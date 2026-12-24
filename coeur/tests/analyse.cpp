// How far can a player get without ever looking? Uses the real draw of the core.
#include <algorithm>
#include <cstdio>
#include <vector>

#include "catalogue_gen.h"
#include "mall8/draw.h"
#include "mall8/save.h"

using namespace mall8;

namespace {

// KnowsRule: answers the opposite after kMaxRun identical visits, otherwise guesses.
// Nothing more can be inferred, since every other visit is an even draw.
enum class Player { Coin, KnowsRule };

bool CoinFlip(std::uint64_t& s) {
    s ^= s << 13;
    s ^= s >> 7;
    s ^= s << 17;
    return (s & 1) != 0;
}

void Measure(const char* label, Player player) {
    constexpr int kRuns = 20000;
    long long visits = 0, right = 0, certain = 0, attempts = 0;
    std::vector<int> length;
    for (int run = 1; run <= kRuns; ++run) {
        DrawState draw = SeedDraw(static_cast<std::uint64_t>(run));
        std::uint64_t coin = 0x9E3779B97F4A7C15ull * static_cast<std::uint64_t>(run);
        bool last = false;
        int streak = 0;  // the verdicts reveal the past visits
        int level = kTopFloor;
        int played = 0;
        while (level > kStreetFloor && played < 20000) {
            const bool known = streak >= kMaxRun;
            bool guess = CoinFlip(coin);
            if (player == Player::KnowsRule && known) {
                guess = !last;
            }
            const bool truth = !DrawNext(draw, kDemoCatalog).empty();
            certain += known ? 1 : 0;
            right += guess == truth ? 1 : 0;
            ++visits;
            ++played;
            streak = (streak > 0 && truth == last) ? streak + 1 : 1;
            last = truth;
            if (guess == truth) {
                --level;
                attempts += level == kStreetFloor ? 1 : 0;
            } else {
                level = kTopFloor;
                ++attempts;
            }
        }
        length.push_back(played);
    }
    std::sort(length.begin(), length.end());
    std::printf("%-34s bonnes reponses %5.1f %% | sortie par tentative %6.2f %% | mediane %4d visites",
                label, 100.0 * static_cast<double>(right) / static_cast<double>(visits),
                100.0 * kRuns / static_cast<double>(attempts), length[length.size() / 2]);
    if (player == Player::KnowsRule) {
        std::printf(" | reponse certaine %4.1f %% des visites",
                    100.0 * static_cast<double>(certain) / static_cast<double>(visits));
    }
    std::printf("\n");
}

}  // namespace

int main() {
    std::printf("Joueur qui ne regarde jamais le decor, 20 000 parties, tirage du coeur.\n");
    std::printf("Reference sans memoire (pile ou face independant) : sortie par tentative 0,39 %%.\n");
    Measure("Au hasard", Player::Coin);
    Measure("Connait la serie maximale", Player::KnowsRule);
    return 0;
}
