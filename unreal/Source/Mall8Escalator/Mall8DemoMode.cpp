#include "Mall8DemoMode.h"

#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/GameInstance.h"
#include "Engine/HitResult.h"
#include "Engine/TargetPoint.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/RootMotionSource.h"
#include "GenericPlatform/GenericPlatformFile.h"
#include "HAL/PlatformFileManager.h"
#include "InputKeyEventArgs.h"
#include "Kismet/GameplayStatics.h"
#include "Mall8DemoHUD.h"
#include "Mall8DemoStage.h"
#include "Mall8DemoShared.h"
#include "Mall8EscalatorBelt.h"
#include "Mall8Lot1Mode.h"
#include "Mall8RunSubsystem.h"
#include "Math/RotationMatrix.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Sound/AudioSettings.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundMix.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
constexpr float FadeSeconds = 0.23f;
constexpr double ArmReturnDistance = 150.0;
constexpr double ArmPassageDistance = 45.0;
constexpr double SeenDoorDistance = 250.0;
constexpr double FullStrideSpeed = 410.0;
constexpr float SlabStepVolume = 0.34f;
constexpr float CombStepVolume = 0.30f;
const TCHAR* const MarkerNames[] = { TEXT("Start"), TEXT("Arrival"), TEXT("Learn"), TEXT("Down"), TEXT("Return"), TEXT("Ground"), TEXT("Street"),
    TEXT("JointCurtain"), TEXT("JointAnnounce"), TEXT("JointTicket"),
    TEXT("SeamDown"), TEXT("SeamReturn"), TEXT("ArrivalLink"), TEXT("GroundLink") };

// Radians per second. The optional camera sway and the footsteps share one cadence.
double GaitRate(double Speed)
{
    return 8.0 + 5.0 * FMath::Clamp(Speed / FullStrideSpeed, 0.0, 1.0);
}

mall8::Vec3 ToCore(const FVector& V)
{
    return {V.X, V.Y, V.Z};
}

mall8::GatePlane MakePlane(const AActor& Marker)
{
    const FVector Forward = Marker.GetActorForwardVector().GetSafeNormal2D();
    return {ToCore(Marker.GetActorLocation()), ToCore(Forward),
        ToCore(FVector::CrossProduct(FVector::UpVector, Forward)), 260.0, 165.0};
}

}

AMall8DemoController::AMall8DemoController()
{
    // The Lot1 pawn is reused. Keep the demo's explicit keyboard bindings separate
    // from the historical Blueprint controller's enhanced input context.
    OverridePlayerInputClass = UPlayerInput::StaticClass();
}

bool UMall8DemoComfortCamera::ModifyCamera(float DeltaTime, FMinimalViewInfo& InOutPOV)
{
    InOutPOV.PostProcessSettings.bOverride_MotionBlurAmount = true;
    InOutPOV.PostProcessSettings.MotionBlurAmount = bBlur ? 0.24f : 0.0f;
    InOutPOV.PostProcessBlendWeight = 1.0f;
    const ACharacter* Character = CameraOwner ? Cast<ACharacter>(CameraOwner->GetViewTarget()) : nullptr;
    const UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr;
    if (bMotion && Movement && Movement->IsMovingOnGround() && Movement->Velocity.SizeSquared2D() > 100.0)
    {
        const double Gait = FMath::Clamp(Movement->Velocity.Size2D() / FullStrideSpeed, 0.0, 1.0);
        StridePhase = FMath::Fmod(StridePhase + FMath::Min(DeltaTime, 0.1f) * GaitRate(Movement->Velocity.Size2D()),
            2.0 * UE_DOUBLE_PI);
        InOutPOV.Location.Z += Gait * FMath::Sin(StridePhase);
    }
    else
    {
        StridePhase = 0.0;
    }
    return false;
}

AMall8DemoMode::AMall8DemoMode()
{
    PrimaryActorTick.bCanEverTick = true;
    static const ConstructorHelpers::FClassFinder<APawn> Rig(TEXT("/Game/FirstPerson/Blueprints/BP_FirstPersonCharacter"));
    DefaultPawnClass = Rig.Class.Get() ? Rig.Class.Get() : ACharacter::StaticClass();
    PlayerControllerClass = AMall8DemoController::StaticClass();
    HUDClass = AMall8DemoHUD::StaticClass();
    for (int32 Index = 1; Index <= 4; ++Index)
    {
        // The finder keeps a pointer to the path, so the strings must outlive it.
        const FString SlabPath = FString::Printf(TEXT("/Game/Mall8/Demo/Audio/Pas_Dalle_%02d.Pas_Dalle_%02d"), Index, Index);
        const FString CombPath = FString::Printf(TEXT("/Game/Mall8/Demo/Audio/Pas_Peigne_%02d.Pas_Peigne_%02d"), Index, Index);
        ConstructorHelpers::FObjectFinderOptional<USoundBase> Slab(*SlabPath, LOAD_Quiet | LOAD_NoWarn);
        ConstructorHelpers::FObjectFinderOptional<USoundBase> Comb(*CombPath, LOAD_Quiet | LOAD_NoWarn);
        if (Slab.Get()) SlabSteps.Add(Slab.Get());
        if (Comb.Get()) CombSteps.Add(Comb.Get());
    }
}

