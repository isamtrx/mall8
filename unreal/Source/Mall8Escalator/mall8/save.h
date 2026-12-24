#pragma once

#include <cstddef>
#include <cstdint>
#include <string>
#include <vector>

#include "mall8/draw.h"

namespace mall8 {

constexpr int kTopFloor = 8;
constexpr int kStreetFloor = 0;

enum class Phase : std::uint8_t { Tutorial, Evaluated, GroundFloor, Completed };
enum class Route : std::uint8_t { None, Descent, Return };

struct Visit {
    std::uint64_t id = 0;
    int level = kTopFloor;
    std::string drawn;                  // empty: normal
    bool presentationFallback = false;  // drawn anomaly could not be shown
    bool forced = false;                // set only by the development override
};

struct Commitment {
    std::uint64_t visitId = 0;  // 0: nothing committed yet
    int level = kTopFloor;
    std::string presented;
    Route route = Route::None;
    bool correct = false;
    int destination = kTopFloor;
};

// One record holds the destination, the draw and the next visit: they are written together.
struct RunState {
    std::uint64_t seed = 0;
    Phase phase = Phase::Tutorial;
    Visit visit;
    Commitment last;
    DrawState draw;
};

constexpr std::uint32_t kSaveSchema = 2;
constexpr std::size_t kMaxSavedIdBytes = 64;
constexpr int kSlotCount = 2;

class ISlotStorage {
public:
    virtual ~ISlotStorage() = default;
    virtual bool Read(int slot, std::vector<std::uint8_t>& out) = 0;  // false: slot absent
    virtual bool Write(int slot, const std::vector<std::uint8_t>& data) = 0;
};

enum class LoadStatus { Loaded, Empty, Corrupt, NewerSchema };

// Two slots written alternately. A write never touches the slot holding the latest good record.
class RunStore {
public:
    explicit RunStore(ISlotStorage& storage) : storage_(storage) {}
    LoadStatus Load(RunState& out);
    bool Save(const RunState& state);

private:
    ISlotStorage& storage_;
};

// Returns an empty vector if the state cannot be represented in the save format.
std::vector<std::uint8_t> EncodeRecord(const RunState& state, std::uint64_t sequence);

}  // namespace mall8
