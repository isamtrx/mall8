#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "mall8/save.h"

#include <string>

namespace mall8demo
{
namespace shared
{
inline constexpr double PassageHalfWidth = 120.0;

inline const TCHAR* PassageName(mall8::Route Route)
{
    return Route == mall8::Route::Descent ? TEXT("descend") : TEXT("return");
}

inline FTransform PassageFrame(const AActor& Marker)
{
    const FQuat Rotation = Marker.GetActorForwardVector().GetSafeNormal2D().Rotation().Quaternion();
    return FTransform(Rotation, Marker.GetActorLocation());
}

inline FString DisplayAnomaly(const std::string& Id)
{
    return Id.empty() ? FString(TEXT("Normal")) : FString(UTF8_TO_TCHAR(Id.c_str()));
}

inline const TCHAR* PhaseName(mall8::Phase Phase)
{
    switch (Phase)
    {
    case mall8::Phase::Tutorial: return TEXT("tutorial");
    case mall8::Phase::Evaluated: return TEXT("evaluated");
    case mall8::Phase::GroundFloor: return TEXT("ground");
    case mall8::Phase::Completed: return TEXT("completed");
    default: return TEXT("unknown");
    }
}
}
}
