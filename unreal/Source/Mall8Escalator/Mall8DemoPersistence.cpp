#include "Mall8DemoMode.h"
#include "Mall8DemoStage.h"
#include "Mall8DemoOptions.h"
#include "Mall8DemoShared.h"
#include "Mall8RunSubsystem.h"
#include "Mall8SlotStorage.h"
#include "mall8/director.h"
#include "mall8/floor.h"
#include "mall8/save.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/CapsuleComponent.h"
#include "Engine/TargetPoint.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GenericPlatform/GenericPlatformFile.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Guid.h"
#include "Misc/Paths.h"
#include "Sound/SoundMix.h"
#include "Kismet/GameplayStatics.h"

namespace {
class FReadOnlySlot final : public mall8::ISlotStorage {
public:
    FReadOnlySlot(FMall8SlotStorage& InStorage, int InSlot) : Storage(InStorage), Slot(InSlot) {}
    bool Read(int Index, std::vector<std::uint8_t>& Bytes) override { return Index == 0 && Storage.Read(Slot, Bytes); }
    bool Write(int, const std::vector<std::uint8_t>&) override { return false; }
private:
    FMall8SlotStorage& Storage;
    int Slot;
};
}

const mall8::Catalog& AMall8DemoMode::DemoCatalog()
{
    static const mall8::Catalog Catalog = {
#include "Mall8DemoCatalog.inl"
    };
    return Catalog;
}

void AMall8DemoMode::OpenSave()
{
    bLoadingRetry = true;
    bResumeInPlace = false;
    SlotToArchive.Reset();
    Screen = EScreen::ProtectedSave;
    if (!Runs.IsValid())
    {
        Problem = TEXT("Le service de sauvegarde est indisponible.");
        return;
    }
    FMall8SlotStorage Storage(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("SaveGames/Mall8")));
    IPlatformFile& Files = FPlatformFileManager::Get().GetPlatformFile();
    int32 Good = 0;
    int32 Damaged = 0;
    FString DamagedPath;
    for (int32 Slot = 0; Slot < mall8::kSlotCount; ++Slot)
    {
        const FString Path = Storage.SlotPath(Slot);
        if (Files.DirectoryExists(*Path) || (Files.FileExists(*Path) && !TUniquePtr<IFileHandle>(Files.OpenRead(*Path))))
        {
            Problem = TEXT("Un fichier de sauvegarde est inaccessible. Vérifiez le dossier de sauvegarde.");
            return;
        }
        FReadOnlySlot View(Storage, Slot);
        mall8::RunStore Probe(View);
        mall8::RunState Ignored;
        switch (Probe.Load(Ignored))
        {
        case mall8::LoadStatus::NewerSchema:
            Problem = TEXT("Sauvegarde créée par une version plus récente de Mall8. Utilisez cette version.");
            return;
        case mall8::LoadStatus::Corrupt:
            ++Damaged;
            DamagedPath = Path;
            break;
        case mall8::LoadStatus::Loaded:
            ++Good;
            break;
        case mall8::LoadStatus::Empty:
            break;
        }
    }
    if (Damaged)
    {
        if (Damaged == 1 && Good == 1)
        {
            SlotToArchive = DamagedPath;
            Problem = TEXT("Un emplacement est endommagé. L’autre contient une visite récupérable.");
        }
        else
        {
            Problem = TEXT("Sauvegarde endommagée. Replacez une copie intacte dans le dossier avant de réessayer.");
        }
        return;
    }

    if (Sequencer)
    {
        Sequencer->Teardown();
        Sequencer.Reset();
    }
    const mall8::LoadStatus Status = Runs->Open(DemoCatalog(), RunSeed());
    mall8::RunDirector* Run = Director();
    if (Status == mall8::LoadStatus::Corrupt || Status == mall8::LoadStatus::NewerSchema || !Run || !Run->HasRun())
    {
        Problem = (Status == mall8::LoadStatus::NewerSchema)
            ? TEXT("Sauvegarde créée par une version plus récente de Mall8.")
            : TEXT("Sauvegarde illisible. Vérifiez les fichiers de partie avant de réessayer.");
        return;
    }
    Sequencer = MakeUnique<mall8::VisitSequencer>(*Run, *Stage);
    bExistingRun = Status == mall8::LoadStatus::Loaded;
    bLoadingRetry = false;
    if (!Run->SaveIsCurrent())
    {
        Problem = TEXT("Impossible d’enregistrer le départ de la partie.");
        Screen = EScreen::WriteFault;
        return;
    }
    Screen = EScreen::Menu;
    LogState(TEXT("OPEN"));
}

