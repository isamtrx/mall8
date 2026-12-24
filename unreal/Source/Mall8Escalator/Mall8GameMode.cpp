#include "Mall8GameMode.h"

#include "Mall8EscalatorBelt.h"
#include "Mall8StrideCameraModifier.h"

#include "Camera/PlayerCameraManager.h"

#include "Components/InputComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/Canvas.h"
#include "Engine/TargetPoint.h"
#include "Engine/TextRenderActor.h"
#include "Engine/TriggerBox.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "GameFramework/RootMotionSource.h"
#include "InputCoreTypes.h"
#include "Math/RandomStream.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

#if PLATFORM_WASM
#include <cstdio>
#include <emscripten/emscripten.h>
#endif

namespace
{
bool LoadNaturalCameraPreference()
{
#if PLATFORM_WASM
    return MAIN_THREAD_EM_ASM_INT({
        const defaultValue = typeof matchMedia === 'function'
            && matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1;
        try {
            const stored = localStorage.getItem('mall8-natural-camera');
            return stored === '1' ? 1 : stored === '0' ? 0 : defaultValue;
        } catch (error) {
            return defaultValue;
        }
    }, 0) != 0;
#else
    bool bEnabled = true;
    if (GConfig)
    {
        GConfig->GetBool(TEXT("Mall8.Camera"), TEXT("Natural"), bEnabled, GGameUserSettingsIni);
    }
    return bEnabled;
#endif
}

void SaveNaturalCameraPreference(bool bEnabled)
{
#if PLATFORM_WASM
    MAIN_THREAD_EM_ASM({
        try {
            localStorage.setItem('mall8-natural-camera', $0 ? '1' : '0');
        } catch (error) {
            // The camera mode remains available for this session with storage disabled.
        }
    }, bEnabled ? 1 : 0);
#else
    if (GConfig)
    {
        GConfig->SetBool(TEXT("Mall8.Camera"), TEXT("Natural"), bEnabled, GGameUserSettingsIni);
        GConfig->Flush(false, GGameUserSettingsIni);
    }
#endif
}
}

AMall8GameMode::AMall8GameMode()
{
    static const ConstructorHelpers::FClassFinder<APawn> Character(
        TEXT("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"));
    static const ConstructorHelpers::FClassFinder<APlayerController> Controller(
        TEXT("/Game/FirstPerson/Blueprints/BP_FirstPersonPlayerController"));
    if (Character.Class)
    {
        DefaultPawnClass = Character.Class;
    }
    if (Controller.Class)
    {
        PlayerControllerClass = Controller.Class;
    }
    HUDClass = AMall8HUD::StaticClass();
}

void AMall8GameMode::StartPlay()
{
    Super::StartPlay();
    ReadTestOptions();
    FindRoute();
    FindEscalatorBelts();
    if (!bRouteReady)
    {
        SetFeedback(TEXT("Le parcours est incomplet."), 8.0f);
        return;
    }

    bNaturalCamera = LoadNaturalCameraPreference();
    PickAnomalies();
    for (int32 Floor = 1; Floor <= TopFloor; ++Floor)
    {
        ShowVariant(Floor, EAnomaly::Normal);
    }
    EnterFloor(TopFloor);
    SetFeedback(TEXT("Descendez si tout semble normal. Sinon, revenez en arri\u00e8re."), 10.0f);

    if (APlayerController* Controller = GetWorld()->GetFirstPlayerController())
    {
        EnableInput(Controller);
        BindPlayerToEscalatorBelts(*Controller);
        if (APlayerCameraManager* CameraManager = Controller->PlayerCameraManager)
        {
            StrideCamera = Cast<UMall8StrideCameraModifier>(
                CameraManager->AddNewCameraModifier(UMall8StrideCameraModifier::StaticClass()));
        }
        if (InputComponent)
        {
            InputComponent->BindKey(EKeys::R, IE_Pressed, this, &AMall8GameMode::Replay);
            InputComponent->BindKey(EKeys::B, IE_Pressed, this, &AMall8GameMode::ToggleNaturalCamera);
        }
    }
    if (bTrace)
    {
        GetWorldTimerManager().SetTimer(PoseTimer, this, &AMall8GameMode::TracePose, 0.2f, true);
    }
}

