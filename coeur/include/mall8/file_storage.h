#pragma once

#include <filesystem>
#include <utility>

#include "mall8/save.h"

namespace mall8 {

// Slot storage on disk (run.a, run.b). Inside Unreal, the host may replace it with IPlatformFile.
class FileSlotStorage : public ISlotStorage {
public:
    explicit FileSlotStorage(std::filesystem::path directory) : directory_(std::move(directory)) {}
    bool Read(int slot, std::vector<std::uint8_t>& out) override;
    bool Write(int slot, const std::vector<std::uint8_t>& data) override;
    std::filesystem::path SlotPath(int slot) const;

private:
    std::filesystem::path directory_;
};

}  // namespace mall8
