#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraModifier.h"
#include "Mall8GameMode.h"
#include "Mall8Lot1Mode.generated.h"

class ACameraActor;
class APlayerController;

UCLASS()
class UMall8Lot1EyeHeight : public UCameraModifier
{
    GENERATED_BODY()

public:
    virtual bool ModifyCamera(float DeltaTime, FMinimalViewInfo& InOutPOV) override;
};

UCLASS()
class AMall8Lot1Mode : public AMall8GameMode
{
    GENERATED_BODY()

public:
    AMall8Lot1Mode();
    virtual void StartPlay() override;

#if !UE_BUILD_SHIPPING
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
#endif

private:
#if !UE_BUILD_SHIPPING
    void StartCapture(APlayerController& Controller);
    bool VerifyPendingScreenshot();
    void FinishCapture(bool bSuccess);

    TWeakObjectPtr<ACameraActor> CaptureCamera;
    FString CaptureDirectory;
    FString PendingScreenshot;
    FString PendingAnchor;
    int32 FrameIndex = 0;
    int32 WarmupFrames = 60;
    int32 PendingTicks = 0;
    int32 VerifiedImages = 0;
    bool bCaptureFrames = false;
    bool bCaptureAtriumAnchor = false;
    bool bTimeStepOverridden = false;
    bool bPreviousFixedTimeStep = false;
    double PreviousFixedDeltaTime = 0.0;
#endif
};