void AMall8GameMode::FindEscalatorBelts()
{
    for (TActorIterator<AMall8EscalatorBelt> It(GetWorld()); It; ++It)
    {
        if (It->IsReady())
        {
            EscalatorBelts.Add(*It);
        }
    }

    Trace(FString::Printf(TEXT("BELTS ready=%d expected=%d"), EscalatorBelts.Num(), TopFloor));
}

void AMall8GameMode::BindPlayerToEscalatorBelts(APlayerController& Controller)
{
    Controller.OnPossessedPawnChanged.AddUniqueDynamic(this, &AMall8GameMode::OnPlayerPawnChanged);
    OnPlayerPawnChanged(nullptr, Controller.GetPawn());
}

void AMall8GameMode::OnPlayerPawnChanged(APawn*, APawn* NewPawn)
{
    if (ACharacter* Previous = BeltCharacter.Get())
    {
        StopBelt(true);
        Previous->OnCharacterMovementUpdated.RemoveDynamic(this, &AMall8GameMode::OnBeltMovementUpdated);
        Previous->MovementModeChangedDelegate.RemoveDynamic(this, &AMall8GameMode::OnBeltMovementModeChanged);
    }
    BeltCharacter = Cast<ACharacter>(NewPawn);
    if (ACharacter* Current = BeltCharacter.Get())
    {
        Current->OnCharacterMovementUpdated.AddUniqueDynamic(this, &AMall8GameMode::OnBeltMovementUpdated);
        Current->MovementModeChangedDelegate.AddUniqueDynamic(this, &AMall8GameMode::OnBeltMovementModeChanged);
    }
}

void AMall8GameMode::OnBeltMovementUpdated(float, FVector, FVector)
{
    ACharacter* Character = BeltCharacter.Get();
    UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr;
    if (!Movement || !Movement->IsMovingOnGround() || bTransitionPending || bWon)
    {
        StopBelt(false);
        return;
    }

    const AMall8EscalatorBelt* Previous = ActiveBelt.Get();
    if (Previous && Previous->CanCarry(*Character, true))
    {
        return;
    }
    StopBelt(false);

    for (const TWeakObjectPtr<AMall8EscalatorBelt>& WeakBelt : EscalatorBelts)
    {
        AMall8EscalatorBelt* Belt = WeakBelt.Get();
        if (!Belt || !Belt->CanCarry(*Character, false))
        {
            continue;
        }

        TSharedPtr<FRootMotionSource_ConstantForce> Drive = MakeShared<FRootMotionSource_ConstantForce>();
        Drive->InstanceName = TEXT("Mall8EscalatorDrive");
        Drive->AccumulateMode = ERootMotionAccumulateMode::Additive;
        Drive->Duration = -1.0f;
        Drive->Force = Belt->GetBeltVelocity();
        BeltMotionSourceId = Movement->ApplyRootMotionSource(Drive);
        if (BeltMotionSourceId != static_cast<uint16>(ERootMotionSourceID::Invalid))
        {
            ActiveBelt = Belt;
            if (bTrace)
            {
                Trace(FString::Printf(TEXT("BELT action=enter flight=%d %s"), Belt->GetFlightId(), *PoseFields()));
            }
        }
        return;
    }
}

void AMall8GameMode::OnBeltMovementModeChanged(ACharacter* Character, EMovementMode, uint8)
{
    if (Character && Character == BeltCharacter.Get() && !Character->GetCharacterMovement()->IsMovingOnGround())
    {
        StopBelt(false);
    }
}

void AMall8GameMode::StopBelt(bool bStopMovement)
{
    if (BeltMotionSourceId == static_cast<uint16>(ERootMotionSourceID::Invalid))
    {
        return;
    }

    const AMall8EscalatorBelt* Belt = ActiveBelt.Get();
    ACharacter* Character = BeltCharacter.Get();
    if (UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr)
    {
        if (TSharedPtr<FRootMotionSource> Drive = Movement->GetRootMotionSourceByID(BeltMotionSourceId))
        {
            // Unreal normally preserves an additive source's momentum on removal.
            // Zero only the belt contribution; keep input velocity on ordinary exits.
            Drive->RootMotionParams.Clear();
            if (bStopMovement)
            {
                Drive->FinishVelocityParams.Mode = ERootMotionFinishVelocityMode::SetVelocity;
                Drive->FinishVelocityParams.SetVelocity = FVector::ZeroVector;
            }
        }
        Movement->RemoveRootMotionSourceByID(BeltMotionSourceId);
    }
    BeltMotionSourceId = static_cast<uint16>(ERootMotionSourceID::Invalid);
    ActiveBelt.Reset();

    if (bTrace && Belt)
    {
        Trace(FString::Printf(TEXT("BELT action=leave flight=%d %s"), Belt->GetFlightId(), *PoseFields()));
    }
}

