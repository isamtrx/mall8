#include "Mall8Lot1Mode.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"

#if !UE_BUILD_SHIPPING
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/DateTime.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#endif

bool UMall8Lot1EyeHeight::ModifyCamera(float /*DeltaTime*/, FMinimalViewInfo& InOutPOV)
{
    if (CameraOwner && Cast<ACharacter>(CameraOwner->GetViewTarget()))
    {
        // The reused first-person rig rests 167.52 cm above the slab in this level.
        // Eye height 130 cm, as measured on the reference picture of the opening view.
        InOutPOV.Location.Z -= 37.52;
    }
    return false;
}

AMall8Lot1Mode::AMall8Lot1Mode()
{
    HUDClass = nullptr;

#if !UE_BUILD_SHIPPING
    PrimaryActorTick.bCanEverTick = true;
    PrimaryActorTick.bStartWithTickEnabled = false;
#endif
}

void AMall8Lot1Mode::StartPlay()
{
    AGameModeBase::StartPlay();
    FindEscalatorBelts();
    APlayerController* Controller = GetWorld()->GetFirstPlayerController();
    if (Controller)
    {
        BindPlayerToEscalatorBelts(*Controller);
        if (Controller->PlayerCameraManager)
        {
            Controller->PlayerCameraManager->AddNewCameraModifier(UMall8Lot1EyeHeight::StaticClass());
        }
    }

#if !UE_BUILD_SHIPPING
    if (Controller && FParse::Param(FCommandLine::Get(), TEXT("Mall8Lot1Capture")))
    {
        StartCapture(*Controller);
    }
#endif
}

#if !UE_BUILD_SHIPPING
namespace
{
constexpr int32 CaptureRate = 30;
constexpr int32 CaptureDuration = 45;
constexpr int32 CaptureLength = CaptureDuration * CaptureRate;
constexpr double CaptureEyeZ = 485.0;
constexpr float CaptureFov = 82.0f;

struct FCapturePose
{
    double Seconds;
    double X;
    double Y;
    double Yaw;
    double Pitch;
};

const FCapturePose CapturePath[] = {
    {  0.0, -925,  148,   -4, -7.0 },
    {  2.0, -925,  148,   -4, -7.0 },
    {  8.0, -777,   82,  -26, -6.0 },
    { 13.0, -765, -175,  -90, -6.5 },
    { 16.0, -765, -175,  -90, -6.5 },
    { 22.0, -664,  118,  -11, -7.0 },
    { 25.0, -430,  145, 41.35, -54.0 },
    { 26.0, -430,  145, 41.35, -54.0 },
    { 29.0, -205,  118,   -5, -8.0 },
    { 30.0, -205,  118,   -5, -8.0 },
    { 33.5, -205,  118, -184, -6.0 },
    { 44.0, -925,  148, -184, -6.0 },
    { 45.0, -925,  148, -184, -6.0 },
};

struct FCaptureAnchor
{
    int32 Frame;
    const TCHAR* FileName;
    bool bOptional = false;
};

const FCaptureAnchor CaptureAnchors[] = {
    {  0 * CaptureRate, TEXT("01-depart.png") },
    { 15 * CaptureRate, TEXT("02-vitrine.png") },
    { 25 * CaptureRate, TEXT("04-atrium.png"), true },
    { 29 * CaptureRate, TEXT("03-palier.png") },
};

FCapturePose SampleCapturePose(double Seconds)
{
    for (int32 Index = 1; Index < UE_ARRAY_COUNT(CapturePath); ++Index)
    {
        const FCapturePose& Right = CapturePath[Index];
        if (Seconds > Right.Seconds)
        {
            continue;
        }

        const FCapturePose& Left = CapturePath[Index - 1];
        const double Alpha = FMath::SmoothStep(Left.Seconds, Right.Seconds, Seconds);
        return {
            Seconds,
            FMath::Lerp(Left.X, Right.X, Alpha),
            FMath::Lerp(Left.Y, Right.Y, Alpha),
            FMath::Lerp(Left.Yaw, Right.Yaw, Alpha),
            FMath::Lerp(Left.Pitch, Right.Pitch, Alpha),
        };
    }
    return CapturePath[UE_ARRAY_COUNT(CapturePath) - 1];
}
}

