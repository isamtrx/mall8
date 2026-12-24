#pragma once

#include <cstdint>
#include <string>
#include <vector>

namespace mall8 {

struct AnomalyRef {
    std::string id;
    int version = 1;
};

using Catalog = std::vector<AnomalyRef>;

// At most this many normal, or anomalous, visits in a row.
constexpr int kMaxRun = 3;

// Everything needed to continue a draw. It is saved whole, so a reload never redraws.
struct DrawState {
    std::uint64_t rng = 0;
    std::uint8_t lastAnomalous = 0;
    std::uint8_t runLength = 0;    // 0: no visit drawn yet
    std::vector<std::string> bag;  // anomaly IDs, drawn without replacement
    std::uint32_t bagPos = 0;
};

DrawState SeedDraw(std::uint64_t seed);

// Returns the anomaly ID of the next evaluated visit, or an empty string for a normal visit.
// Each visit is an even draw; after kMaxRun identical visits the other kind is forced.
// There is deliberately no balanced packet: counting visits must not reveal the answer.
std::string DrawNext(DrawState& state, const Catalog& catalog);

}  // namespace mall8
