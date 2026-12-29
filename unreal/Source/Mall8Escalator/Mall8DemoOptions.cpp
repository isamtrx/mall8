#include "Mall8DemoOptions.h"

#include "Misc/ConfigCacheIni.h"

namespace
{
const TCHAR* const OptionsSection = TEXT("Mall8.Demo.Options");
const TCHAR* const KeyNames[] = { TEXT("Forward"), TEXT("Back"), TEXT("Left"), TEXT("Right") };
const FKey DefaultMovePrimary[] = { EKeys::W, EKeys::S, EKeys::A, EKeys::D };
const FKey DefaultMoveAlternate[] = { EKeys::Z, EKeys::S, EKeys::Q, EKeys::D };
}

TArray<FKey> FMall8DemoOptions::BindableKeys()
{
    TArray<FKey> Keys;
    for (TCHAR Letter = TEXT('A'); Letter <= TEXT('Z'); ++Letter)
    {
        if (Letter != TEXT('E'))
        {
            const TCHAR Name[] = { Letter, 0 };
            Keys.Emplace(FName(Name));
        }
    }
    Keys.Append({EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right});
    return Keys;
}

FKey FMall8DemoOptions::DefaultPrimaryKey(int32 Index)
{
    return Index >= 0 && Index < KeyCount ? DefaultMovePrimary[Index] : FKey();
}

FKey FMall8DemoOptions::DefaultAlternateKey(int32 Index)
{
    return Index >= 0 && Index < KeyCount ? DefaultMoveAlternate[Index] : FKey();
}

void FMall8DemoOptions::Load()
{
    if (!GConfig)
    {
        return;
    }
    GConfig->GetFloat(OptionsSection, TEXT("Fov"), Fov, GGameUserSettingsIni);
    GConfig->GetFloat(OptionsSection, TEXT("Sensitivity"), Sensitivity, GGameUserSettingsIni);
    GConfig->GetFloat(OptionsSection, TEXT("Volume"), Volume, GGameUserSettingsIni);
    Fov = FMath::IsFinite(Fov) ? FMath::Clamp(Fov, 65.0f, 105.0f) : 78.0f;
    Sensitivity = FMath::IsFinite(Sensitivity) ? FMath::Clamp(Sensitivity, 0.06f, 0.40f) : 0.16f;
    Volume = FMath::IsFinite(Volume) ? FMath::Clamp(Volume, 0.0f, 1.0f) : 1.0f;
    GConfig->GetBool(OptionsSection, TEXT("Motion"), Motion, GGameUserSettingsIni);
    GConfig->GetBool(OptionsSection, TEXT("Blur"), Blur, GGameUserSettingsIni);
    GConfig->GetBool(OptionsSection, TEXT("Subtitles"), Subtitles, GGameUserSettingsIni);
    const TArray<FKey> Allowed = BindableKeys();
    for (int32 Index = 0; Index < KeyCount; ++Index)
    {
        FString Value;
        GConfig->GetString(OptionsSection, KeyNames[Index], Value, GGameUserSettingsIni);
        const FKey Key{FName(*Value)};
        if (Allowed.Contains(Key))
        {
            MoveKeys[Index] = Key;
        }
    }
    for (int32 Index = 0; Index < KeyCount; ++Index)
    {
        if (MoveKeys[Index].IsValid() && !CanBindMoveKey(Index, MoveKeys[Index]))
        {
            for (FKey& Key : MoveKeys)
            {
                Key = FKey();
            }
            break;
        }
    }
}

void FMall8DemoOptions::Save() const
{
    if (!GConfig)
    {
        return;
    }
    GConfig->SetFloat(OptionsSection, TEXT("Fov"), Fov, GGameUserSettingsIni);
    GConfig->SetFloat(OptionsSection, TEXT("Sensitivity"), Sensitivity, GGameUserSettingsIni);
    GConfig->SetFloat(OptionsSection, TEXT("Volume"), Volume, GGameUserSettingsIni);
    GConfig->SetBool(OptionsSection, TEXT("Motion"), Motion, GGameUserSettingsIni);
    GConfig->SetBool(OptionsSection, TEXT("Blur"), Blur, GGameUserSettingsIni);
    GConfig->SetBool(OptionsSection, TEXT("Subtitles"), Subtitles, GGameUserSettingsIni);
    for (int32 Index = 0; Index < KeyCount; ++Index)
    {
        GConfig->SetString(OptionsSection, KeyNames[Index],
            MoveKeys[Index].IsValid() ? *MoveKeys[Index].GetFName().ToString() : TEXT(""), GGameUserSettingsIni);
    }
    GConfig->Flush(false, GGameUserSettingsIni);
}

bool FMall8DemoOptions::CanBindMoveKey(int32 Index, const FKey& Key) const
{
    if (Index < 0 || Index >= KeyCount || !BindableKeys().Contains(Key))
    {
        return false;
    }
    for (int32 Other = 0; Other < KeyCount; ++Other)
    {
        if (Other == Index)
        {
            continue;
        }
        const bool bInUse = MoveKeys[Other].IsValid() ? MoveKeys[Other] == Key :
            DefaultMovePrimary[Other] == Key || DefaultMoveAlternate[Other] == Key;
        if (bInUse)
        {
            return false;
        }
    }
    return true;
}
