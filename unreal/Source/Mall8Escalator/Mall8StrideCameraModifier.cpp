#include "Mall8StrideCameraModifier.h"

#include "Mall8GameMode.h"

#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

UMall8StrideCameraModifier::UMall8StrideCameraModifier()
{
    // Observe the existing view before spending the remaining vertical motion budget.
    Priority = 250;
}

bool UMall8StrideCameraModifier::ModifyCamera(float DeltaTime, FMinimalViewInfo& InOutPOV)
{
    LastOffsetZ = 0.0;
    StrideSpeed = 0.0;
    ACharacter* Character = CameraOwner ? Cast<ACharacter>(CameraOwner->GetViewTarget()) : nullptr;
    const UWorld* World = Character ? Character->GetWorld() : nullptr;
    const AMall8GameMode* Game = World ? World->GetAuthGameMode<AMall8GameMode>() : nullptr;
    const UCharacterMovementComponent* Movement = Character ? Character->GetCharacterMovement() : nullptr;
    if (!Movement || !Game)
    {
        TrackedCharacter.Reset();
        BaseMotion = 0.0;
        Amplitude = 0.0;
        return false;
    }

    const FVector CharacterLocation = Character->GetActorLocation();
    const double EyeHeight = InOutPOV.Location.Z - CharacterLocation.Z;
    if (TrackedCharacter.Get() != Character
        || FVector::DistSquared(CharacterLocation, LastCharacterLocation) > FMath::Square(150.0))
    {
        TrackedCharacter = Character;
        NeutralEyeHeight = EyeHeight;
        BaseMotion = 0.0;
        Amplitude = 0.0;
        Phase = 0.0;
    }
    LastCharacterLocation = CharacterLocation;

    const double StepTime = FMath::Clamp(static_cast<double>(DeltaTime), 0.0, 0.1);
    NeutralEyeHeight = FMath::Lerp(NeutralEyeHeight, EyeHeight, 1.0 - FMath::Exp(-6.0 * StepTime));
    BaseMotion = FMath::Max(FMath::Abs(EyeHeight - NeutralEyeHeight), BaseMotion * FMath::Exp(-7.0 * StepTime));

    if (Movement->IsMovingOnGround() && Movement->GetCurrentAcceleration().SizeSquared2D() > 1.0)
    {
        StrideSpeed = (Movement->Velocity - Game->GetCameraBeltVelocity()).Size2D();
    }
    if (!Game->IsNaturalCameraEnabled() || StrideSpeed < 8.0)
    {
        Amplitude = 0.0;
        Phase = 0.0;
        return false;
    }

    constexpr double FullStrideSpeed = 410.0;
    constexpr double MaxOffsetCm = 1.0;
    constexpr double FullCircle = 2.0 * UE_DOUBLE_PI;
    const double Gait = FMath::Clamp(StrideSpeed / FullStrideSpeed, 0.0, 1.0);
    const double AvailableMotion = FMath::Max(0.0, MaxOffsetCm - BaseMotion);
    Amplitude = FMath::Lerp(Amplitude, AvailableMotion * Gait, 1.0 - FMath::Exp(-10.0 * StepTime));
    Phase = FMath::Fmod(Phase + FullCircle * FMath::Lerp(1.35, 2.1, Gait) * StepTime, FullCircle);
    LastOffsetZ = FMath::Min(Amplitude, AvailableMotion) * FMath::Sin(Phase);
    InOutPOV.Location.Z += LastOffsetZ;
    return false;
}