void AMall8GameMode::ReadTestOptions()
{
    const TCHAR* CommandLine = FCommandLine::Get();
    bUseTestSeed = FParse::Value(CommandLine, TEXT("Mall8TestSeed="), TestSeed);
    bTrace = bUseTestSeed || FParse::Param(CommandLine, TEXT("Mall8Trace"));

    FString Sequence;
    if (!FParse::Value(CommandLine, TEXT("Mall8TestSequence="), Sequence, false))
    {
        return;
    }

    bTrace = true;
    TArray<FString> Entries;
    Sequence.ParseIntoArray(Entries, TEXT(","), false);
    for (const FString& Entry : Entries)
    {
        const FString Token = Entry.TrimStartAndEnd().ToLower();
        if (Token == TEXT("n") || Token == TEXT("normal"))
        {
            TestSequence.Add(EAnomaly::Normal);
        }
        else if (Token == TEXT("e") || Token == TEXT("escalator"))
        {
            TestSequence.Add(EAnomaly::Escalator);
        }
        else if (Token == TEXT("g") || Token == TEXT("gallery"))
        {
            TestSequence.Add(EAnomaly::Gallery);
        }
        else if (Token == TEXT("a") || Token == TEXT("atrium"))
        {
            TestSequence.Add(EAnomaly::Atrium);
        }
        else
        {
            TestSequence.Reset();
            break;
        }
    }
    if (TestSequence.Num() != TopFloor)
    {
        TestSequence.Reset();
        Trace(TEXT("TEST_INVALID_SEQUENCE expected=8"));
    }
}

void AMall8GameMode::PickAnomalies()
{
    FRandomStream Random(bUseTestSeed ? TestSeed : FMath::Rand());
    const EAnomaly Outcomes[] = {
        EAnomaly::Normal, EAnomaly::Normal, EAnomaly::Normal,
        EAnomaly::Escalator, EAnomaly::Gallery, EAnomaly::Atrium
    };

    for (int32 Floor = TopFloor; Floor > 0; --Floor)
    {
        Floors[Floor].Anomaly = TestSequence.IsEmpty()
            ? Outcomes[Random.RandRange(0, UE_ARRAY_COUNT(Outcomes) - 1)]
            : TestSequence[TopFloor - Floor];
    }
}