AMall8DemoMode::~AMall8DemoMode() = default;

void AMall8DemoMode::StartPlay()
{
    Super::StartPlay();
#if !UE_BUILD_SHIPPING
    bQa = FParse::Param(FCommandLine::Get(), TEXT("Mall8DemoQA"));
    bTrace = bQa || FParse::Param(FCommandLine::Get(), TEXT("Mall8DemoTrace"));
#endif
    Options.Load();
    ReadScene();
    if (!bMapReady)
    {
        return;
    }
    Stage = MakeUnique<FMall8DemoStage>(*GetWorld());
#if !UE_BUILD_SHIPPING
    {
        for (const mall8::AnomalyRef& Entry : DemoCatalog())
        {
            if (!Stage->Resolve(Entry.id))
            {
                bMapReady = false;
                Screen = EScreen::SceneFault;
                Problem = FString::Printf(TEXT("Ancre ou ressource absente pour %s."), *mall8demo::shared::DisplayAnomaly(Entry.id));
                UE_LOG(LogTemp, Error, TEXT("MALL8 DEMO SCENE %s"), *Problem);
                return;
            }
        }
    }
#endif
    Runs = GetGameInstance()->GetSubsystem<UMall8RunSubsystem>();
    OpenSave();
}

void AMall8DemoMode::ReadScene()
{
    for (TActorIterator<ATargetPoint> It(GetWorld()); It; ++It)
    {
        for (const TCHAR* ShortName : MarkerNames)
        {
            const FName Key(ShortName);
            if (It->ActorHasTag(FName(*(FString(TEXT("Mall8.Demo.")) + ShortName))))
            {
                if (Markers.Contains(Key))
                {
                    Problem = FString::Printf(TEXT("Repère en double : %s"), ShortName);
                    Screen = EScreen::SceneFault;
                    UE_LOG(LogTemp, Error, TEXT("MALL8 DEMO SCENE %s"), *Problem);
                    return;
                }
                Markers.Add(Key, *It);
            }
        }
    }
    for (const TCHAR* ShortName : MarkerNames)
    {
        const AActor* Marker = Markers.FindRef(FName(ShortName)).Get();
        if (!Marker && !bQa && FCString::Strncmp(ShortName, TEXT("Joint"), 5) == 0)
        {
            continue;
        }
        if (!Marker || Marker->GetActorForwardVector().SizeSquared2D() < 0.01)
        {
            Problem = FString::Printf(TEXT("Repère absent ou sans direction : %s"), ShortName);
            Screen = EScreen::SceneFault;
            UE_LOG(LogTemp, Error, TEXT("MALL8 DEMO SCENE %s"), *Problem);
            return;
        }
    }
    LearnPlane = MakePlane(*Markers.FindRef(TEXT("Learn")).Get());
    // The landing in front of the escalator is wider than the gallery.
    LearnPlane.halfWidth = 520.0;
    Down = MakeUnique<mall8::DecisionGate>(MakePlane(*Markers.FindRef(TEXT("Down")).Get()), 30.0);
    Return = MakeUnique<mall8::DecisionGate>(MakePlane(*Markers.FindRef(TEXT("Return")).Get()), ArmReturnDistance);
    Street = MakeUnique<mall8::DecisionGate>(MakePlane(*Markers.FindRef(TEXT("Street")).Get()), 30.0);
    mall8::GatePlane DownLink = MakePlane(*Markers.FindRef(TEXT("SeamDown")).Get());
    mall8::GatePlane ReturnLink = MakePlane(*Markers.FindRef(TEXT("SeamReturn")).Get());
    DownLink.halfWidth = mall8demo::shared::PassageHalfWidth;
    ReturnLink.halfWidth = mall8demo::shared::PassageHalfWidth;
    SeamDown = MakeUnique<mall8::DecisionGate>(DownLink, ArmPassageDistance);
    SeamReturn = MakeUnique<mall8::DecisionGate>(ReturnLink, ArmPassageDistance);
    for (TActorIterator<AMall8EscalatorBelt> It(GetWorld()); It; ++It)
    {
        if (It->IsReady())
        {
            Belts.Add(*It);
        }
    }
    bMapReady = true;
}

