// Prints the first eight evaluated draws of each seed, for comparison with game logs.
#include <cstdint>
#include <cstdio>
#include <cstdlib>

#include "catalogue_gen.h"
#include "mall8/draw.h"

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const std::uint64_t last = std::strtoull(argv[2], nullptr, 10);
    for (std::uint64_t seed = std::strtoull(argv[1], nullptr, 10); seed <= last; ++seed) {
        mall8::DrawState draw = mall8::SeedDraw(seed);
        std::printf("%llu", static_cast<unsigned long long>(seed));
        for (int visit = 0; visit < 8; ++visit) {
            const std::string id = mall8::DrawNext(draw, kDemoCatalog);
            std::printf(" %s", id.empty() ? "Normal" : id.c_str());
        }
        std::printf("\n");
    }
    return 0;
}
