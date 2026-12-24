#pragma once

#include "CoreMinimal.h"

#include "mall8/save.h"

// The two save slots on Unreal's file layer.
class FMall8SlotStorage : public mall8::ISlotStorage
{
public:
    explicit FMall8SlotStorage(FString InDirectory);

    virtual bool Read(int Slot, std::vector<std::uint8_t>& Out) override;
    virtual bool Write(int Slot, const std::vector<std::uint8_t>& Data) override;
    FString SlotPath(int Slot) const;

private:
    FString Directory;
};