mall8::RunDirector* AMall8DemoMode::Director() const
{
    return Runs.IsValid() ? Runs->Director() : nullptr;
}



void AMall8DemoMode::AttachPlayer(APlayerController& Controller, ACharacter& Character)
{
    if (Body.IsValid())
    {
        ClearBelt();
        Body->OnCharacterMovementUpdated.RemoveDynamic(this, &AMall8DemoMode::OnMovement);
    }
    const bool bNewController = Player.Get() != &Controller;
    Player = &Controller;
    Body = &Character;
    Character.OnCharacterMovementUpdated.AddUniqueDynamic(this, &AMall8DemoMode::OnMovement);
    // Sur l'escalator, l'animation remonte les jambes devant la caméra : le joueur ne voit pas son corps, l'ombre reste.
    Character.ForEachComponent<USkeletalMeshComponent>(false, [](USkeletalMeshComponent* Mesh)
    {
        if (!Mesh->bOwnerNoSee)
        {
            Mesh->SetCastHiddenShadow(Mesh->CastShadow);
            Mesh->SetOwnerNoSee(true);
        }
    });
    Controller.SetInputMode(FInputModeGameOnly());
    Controller.SetShowMouseCursor(false);
    if (bNewController && Controller.PlayerCameraManager)
    {
        Controller.PlayerCameraManager->AddNewCameraModifier(UMall8Lot1EyeHeight::StaticClass());
        ComfortCamera = Cast<UMall8DemoComfortCamera>(
            Controller.PlayerCameraManager->AddNewCameraModifier(UMall8DemoComfortCamera::StaticClass()));
    }
    ApplyOptions();
    ResetGates(false);
}

void AMall8DemoMode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    ACharacter* Character = Controller ? Cast<ACharacter>(Controller->GetPawn()) : nullptr;
    if (!Controller || !Character)
    {
        return;
    }
    if (Body.Get() != Character || Player.Get() != Controller)
    {
        AttachPlayer(*Controller, *Character);
    }
    if (bQa && Screen == EScreen::Menu && !bResumeInPlace && !PendingSwap && FadeTimeLeft <= 0.0f)
    {
        FadeTo([this] { PresentVisitAfterSave(); });
    }
    TickFade(DeltaSeconds);
    if (bLinkPending && IsPlaying())
    {
        FinishPassage();
    }
    UpdateInput(*Controller);
    if (IsPlaying() && Stage)
    {
        Stage->Tick(DeltaSeconds, Character->GetCapsuleComponent()->GetComponentLocation());
    }
    TickFootsteps(DeltaSeconds);
}

void AMall8DemoMode::TickFootsteps(float DeltaSeconds)
{
    const UCharacterMovementComponent* Movement = Body.IsValid() ? Body->GetCharacterMovement() : nullptr;
    // Standing on the moving steps is silent: only the player's own effort counts.
    if (!IsPlaying() || !Movement || !Movement->IsMovingOnGround() || Movement->GetCurrentAcceleration().SizeSquared2D() < 1.0)
    {
        GaitPhase = 0.0;
        return;
    }
    const FVector Carried = ActiveBelt.IsValid() ? ActiveBelt->GetBeltVelocity() : FVector::ZeroVector;
    const double Speed = (Movement->Velocity - Carried).Size2D();
    if (Speed < 20.0)
    {
        GaitPhase = 0.0;
        return;
    }
    // The foot lands when the sway is at its lowest point.
    constexpr double Landing = 1.5 * UE_DOUBLE_PI;
    const double Before = GaitPhase;
    GaitPhase += FMath::Min(DeltaSeconds, 0.1f) * GaitRate(Speed);
    const bool bLanded = Before < Landing && GaitPhase >= Landing;
    GaitPhase = FMath::Fmod(GaitPhase, 2.0 * UE_DOUBLE_PI);
    const TArray<TObjectPtr<USoundBase>>& Steps = ActiveBelt.IsValid() ? CombSteps : SlabSteps;
    if (!bLanded || Steps.Num() < 2)
    {
        return;
    }
    // Draw among the other recordings, so the same one never plays twice in a row.
    int32 Next = FMath::RandRange(0, Steps.Num() - (Steps.IsValidIndex(LastStep) ? 2 : 1));
    if (Steps.IsValidIndex(LastStep) && Next >= LastStep) ++Next;
    LastStep = Next;
    UGameplayStatics::PlaySound2D(this, Steps[Next], ActiveBelt.IsValid() ? CombStepVolume : SlabStepVolume,
        FMath::FRandRange(0.96f, 1.04f));
    if (bTrace)
    {
        UE_LOG(LogTemp, Display, TEXT("MALL8_DEMO_STEP sound=%s speed=%.0f"), *Steps[Next]->GetName(), Speed);
    }
}

