#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Templates/UniquePtr.h"

#include "Mall8SlotStorage.h"
#include "mall8/director.h"

#include "Mall8RunSubsystem.generated.h"

// Owns the run for the whole game instance, so a map change never loses or redraws a visit.
UCLASS()
class UMall8RunSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()

public:
    // `Catalog` lists the anomalies the current floor can really show.
    // Loaded: resumed. Empty: a new run was started. Corrupt or NewerSchema: nothing was touched.
    mall8::LoadStatus Open(const mall8::Catalog& Catalog, uint64 NewSeed);
    bool Restart(uint64 NewSeed); // explicit new game, after Open
    mall8::RunDirector* Director() const { return Run.Get(); }

    virtual void Deinitialize() override;

private:
    TUniquePtr<FMall8SlotStorage> Storage;
    TUniquePtr<mall8::RunStore> Store;
    TUniquePtr<mall8::RunDirector> Run;
};
