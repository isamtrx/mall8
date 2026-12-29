#pragma once

#include "CoreMinimal.h"
#include "InputCoreTypes.h"

// Owns the demo's persistent and configurable player preferences.
class FMall8DemoOptions
{
public:
    static constexpr int32 KeyCount = 4;

    float Fov = 78.0f;
    float Sensitivity = 0.16f;
    float Volume = 1.0f;
    bool Motion = false;
    bool Blur = false;
    bool Subtitles = true;
    FKey MoveKeys[KeyCount];

    static TArray<FKey> BindableKeys();
    static FKey DefaultPrimaryKey(int32 Index);
    static FKey DefaultAlternateKey(int32 Index);

    void Load();
    void Save() const;
    bool CanBindMoveKey(int32 Index, const FKey& Key) const;
};