void AMall8GameMode::FindRoute()
{
    for (TActorIterator<AActor> It(GetWorld()); It; ++It)
    {
        AActor* Actor = *It;
        for (const FName Tag : Actor->Tags)
        {
            if (Tag == TEXT("Mall8.Exit"))
            {
                Exit = Cast<ATriggerBox>(Actor);
                continue;
            }

            FString Name = Tag.ToString();
            FString TagRole;
            FString Number;
            if (!Name.RemoveFromStart(TEXT("Mall8.")) || !Name.Split(TEXT("."), &TagRole, &Number))
            {
                continue;
            }

            const int32 Floor = FCString::Atoi(*Number);
            if (Floor < 0 || Floor > TopFloor || Number != FString::FromInt(Floor))
            {
                continue;
            }

            FFloor& Route = Floors[Floor];
            if (TagRole == TEXT("Spawn"))
            {
                if ((Floor == TopFloor && Actor->IsA<APlayerStart>())
                    || (Floor != TopFloor && Actor->IsA<ATargetPoint>()))
                {
                    Route.Spawn = Actor;
                }
            }
            else if (TagRole == TEXT("Descend"))
            {
                Route.Descend = Cast<ATriggerBox>(Actor);
            }
            else if (TagRole == TEXT("Ascend"))
            {
                Route.Ascend = Cast<ATriggerBox>(Actor);
            }
            else if (TagRole == TEXT("Return"))
            {
                Route.Return = Cast<ATriggerBox>(Actor);
            }
            else if (TagRole == TEXT("ReturnArrival"))
            {
                Route.ReturnArrival = Cast<ATargetPoint>(Actor);
            }
            else if (TagRole == TEXT("Repeat"))
            {
                if (ATextRenderActor* Sign = Cast<ATextRenderActor>(Actor))
                {
                    Route.ArrivalSigns.AddUnique(Sign);
                }
            }
            else if (TagRole == TEXT("Mannequin"))
            {
                Route.Gallery.AddUnique(Actor);
            }
            else if (TagRole == TEXT("Atrium"))
            {
                Route.Atrium.AddUnique(Actor);
            }
            else if (TagRole == TEXT("AtriumBottom"))
            {
                Route.AtriumBottom.AddUnique(Actor);
            }
        }
    }

    bRouteReady = Exit.IsValid() && Floors[0].Spawn.IsValid();
    for (int32 Floor = 1; Floor <= TopFloor; ++Floor)
    {
        const FFloor& Route = Floors[Floor];
        if (!Route.Spawn.IsValid() || !Route.Descend.IsValid() || !Route.Ascend.IsValid()
            || !Route.Return.IsValid() || !Floors[Floor - 1].ReturnArrival.IsValid()
            || Route.ArrivalSigns.IsEmpty() || Route.Gallery.IsEmpty() || Route.Atrium.IsEmpty())
        {
            bRouteReady = false;
            Trace(FString::Printf(
                TEXT("ROUTE_MISSING floor=%d spawn=%d descend=%d ascend=%d return=%d arrival=%d repeat=%d gallery=%d atrium=%d"),
                Floor, Route.Spawn.IsValid(), Route.Descend.IsValid(), Route.Ascend.IsValid(),
                Route.Return.IsValid(), Floors[Floor - 1].ReturnArrival.IsValid(),
                Route.ArrivalSigns.Num(), Route.Gallery.Num(), Route.Atrium.Num()));
        }
    }
    Trace(FString::Printf(TEXT("ROUTE ready=%d ground_spawn=%d exit=%d"),
        bRouteReady, Floors[0].Spawn.IsValid(), Exit.IsValid()));
    if (!bRouteReady)
    {
        return;
    }

    for (int32 Floor = 1; Floor <= TopFloor; ++Floor)
    {
        BindThreshold(Floors[Floor].Descend.Get(), Floor, EChoice::Descend);
        BindThreshold(Floors[Floor].Ascend.Get(), Floor - 1, EChoice::Ascend);
        BindThreshold(Floors[Floor].Return.Get(), Floor, EChoice::Return);
    }
    BindThreshold(Exit.Get(), 0, EChoice::Exit);
}

void AMall8GameMode::BindThreshold(ATriggerBox* Trigger, int32 Floor, EChoice Choice)
{
    Thresholds.Add(Trigger, FThreshold{Floor, Choice});
    Trigger->OnActorBeginOverlap.AddUniqueDynamic(this, &AMall8GameMode::OnThresholdEntered);
    if (Choice == EChoice::Return)
    {
        Trigger->OnActorEndOverlap.AddUniqueDynamic(this, &AMall8GameMode::OnThresholdExited);
    }
}

void AMall8GameMode::ShowVariant(int32 Floor, EAnomaly Anomaly)
{
    FFloor& Route = Floors[Floor];
    const int32 Number = Anomaly == EAnomaly::Escalator ? Floor : Floor - 1;
    for (const TWeakObjectPtr<ATextRenderActor>& Sign : Route.ArrivalSigns)
    {
        if (ATextRenderActor* Actor = Sign.Get())
        {
            Actor->GetTextRender()->SetText(FText::AsNumber(Number));
        }
    }

    const auto SetVisible = [](const TArray<TWeakObjectPtr<AActor>>& Group, bool bVisible)
    {
        for (const TWeakObjectPtr<AActor>& Item : Group)
        {
            if (AActor* Actor = Item.Get())
            {
                Actor->SetActorHiddenInGame(!bVisible);
            }
        }
    };
    SetVisible(Route.Gallery, Anomaly == EAnomaly::Gallery);
    SetVisible(Route.Atrium, Anomaly == EAnomaly::Atrium);
    SetVisible(Route.AtriumBottom, Anomaly != EAnomaly::Atrium);
}