bool AMall8DemoMode::IsPlaying() const
{
    return Screen == EScreen::Play && !PendingSwap && FadeTimeLeft <= 0.0f;
}

mall8::DecisionGate& AMall8DemoMode::PassageGate() const
{
    return PassageRoute.GetValue() == mall8::Route::Descent ? *SeamDown : *SeamReturn;
}

void AMall8DemoMode::ResetGates(bool bSamplePosition)
{
    if (!bMapReady)
    {
        return;
    }
    Down->BeginVisit();
    Return->BeginVisit();
    Street->BeginVisit();
    SeamDown->BeginVisit();
    SeamReturn->BeginVisit();
    bLinkPending = false;
    if (bSamplePosition && Body.IsValid())
    {
        const mall8::Vec3 Position = ToCore(Body->GetCapsuleComponent()->GetComponentLocation());
        Down->Update(Position);
        Return->Update(Position);
        Street->Update(Position);
        if (PassageRoute.IsSet())
        {
            PassageGate().Update(Position);
        }
    }
}

bool AMall8DemoMode::MoveTo(const FVector& Location, const FRotator& Rotation)
{
    if (!Body.IsValid() || !Player.IsValid())
    {
        return false;
    }
    ClearBelt();
    Body->GetCharacterMovement()->StopMovementImmediately();
    Body->ConsumeMovementInputVector();
    if (!Body->TeleportTo(Location, FRotator(0, Rotation.Yaw, 0), false, false))
    {
        return false;
    }
    Player->SetControlRotation(Rotation);
    ResetGates(true);
    if (Stage)
    {
        Stage->Teleported();
    }
    return true;
}

bool AMall8DemoMode::CanReadLearn() const
{
    if (!Body.IsValid() || !Player.IsValid() || !Director() ||
        Director()->State().phase != mall8::Phase::Tutorial || !bGallerySeen)
    {
        return false;
    }
    const FVector Normal(LearnPlane.forward.x, LearnPlane.forward.y, 0);
    const FVector Eye = Player->GetControlRotation().Vector().GetSafeNormal2D();
    const FVector Offset = Body->GetCapsuleComponent()->GetComponentLocation() -
        FVector(LearnPlane.center.x, LearnPlane.center.y, LearnPlane.center.z);
    const FVector Right(LearnPlane.right.x, LearnPlane.right.y, 0);
    return FVector::DotProduct(Normal, Eye) > 0.55 &&
        FMath::Abs(FVector::DotProduct(Offset, Normal)) <= 175.0 &&
        FMath::Abs(FVector::DotProduct(Offset, Right)) <= LearnPlane.halfWidth &&
        FMath::Abs(Offset.Z) <= LearnPlane.halfHeight;
}

void AMall8DemoMode::WatchGallery(const FVector& Position)
{
    // The first visit opens in front of the escalator. The exit plate only works
    // once the player has walked the gallery back to the service door.
    const AActor* Door = Markers.FindRef(TEXT("Return")).Get();
    if (!Door)
    {
        return;
    }
    const FVector Forward = Door->GetActorForwardVector().GetSafeNormal2D();
    const FVector Offset = Position - Door->GetActorLocation();
    if (FVector::DotProduct(Offset, Forward) >= -SeenDoorDistance && FMath::Abs(Offset.Z) <= 165.0)
    {
        bGallerySeen = true;
        Stage->SetLearnReady(true);
        SetNotice(TEXT("Galerie mémorisée. Revenez vers l’escalator."), 6.0);
        LogState(TEXT("GALLERY"));
    }
    else if (mall8::CrossingDirection(LearnPlane, ToCore(LastSeenPosition), ToCore(Position)) > 0)
    {
        SetNotice(TEXT("Parcourez d’abord la galerie, jusqu’à la porte de service."), 5.0);
    }
    LastSeenPosition = Position;
}