void AMall8DemoMode::ArchiveDamagedSlot()
{
    if (SlotToArchive.IsEmpty())
    {
        return;
    }
    const FString Archive = SlotToArchive + TEXT(".endommage-") + FGuid::NewGuid().ToString();
    IPlatformFile& Files = FPlatformFileManager::Get().GetPlatformFile();
    if (!Files.MoveFile(*Archive, *SlotToArchive))
    {
        Problem = TEXT("Impossible de conserver une copie du fichier endommagé. Réessayez après vérification.");
        return;
    }
    UE_LOG(LogTemp, Display, TEXT("MALL8 DEMO SAVE damaged slot archived to %s"), *Archive);
    OpenSave();
}

void AMall8DemoMode::PresentVisitAfterSave()
{
    mall8::RunDirector* Run = Director();
    bResumeInPlace = false;
    if (!Run || !Run->HasRun() || !Sequencer)
    {
        Screen = EScreen::ProtectedSave;
        Problem = TEXT("Aucune visite récupérable.");
        return;
    }
    if (!Run->SaveIsCurrent())
    {
        Screen = EScreen::WriteFault;
        Problem = TEXT("La visite est en mémoire. L’écriture de la sauvegarde doit être retentée.");
        LogState(TEXT("WRITE_PENDING"));
        return;
    }
    const mall8::Phase Phase = Run->State().phase;
    const bool bGround = Phase == mall8::Phase::GroundFloor;
    const bool bFinished = Phase == mall8::Phase::Completed;
    AActor* Anchor = Markers.FindRef(bFinished ? FName(TEXT("Street")) :
        bGround ? FName(TEXT("Ground")) :
        Phase == mall8::Phase::Tutorial && !bGallerySeen ? FName(TEXT("Start")) : FName(TEXT("Arrival"))).Get();
    if (!Anchor || !MoveTo(Anchor->GetActorLocation() +
        (bFinished ? Anchor->GetActorForwardVector().GetSafeNormal2D() * 110.0 : FVector::ZeroVector),
        Anchor->GetActorRotation()))
    {
        Screen = EScreen::SceneFault;
        Problem = TEXT("Le point d’arrivée de la visite est obstrué ou introuvable.");
        LogState(TEXT("PLACE_FAILED"));
        return;
    }
    PresentAtCurrentPosition();
}

void AMall8DemoMode::PresentAtCurrentPosition()
{
    const mall8::RunDirector& Run = *Director();
    const mall8::Phase Phase = Run.State().phase;
    Stage->SetTutorial(Phase == mall8::Phase::Tutorial);
    Stage->SetLearnReady(bGallerySeen);
    LastSeenPosition = Body->GetCapsuleComponent()->GetComponentLocation();
    if (Phase == mall8::Phase::Completed)
    {
        Sequencer->Teardown();
        Screen = EScreen::Finished;
    }
    else if (!Sequencer->Present())
    {
        Screen = EScreen::SceneFault;
        Problem = TEXT("La scène de cette visite n’a pas pu être présentée.");
        return;
    }
    else if (!Run.SaveIsCurrent())
    {
        Screen = EScreen::WriteFault;
        Problem = TEXT("L’état visible de la visite doit être enregistré avant de continuer.");
        return;
    }
    else
    {
        Screen = EScreen::Play;
        bResumeInPlace = true;
    }
    bRetryPresentInPlace = false;
    Problem.Reset();
    bExistingRun = true;
    VisitStartedAt = GetWorld()->GetTimeSeconds();
    if (bChimeOnArrival)
    {
        Stage->PlayChime();
        bChimeOnArrival = false;
    }
    SetNotice(NextNotice);
    NextNotice.Reset();
    LogState(TEXT("PRESENT"));
}

void AMall8DemoMode::StartNew()
{
    if (!Director() || !Director()->HasRun() || !Director()->SaveIsCurrent() ||
        Screen == EScreen::ProtectedSave || Screen == EScreen::WriteFault)
    {
        return;
    }
    FadeTo([this]
    {
        PassageRoute.Reset();
        bLinkPending = false;
        bRetryPresentInPlace = false;
        Runs->Restart(RunSeed());
        bGallerySeen = false;
        bChimeOnArrival = false;
        NextNotice = TEXT("Mémorisez la galerie jusqu’à la porte de service, derrière vous, puis revenez à l’escalator.");
        PresentVisitAfterSave();
    });
}