void AMall8GameMode::EnterFloor(int32 Floor)
{
    if (CurrentFloor > 0 && CurrentFloor != Floor)
    {
        ShowVariant(CurrentFloor, EAnomaly::Normal);
    }
    CurrentFloor = Floor;
    if (Floor > 0)
    {
        ShowVariant(Floor, Floors[Floor].Anomaly);
    }
    Trace(FString::Printf(TEXT("FLOOR floor=%d anomaly=%s %s"),
        Floor, AnomalyName(Floors[Floor].Anomaly), *PoseFields()));
}

bool AMall8GameMode::MovePlayerToFloor(int32 Floor)
{
    const AActor* Destination = Floors[Floor].Spawn.Get();
    APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    APawn* Pawn = Controller ? Controller->GetPawn() : nullptr;
    if (!Destination || !Pawn)
    {
        Trace(FString::Printf(TEXT("MOVE_FAILED floor=%d"), Floor));
        SetFeedback(TEXT("Le point de reprise est indisponible."), 6.0f);
        return false;
    }

    StopBelt(true);
    if (ACharacter* Character = Cast<ACharacter>(Pawn))
    {
        Character->GetCharacterMovement()->StopMovementImmediately();
    }
    const FRotator ViewRotation = Destination->GetActorRotation();
    const FRotator BodyRotation(0, ViewRotation.Yaw, 0);
    if (!Pawn->SetActorLocationAndRotation(
        Destination->GetActorLocation(), BodyRotation, false, nullptr, ETeleportType::TeleportPhysics))
    {
        Trace(FString::Printf(TEXT("MOVE_FAILED floor=%d"), Floor));
        return false;
    }
    Controller->SetControlRotation(ViewRotation);
    return true;
}

bool AMall8GameMode::MoveThroughService(int32 Floor, const FVector& Source)
{
    const ATargetPoint* Destination = Floors[Floor].ReturnArrival.Get();
    const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    APawn* Pawn = Controller ? Controller->GetPawn() : nullptr;
    if (!Destination || !Pawn)
    {
        return false;
    }

    StopBelt(false);
    const FVector Offset = Pawn->GetActorLocation() - Source;
    // The receiving marker is 32 cm south of its trigger centre, inside the capsule overlap.
    const FVector Arrival = Destination->GetActorLocation() + FVector(
        FMath::Clamp(Offset.X, -50.0, 50.0), FMath::Clamp(Offset.Y + 32.0, -2.0, 35.0), 0.0);
    SuppressedReturnFloor = Floors[Floor].Return.IsValid() ? Floor : INDEX_NONE;
    if (Pawn->SetActorLocation(Arrival, false, nullptr, ETeleportType::TeleportPhysics))
    {
        return true;
    }
    SuppressedReturnFloor = INDEX_NONE;
    return false;
}

void AMall8GameMode::OnThresholdEntered(AActor* OverlappedActor, AActor* OtherActor)
{
    const FThreshold* Threshold = Thresholds.Find(OverlappedActor);
    const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    if (bTransitionPending || bWon || !Threshold || Threshold->Floor != CurrentFloor
        || !Controller || OtherActor != Controller->GetPawn())
    {
        return;
    }

    if (Threshold->Choice == EChoice::Exit)
    {
        StopBelt(false);
        bWon = true;
        SetFeedback(TEXT("Sortie atteinte. R pour rejouer."), 0.0f);
        Trace(FString::Printf(TEXT("WIN floor=0 %s"), *PoseFields()));
        return;
    }

    if (Threshold->Choice == EChoice::Return
        && (SuppressedReturnFloor == CurrentFloor || OtherActor->GetVelocity().Y <= 0.0))
    {
        return;
    }

    const EChoice Expected = Floors[CurrentFloor].Anomaly == EAnomaly::Normal
        ? EChoice::Descend : EChoice::Return;
    const bool bAscending = Threshold->Choice == EChoice::Ascend;
    const bool bCorrect = bAscending || Expected == Threshold->Choice;
    if (!bAscending)
    {
        Trace(FString::Printf(TEXT("CHOICE floor=%d action=%s correct=%d %s"),
            CurrentFloor, Threshold->Choice == EChoice::Descend ? TEXT("descend") : TEXT("return"),
            bCorrect, *PoseFields()));
    }

    bTransitionPending = true;
    GetWorldTimerManager().SetTimerForNextTick(
        FTimerDelegate::CreateUObject(this, &AMall8GameMode::CompleteChoice, Threshold->Choice,
            bCorrect, OverlappedActor->GetActorLocation()));
}

