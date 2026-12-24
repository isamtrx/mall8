#pragma once

#include "CoreMinimal.h"
#include "Camera/CameraModifier.h"
#include "Mall8StrideCameraModifier.generated.h"

class ACharacter;

UCLASS()
class UMall8StrideCameraModifier : public UCameraModifier
{
    GENERATED_BODY()

public:
    UMall8StrideCameraModifier();
    virtual bool ModifyCamera(float DeltaTime, FMinimalViewInfo& InOutPOV) override;

    double GetLastOffsetZ() const { return LastOffsetZ; }
    double GetBaseMotion() const { return BaseMotion; }
    double GetStrideSpeed() const { return StrideSpeed; }

private:
    TWeakObjectPtr<ACharacter> TrackedCharacter;
    FVector LastCharacterLocation = FVector::ZeroVector;
    double NeutralEyeHeight = 0.0;
    double BaseMotion = 0.0;
    double StrideSpeed = 0.0;
    double Amplitude = 0.0;
    double Phase = 0.0;
    double LastOffsetZ = 0.0;
};