void AMall8DemoMode::StartEvaluation()
{
    if (!IsPlaying() || !CanReadLearn())
    {
        return;
    }
    const uint64 Id = Director()->State().visit.id;
    FadeTo([this, Id]
    {
        if (Director()->EndTutorial(Id))
        {
            NextNotice = TEXT("Repérage terminé. La ronde commence au huitième étage.");
            LogState(TEXT("LEARN"));
        }
        PresentVisitAfterSave();
    });
}

void AMall8DemoMode::Commit(mall8::Route Route)
{
    if (PassageRoute.IsSet())
    {
        return;
    }
    const uint64 Id = Director()->State().visit.id;
    const double Seconds = GetWorld()->GetTimeSeconds() - VisitStartedAt;
    const mall8::Verdict Verdict = Sequencer->Commit(Id, Route, Seconds);
    if (!Verdict.accepted)
    {
        NextNotice = TEXT("La visite reprend depuis son entrée.");
        FadeTo([this] { PresentVisitAfterSave(); });
        return;
    }

    PassageRoute = Route;
    ResetGates(true);
    const mall8::Commitment& Result = Verdict.commitment;
    if (bTrace)
    {
        const FVector Position = Body->GetActorLocation();
        const FRotator View = Player->GetControlRotation();
        UE_LOG(LogTemp, Display,
            TEXT("MALL8 DEMO VERDICT visit=%llu floor=%d choice=%s presented=%s correct=%d destination=%d saved=%d"),
            static_cast<unsigned long long>(Result.visitId), Result.level, mall8demo::shared::PassageName(Route),
            *mall8demo::shared::DisplayAnomaly(Result.presented), Result.correct, Result.destination, Verdict.saved);
        UE_LOG(LogTemp, Display,
            TEXT("MALL8 DEMO LINK_START route=%s visit=%llu destination=%d saved=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f"),
            mall8demo::shared::PassageName(Route), static_cast<unsigned long long>(Result.visitId), Result.destination, Verdict.saved,
            Position.X, Position.Y, Position.Z, View.Yaw, View.Pitch);
    }

    bChimeOnArrival = !Result.correct;
    NextNotice = !Result.correct ? TEXT("Mauvaise issue. Retour au huitième étage.") :
        Result.destination == 0 ? TEXT("Rez-de-chaussée. Traversez le vestibule pour gagner la rue.") : TEXT("");
    if (!Verdict.saved)
    {
        Screen = EScreen::WriteFault;
        Problem = TEXT("La destination attend l’écriture de la sauvegarde. Appuyez sur R pour reprendre le passage.");
        ClearBelt();
        Body->GetCharacterMovement()->StopMovementImmediately();
        Body->ConsumeMovementInputVector();
        LogState(TEXT("WRITE_PENDING"));
    }
}

