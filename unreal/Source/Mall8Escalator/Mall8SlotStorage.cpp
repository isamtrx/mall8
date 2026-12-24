#include "Mall8SlotStorage.h"

#include "GenericPlatform/GenericPlatformFile.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/Paths.h"
#include "Templates/UniquePtr.h"

FMall8SlotStorage::FMall8SlotStorage(FString InDirectory) : Directory(MoveTemp(InDirectory)) {}

FString FMall8SlotStorage::SlotPath(int Slot) const
{
    return FPaths::Combine(Directory, Slot == 0 ? TEXT("run.a") : TEXT("run.b"));
}

bool FMall8SlotStorage::Read(int Slot, std::vector<std::uint8_t>& Out)
{
    IPlatformFile& Files = FPlatformFileManager::Get().GetPlatformFile();
    TUniquePtr<IFileHandle> Handle(Files.OpenRead(*SlotPath(Slot)));
    if (!Handle)
    {
        return false;
    }
    Out.clear();
    const int64 Size = Handle->Size();
    if (Size <= 0 || Size > (1 << 20))
    {
        return true; // present but unusable: the core reports it as damaged
    }
    Out.resize(static_cast<std::size_t>(Size));
    if (!Handle->Read(Out.data(), Size))
    {
        Out.clear();
    }
    return true;
}

bool FMall8SlotStorage::Write(int Slot, const std::vector<std::uint8_t>& Data)
{
    IPlatformFile& Files = FPlatformFileManager::Get().GetPlatformFile();
    Files.CreateDirectoryTree(*Directory);
    TUniquePtr<IFileHandle> Handle(Files.OpenWrite(*SlotPath(Slot)));
    return Handle && Handle->Write(Data.data(), static_cast<int64>(Data.size())) && Handle->Flush(true);
}