void AMall8DemoMode::OnMovement(float, FVector OldLocation, FVector)
{
    mall8::RunDirector* Run = Director();
    if (!IsPlaying() || !Run || !Body.IsValid())
    {
        return;
    }
    const FVector Position = Body->GetCapsuleComponent()->GetComponentLocation();
    if (FVector::DistSquared(OldLocation, Position) > FMath::Square(650.0))
    {
        ResetGates(true);
        Stage->Teleported();
        return;
    }
    const mall8::Vec3 Point = ToCore(Position);
    if (PassageRoute.IsSet())
    {
        // Only the chosen corridor can finish the saved passage. Apply it outside the
        // movement delegate so the teleport cannot be overwritten by this movement update.
        bLinkPending = bLinkPending || PassageGate().Update(Point);
        UpdateBelt();
        return;
    }
    switch (Run->State().phase)
    {
    case mall8::Phase::Tutorial:
        if (!bGallerySeen)
        {
            WatchGallery(Position);
        }
        if (mall8::CrossingDirection(LearnPlane, ToCore(OldLocation), Point) > 0 && CanReadLearn())
        {
            StartEvaluation();
        }
        else if (Down->Update(Point))
        {
            NextNotice = bGallerySeen ? TEXT("Le repérage se termine face à l’escalator, avant la première marche.") :
                TEXT("Parcourez d’abord la galerie, jusqu’à la porte de service.");
            FadeTo([this] { PresentVisitAfterSave(); });
        }
        break;
    case mall8::Phase::Evaluated:
        if (Down->Update(Point))
        {
            Commit(mall8::Route::Descent);
        }
        else if (Return->Update(Point))
        {
            Commit(mall8::Route::Return);
        }
        break;
    case mall8::Phase::GroundFloor:
        if (Street->Update(Point))
        {
            ReachStreet();
        }
        break;
    case mall8::Phase::Completed:
        break;
    }
    if (IsPlaying())
    {
        UpdateBelt();
    }
}

void AMall8DemoMode::UpdateBelt()
{
    ACharacter* Character = Body.Get();
    UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr;
    if (!Movement || !Movement->IsMovingOnGround())
    {
        ClearBelt();
        return;
    }
    if (ActiveBelt.IsValid() && ActiveBelt->CanCarry(*Character, true))
    {
        return;
    }
    ClearBelt();
    for (const TWeakObjectPtr<AMall8EscalatorBelt>& WeakBelt : Belts)
    {
        AMall8EscalatorBelt* Belt = WeakBelt.Get();
        if (!Belt || !Belt->CanCarry(*Character, false))
        {
            continue;
        }
        TSharedPtr<FRootMotionSource_ConstantForce> Drive = MakeShared<FRootMotionSource_ConstantForce>();
        Drive->InstanceName = TEXT("Mall8DemoBelt");
        Drive->AccumulateMode = ERootMotionAccumulateMode::Additive;
        Drive->Duration = -1.0f;
        Drive->Force = Belt->GetBeltVelocity();
        BeltSource = Movement->ApplyRootMotionSource(Drive);
        if (BeltSource != static_cast<uint16>(ERootMotionSourceID::Invalid))
        {
            ActiveBelt = Belt;
        }
        return;
    }
}

void AMall8DemoMode::ClearBelt()
{
    if (BeltSource == static_cast<uint16>(ERootMotionSourceID::Invalid))
    {
        return;
    }
    if (Body.IsValid())
    {
        UCharacterMovementComponent* Movement = Body->GetCharacterMovement();
        if (TSharedPtr<FRootMotionSource> Drive = Movement->GetRootMotionSourceByID(BeltSource))
        {
            Drive->RootMotionParams.Clear();
        }
        Movement->RemoveRootMotionSourceByID(BeltSource);
    }
    BeltSource = static_cast<uint16>(ERootMotionSourceID::Invalid);
    ActiveBelt.Reset();
}

void AMall8DemoMode::FadeTo(TFunction<void()> Action)
{
    if (PendingSwap || FadeTimeLeft > 0.0f || !Body.IsValid() || !Player.IsValid())
    {
        return;
    }
    ClearBelt();
    Body->GetCharacterMovement()->StopMovementImmediately();
    Body->ConsumeMovementInputVector();
    PendingSwap = MoveTemp(Action);
    FadeTimeLeft = FadeSeconds;
    if (Player->PlayerCameraManager)
    {
        Player->PlayerCameraManager->StartCameraFade(0, 1, FadeSeconds, FLinearColor::Black, false, true);
    }
}

void AMall8DemoMode::TickFade(float DeltaSeconds)
{
    if (FadeTimeLeft <= 0.0f)
    {
        return;
    }
    FadeTimeLeft -= DeltaSeconds;
    if (FadeTimeLeft > 0.0f || !PendingSwap)
    {
        return;
    }
    if (Player->PlayerCameraManager)
    {
        Player->PlayerCameraManager->SetManualCameraFade(1.0f, FLinearColor::Black, false);
    }
    TFunction<void()> Swap = MoveTemp(PendingSwap);
    PendingSwap = nullptr;
    Swap();
    FadeTimeLeft = FadeSeconds;
    if (Player->PlayerCameraManager)
    {
        Player->PlayerCameraManager->StartCameraFade(1, 0, FadeSeconds, FLinearColor::Black);
    }
}









