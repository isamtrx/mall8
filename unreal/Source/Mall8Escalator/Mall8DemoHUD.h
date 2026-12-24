#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "Mall8DemoHUD.generated.h"

UCLASS()
class AMall8DemoHUD : public AHUD
{
    GENERATED_BODY()

public:
    virtual void DrawHUD() override;
};