void AMall8Lot1Mode::StartCapture(APlayerController& Controller)
{
    if (GetWorld()->WorldType != EWorldType::Game || !FApp::CanEverRender() || FParse::Param(FCommandLine::Get(), TEXT("NullRHI")))
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 LOT1 CAPTURE use a standalone game with a rendering viewport."));
        return;
    }

    const TCHAR* Options = FCommandLine::Get();
    bCaptureFrames = FParse::Param(Options, TEXT("Mall8Lot1Frames"));
    bCaptureAtriumAnchor = bCaptureFrames || FParse::Param(Options, TEXT("Mall8Lot1AtriumAnchor"));
    if (!FParse::Value(Options, TEXT("Mall8Lot1CaptureDir="), CaptureDirectory) || CaptureDirectory.IsEmpty())
    {
        CaptureDirectory = FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Mall8Lot1Capture"),
            FDateTime::UtcNow().ToString(TEXT("%Y%m%d-%H%M%S")));
    }
    CaptureDirectory = FPaths::ConvertRelativePathToFull(CaptureDirectory);
    FPaths::NormalizeDirectoryName(CaptureDirectory);
    IFileManager& Files = IFileManager::Get();
    TArray<FString> ExistingScreenshots;
    Files.FindFiles(ExistingScreenshots, *FPaths::Combine(CaptureDirectory, TEXT("*.png")), true, false);
    if (!ExistingScreenshots.IsEmpty() || !Files.MakeDirectory(*CaptureDirectory, true))
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 LOT1 CAPTURE needs a writable directory without PNG files: %s"), *CaptureDirectory);
        FinishCapture(false);
        return;
    }

    const FCapturePose& Start = CapturePath[0];
    CaptureCamera = GetWorld()->SpawnActor<ACameraActor>(
        FVector(Start.X, Start.Y, CaptureEyeZ), FRotator(Start.Pitch, Start.Yaw, 0.0));
    if (!CaptureCamera.IsValid())
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 LOT1 CAPTURE camera could not spawn."));
        FinishCapture(false);
        return;
    }

    UCameraComponent* Lens = CaptureCamera->GetCameraComponent();
    Lens->SetFieldOfView(CaptureFov);
    Lens->SetAspectRatio(16.0f / 9.0f);
    Controller.SetIgnoreMoveInput(true);
    Controller.SetIgnoreLookInput(true);
    if (APawn* Pawn = Controller.GetPawn())
    {
        Pawn->SetActorHiddenInGame(true);
    }
    Controller.SetViewTarget(CaptureCamera.Get());

    bPreviousFixedTimeStep = FApp::UseFixedTimeStep();
    PreviousFixedDeltaTime = FApp::GetFixedDeltaTime();
    bTimeStepOverridden = true;
    FApp::SetUseFixedTimeStep(true);
    FApp::SetFixedDeltaTime(1.0 / CaptureRate);
    SetActorTickEnabled(true);

    UE_LOG(LogTemp, Display, TEXT("MALL8 LOT1 CAPTURE start fps=%d seconds=%d render_frames=%d output=\"%s\""),
        CaptureRate, CaptureDuration, bCaptureFrames, *CaptureDirectory);
}

bool AMall8Lot1Mode::VerifyPendingScreenshot()
{
    if (PendingScreenshot.IsEmpty())
    {
        return true;
    }
    if (FScreenshotRequest::IsScreenshotRequested() && ++PendingTicks < 120)
    {
        return false;
    }
    IFileManager& Files = IFileManager::Get();
    if (Files.FileSize(*PendingScreenshot) <= 0 ||
        (!PendingAnchor.IsEmpty() && Files.Copy(*PendingAnchor, *PendingScreenshot, false) != COPY_OK))
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 LOT1 CAPTURE failed to write \"%s\"."), *PendingScreenshot);
        FinishCapture(false);
        return false;
    }
    PendingScreenshot.Reset();
    PendingAnchor.Reset();
    PendingTicks = 0;
    ++VerifiedImages;
    return true;
}

void AMall8Lot1Mode::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    ACameraActor* Camera = CaptureCamera.Get();
    if (!Camera || !VerifyPendingScreenshot())
    {
        return;
    }
    if (WarmupFrames > 0)
    {
        --WarmupFrames;
        if (WarmupFrames == 0 && (!GEngine || !GEngine->GameViewport || !GEngine->GameViewport->Viewport))
        {
            UE_LOG(LogTemp, Error, TEXT("MALL8 LOT1 CAPTURE has no active viewport."));
            FinishCapture(false);
        }
        return;
    }
    if (FrameIndex >= CaptureLength)
    {
        const int32 Expected = bCaptureFrames ? CaptureLength : UE_ARRAY_COUNT(CaptureAnchors) - (bCaptureAtriumAnchor ? 0 : 1);
        FinishCapture(VerifiedImages == Expected);
        return;
    }

    const double Seconds = static_cast<double>(FrameIndex) / CaptureRate;
    const FCapturePose Pose = SampleCapturePose(Seconds);
    Camera->SetActorLocationAndRotation(FVector(Pose.X, Pose.Y, CaptureEyeZ), FRotator(Pose.Pitch, Pose.Yaw, 0.0));

    if (bCaptureFrames)
    {
        PendingScreenshot = FPaths::Combine(CaptureDirectory, FString::Printf(TEXT("frame-%06d.png"), FrameIndex));
    }
    for (const FCaptureAnchor& Anchor : CaptureAnchors)
    {
        if (FrameIndex != Anchor.Frame || (Anchor.bOptional && !bCaptureAtriumAnchor))
        {
            continue;
        }
        const FString AnchorPath = FPaths::Combine(CaptureDirectory, Anchor.FileName);
        if (bCaptureFrames)
        {
            PendingAnchor = AnchorPath;
        }
        else
        {
            PendingScreenshot = AnchorPath;
        }
        UE_LOG(LogTemp, Display,
            TEXT("MALL8 LOT1 ANCHOR name=%s frame=%d t=%.3f x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f fov=%.2f"),
            Anchor.FileName, FrameIndex, Seconds, Pose.X, Pose.Y, CaptureEyeZ, Pose.Yaw, Pose.Pitch, CaptureFov);
        break;
    }
    if (!PendingScreenshot.IsEmpty())
    {
        FScreenshotRequest::RequestScreenshot(PendingScreenshot, false, false);
    }
    ++FrameIndex;
}

void AMall8Lot1Mode::FinishCapture(bool bSuccess)
{
    SetActorTickEnabled(false);
    UE_LOG(LogTemp, Display, TEXT("MALL8 LOT1 CAPTURE finished success=%d image_count=%d frame_count=%d output=\"%s\""),
        bSuccess, VerifiedImages, FrameIndex, *CaptureDirectory);
    FPlatformMisc::RequestExitWithStatus(false, bSuccess ? 0 : 1, TEXT("Mall8Lot1"));
}

void AMall8Lot1Mode::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
    if (bTimeStepOverridden)
    {
        FApp::SetUseFixedTimeStep(bPreviousFixedTimeStep);
        FApp::SetFixedDeltaTime(PreviousFixedDeltaTime);
    }
    Super::EndPlay(EndPlayReason);
}
#endif