void AMall8DemoMode::FinishPassage()
{
    bLinkPending = false;
    mall8::RunDirector* Run = Director();
    if (!PassageRoute.IsSet() || !Run || !Run->SaveIsCurrent() || !Body.IsValid() || !Player.IsValid())
    {
        return;
    }
    const mall8::Route Route = PassageRoute.GetValue();
    const bool bGround = Run->State().phase == mall8::Phase::GroundFloor;
    const AActor* Source = Markers.FindRef(Route == mall8::Route::Descent ? TEXT("SeamDown") : TEXT("SeamReturn")).Get();
    const AActor* Destination = Markers.FindRef(bGround ? TEXT("GroundLink") : TEXT("ArrivalLink")).Get();
    UCharacterMovementComponent* Movement = Body->GetCharacterMovement();
    if (!Source || !Destination)
    {
        Screen = EScreen::SceneFault;
        Problem = TEXT("Un repère de raccord est indisponible.");
        LogState(TEXT("LINK_FAILED"));
        return;
    }

    const FTransform From = mall8demo::shared::PassageFrame(*Source);
    const FTransform To = mall8demo::shared::PassageFrame(*Destination);
    const FVector Before = Body->GetActorLocation();
    const FVector LocalVelocity = From.InverseTransformVectorNoScale(Movement->Velocity);
    const FQuat LocalView = From.InverseTransformRotation(Player->GetControlRotation().Quaternion());
    const FQuat LocalBody = From.InverseTransformRotation(Body->GetActorQuat());
    FVector Offset = From.InverseTransformPositionNoScale(Before);
    const double Clearance = FMath::Max(0.0, mall8demo::shared::PassageHalfWidth -
        Body->GetCapsuleComponent()->GetScaledCapsuleRadius() - 8.0);
    // Keep the crossing overshoot and usable lateral offset. The destination marker
    // is at capsule height: a small negative floor delta must not bury the capsule.
    Offset.X = FMath::Max(0.0, Offset.X);
    Offset.Y = FMath::Clamp(Offset.Y, -Clearance, Clearance);
    Offset.Z = FMath::Clamp(Offset.Z, 0.0, 35.0);
    const FVector Position = To.TransformPositionNoScale(Offset);
    if (!Body->TeleportTo(Position, To.TransformRotation(LocalBody).Rotator(), false, false))
    {
        Screen = EScreen::SceneFault;
        Problem = TEXT("Le corridor d’arrivée est obstrué. Appuyez sur R pour retenter le raccord.");
        ClearBelt();
        Movement->StopMovementImmediately();
        Body->ConsumeMovementInputVector();
        LogState(TEXT("LINK_FAILED"));
        return;
    }

    ClearBelt();
    Player->SetControlRotation(To.TransformRotation(LocalView).Rotator());
    Movement->Velocity = To.TransformVectorNoScale(LocalVelocity);
    Movement->UpdateComponentVelocity();

    if (bTrace)
    {
        const FVector After = Body->GetActorLocation();
        const FVector AfterLocalVelocity = To.InverseTransformVectorNoScale(Movement->Velocity);
        const FRotator BeforeLocalView = LocalView.Rotator();
        const FRotator AfterLocalView = To.InverseTransformRotation(Player->GetControlRotation().Quaternion()).Rotator();
        UE_LOG(LogTemp, Display,
            TEXT("MALL8 DEMO LINK_END route=%s visit=%llu destination=%d from_x=%.2f from_y=%.2f from_z=%.2f to_x=%.2f to_y=%.2f to_z=%.2f local_speed=%.2f local_speed_after=%.2f velocity_delta=%.3f local_yaw=%.2f local_yaw_after=%.2f local_pitch=%.2f local_pitch_after=%.2f"),
            mall8demo::shared::PassageName(Route), static_cast<unsigned long long>(Run->State().last.visitId), Run->State().visit.level,
            Before.X, Before.Y, Before.Z, After.X, After.Y, After.Z, LocalVelocity.Size(), AfterLocalVelocity.Size(),
            FVector::Distance(LocalVelocity, AfterLocalVelocity), BeforeLocalView.Yaw, AfterLocalView.Yaw,
            BeforeLocalView.Pitch, AfterLocalView.Pitch);
    }

    PassageRoute.Reset();
    ResetGates(true);
    bRetryPresentInPlace = true;
    PresentAtCurrentPosition();
}

void AMall8DemoMode::ReachStreet()
{
    const uint64 Id = Director()->State().visit.id;
    FadeTo([this, Id]
    {
        if (Director()->ReachStreet(Id))
        {
            LogState(TEXT("STREET"));
            if (Director()->SaveIsCurrent())
            {
                Screen = EScreen::Finished;
                bResumeInPlace = false;
                Sequencer->Teardown();
                return;
            }
        }
        PresentVisitAfterSave();
    });
}

void AMall8DemoMode::Retry()
{
    if (Screen == EScreen::ProtectedSave || bLoadingRetry)
    {
        OpenSave();
    }
    else if (Screen == EScreen::WriteFault)
    {
        if (Director() && Director()->RetrySave())
        {
            Problem.Reset();
            if (PassageRoute.IsSet())
            {
                Screen = EScreen::Play;
                ResetGates(true);
                LogState(TEXT("LINK_RETRY"));
            }
            else if (bRetryPresentInPlace)
            {
                PresentAtCurrentPosition();
            }
            else
            {
                FadeTo([this] { PresentVisitAfterSave(); });
            }
        }
        else
        {
            Problem = TEXT("Écriture encore impossible. Vérifiez l’accès au dossier puis appuyez sur R.");
        }
    }
    else if (Screen == EScreen::SceneFault && bMapReady)
    {
        if (PassageRoute.IsSet())
        {
            FinishPassage();
        }
        else if (bRetryPresentInPlace)
        {
            PresentAtCurrentPosition();
        }
        else
        {
            FadeTo([this] { PresentVisitAfterSave(); });
        }
    }
}
