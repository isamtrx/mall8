#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Mall8EscalatorBelt.generated.h"

class ACharacter;
class UInstancedStaticMeshComponent;
class UMaterialInterface;
class UStaticMesh;

UCLASS()
class MALL8ESCALATOR_API AMall8EscalatorBelt : public AActor
{
    GENERATED_BODY()

public:
    AMall8EscalatorBelt();

    virtual void OnConstruction(const FTransform& Transform) override;
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaSeconds) override;

    bool IsReady() const;
    bool CanCarry(const ACharacter& Character, bool bContinuing) const;
    int32 GetFlightId() const { return FlightId; }
    FVector GetBeltVelocity() const;
    double GetBeltVerticalSpeed() const;
    double DistanceAlong(const FVector& Position) const;
    static double PhaseAtTime(double TimeSeconds);

private:
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Escalator",
        meta = (AllowPrivateAccess = "true"))
    TObjectPtr<UInstancedStaticMeshComponent> StepInstances;

    UPROPERTY(EditInstanceOnly, Category = "Escalator")
    TObjectPtr<UStaticMesh> StepMesh;

    UPROPERTY(EditInstanceOnly, Category = "Escalator")
    TObjectPtr<UMaterialInterface> TreadMaterial;

    UPROPERTY(EditInstanceOnly, Category = "Escalator")
    TObjectPtr<UMaterialInterface> EdgeMaterial;

    UPROPERTY(EditInstanceOnly, Category = "Escalator")
    TObjectPtr<AActor> SupportActor;

    UPROPERTY(EditInstanceOnly, Category = "Escalator", meta = (ClampMin = "1", ClampMax = "8"))
    int32 FlightId = 1;

    TArray<FTransform> StepTransforms;

    void ConfigureSteps(double Phase);
    void UpdateStepTransforms(double Phase);
};