void AMall8DemoMode::OpenPanel(EScreen Panel)
{
    ParentScreen = Screen;
    Screen = Panel;
    if (Panel == EScreen::Options)
    {
        MappingMessage.Reset();
    }
    ClearBelt();
    if (Body.IsValid())
    {
        Body->GetCharacterMovement()->StopMovementImmediately();
        Body->ConsumeMovementInputVector();
    }
}

void AMall8DemoMode::UpdateInput(APlayerController& Controller)
{
    if (PendingSwap || FadeTimeLeft > 0.0f)
    {
        return;
    }
    const auto Pressed = [&Controller](const FKey& Key) { return Controller.WasInputKeyJustPressed(Key); };
    if (Screen == EScreen::Options)
    {
        UpdateOptions(Controller);
        return;
    }
    if (Screen == EScreen::Help)
    {
        if (Pressed(EKeys::Escape) || Pressed(EKeys::F1))
        {
            Screen = ParentScreen;
        }
        return;
    }
    if (Screen == EScreen::ConfirmNew)
    {
        if (Pressed(EKeys::Enter))
        {
            StartNew();
        }
        else if (Pressed(EKeys::Escape))
        {
            Screen = ParentScreen;
        }
        return;
    }
    if (Screen == EScreen::ProtectedSave || Screen == EScreen::WriteFault || Screen == EScreen::SceneFault)
    {
        if (Pressed(EKeys::R))
        {
            Retry();
        }
        else if (Screen == EScreen::ProtectedSave && Pressed(EKeys::A))
        {
            ArchiveDamagedSlot();
        }
        return;
    }
    if (Pressed(EKeys::F1))
    {
        OpenPanel(EScreen::Help);
        return;
    }
    if (Pressed(EKeys::F2))
    {
        OpenPanel(EScreen::Options);
        return;
    }
    if (Screen == EScreen::Menu || Screen == EScreen::Finished)
    {
        if (Pressed(EKeys::N))
        {
            if (bExistingRun)
            {
                OpenPanel(EScreen::ConfirmNew);
            }
            else
            {
                StartNew();
            }
        }
        else if (Screen == EScreen::Menu && (Pressed(EKeys::Enter) || Pressed(EKeys::Escape)))
        {
            if (bResumeInPlace)
            {
                Screen = EScreen::Play;
            }
            else
            {
                FadeTo([this] { PresentVisitAfterSave(); });
            }
        }
        return;
    }
    if (!IsPlaying())
    {
        return;
    }
    if (Pressed(EKeys::Escape))
    {
        OpenPanel(EScreen::Menu);
        return;
    }
    if (Pressed(EKeys::E) && CanReadLearn())
    {
        StartEvaluation();
        return;
    }

    float MouseX = 0.0f;
    float MouseY = 0.0f;
    Controller.GetInputMouseDelta(MouseX, MouseY);
    FRotator Rotation = Controller.GetControlRotation().GetNormalized();
    Rotation.Yaw += MouseX * Options.Sensitivity;
    Rotation.Pitch = FMath::Clamp(Rotation.Pitch + MouseY * Options.Sensitivity, -85.0, 85.0);
    Rotation.Roll = 0;
    Controller.SetControlRotation(Rotation);

    const auto DownKey = [&Controller, this](int32 Index)
    {
        return Options.MoveKeys[Index].IsValid() ? Controller.IsInputKeyDown(Options.MoveKeys[Index]) :
            Controller.IsInputKeyDown(FMall8DemoOptions::DefaultPrimaryKey(Index)) || Controller.IsInputKeyDown(FMall8DemoOptions::DefaultAlternateKey(Index));
    };
    const float Ahead = static_cast<float>(DownKey(0)) - static_cast<float>(DownKey(1));
    const float Across = static_cast<float>(DownKey(3)) - static_cast<float>(DownKey(2));
    const FRotationMatrix Axes(FRotator(0, Rotation.Yaw, 0));
    Body->AddMovementInput((Axes.GetUnitAxis(EAxis::X) * Ahead + Axes.GetUnitAxis(EAxis::Y) * Across).GetClampedToMaxSize(1.0));
}

void AMall8DemoMode::ApplyOptions()
{
    if (Player.IsValid() && Player->PlayerCameraManager)
    {
        Player->PlayerCameraManager->SetFOV(Options.Fov);
    }
    if (ComfortCamera.IsValid())
    {
        ComfortCamera->bMotion = Options.Motion;
        ComfortCamera->bBlur = Options.Blur;
    }
    if (USoundClass* RootSoundClass = GetDefault<UAudioSettings>()->GetDefaultSoundClass())
    {
        if (!DemoMix)
        {
            DemoMix = NewObject<USoundMix>(this);
            UGameplayStatics::PushSoundMixModifier(this, DemoMix);
        }
        UGameplayStatics::SetSoundMixClassOverride(this, DemoMix, RootSoundClass, Options.Volume, 1.0f, 0.15f, true);
    }
}

