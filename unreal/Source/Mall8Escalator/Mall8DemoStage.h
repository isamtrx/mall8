#pragma once

#include "CoreMinimal.h"
#include "UObject/WeakObjectPtr.h"
#include "mall8/floor.h"
#include "mall8/gate.h"

class AActor;
class UWorld;

// Owns the visual and audible changes for one visit of the master floor.
class FMall8DemoStage final : public mall8::IFloorStage
{
public:
    explicit FMall8DemoStage(UWorld& World);
    bool Resolve(const std::string& AnomalyId) override;
    void ApplyNormal(int Level) override;
    bool ApplyAnomaly(const std::string& AnomalyId, int Level) override;
    void ArmEvents(std::uint64_t VisitId) override;
    void StopEvents() override;
    bool RestoreProperties() override;
    void DestroyTemporaries() override;

    void Tick(float DeltaSeconds, const FVector& Position);
    void SetTutorial(bool bInTutorial);
    void SetLearnReady(bool bReady);
    void Teleported();
    void PlayChime();
    FString Subtitle() const;

private:
    struct FBaseline
    {
        TWeakObjectPtr<AActor> Actor;
        FTransform Transform;
        FText Text;
        bool bHasText = false;
        bool bHidden = false;
        bool bCollision = false;
    };

    using FActorGroup = TArray<TWeakObjectPtr<AActor>>;
    TMap<FName, FActorGroup> Groups;
    TMap<AActor*, FBaseline> Baselines;
    TUniquePtr<mall8::PassageTrigger> Trigger;
    FString ActiveId;
    FString EventSubtitle;
    std::uint64_t ActiveVisit = 0;
    float EventSeconds = -1.0f;
    float ChimeSeconds = 0.0f;
    bool bTutorial = true;
    bool bLearnReady = false;
    int32 LowerView = -1;
    int32 StreetView = -1;
    bool bTrace = false;

    const FActorGroup& Group(FName Tag) const;
    AActor* First(FName Tag) const;
    bool HasText(FName Tag) const;
    bool HasAudio(FName Tag) const;
    bool HasMovableActors(FName Tag) const;
    void SetText(FName Tag, const FText& Text) const;
    void SetDigit(int Level) const;
    void SetVisible(FName Tag, bool bVisible) const;
    void SetAudio(FName Tag, bool bPlaying) const;
    void Trace(const TCHAR* Event) const;
    void BeginEvent();
};
