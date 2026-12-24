#include "Mall8DemoMode.h"
#include "Mall8DemoOptions.h"
#include "Mall8DemoShared.h"
#include "Mall8DemoStage.h"
#include "Mall8RunSubsystem.h"
#include "mall8/director.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Engine/HitResult.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"

bool AMall8DemoMode::AllowsQA() const
{
#if !UE_BUILD_SHIPPING
    return bQa && bMapReady && Body.IsValid() && !PendingSwap && FadeTimeLeft <= 0.0f;
#else
    return false;
#endif
}

uint64 AMall8DemoMode::RunSeed() const
{
#if !UE_BUILD_SHIPPING
    uint64 QaSeed = 0;
    if (bQa && FParse::Value(FCommandLine::Get(), TEXT("Mall8DemoSeed="), QaSeed))
    {
        return QaSeed;
    }
#endif
    const FGuid Guid = FGuid::NewGuid();
    return (static_cast<uint64>(Guid.A) << 32) | Guid.B;
}

void AMall8DemoMode::LogState(const TCHAR* Event) const
{
    if (!bTrace)
    {
        return;
    }
    const mall8::RunDirector* Run = Director();
    if (!Run || !Run->HasRun())
    {
        UE_LOG(LogTemp, Display, TEXT("MALL8 DEMO %s state=unavailable screen=%d"), Event, static_cast<int32>(Screen));
        return;
    }
    const auto& State = Run->State();
    const FString Shown = mall8demo::shared::DisplayAnomaly(PassageRoute.IsSet() ? State.last.presented : Run->AnomalyToPresent());
    const FVector Position = Body.IsValid() ? Body->GetActorLocation() : FVector::ZeroVector;
    const FRotator View = Player.IsValid() ? Player->GetControlRotation() : FRotator::ZeroRotator;
    UE_LOG(LogTemp, Display,
        TEXT("MALL8 DEMO %s phase=%s floor=%d visit=%llu drawn=%s presented=%s saved=%d armed=%d x=%.2f y=%.2f z=%.2f yaw=%.2f pitch=%.2f passage=%s"),
        Event, mall8demo::shared::PhaseName(State.phase), State.visit.level, static_cast<unsigned long long>(State.visit.id),
        *mall8demo::shared::DisplayAnomaly(State.visit.drawn), *Shown, Run->SaveIsCurrent(), Return && Return->Armed(),
        Position.X, Position.Y, Position.Z, View.Yaw, View.Pitch,
        PassageRoute.IsSet() ? mall8demo::shared::PassageName(PassageRoute.GetValue()) : TEXT("none"));
}

void AMall8DemoMode::Mall8DemoState()
{
    if (AllowsQA())
    {
        LogState(TEXT("STATE"));
    }
}

void AMall8DemoMode::Mall8DemoFresh()
{
    if (AllowsQA() && !PassageRoute.IsSet())
    {
        StartNew();
    }
}

void AMall8DemoMode::Mall8DemoKey(const FString& Name, bool bPressed)
{
#if !UE_BUILD_SHIPPING
    // Let releases through during a fade so the next visit cannot inherit a held key.
    if (!bQa || !Player.IsValid() || (bPressed && (!AllowsQA() || !IsPlaying())))
    {
        return;
    }
    const FKey Key{FName(*Name)};
    if (!FMall8DemoOptions::BindableKeys().Contains(Key) && Key != EKeys::E)
    {
        UE_LOG(LogTemp, Warning, TEXT("MALL8 DEMO KEY refused=%s"), *Name);
        return;
    }
    Player->InputKey(FInputKeyEventArgs::CreateSimulated(Key, bPressed ? IE_Pressed : IE_Released,
        bPressed ? 1.0f : 0.0f));
#else
    (void)Name;
    (void)bPressed;
#endif
}