void AMall8DemoMode::UpdateOptions(APlayerController& Controller)
{
    const auto Pressed = [&Controller](const FKey& Key) { return Controller.WasInputKeyJustPressed(Key); };
    if (Pressed(EKeys::Escape) || Pressed(EKeys::F2))
    {
        if (RemapIndex != INDEX_NONE)
        {
            RemapIndex = INDEX_NONE;
            MappingMessage.Reset();
        }
        else
        {
            Screen = ParentScreen;
        }
        return;
    }
    if (RemapIndex != INDEX_NONE)
    {
        for (const FKey& Key : FMall8DemoOptions::BindableKeys())
        {
            if (!Pressed(Key))
            {
                continue;
            }
            if (!Options.CanBindMoveKey(RemapIndex, Key))
            {
                MappingMessage = TEXT("Touche déjà utilisée par un autre déplacement. Choisissez-en une autre.");
                return;
            }
            Options.MoveKeys[RemapIndex] = Key;
            RemapIndex = INDEX_NONE;
            MappingMessage.Reset();
            Options.Save();
            return;
        }
        return;
    }
    // On an AZERTY keyboard the unshifted top row reports & é " ' instead of the digits.
    const FKey Remap[][3] = {
        { EKeys::One, EKeys::NumPadOne, EKeys::Ampersand },
        { EKeys::Two, EKeys::NumPadTwo, EKeys::E_AccentAigu },
        { EKeys::Three, EKeys::NumPadThree, EKeys::Quote },
        { EKeys::Four, EKeys::NumPadFour, EKeys::Apostrophe } };
    for (int32 Index = 0; Index < FMall8DemoOptions::KeyCount; ++Index)
    {
        if (Pressed(Remap[Index][0]) || Pressed(Remap[Index][1]) || Pressed(Remap[Index][2]))
        {
            RemapIndex = Index;
            MappingMessage.Reset();
            return;
        }
    }
    bool bChanged = true;
    if (Pressed(EKeys::Left)) Options.Fov = FMath::Max(65.0f, Options.Fov - 5.0f);
    else if (Pressed(EKeys::Right)) Options.Fov = FMath::Min(105.0f, Options.Fov + 5.0f);
    else if (Pressed(EKeys::PageDown)) Options.Sensitivity = FMath::Max(0.06f, Options.Sensitivity - 0.02f);
    else if (Pressed(EKeys::PageUp)) Options.Sensitivity = FMath::Min(0.40f, Options.Sensitivity + 0.02f);
    else if (Pressed(EKeys::F7)) Options.Volume = FMath::Max(0.0f, Options.Volume - 0.10f);
    else if (Pressed(EKeys::F8)) Options.Volume = FMath::Min(1.0f, Options.Volume + 0.10f);
    else if (Pressed(EKeys::B)) Options.Motion = !Options.Motion;
    else if (Pressed(EKeys::M)) Options.Blur = !Options.Blur;
    else if (Pressed(EKeys::T)) Options.Subtitles = !Options.Subtitles;
    else if (Pressed(EKeys::F5))
    {
        for (FKey& Key : Options.MoveKeys)
        {
            Key = FKey();
        }
    }
    else bChanged = false;
    if (bChanged)
    {
        ApplyOptions();
        Options.Save();
    }
}

FString AMall8DemoMode::PanelTitle() const
{
    switch (Screen)
    {
    case EScreen::Loading: return TEXT("Ouverture de la galerie");
    case EScreen::Menu: return TEXT("Le huitième étage");
    case EScreen::ConfirmNew: return TEXT("Nouvelle partie");
    case EScreen::Help: return TEXT("Les repères de la ronde");
    case EScreen::Options: return TEXT("Commandes et confort");
    case EScreen::ProtectedSave: return TEXT("Sauvegarde protégée");
    case EScreen::WriteFault: return TEXT("Écriture interrompue");
    case EScreen::SceneFault: return TEXT("Passage indisponible");
    case EScreen::Finished: return TEXT("Vous avez rejoint la rue");
    case EScreen::Play: return FString();
    }
    return FString();
}

