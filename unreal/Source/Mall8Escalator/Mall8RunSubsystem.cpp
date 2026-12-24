#include "Mall8RunSubsystem.h"

#include "Misc/Paths.h"

mall8::LoadStatus UMall8RunSubsystem::Open(const mall8::Catalog& Catalog, uint64 NewSeed)
{
    Run.Reset();
    Store.Reset();
    Storage = MakeUnique<FMall8SlotStorage>(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("SaveGames/Mall8")));
    Store = MakeUnique<mall8::RunStore>(*Storage);
    Run = MakeUnique<mall8::RunDirector>(Catalog, *Store);

    const mall8::LoadStatus Status = Run->Resume();
    if (Status == mall8::LoadStatus::Empty && !Run->NewRun(NewSeed))
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 CORE the first save could not be written."));
    }
    else if (Status == mall8::LoadStatus::Corrupt || Status == mall8::LoadStatus::NewerSchema)
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 CORE save refused status=%d path=\"%s\""),
            static_cast<int32>(Status), *Storage->SlotPath(0));
    }
    return Status;
}

bool UMall8RunSubsystem::Restart(uint64 NewSeed)
{
    return Run && Run->NewRun(NewSeed);
}

void UMall8RunSubsystem::Deinitialize()
{
    if (Run && Run->HasRun() && !Run->RetrySave())
    {
        UE_LOG(LogTemp, Error, TEXT("MALL8 CORE the last verdict is not on disk."));
    }
    Run.Reset();
    Store.Reset();
    Storage.Reset();
    Super::Deinitialize();
}
