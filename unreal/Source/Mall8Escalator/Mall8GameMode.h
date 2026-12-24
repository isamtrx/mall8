#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "TimerManager.h"
#include "Mall8GameMode.generated.h"

class ACharacter;
class AMall8EscalatorBelt;
class ATextRenderActor;
class ATargetPoint;
class ATriggerBox;
class UMall8StrideCameraModifier;

UCLASS()
class AMall8GameMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AMall8GameMode();
    virtual void StartPlay() override;

    int32 GetFloor() const { return CurrentFloor; }
    bool IsRouteReady() const { return bRouteReady; }
    FString GetFeedback() const;
    bool IsNaturalCameraEnabled() const { return bNaturalCamera; }
    FVector GetCameraBeltVelocity() const;

protected:
    void FindEscalatorBelts();
    void BindPlayerToEscalatorBelts(APlayerController& Controller);

private:
    static constexpr int32 TopFloor = 8;

    enum class EChoice : uint8 { Descend, Ascend, Return, Exit };
    enum class EAnomaly : uint8 { Normal, Escalator, Gallery, Atrium };

    struct FThreshold
    {
        int32 Floor;
        EChoice Choice;
    };

    struct FFloor
    {
        TWeakObjectPtr<AActor> Spawn;
        TWeakObjectPtr<ATargetPoint> ReturnArrival;
        TWeakObjectPtr<ATriggerBox> Descend;
        TWeakObjectPtr<ATriggerBox> Ascend;
        TWeakObjectPtr<ATriggerBox> Return;
        TArray<TWeakObjectPtr<ATextRenderActor>> ArrivalSigns;
        TArray<TWeakObjectPtr<AActor>> Gallery;
        TArray<TWeakObjectPtr<AActor>> Atrium;
        TArray<TWeakObjectPtr<AActor>> AtriumBottom;
        EAnomaly Anomaly = EAnomaly::Normal;
    };

    FFloor Floors[TopFloor + 1];
    TWeakObjectPtr<ATriggerBox> Exit;
    TMap<AActor*, FThreshold> Thresholds;
    TArray<EAnomaly> TestSequence;
    TArray<TWeakObjectPtr<AMall8EscalatorBelt>> EscalatorBelts;
    TWeakObjectPtr<AMall8EscalatorBelt> ActiveBelt;
    TWeakObjectPtr<ACharacter> BeltCharacter;
    TWeakObjectPtr<UMall8StrideCameraModifier> StrideCamera;
    uint16 BeltMotionSourceId = 0;
    int32 CurrentFloor = TopFloor;
    int32 SuppressedReturnFloor = INDEX_NONE;
    int32 TestSeed = 0;
    bool bUseTestSeed = false;
    bool bTrace = false;
    bool bRouteReady = false;
    bool bTransitionPending = false;
    bool bWon = false;
    bool bNaturalCamera = true;
    FTimerHandle PoseTimer;
    FString Feedback;
    double FeedbackUntil = 0;

    void FindRoute();
    void StopBelt(bool bStopMovement);

    UFUNCTION()
    void OnPlayerPawnChanged(APawn* PreviousPawn, APawn* NewPawn);

    UFUNCTION()
    void OnBeltMovementUpdated(float DeltaSeconds, FVector OldLocation, FVector OldVelocity);

    UFUNCTION()
    void OnBeltMovementModeChanged(ACharacter* Character, EMovementMode PreviousMode, uint8 PreviousCustomMode);

    void BindThreshold(ATriggerBox* Trigger, int32 Floor, EChoice Choice);
    void ReadTestOptions();
    void PickAnomalies();
    void ShowVariant(int32 Floor, EAnomaly Anomaly);
    void EnterFloor(int32 Floor);
    bool MovePlayerToFloor(int32 Floor);
    bool MoveThroughService(int32 Floor, const FVector& Source);
    void CompleteChoice(EChoice Choice, bool bCorrect, FVector Source);
    void Replay();
    void ToggleNaturalCamera();
    void ResetRun(const TCHAR* Reason);
    void SetFeedback(FString Text, float Seconds);
    void TracePose() const;
    FString PoseFields() const;
    void Trace(const FString& Event) const;
    static const TCHAR* AnomalyName(EAnomaly Anomaly);

    UFUNCTION()
    void OnThresholdEntered(AActor* OverlappedActor, AActor* OtherActor);

    UFUNCTION()
    void OnThresholdExited(AActor* OverlappedActor, AActor* OtherActor);
};

UCLASS()
class AMall8HUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;
};