TArray<FString> AMall8DemoMode::PanelLines() const
{
    switch (Screen)
    {
    case EScreen::Menu:
        return {bExistingRun ? TEXT("Entrée   Reprendre") : TEXT("Entrée   Commencer le repérage"),
            TEXT("N   Nouvelle partie"), TEXT("F1   Aide     F2   Commandes et confort")};
    case EScreen::ConfirmNew:
        return {TEXT("La reprise courante sera remplacée par un nouveau départ."),
            TEXT("Entrée   Confirmer     Échap   Annuler")};
    case EScreen::Help:
        return {TEXT("Déplacement   ZQSD ou WASD par défaut. Regard   souris."),
            TEXT("Apprenez les repères jusqu’à la plaque, face à la volée."),
            TEXT("Avancez au-delà de la plaque ou appuyez sur E pour commencer la ronde."),
            TEXT("Galerie normale   Escalator, au-delà du peigne."),
            TEXT("Changement observé   Sas de service, après la porte."),
            TEXT("Échap ou F1   Fermer")};
    case EScreen::Options:
    {
        const TCHAR* Defaults[] = { TEXT("W/Z"), TEXT("S"), TEXT("A/Q"), TEXT("D") };
        const auto KeyLabel = [this, &Defaults](int32 Index)
        {
            return Options.MoveKeys[Index].IsValid() ? Options.MoveKeys[Index].GetDisplayName().ToString() : FString(Defaults[Index]);
        };
        return {
            FString::Printf(TEXT("1 Avancer %s    2 Reculer %s    3 Gauche %s    4 Droite %s"),
                *KeyLabel(0), *KeyLabel(1), *KeyLabel(2), *KeyLabel(3)),
            RemapIndex == INDEX_NONE ? FString(TEXT("1 à 4   Modifier une touche     F5   ZQSD/WASD par défaut")) :
                (MappingMessage.IsEmpty() ? FString(TEXT("Appuyez sur une lettre ou une flèche. Échap annule.")) : MappingMessage),
            FString::Printf(TEXT("← / →   Champ de vision %.0f°     Page ↑ / ↓   Sensibilité %.2f"), Options.Fov, Options.Sensitivity),
            FString::Printf(TEXT("F7 / F8   Volume %.0f %%"), Options.Volume * 100.0f),
            FString::Printf(TEXT("B   Balancement %s     M   Flou %s     T   Sous-titres %s"),
                Options.Motion ? TEXT("oui") : TEXT("non"), Options.Blur ? TEXT("oui") : TEXT("non"),
                Options.Subtitles ? TEXT("oui") : TEXT("non")),
            TEXT("Échap ou F2   Fermer")
        };
    }
    case EScreen::ProtectedSave:
        return {Problem, SlotToArchive.IsEmpty() ? TEXT("R   Relire les fichiers sans les remplacer") :
            TEXT("A   Archiver le fichier endommagé et reprendre la visite récupérable"),
            TEXT("Dossier   Saved/SaveGames/Mall8")};
    case EScreen::WriteFault:
        return {Problem, TEXT("R   Réessayer d’écrire cette visite."),
            TEXT("Fermer maintenant peut reprendre le dernier enregistrement valide.")};
    case EScreen::SceneFault:
        return {Problem, bMapReady ? TEXT("R   Réessayer l’arrivée") : TEXT("Vérifiez les repères de la carte de démo.")};
    case EScreen::Finished:
        return {TEXT("La ronde est terminée."), TEXT("N   Nouvelle partie     F2   Commandes et confort")};
    default:
        return {};
    }
}

void AMall8DemoMode::SetNotice(const FString& Text, double Seconds)
{
    Notice = Text;
    NoticeUntil = GetWorld()->GetTimeSeconds() + Seconds;
}

FString AMall8DemoMode::NoticeText() const
{
    if (!IsPlaying())
    {
        return FString();
    }
    if (CanReadLearn())
    {
        return TEXT("Fin du repérage   E ou avancer face à l’escalator");
    }
    return GetWorld()->GetTimeSeconds() < NoticeUntil ? Notice : FString();
}

FString AMall8DemoMode::SubtitleText() const
{
    return Options.Subtitles && IsPlaying() && Stage ? Stage->Subtitle() : FString();
}









void AMall8DemoMode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    PendingSwap = nullptr;
    PassageRoute.Reset();
    bLinkPending = false;
    ClearBelt();
    if (Body.IsValid())
    {
        Body->OnCharacterMovementUpdated.RemoveDynamic(this, &AMall8DemoMode::OnMovement);
    }
    if (Sequencer)
    {
        Sequencer->Teardown();
        Sequencer.Reset();
    }
    Stage.Reset();
    if (DemoMix)
    {
        UGameplayStatics::PopSoundMixModifier(this, DemoMix);
    }
    Super::EndPlay(EndPlayReason);
}
