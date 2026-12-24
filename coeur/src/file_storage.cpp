#include "mall8/file_storage.h"

#include <cstdio>
#include <system_error>

#if defined(_WIN32)
#include <io.h>
#else
#include <unistd.h>
#endif

namespace mall8 {
namespace {

std::FILE* Open(const std::filesystem::path& path, bool write) {
#if defined(_WIN32)
    std::FILE* file = nullptr;
    return _wfopen_s(&file, path.c_str(), write ? L"wb" : L"rb") == 0 ? file : nullptr;
#else
    return std::fopen(path.c_str(), write ? "wb" : "rb");
#endif
}

bool FlushToDisk(std::FILE* file) {
    if (std::fflush(file) != 0) {
        return false;
    }
#if defined(_WIN32)
    return _commit(_fileno(file)) == 0;
#else
    return fsync(fileno(file)) == 0;
#endif
}

}  // namespace

std::filesystem::path FileSlotStorage::SlotPath(int slot) const {
    return directory_ / (slot == 0 ? "run.a" : "run.b");
}

bool FileSlotStorage::Read(int slot, std::vector<std::uint8_t>& out) {
    std::FILE* file = Open(SlotPath(slot), false);
    if (file == nullptr) {
        return false;
    }
    out.clear();
    std::uint8_t buffer[4096];
    std::size_t count = 0;
    while ((count = std::fread(buffer, 1, sizeof(buffer), file)) > 0 && out.size() < (1u << 20)) {
        out.insert(out.end(), buffer, buffer + count);
    }
    std::fclose(file);
    return true;
}

bool FileSlotStorage::Write(int slot, const std::vector<std::uint8_t>& data) {
    std::error_code error;
    std::filesystem::create_directories(directory_, error);
    std::FILE* file = Open(SlotPath(slot), true);
    if (file == nullptr) {
        return false;
    }
    const bool complete = std::fwrite(data.data(), 1, data.size(), file) == data.size() && FlushToDisk(file);
    return std::fclose(file) == 0 && complete;
}

}  // namespace mall8
