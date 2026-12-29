#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraModifier.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Mall8DemoStage.h"
#include "Mall8DemoOptions.h"
#include "Misc/Optional.h"
#include "mall8/draw.h"
#include "mall8/gate.h"
#include <cstdint>
#include "Mall8DemoMode.generated.h"

class ACharacter;
class AMall8EscalatorBelt;
class UMall8RunSubsystem;
class USoundBase;
class USoundMix;
namespace mall8
{
class RunDirector;
enum class Route : std::uint8_t;
}

UCLASS()
class AMall8DemoController : public APlayerController
{
    GENERATED_BODY()

public:
    AMall8DemoController();
};

UCLASS()
class UMall8DemoComfortCamera : public UCameraModifier
{
    GENERATED_BODY()

public:
    virtual bool ModifyCamera(float DeltaTime, FMinimalViewInfo& InOutPOV) override;
    bool bMotion = false;
    bool bBlur = false;

private:
    double StridePhase = 0.0;
};

UCLASS()
class AMall8DemoMode : public AGameModeBase
{
    GENERATED_BODY()

public:
    AMall8DemoMode();
    virtual ~AMall8DemoMode() override;
    virtual void StartPlay() override;
    virtual void Tick(float DeltaSeconds) override;
    virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

    FString PanelTitle() const;
    TArray<FString> PanelLines() const;
    FString NoticeText() const;
    FString SubtitleText() const;

    UFUNCTION(Exec)
    void Mall8DemoState();

    UFUNCTION(Exec)
    void Mall8DemoPlace(const FString& Marker);

    UFUNCTION(Exec)
    void Mall8DemoForce(int32 Level, const FString& Anomaly);

    UFUNCTION(Exec)
    void Mall8DemoFresh();

    UFUNCTION(Exec)
    void Mall8DemoKey(const FString& Name, bool bPressed);

private:
    enum class EScreen : uint8 { Loading, Menu, Play, ConfirmNew, Help, Options, ProtectedSave, WriteFault, SceneFault, Finished };

    UFUNCTION()
    void OnMovement(float DeltaSeconds, FVector OldLocation, FVector OldVelocity);

    void ReadScene();
    void AttachPlayer(APlayerController& Controller, ACharacter& Character);
    void UpdateInput(APlayerController& Controller);
    void UpdateOptions(APlayerController& Controller);
    void UpdateBelt();
    void TickFootsteps(float DeltaSeconds);
    void ClearBelt();
    void ResetGates(bool bSamplePosition);
    bool MoveTo(const FVector& Location, const FRotator& Rotation);
    bool CanReadLearn() const;
    void WatchGallery(const FVector& Position);
    bool IsPlaying() const;
    void FadeTo(TFunction<void()> Action);
    void TickFade(float DeltaSeconds);
    void OpenSave();
    void Retry();
    void ArchiveDamagedSlot();
    void StartNew();
    void StartEvaluation();
    void Commit(mall8::Route Route);
    void FinishPassage();
    mall8::DecisionGate& PassageGate() const;
    void ReachStreet();
    void PresentVisitAfterSave();
    void PresentAtCurrentPosition();
    void OpenPanel(EScreen Panel);
    void SetNotice(const FString& Text, double Seconds = 4.0);
    void ApplyOptions();
    bool AllowsQA() const;
    uint64 RunSeed() const;
    void LogState(const TCHAR* Event) const;
    mall8::RunDirector* Director() const;
    static const mall8::Catalog& DemoCatalog();

    TMap<FName, TWeakObjectPtr<AActor>> Markers;
    TArray<TWeakObjectPtr<AMall8EscalatorBelt>> Belts;
    TWeakObjectPtr<AMall8EscalatorBelt> ActiveBelt;
    TWeakObjectPtr<APlayerController> Player;
    TWeakObjectPtr<ACharacter> Body;
    TWeakObjectPtr<UMall8DemoComfortCamera> ComfortCamera;
    TWeakObjectPtr<UMall8RunSubsystem> Runs;
    UPROPERTY(Transient)
    TObjectPtr<USoundMix> DemoMix;
    UPROPERTY(Transient)
    TArray<TObjectPtr<USoundBase>> SlabSteps;
    UPROPERTY(Transient)
    TArray<TObjectPtr<USoundBase>> CombSteps;
    double GaitPhase = 0.0;
    int32 LastStep = INDEX_NONE;
    TUniquePtr<FMall8DemoStage> Stage;
    TUniquePtr<mall8::VisitSequencer> Sequencer;
    TUniquePtr<mall8::DecisionGate> Down;
    TUniquePtr<mall8::DecisionGate> Return;
    TUniquePtr<mall8::DecisionGate> Street;
    TUniquePtr<mall8::DecisionGate> SeamDown;
    TUniquePtr<mall8::DecisionGate> SeamReturn;
    TOptional<mall8::Route> PassageRoute;
    mall8::GatePlane LearnPlane{};
    TFunction<void()> PendingSwap;
    float FadeTimeLeft = 0.0f;
    double VisitStartedAt = 0.0;
    double NoticeUntil = 0.0;
    FString Notice;
    FString Problem;
    FString SlotToArchive;
    FString NextNotice;
    FString MappingMessage;
    FMall8DemoOptions Options;
    int32 RemapIndex = INDEX_NONE;
    bool bMapReady = false;
    bool bGallerySeen = false;
    FVector LastSeenPosition = FVector::ZeroVector;
    bool bResumeInPlace = false;
    bool bLinkPending = false;
    bool bRetryPresentInPlace = false;
    bool bExistingRun = false;
    bool bLoadingRetry = false;
    bool bChimeOnArrival = false;
    bool bTrace = false;
    bool bQa = false;
    uint16 BeltSource = 0;
    EScreen Screen = EScreen::Loading;
    EScreen ParentScreen = EScreen::Menu;
};