void AMall8GameMode::OnThresholdExited(AActor* OverlappedActor, AActor* OtherActor)
{
    const FThreshold* Threshold = Thresholds.Find(OverlappedActor);
    const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    if (Threshold && Threshold->Choice == EChoice::Return && Threshold->Floor == SuppressedReturnFloor
        && Controller && OtherActor == Controller->GetPawn())
    {
        SuppressedReturnFloor = INDEX_NONE;
    }
}

void AMall8GameMode::CompleteChoice(EChoice Choice, bool bCorrect, FVector Source)
{
    if (Choice == EChoice::Ascend)
    {
        const int32 PreviousFloor = CurrentFloor + 1;
        Trace(FString::Printf(TEXT("ASCEND from=%d to=%d %s"), CurrentFloor, PreviousFloor, *PoseFields()));
        EnterFloor(PreviousFloor);
        SetFeedback(FString(), 0.0f);
    }
    else if (!bCorrect)
    {
        ResetRun(TEXT("error"));
    }
    else
    {
        const int32 NextFloor = CurrentFloor - 1;
        if (Choice == EChoice::Descend || MoveThroughService(NextFloor, Source))
        {
            EnterFloor(NextFloor);
            SetFeedback(NextFloor == 0 ? TEXT("Rejoignez la porte SORTIE.") : TEXT(""), 8.0f);
        }
        else
        {
            Trace(FString::Printf(TEXT("MOVE_FAILED floor=%d"), NextFloor));
            SetFeedback(TEXT("Le passage de service est indisponible."), 6.0f);
        }
    }
    bTransitionPending = false;
}

void AMall8GameMode::Replay()
{
    if (bWon && !bTransitionPending)
    {
        bTransitionPending = true;
        ResetRun(TEXT("replay"));
        bTransitionPending = false;
    }
}

FVector AMall8GameMode::GetCameraBeltVelocity() const
{
    const AMall8EscalatorBelt* Belt = ActiveBelt.Get();
    return Belt ? Belt->GetBeltVelocity() : FVector::ZeroVector;
}

void AMall8GameMode::ToggleNaturalCamera()
{
    bNaturalCamera = !bNaturalCamera;
    SaveNaturalCameraPreference(bNaturalCamera);
    if (!bWon)
    {
        SetFeedback(bNaturalCamera ? TEXT("Cam\u00e9ra naturelle.") : TEXT("Cam\u00e9ra stabilis\u00e9e."), 2.0f);
    }
    Trace(FString::Printf(TEXT("CAMERA mode=%s"), bNaturalCamera ? TEXT("natural") : TEXT("steady")));
}

void AMall8GameMode::ResetRun(const TCHAR* Reason)
{
    if (!MovePlayerToFloor(TopFloor))
    {
        return;
    }

    Trace(FString::Printf(TEXT("RESET from=%d reason=%s"), CurrentFloor, Reason));
    SuppressedReturnFloor = INDEX_NONE;
    bWon = false;
    PickAnomalies();
    EnterFloor(TopFloor);
    SetFeedback(FCString::Strcmp(Reason, TEXT("replay")) == 0
        ? TEXT("Nouvelle partie.") : TEXT("Erreur. Retour au 8."), 5.0f);
}

FString AMall8GameMode::GetFeedback() const
{
    return bWon || GetWorld()->GetTimeSeconds() < FeedbackUntil ? Feedback : FString();
}

void AMall8GameMode::SetFeedback(FString Text, float Seconds)
{
    Feedback = MoveTemp(Text);
    FeedbackUntil = GetWorld()->GetTimeSeconds() + Seconds;
}

void AMall8GameMode::TracePose() const
{
    Trace(FString::Printf(TEXT("POSE floor=%d %s"), CurrentFloor, *PoseFields()));
}

