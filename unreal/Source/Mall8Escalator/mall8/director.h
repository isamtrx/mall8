#pragma once

#include <cstdint>
#include <string>
#include <vector>

#include "mall8/draw.h"
#include "mall8/save.h"

namespace mall8 {

enum class Reject { None, NoRun, WrongPhase, WrongVisit, NotPresented, BadRoute };

struct Verdict {
    bool accepted = false;
    Reject reason = Reject::None;
    Commitment commitment;
    bool saved = false;
};

struct JournalEntry {
    Commitment commitment;
    std::string drawn;
    bool fallback = false;
    bool forced = false;
    double seconds = 0;
};

// The only owner of level, phase, draw and verdict.
class RunDirector {
public:
    RunDirector(Catalog catalog, RunStore& store);

    bool NewRun(std::uint64_t seed);  // returns whether the first record was written
    LoadStatus Resume();              // back to the entry of the recorded visit

    bool HasRun() const { return hasRun_; }
    const RunState& State() const { return state_; }
    std::string AnomalyToPresent() const;  // empty: normal

    // The stage reports what is really on screen. The verdict is judged on that.
    bool ConfirmPresented(std::uint64_t visitId, const std::string& presented);
    bool InvalidatePresentation(std::uint64_t visitId);
    bool EndTutorial(std::uint64_t visitId);  // "Fin du repérage"
    Verdict Commit(std::uint64_t visitId, Route route, double visitSeconds = 0);
    bool ReachStreet(std::uint64_t visitId);

    bool SaveIsCurrent() const { return saveIsCurrent_; }
    bool RetrySave();

    const std::vector<JournalEntry>& Journal() const { return journal_; }
    std::string JournalCsv() const;

#if defined(MALL8_DEV)
    // Overrides the active visit without consuming the draw. Returns true if saved.
    // Invalid input changes nothing. An I/O failure leaves the valid override in memory for RetrySave().
    bool DevForce(int level, const std::string& anomalyId);
#endif

private:
    Reject Gate(std::uint64_t visitId, Phase phase) const;
    void OpenVisit(int level, const std::string& drawn);
    bool Persist();

    Catalog catalog_;
    RunStore& store_;
    RunState state_;
    std::string presented_;
    bool isPresented_ = false;
    bool hasRun_ = false;
    bool saveIsCurrent_ = false;
    std::vector<JournalEntry> journal_;
};

}  // namespace mall8
