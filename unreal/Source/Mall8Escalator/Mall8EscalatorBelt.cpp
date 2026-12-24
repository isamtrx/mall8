#include "Mall8EscalatorBelt.h"

#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
    constexpr double Run = 560.0;
    constexpr double Rise = 320.0;
    constexpr double Length = 644.980619863884;
    constexpr double Slope = Rise / Run;
    constexpr double BeltSpeed = 50.0;
    constexpr double HorizontalSpeed = BeltSpeed * Run / Length;
    constexpr int32 VisibleSteps = 18;
    constexpr int32 StepCount = VisibleSteps + 1;
    constexpr double Pitch = Run / VisibleSteps;
    constexpr double LandingTravel = 24.0;
    constexpr double DeckContactClearance = 4.0;

    double FlattenAtComb(double Distance)
    {
        constexpr double BlendLength = Pitch * 0.5;
        if (Distance >= BlendLength)
        {
            return Distance;
        }
        const double Fraction = FMath::Max(0.0, Distance / BlendLength);
        return BlendLength * Fraction * Fraction * (2.0 - Fraction);
    }

    double StepHeight(double X)
    {
        if (X < Run * 0.5)
        {
            return -FlattenAtComb(X) * Slope;
        }
        return -Rise + FlattenAtComb(Run - X) * Slope;
    }
}

AMall8EscalatorBelt::AMall8EscalatorBelt()
{
    PrimaryActorTick.bCanEverTick = true;

    StepInstances = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("StepInstances"));
    SetRootComponent(StepInstances);
    StepInstances->SetMobility(EComponentMobility::Movable);
    StepInstances->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    StepInstances->SetGenerateOverlapEvents(false);
    StepInstances->SetCanEverAffectNavigation(false);
}

void AMall8EscalatorBelt::OnConstruction(const FTransform& Transform)
{
    Super::OnConstruction(Transform);
    ConfigureSteps(0.0);
}

void AMall8EscalatorBelt::BeginPlay()
{
    Super::BeginPlay();
    ConfigureSteps(PhaseAtTime(GetWorld()->GetTimeSeconds()));
    SetActorTickEnabled(StepMesh != nullptr);
}

void AMall8EscalatorBelt::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    UpdateStepTransforms(PhaseAtTime(GetWorld()->GetTimeSeconds()));
    StepInstances->BatchUpdateInstancesTransforms(0, StepTransforms, false, false, true);
}

bool AMall8EscalatorBelt::IsReady() const
{
    return StepMesh && IsValid(SupportActor.Get()) && FlightId >= 1 && FlightId <= 8;
}

bool AMall8EscalatorBelt::CanCarry(const ACharacter& Character, bool bContinuing) const
{
    const UCharacterMovementComponent* Movement = Character.GetCharacterMovement();
    if (!IsReady() || !Movement || !Movement->IsMovingOnGround() || !Movement->CurrentFloor.IsWalkableFloor())
    {
        return false;
    }

    const FVector Local = GetActorTransform().InverseTransformPositionNoScale(Character.GetActorLocation());
    if (Local.X < 0.0 || FMath::Abs(Local.Y) > 82.0)
    {
        return false;
    }

    const FHitResult& FloorHit = Movement->CurrentFloor.HitResult;
    const bool bOnRamp = FloorHit.GetActor() == SupportActor.Get();
    const double FootZ = Local.Z - Character.GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
    if (Local.X >= Run)
    {
        // The rear of the capsule stays on the slope as its centre crosses the comb.
        // Clear it onto the flat deck before removing the drive.
        const double DeckClearance = FootZ + Rise;
        const bool bOnDeck = !bOnRamp && FloorHit.ImpactNormal.Z >= 0.99
            && DeckClearance <= DeckContactClearance;
        return bContinuing && Local.X < Run + LandingTravel
            && FMath::Abs(DeckClearance) <= 35.0 && !bOnDeck;
    }

    if (bOnRamp)
    {
        return true;
    }

    // At a comb the capsule may already report the flat deck as support.
    // Finish delivering this rider while their centre is still over the moving band.
    return bContinuing && (Local.X <= 36.0 || Local.X >= Run - 36.0)
        && FMath::Abs(FootZ + Local.X * Slope) <= 35.0;
}

FVector AMall8EscalatorBelt::GetBeltVelocity() const
{
    return GetActorForwardVector().GetSafeNormal2D() * HorizontalSpeed;
}

double AMall8EscalatorBelt::GetBeltVerticalSpeed() const
{
    return -BeltSpeed * Rise / Length;
}

double AMall8EscalatorBelt::DistanceAlong(const FVector& Position) const
{
    const double LocalX = GetActorTransform().InverseTransformPositionNoScale(Position).X;
    return LocalX * Length / Run;
}

double AMall8EscalatorBelt::PhaseAtTime(double TimeSeconds)
{
    return FMath::Frac(TimeSeconds * HorizontalSpeed / Pitch);
}

void AMall8EscalatorBelt::ConfigureSteps(double Phase)
{
    StepInstances->ClearInstances();
    StepInstances->SetStaticMesh(StepMesh);
    StepInstances->EmptyOverrideMaterials();
    if (!StepMesh)
    {
        return;
    }

    if (TreadMaterial)
    {
        const int32 Slot = StepMesh->GetMaterialIndex(TEXT("Treads"));
        StepInstances->SetMaterial(Slot == INDEX_NONE ? 0 : Slot, TreadMaterial);
    }
    if (EdgeMaterial)
    {
        const int32 Slot = StepMesh->GetMaterialIndex(TEXT("Yellow"));
        StepInstances->SetMaterial(Slot == INDEX_NONE ? 1 : Slot, EdgeMaterial);
    }

    StepTransforms.SetNum(StepCount);
    UpdateStepTransforms(Phase);
    StepInstances->AddInstances(StepTransforms, false, false, false);
}

void AMall8EscalatorBelt::UpdateStepTransforms(double Phase)
{
    // At the wrap identical treads replace one another. Only the extra tread crosses
    // a comb, with a top just below the floor as it appears or disappears.
    constexpr double CombClearance = 0.45;
    for (int32 Index = 0; Index < StepTransforms.Num(); ++Index)
    {
        const double X = (Index - 0.5 + Phase) * Pitch;
        StepTransforms[Index] = FTransform(FVector(X, 0.0, StepHeight(X) - CombClearance));
    }
}