void AMall8DemoMode::Mall8DemoForce(int32 Level, const FString& Anomaly)
{
#if defined(MALL8_DEV) && !UE_BUILD_SHIPPING
    if (!AllowsQA() || PassageRoute.IsSet() || !Director() || !Director()->HasRun() || !Director()->SaveIsCurrent() ||
        Screen == EScreen::WriteFault || Screen == EScreen::ProtectedSave)
    {
        return;
    }
    const FString Id = Anomaly.Equals(TEXT("Normal"), ESearchCase::IgnoreCase) ? FString() : Anomaly.ToUpper();
    if (Anomaly.IsEmpty() || Level < 1 || Level > mall8::kTopFloor ||
        (!Id.IsEmpty() && (Id.Len() != 3 || !Id.StartsWith(TEXT("A0")) || Id[2] < TEXT('1') || Id[2] > TEXT('6'))))
    {
        UE_LOG(LogTemp, Warning, TEXT("MALL8 DEMO FORCE refused level=%d id=%s"), Level, *Anomaly);
        return;
    }
    FadeTo([this, Level, Id]
    {
        const uint64 Before = Director()->State().visit.id;
        const bool bSaved = Director()->DevForce(Level, TCHAR_TO_UTF8(*Id));
        if (bSaved || Director()->State().visit.id != Before)
        {
            bChimeOnArrival = false;
            NextNotice.Reset();
            PresentVisitAfterSave();
        }
        else
        {
            UE_LOG(LogTemp, Warning, TEXT("MALL8 DEMO FORCE refused by director"));
        }
    });
#else
    (void)Level;
    (void)Anomaly;
#endif
}

void AMall8DemoMode::Mall8DemoPlace(const FString& Marker)
{
    if (!AllowsQA() || !IsPlaying())
    {
        return;
    }
    const bool bLearnBack = Marker.Equals(TEXT("LearnBack"), ESearchCase::IgnoreCase);
    const bool bReturnExit = Marker.Equals(TEXT("ReturnExit"), ESearchCase::IgnoreCase);
    const FName Key(bLearnBack ? TEXT("Learn") : bReturnExit ? TEXT("Return") : *Marker);
    const bool bSeamDown = Key == FName(TEXT("SeamDown"));
    const bool bSeamReturn = Key == FName(TEXT("SeamReturn"));
    if ((PassageRoute.IsSet() && (PassageRoute.GetValue() == mall8::Route::Descent ? !bSeamDown : !bSeamReturn)) ||
        (!PassageRoute.IsSet() && (bSeamDown || bSeamReturn)))
    {
        UE_LOG(LogTemp, Warning, TEXT("MALL8 DEMO PLACE wrong_passage=%s"), *Marker);
        return;
    }
    const AActor* Anchor = Markers.FindRef(Key).Get();
    if (!Anchor)
    {
        UE_LOG(LogTemp, Warning, TEXT("MALL8 DEMO PLACE unknown=%s"), *Marker);
        return;
    }
    FVector Location = Anchor->GetActorLocation();
    FRotator Rotation = Anchor->GetActorRotation();
    if (Key != FName(TEXT("Arrival")) && Key != FName(TEXT("Ground")))
    {
        const FVector Forward = Anchor->GetActorForwardVector().GetSafeNormal2D();
        const double Offset = bReturnExit ? 95.0 : Key == FName(TEXT("Return")) ? -220.0 : -125.0;
        Location += Forward * Offset;
        Rotation = (bLearnBack || bReturnExit ? -Forward : Forward).Rotation();
        FHitResult FloorHit;
        FCollisionQueryParams Query(SCENE_QUERY_STAT(Mall8DemoPlace), false, Body.Get());
        if (GetWorld()->LineTraceSingleByChannel(FloorHit, Location + FVector(0, 0, 65),
            Location - FVector(0, 0, 260), ECC_Visibility, Query))
        {
            Location.Z = FloorHit.ImpactPoint.Z + Body->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2.0;
        }
    }
    if (!MoveTo(Location, Rotation))
    {
        UE_LOG(LogTemp, Warning, TEXT("MALL8 DEMO PLACE blocked=%s"), *Marker);
        return;
    }
    UE_LOG(LogTemp, Display, TEXT("MALL8 DEMO PLACE marker=%s"), *Marker);
    LogState(TEXT("STATE"));
}
