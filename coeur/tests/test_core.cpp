// Engine-free tests of the MALL8 core. A fake floor stands in for Unreal.
#include <cstdio>
#include <filesystem>
#include <map>
#include <set>
#include <string>
#include <vector>

#include "catalogue_gen.h"
#include "mall8/director.h"
#include "mall8/file_storage.h"
#include "mall8/floor.h"
#include "mall8/gate.h"

using namespace mall8;

namespace {

int gFailures = 0;
long long gAssertions = 0;

#define EXPECT(condition)                                              \
    do {                                                               \
        ++gAssertions;                                                 \
        if (!(condition)) {                                            \
            if (++gFailures <= 20) {                                   \
                std::printf("ECHEC ligne %d : %s\n", __LINE__, #condition); \
            }                                                          \
        }                                                              \
    } while (false)

class MemoryStorage : public ISlotStorage {
public:
    std::map<int, std::vector<std::uint8_t>> slots;
    long cutAfter = -1;  // >= 0: the next write stops after that many bytes, as in a power cut
    bool refuse = false;

    bool Read(int slot, std::vector<std::uint8_t>& out) override {
        const auto found = slots.find(slot);
        if (found == slots.end()) {
            return false;
        }
        out = found->second;
        return true;
    }

    bool Write(int slot, const std::vector<std::uint8_t>& data) override {
        if (refuse) {
            return false;
        }
        if (cutAfter >= 0) {
            const std::size_t kept = std::min(data.size(), static_cast<std::size_t>(cutAfter));
            slots[slot].assign(data.begin(), data.begin() + static_cast<std::ptrdiff_t>(kept));
            cutAfter = -1;
            return false;
        }
        slots[slot] = data;
        return true;
    }
};

// Mirrors the properties an anomaly may touch, so a leak between visits shows up.
class FakeStage : public IFloorStage {
public:
    std::set<std::string> missing;
    std::string lowerSign;
    std::string panel = "Service de nuit";
    std::string moved;
    int armed = 0;
    int temporaries = 0;
    bool failApply = false;
    bool failRestore = false;
    std::vector<std::string> calls;
    int level = kTopFloor;

    bool Resolve(const std::string& id) override {
        calls.push_back("resolve");
        return missing.count(id) == 0;
    }
    void ApplyNormal(int floor) override {
        calls.push_back("normal");
        level = floor;
        lowerSign = LowerLandingLabel(floor, "");
    }
    bool ApplyAnomaly(const std::string& id, int floor) override {
        calls.push_back("anomaly");
        moved = id;
        lowerSign = LowerLandingLabel(floor, id);
        panel = id == "A05" ? "0 personne" : panel;
        ++temporaries;
        if (failApply) return false;
        return true;
    }
    void ArmEvents(std::uint64_t) override {
        calls.push_back("arm");
        ++armed;
    }
    void StopEvents() override {
        calls.push_back("stop");
        armed = 0;
    }
    bool RestoreProperties() override {
        calls.push_back("restore");
        moved.clear();
        panel = "Service de nuit";
        lowerSign = LowerLandingLabel(level, "");
        return !failRestore;
    }
    void DestroyTemporaries() override {
        calls.push_back("destroy");
        temporaries = 0;
    }
    bool IsWitness() const {
        return moved.empty() && panel == "Service de nuit" && temporaries == 0 &&
               lowerSign == LowerLandingLabel(level, "");
    }
};

Route Right(const std::string& presented) { return presented.empty() ? Route::Descent : Route::Return; }
Route Wrong(const std::string& presented) { return presented.empty() ? Route::Return : Route::Descent; }

bool SameState(const RunState& a, const RunState& b) {
    const auto encoded = EncodeRecord(a, 0);
    return !encoded.empty() && encoded == EncodeRecord(b, 0);
}

struct Game {
    MemoryStorage storage;
    RunStore store{storage};
    RunDirector director{kDemoCatalog, store};
    FakeStage stage;
    VisitSequencer sequencer{director, stage};

    explicit Game(std::uint64_t seed) {
        EXPECT(director.NewRun(seed));
        EXPECT(sequencer.Present());
        EXPECT(director.State().phase == Phase::Tutorial);
        EXPECT(director.AnomalyToPresent().empty());
        EXPECT(director.EndTutorial(director.State().visit.id));
        EXPECT(sequencer.Present());
    }

    Verdict Play(bool correct) {
        const std::string shown = director.AnomalyToPresent();
        const std::uint64_t id = director.State().visit.id;
        const Verdict v = sequencer.Commit(id, correct ? Right(shown) : Wrong(shown));
        EXPECT(v.accepted && v.saved && v.commitment.correct == correct);
        // A second overlap event for the same visit is refused.
        EXPECT(!sequencer.Commit(id, Route::Descent).accepted);
        EXPECT(!sequencer.Commit(id, Route::Return).accepted);
        sequencer.Teardown();
        EXPECT(director.State().phase == Phase::Completed || stage.IsWitness());
        EXPECT(sequencer.Present());
        return v;
    }
};

void TestSeeds() {
    for (std::uint64_t seed = 1; seed <= 1000; ++seed) {
        Game game(seed);
        // One mistake on every floor, 8 down to 1.
        for (int target = kTopFloor; target >= 1; --target) {
            while (game.director.State().visit.level > target) {
                game.Play(true);
            }
            const Verdict v = game.Play(false);
            EXPECT(v.commitment.level == target && v.commitment.destination == kTopFloor);
            EXPECT(game.director.State().phase == Phase::Evaluated);  // not back to the tutorial
        }
        // Eight good decisions in a row reach the ground floor, then the street.
        for (int step = 0; step < 8; ++step) {
            EXPECT(game.director.State().visit.level == kTopFloor - step);
            game.Play(true);
        }
        EXPECT(game.director.State().phase == Phase::GroundFloor);
        EXPECT(game.director.State().visit.level == kStreetFloor);
        const std::uint64_t id = game.director.State().visit.id;
        EXPECT(!game.sequencer.Commit(id, Route::Descent).accepted);
        EXPECT(game.director.ReachStreet(id));
        EXPECT(!game.director.ReachStreet(id));
        EXPECT(game.director.State().phase == Phase::Completed);
    }
}

void TestDraw() {
    long long total = 0;
    long long totalAnomalous = 0;
    int longestRuns[2] = {0, 0};
    bool unbalancedEight = false;
    for (std::uint64_t seed = 1; seed <= 1000; ++seed) {
        DrawState a = SeedDraw(seed);
        DrawState b = SeedDraw(seed);
        int run = 0;
        bool previous = false;
        int inEight = 0;
        std::set<std::string> window;
        int anomalies = 0;
        for (int i = 0; i < 96; ++i) {
            const std::string id = DrawNext(a, kDemoCatalog);
            EXPECT(id == DrawNext(b, kDemoCatalog));
            const bool anomalous = !id.empty();
            run = (i > 0 && anomalous == previous) ? run + 1 : 1;
            previous = anomalous;
            EXPECT(run <= kMaxRun);
            longestRuns[anomalous ? 1 : 0] += run == kMaxRun ? 1 : 0;
            ++total;
            totalAnomalous += anomalous ? 1 : 0;
            inEight += anomalous ? 1 : 0;
            if (i % 8 == 7) {
                unbalancedEight = unbalancedEight || inEight != 4;
                inEight = 0;
            }
            if (anomalous) {
                EXPECT(window.insert(id).second);  // no repeat before the bag is empty
                if (++anomalies % 6 == 0) {
                    EXPECT(window.size() == 6);
                    window.clear();
                }
            }
        }
    }
    // Both kinds reach three in a row, the long-run share stays even, and no packet is forced.
    EXPECT(longestRuns[0] > 0 && longestRuns[1] > 0);
    EXPECT(totalAnomalous * 100 > total * 49 && totalAnomalous * 100 < total * 51);
    EXPECT(unbalancedEight);
    // A catalogue that grows or shrinks never blocks a saved bag.
    DrawState state = SeedDraw(7);
    for (int i = 0; i < 5; ++i) {
        DrawNext(state, kDemoCatalog);
    }
    const Catalog small = {{"A02", 1}};
    for (int i = 0; i < 64; ++i) {
        const std::string id = DrawNext(state, small);
        EXPECT(id.empty() || id == "A02");
    }
}

void TestReload() {
    for (std::uint64_t seed = 1; seed <= 200; ++seed) {
        Game reference(seed);
        Game reloaded(seed);
        for (int i = 0; i < 20; ++i) {
            const bool correct = (seed + static_cast<std::uint64_t>(i)) % 5 != 0;
            if (reference.director.State().phase != Phase::Evaluated) {
                break;
            }
            reference.Play(correct);
            reloaded.Play(correct);
            // Quit and come back: same entry, same anomaly, same future.
            RunDirector fresh(kDemoCatalog, reloaded.store);
            EXPECT(fresh.Resume() == LoadStatus::Loaded);
            EXPECT(SameState(fresh.State(), reference.director.State()));
            EXPECT(reloaded.director.Resume() == LoadStatus::Loaded);
            EXPECT(!reloaded.director.Commit(reloaded.director.State().visit.id, Route::Descent).accepted);
            EXPECT(reloaded.director.State().phase == Phase::Completed || reloaded.sequencer.Present());
        }
    }
}

void TestInterruptedWrite() {
    Game game(42);
    game.Play(true);
    game.Play(true);
    const RunState before = game.director.State();
    const auto slots = game.storage.slots;
    const std::size_t length = EncodeRecord(before, 1).size() + 8;
    for (std::size_t cut = 0; cut < length; ++cut) {
        game.storage.slots = slots;
        EXPECT(game.director.Resume() == LoadStatus::Loaded);
        EXPECT(game.sequencer.Present());
        const std::string shown = game.director.AnomalyToPresent();
        game.storage.cutAfter = static_cast<long>(cut);
        const Verdict v = game.sequencer.Commit(game.director.State().visit.id, Right(shown));
        EXPECT(v.accepted && !v.saved && !game.director.SaveIsCurrent());
        RunDirector fresh(kDemoCatalog, game.store);
        EXPECT(fresh.Resume() == LoadStatus::Loaded);
        // Either nothing of the decision, or all of it (a cut past the last byte).
        const bool whole = cut >= EncodeRecord(game.director.State(), 3).size();
        EXPECT(SameState(fresh.State(), whole ? game.director.State() : before));
        EXPECT(game.director.RetrySave());
        EXPECT(fresh.Resume() == LoadStatus::Loaded && SameState(fresh.State(), game.director.State()));
    }
    // A flipped bit anywhere in either slot still leaves one good record to reopen.
    game.storage.slots = slots;
    RunDirector latest(kDemoCatalog, game.store);
    EXPECT(latest.Resume() == LoadStatus::Loaded && SameState(latest.State(), before));
    int fellBack = 0;
    for (int slot = 0; slot < kSlotCount; ++slot) {
        for (std::size_t byte = 0; byte < slots.at(slot).size(); ++byte) {
            game.storage.slots = slots;
            game.storage.slots[slot][byte] ^= 0x10;
            RunDirector fresh(kDemoCatalog, game.store);
            EXPECT(fresh.Resume() == LoadStatus::Loaded);
            fellBack += SameState(fresh.State(), before) ? 0 : 1;
        }
    }
    EXPECT(fellBack > 0);  // damage to the newest slot reopens the previous record
    // A write that fails outright keeps the verdict in memory until a retry succeeds.
    game.storage.slots = slots;
    EXPECT(game.director.Resume() == LoadStatus::Loaded && game.sequencer.Present());
    game.storage.refuse = true;
    const Verdict refused =
        game.sequencer.Commit(game.director.State().visit.id, Right(game.director.AnomalyToPresent()));
    EXPECT(refused.accepted && !refused.saved && !game.director.RetrySave());
    game.storage.refuse = false;
    EXPECT(game.director.RetrySave() && game.director.SaveIsCurrent());
    game.storage.slots.clear();
    RunDirector none(kDemoCatalog, game.store);
    EXPECT(none.Resume() == LoadStatus::Empty);
    game.storage.slots[0] = {1, 2, 3};
    EXPECT(none.Resume() == LoadStatus::Corrupt);
}

void TestFiles(const std::filesystem::path& directory) {
    std::filesystem::remove(directory / "run.a");
    std::filesystem::remove(directory / "run.b");
    FileSlotStorage storage(directory);
    RunStore store(storage);
    RunDirector director(kDemoCatalog, store);
    EXPECT(director.Resume() == LoadStatus::Empty);
    EXPECT(director.NewRun(99));
    EXPECT(director.ConfirmPresented(1, ""));
    EXPECT(director.EndTutorial(1));
    RunDirector second(kDemoCatalog, store);
    EXPECT(second.Resume() == LoadStatus::Loaded && SameState(second.State(), director.State()));
    // Truncate the newest file: the game reopens on the record before it.
    std::filesystem::resize_file(storage.SlotPath(1), 11);
    EXPECT(second.Resume() == LoadStatus::Loaded && second.State().phase == Phase::Tutorial);
}

void TestSaveSchemas() {
    // Authentic V1 run.a: seed 98, finish the tutorial, then DevForce(4, "A01").
    const std::vector<std::uint8_t> v1 = {
        0x4D, 0x38, 0x53, 0x56, 0x01, 0x00, 0x00, 0x00, 0x03, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x38, 0x00, 0x00, 0x00, 0x62, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x01, 0x03, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x04, 0x03, 0x41, 0x30, 0x31, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x08, 0x00, 0x00, 0x00, 0x08, 0x77, 0x7C, 0x4A, 0x7F, 0xB9, 0x79, 0x37, 0x9E,
        0x01, 0x01, 0x01, 0x00, 0x00, 0x00, 0x01, 0x00, 0x03, 0x41, 0x30, 0x31, 0xF3, 0x6E, 0xE6, 0xA5,
    };
    MemoryStorage storage;
    storage.slots[0] = v1;
    RunStore store(storage);
    RunDirector director(kDemoCatalog, store);
    EXPECT(director.Resume() == LoadStatus::Loaded);
    EXPECT(director.State().seed == 98 && director.State().phase == Phase::Evaluated);
    EXPECT(director.State().visit.id == 3 && director.State().visit.level == 4);
    EXPECT(director.AnomalyToPresent() == "A01" && !director.State().visit.forced);
    EXPECT(storage.slots.size() == 1 && storage.slots.at(0) == v1);

    EXPECT(director.ConfirmPresented(3, "A01"));
    const auto verdict = director.Commit(3, Route::Return);
    EXPECT(verdict.accepted && verdict.saved && verdict.commitment.correct && verdict.commitment.destination == 3);
    EXPECT(director.Journal().size() == 1 && !director.Journal().front().forced);
    EXPECT(storage.slots.at(0) == v1);
    const auto v2 = storage.slots.at(1);
    EXPECT(v2.size() > 5 && v2[4] == 2);
    EXPECT(v2 == EncodeRecord(director.State(), 4));
    RunState loaded;
    EXPECT(store.Load(loaded) == LoadStatus::Loaded && SameState(loaded, director.State()));
    EXPECT(loaded.visit.id == 4 && loaded.visit.level == 3 && !loaded.visit.forced);

    // A valid envelope from an unknown schema blocks both reads and writes, even in the older slot.
    auto future = v1;
    future[4] = 3;
    future[76] = 0x9A;
    future[77] = 0xCF;
    future[78] = 0x81;
    future[79] = 0x22;
    storage.slots[0] = future;
    EXPECT(store.Load(loaded) == LoadStatus::NewerSchema);
    EXPECT(!store.Save(director.State()));
    EXPECT(storage.slots.at(0) == future && storage.slots.at(1) == v2);
}

void TestForcedVisits() {
    auto cases = kDemoCatalog;
    cases.push_back({""});
    for (const auto& entry : cases) {
        Game game(98);
        const auto before = game.director.State().draw;
        EXPECT(game.director.DevForce(8, entry.id) && game.director.SaveIsCurrent());
        const auto& forced = game.director.State();
        EXPECT(forced.visit.forced && forced.visit.drawn == entry.id);
        EXPECT(forced.draw.rng == before.rng && forced.draw.bag == before.bag && forced.draw.bagPos == before.bagPos);
        EXPECT(forced.draw.lastAnomalous == before.lastAnomalous && forced.draw.runLength == before.runLength);

        RunDirector resumed(kDemoCatalog, game.store);
        EXPECT(resumed.Resume() == LoadStatus::Loaded && SameState(resumed.State(), forced));
        EXPECT(resumed.ConfirmPresented(forced.visit.id, entry.id));
        const auto verdict = resumed.Commit(forced.visit.id, Right(entry.id));
        EXPECT(verdict.accepted && verdict.saved && verdict.commitment.correct);
        EXPECT(resumed.Journal().size() == 1 && resumed.Journal().front().forced);
        EXPECT(resumed.JournalCsv().find(",0,1,") != std::string::npos);
        EXPECT(!resumed.State().visit.forced);
        EXPECT(resumed.Resume() == LoadStatus::Loaded && !resumed.State().visit.forced);
        const auto nextId = resumed.State().visit.id;
        const auto next = resumed.AnomalyToPresent();
        EXPECT(resumed.ConfirmPresented(nextId, next));
        EXPECT(resumed.Commit(nextId, Right(next)).accepted);
        EXPECT(resumed.Journal().size() == 1 && !resumed.Journal().front().forced);
    }
}

void TestForceRefusalAndRetry() {
    Game game(98);
    const RunState before = game.director.State();
    const auto slots = game.storage.slots;
    const auto atLimit = std::string(64, 'A');
    const auto tooLong = std::string(65, 'A');
    EXPECT(!game.director.DevForce(8, "A99"));
    EXPECT(!game.director.DevForce(8, tooLong));
    EXPECT(game.storage.slots == slots && SameState(game.director.State(), before) && game.director.SaveIsCurrent());

    game.storage.refuse = true;
    EXPECT(!game.director.DevForce(8, "A01"));
    EXPECT(game.director.State().visit.forced && game.director.State().visit.drawn == "A01");
    EXPECT(!game.director.SaveIsCurrent() && !game.director.RetrySave());
    RunState lastGood;
    EXPECT(game.store.Load(lastGood) == LoadStatus::Loaded && SameState(lastGood, before));
    EXPECT(game.storage.slots == slots);
    game.storage.refuse = false;
    EXPECT(game.director.RetrySave() && game.director.SaveIsCurrent());
    RunDirector resumed(kDemoCatalog, game.store);
    EXPECT(resumed.Resume() == LoadStatus::Loaded && SameState(resumed.State(), game.director.State()));
    EXPECT(resumed.State().visit.forced && resumed.State().visit.drawn == "A01");

    RunDirector boundaries({{atLimit}, {tooLong}}, game.store);
    EXPECT(boundaries.Resume() == LoadStatus::Loaded);
    EXPECT(boundaries.DevForce(8, atLimit));
    EXPECT(boundaries.Resume() == LoadStatus::Loaded && boundaries.AnomalyToPresent() == atLimit);
    const RunState atLimitState = boundaries.State();
    const auto atLimitSlots = game.storage.slots;
    EXPECT(!boundaries.DevForce(8, tooLong));  // Even when the identifier is in the caller's catalogue.
    EXPECT(SameState(boundaries.State(), atLimitState) && game.storage.slots == atLimitSlots);
}

void TestUnrepresentableStates() {
    Game game(98);
    const auto slots = game.storage.slots;
    const auto tooLong = std::string(65, 'A');
    const auto reject = [&game, &slots](const RunState& invalid) {
        EXPECT(!game.store.Save(invalid));
        EXPECT(game.storage.slots == slots);
    };
    RunState invalid = game.director.State();
    invalid.visit.drawn = tooLong;
    reject(invalid);
    invalid = game.director.State();
    invalid.last.presented = tooLong;
    reject(invalid);
    invalid = game.director.State();
    invalid.draw.bag = {tooLong};
    invalid.draw.bagPos = 0;
    reject(invalid);
    invalid = game.director.State();
    invalid.visit.level = 264;  // Would be silently narrowed to level 8.
    reject(invalid);
    invalid = game.director.State();
    invalid.last.route = static_cast<Route>(3);
    reject(invalid);
    RunState loaded;
    EXPECT(game.store.Load(loaded) == LoadStatus::Loaded && SameState(loaded, game.director.State()));
}

void TestAnomaliesAndFallback() {
    for (const AnomalyRef& entry : kDemoCatalog) {
        for (int level : {8, 4, 1}) {
            Game game(5);
            EXPECT(game.director.DevForce(level, entry.id));
            EXPECT(game.sequencer.Present());
            EXPECT(game.stage.moved == entry.id);
            game.stage.calls.clear();
            EXPECT(game.sequencer.Commit(game.director.State().visit.id, Route::Return).commitment.correct);
            EXPECT(game.stage.calls.empty());  // nothing changes while the player may still see it
            EXPECT(game.director.DevForce(level, ""));
            EXPECT(game.sequencer.Present());
            const std::vector<std::string> expected = {"stop", "restore", "destroy", "normal", "arm"};
            EXPECT(game.stage.calls == expected);
            EXPECT(game.stage.IsWitness() && game.stage.armed == 1);

            // Missing resource: shown as normal, judged as normal, still so after a reload.
            game.stage.missing.insert(entry.id);
            EXPECT(game.director.DevForce(level, entry.id));
            EXPECT(game.sequencer.Present());
            EXPECT(game.director.State().visit.presentationFallback && game.stage.IsWitness());
            EXPECT(game.director.Resume() == LoadStatus::Loaded);
            game.stage.missing.clear();
            EXPECT(game.sequencer.Present() && game.stage.IsWitness());
            const Verdict v = game.sequencer.Commit(game.director.State().visit.id, Route::Descent);
            EXPECT(v.commitment.correct && v.commitment.presented.empty());
            EXPECT(game.director.Journal().back().fallback && game.director.Journal().back().forced);
        }
    }
    {
        Game game(11);
        EXPECT(game.director.DevForce(8, "A02"));
        game.stage.calls.clear();
        game.stage.failApply = true;
        EXPECT(game.sequencer.Present());
        EXPECT(game.director.State().visit.presentationFallback);
        EXPECT(game.director.AnomalyToPresent().empty());
        EXPECT(game.stage.IsWitness());
        const std::vector<std::string> expected = {
            "stop", "restore", "destroy", "resolve", "normal", "anomaly", "stop", "restore", "destroy", "normal", "arm"};
        EXPECT(game.stage.calls == expected);
        EXPECT(game.sequencer.Commit(game.director.State().visit.id, Route::Descent).commitment.correct);
    }
    {
        Game game(12);
        game.sequencer.Teardown();
        EXPECT(game.director.DevForce(8, "A02"));
        game.stage.failApply = true;
        game.stage.failRestore = true;
        game.stage.calls.clear();
        EXPECT(!game.sequencer.Present());
        EXPECT(game.director.State().phase == Phase::Evaluated);
        EXPECT(game.director.AnomalyToPresent() == "A02");
        EXPECT(game.director.Commit(game.director.State().visit.id, Route::Return).reason == Reject::NotPresented);
        EXPECT(game.sequencer.Commit(game.director.State().visit.id, Route::Return).reason == Reject::NotPresented);
        game.stage.failApply = false;
        game.stage.failRestore = false;
        EXPECT(game.sequencer.Present());
        EXPECT(game.director.AnomalyToPresent() == "A02");
    }
    {
        Game game(13);
        const std::uint64_t id = game.director.State().visit.id;
        const std::string shown = game.director.AnomalyToPresent();
        game.stage.failRestore = true;
        EXPECT(!game.sequencer.Present());  // the old presentation is withdrawn before teardown fails
        EXPECT(game.director.Commit(id, Right(shown)).reason == Reject::NotPresented);
        EXPECT(game.sequencer.Commit(id, Right(shown)).reason == Reject::NotPresented);
        game.stage.failRestore = false;
        EXPECT(game.sequencer.Present());  // the same visit can be presented after restoration recovers
        EXPECT(game.sequencer.Commit(id, Right(game.director.AnomalyToPresent())).accepted);
    }
    {
        Game game(14);
        const std::uint64_t id = game.director.State().visit.id;
        EXPECT(game.director.InvalidatePresentation(id));
        EXPECT(game.director.Commit(id, Route::Descent).reason == Reject::NotPresented);
    }
    Game game(3);
    const std::uint64_t id = game.director.State().visit.id;
    EXPECT(!game.director.ConfirmPresented(id, "A99"));
    EXPECT(game.director.Commit(id, Route::None).reason == Reject::BadRoute);
    EXPECT(game.director.Commit(id + 1, Route::Descent).reason == Reject::WrongVisit);
    EXPECT(game.director.JournalCsv().rfind("visite,etage", 0) == 0);
}

void TestSignsAndTimelines() {
    EXPECT(PillarLabel(8) == "8" && PillarLabel(0) == "RDC");
    EXPECT(LowerLandingLabel(8, "") == "7" && LowerLandingLabel(8, "A01") == "8");
    EXPECT(LowerLandingLabel(1, "") == "RDC" && LowerLandingLabel(1, "A01") == "1");
    EXPECT(LowerLandingLabel(4, "A02") == "3");
    EXPECT(CurtainLowered(-1) == 0 && CurtainLowered(0) == 0);
    EXPECT(CurtainLowered(10) > 0.4999 && CurtainLowered(10) < 0.5001);
    EXPECT(CurtainLowered(0.45) == CurtainLowered(0.55));  // pause between impulses
    EXPECT(TicketUnrolled(10) == 1 && TicketUnrolled(-1) == 0);
    EXPECT(TicketMotorRunning(1) && !TicketMotorRunning(10) && !TicketMotorRunning(-1));
}

void TestGates() {
    // Service doorway at X = 0, "return" points into the passage (+X).
    const GatePlane door{{0, 0, 100}, {1, 0, 0}, {0, 1, 0}, 100, 120};
    DecisionGate gate(door, 150);
    auto at = [](double x, double y = 0) { return Vec3{x, y, 100}; };
    gate.BeginVisit();
    EXPECT(!gate.Update(at(200)));  // spawn inside the passage
    EXPECT(!gate.Update(at(-20)));  // walking out
    EXPECT(!gate.Update(at(40)));   // stepping straight back in: not armed yet
    EXPECT(!gate.Update(at(-20)));
    EXPECT(!gate.Update(at(-400)));
    EXPECT(gate.Armed());
    EXPECT(!gate.Update(at(0)));    // resting on the plane
    EXPECT(gate.Update(at(1)));     // the return
    EXPECT(!gate.Update(at(-5)));
    EXPECT(!gate.Update(at(5)));    // collision bounce
    EXPECT(!gate.Update(at(-400)));
    EXPECT(!gate.Update(at(400)));  // same visit: never twice
    gate.BeginVisit();
    EXPECT(!gate.Update(at(-400)));
    EXPECT(gate.Update(at(900)));   // a long frame still crosses
    gate.BeginVisit();
    EXPECT(!gate.Update(at(-400, 500)));
    EXPECT(!gate.Update(at(400, 500)));  // beside the doorway
    gate.BeginVisit();
    EXPECT(!gate.Update(at(-400)));
    gate.Teleported();
    EXPECT(!gate.Update(at(400)));  // a transfer is not a walk
    gate.BeginVisit();
    EXPECT(!gate.Update(at(-400)));
    EXPECT(!gate.Update(at(-1)));
    EXPECT(!gate.Update(at(-300)));  // about turn before the threshold stays free

    PassageTrigger joint(door);
    joint.BeginVisit();
    EXPECT(!joint.Update(at(100)));
    EXPECT(joint.Update(at(-100)));  // crossed backwards: still starts
    EXPECT(!joint.Update(at(100)));
    joint.BeginVisit();
    EXPECT(!joint.Update(at(-100)));
    EXPECT(joint.Update(at(100)));
}

}  // namespace

int main(int argc, char** argv) {
    TestSeeds();
    TestDraw();
    TestReload();
    TestInterruptedWrite();
    TestFiles(argc > 1 ? std::filesystem::path(argv[1]) : std::filesystem::path("save-test"));
    TestSaveSchemas();
    TestForcedVisits();
    TestForceRefusalAndRetry();
    TestUnrepresentableStates();
    TestAnomaliesAndFallback();
    TestSignsAndTimelines();
    TestGates();
    std::printf("%lld assertions, %d echec(s)\n", gAssertions, gFailures);
    return gFailures == 0 ? 0 : 1;
}
