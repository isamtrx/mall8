#include "mall8/draw.h"

#include <algorithm>
#include <utility>

namespace mall8 {
namespace {

// SplitMix64. Written out so a seed gives the same run on every compiler.
std::uint64_t NextRandom(std::uint64_t& state) {
    state += 0x9E3779B97F4A7C15ull;
    std::uint64_t z = state;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ull;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBull;
    return z ^ (z >> 31);
}

std::uint64_t Below(std::uint64_t& state, std::uint64_t bound) {
    const std::uint64_t threshold = (0ull - bound) % bound;
    for (;;) {
        const std::uint64_t r = NextRandom(state);
        if (r >= threshold) {
            return r % bound;
        }
    }
}

void RefillBag(DrawState& state, const Catalog& catalog) {
    state.bag.clear();
    for (const AnomalyRef& entry : catalog) {
        state.bag.push_back(entry.id);
    }
    for (std::size_t i = state.bag.size(); i > 1; --i) {
        std::swap(state.bag[i - 1], state.bag[static_cast<std::size_t>(Below(state.rng, i))]);
    }
    state.bagPos = 0;
}

bool InCatalog(const Catalog& catalog, const std::string& id) {
    return std::any_of(catalog.begin(), catalog.end(),
                       [&id](const AnomalyRef& entry) { return entry.id == id; });
}

}  // namespace

DrawState SeedDraw(std::uint64_t seed) {
    DrawState state;
    state.rng = seed;
    return state;
}

std::string DrawNext(DrawState& state, const Catalog& catalog) {
    if (catalog.empty()) {
        return std::string();
    }
    const bool forced = state.runLength >= kMaxRun;
    const bool anomalous = forced ? state.lastAnomalous == 0 : Below(state.rng, 2) == 1;
    const bool sameAsLast = state.runLength > 0 && anomalous == (state.lastAnomalous != 0);
    state.runLength = static_cast<std::uint8_t>(sameAsLast ? state.runLength + 1 : 1);
    state.lastAnomalous = anomalous ? 1 : 0;
    if (!anomalous) {
        return std::string();
    }
    // A saved bag may still hold an ID that left the catalogue since: skip it.
    for (;;) {
        if (state.bagPos >= state.bag.size()) {
            RefillBag(state, catalog);
        }
        const std::string& id = state.bag[state.bagPos++];
        if (InCatalog(catalog, id)) {
            return id;
        }
    }
}

}  // namespace mall8