FString AMall8GameMode::PoseFields() const
{
    const APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    const APawn* Pawn = Controller ? Controller->GetPawn() : nullptr;
    if (!Pawn)
    {
        return TEXT("pawn=none");
    }

    const FVector Position = Pawn->GetActorLocation();
    const FVector Velocity = Pawn->GetVelocity();
    const FRotator Rotation = Controller->GetControlRotation();
    const double Time = GetWorld()->GetTimeSeconds();
    const AMall8EscalatorBelt* Belt = ActiveBelt.Get();
    const ACharacter* Character = Cast<ACharacter>(Pawn);
    const UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr;
    const FVector BeltVelocity = Belt ? Belt->GetBeltVelocity() : FVector::ZeroVector;
    const APlayerCameraManager* CameraManager = Controller->PlayerCameraManager;
    const FMinimalViewInfo* View = CameraManager ? &CameraManager->GetCameraCacheView() : nullptr;
    const FVector CameraPosition = View ? View->Location : Position;
    const FRotator CameraRotation = View ? View->Rotation : Rotation;
    const UMall8StrideCameraModifier* Camera = StrideCamera.Get();
    return FString::Printf(
        TEXT("x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f t=%.4f vx=%.2f vy=%.2f vz=%.2f "
             "belt=%d s=%.2f belt_vx=%.3f belt_vz=%.3f phase=%.5f grounded=%d "
             "cam_x=%.3f cam_y=%.3f cam_z=%.3f cam_yaw=%.3f cam_pitch=%.3f cam_roll=%.3f "
             "cam_offset_z=%.4f cam_base_motion=%.4f cam_mode=%s cam_speed=%.2f"),
        Position.X, Position.Y, Position.Z, Rotation.Yaw, Rotation.Pitch, Time,
        Velocity.X, Velocity.Y, Velocity.Z, Belt ? Belt->GetFlightId() : 0,
        Belt ? Belt->DistanceAlong(Position) : 0.0, BeltVelocity.X,
        Belt ? Belt->GetBeltVerticalSpeed() : 0.0, AMall8EscalatorBelt::PhaseAtTime(Time),
        Movement && Movement->IsMovingOnGround(),
        CameraPosition.X, CameraPosition.Y, CameraPosition.Z,
        CameraRotation.Yaw, CameraRotation.Pitch, CameraRotation.Roll,
        Camera ? Camera->GetLastOffsetZ() : 0.0, Camera ? Camera->GetBaseMotion() : 0.0,
        bNaturalCamera ? TEXT("natural") : TEXT("steady"), Camera ? Camera->GetStrideSpeed() : 0.0);
}

void AMall8GameMode::Trace(const FString& Event) const
{
    if (!bTrace)
    {
        return;
    }

#if PLATFORM_WASM
    std::printf("MALL8 %s\n", TCHAR_TO_UTF8(*Event));
    std::fflush(stdout);
#else
    UE_LOG(LogTemp, Display, TEXT("MALL8 %s"), *Event);
#endif
}

const TCHAR* AMall8GameMode::AnomalyName(EAnomaly Anomaly)
{
    switch (Anomaly)
    {
    case EAnomaly::Escalator: return TEXT("escalator");
    case EAnomaly::Gallery: return TEXT("gallery");
    case EAnomaly::Atrium: return TEXT("atrium");
    default: return TEXT("normal");
    }
}

void AMall8HUD::DrawHUD()
{
    Super::DrawHUD();
    const AMall8GameMode* Game = GetWorld()->GetAuthGameMode<AMall8GameMode>();
    if (!Canvas || !Game)
    {
        return;
    }

    const FLinearColor Ink(0.94f, 0.93f, 0.87f, 1.0f);
    if (Game->IsRouteReady())
    {
        const int32 Floor = Game->GetFloor();
        const FString Label = Floor == 0
            ? TEXT("Rez-de-chauss\u00e9e")
            : FString::Printf(TEXT("\u00c9tage %d"), Floor);
        DrawText(Label, Ink, 24.0f, 21.0f, nullptr, 1.35f);
    }

    if (const FString Message = Game->GetFeedback(); !Message.IsEmpty())
    {
        DrawText(Message, Ink, 24.0f, Canvas->ClipY - 43.0f, nullptr, 1.25f);
    }
}
