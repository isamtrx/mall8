#include "mall8/director.h"

#include <algorithm>
#include <utility>

namespace mall8 {

RunDirector::RunDirector(Catalog catalog, RunStore& store) : catalog_(std::move(catalog)), store_(store) {}

bool RunDirector::NewRun(std::uint64_t seed) {
    state_ = RunState();
    state_.seed = seed;
    state_.draw = SeedDraw(seed);
    state_.phase = Phase::Tutorial;
    state_.visit.id = 1;  // witness visit: announced, always normal, never drawn
    hasRun_ = true;
    isPresented_ = false;
    journal_.clear();
    return Persist();
}

LoadStatus RunDirector::Resume() {
    RunState loaded;
    const LoadStatus status = store_.Load(loaded);
    if (status == LoadStatus::Loaded) {
        state_ = loaded;
        hasRun_ = true;
        isPresented_ = false;
        saveIsCurrent_ = true;
        journal_.clear();
    }
    return status;
}

std::string RunDirector::AnomalyToPresent() const {
    return state_.visit.presentationFallback ? std::string() : state_.visit.drawn;
}

Reject RunDirector::Gate(std::uint64_t visitId, Phase phase) const {
    if (!hasRun_) {
        return Reject::NoRun;
    }
    if (visitId != state_.visit.id) {
        return Reject::WrongVisit;
    }
    if (state_.phase != phase) {
        return Reject::WrongPhase;
    }
    return isPresented_ ? Reject::None : Reject::NotPresented;
}

bool RunDirector::ConfirmPresented(std::uint64_t visitId, const std::string& presented) {
    if (!hasRun_ || visitId != state_.visit.id || state_.phase == Phase::Completed) {
        return false;
    }
    const std::string wanted = AnomalyToPresent();
    if (presented != wanted && !presented.empty()) {
        return false;  // a stage may fail back to normal, never substitute another anomaly
    }
    presented_ = presented;
    isPresented_ = true;
    if (presented.empty() && !wanted.empty()) {
        state_.visit.presentationFallback = true;
        Persist();
    }
    return true;
}

bool RunDirector::InvalidatePresentation(std::uint64_t visitId) {
    if (!hasRun_ || visitId != state_.visit.id || state_.phase == Phase::Completed) {
        return false;
    }
    isPresented_ = false;
    presented_.clear();
    return true;
}

void RunDirector::OpenVisit(int level, const std::string& drawn) {
    Visit next;
    next.id = state_.visit.id + 1;
    next.level = level;
    next.drawn = drawn;
    state_.visit = next;
    isPresented_ = false;
}

bool RunDirector::EndTutorial(std::uint64_t visitId) {
    if (Gate(visitId, Phase::Tutorial) != Reject::None) {
        return false;
    }
    state_.phase = Phase::Evaluated;
    OpenVisit(kTopFloor, DrawNext(state_.draw, catalog_));
    Persist();
    return true;
}

Verdict RunDirector::Commit(std::uint64_t visitId, Route route, double visitSeconds) {
    Verdict verdict;
    verdict.reason = Gate(visitId, Phase::Evaluated);
    if (verdict.reason == Reject::None && route == Route::None) {
        verdict.reason = Reject::BadRoute;
    }
    if (verdict.reason != Reject::None) {
        return verdict;
    }

    Commitment c;
    c.visitId = visitId;
    c.level = state_.visit.level;
    c.presented = presented_;
    c.route = route;
    c.correct = !presented_.empty() == (route == Route::Return);
    c.destination = c.correct ? c.level - 1 : kTopFloor;

    journal_.push_back({c, state_.visit.drawn, state_.visit.presentationFallback, state_.visit.forced, visitSeconds});
    state_.last = c;
    if (c.destination == kStreetFloor) {
        state_.phase = Phase::GroundFloor;
        OpenVisit(kStreetFloor, std::string());
    } else {
        OpenVisit(c.destination, DrawNext(state_.draw, catalog_));
    }

    verdict.accepted = true;
    verdict.commitment = c;
    verdict.saved = Persist();
    return verdict;
}

bool RunDirector::ReachStreet(std::uint64_t visitId) {
    if (Gate(visitId, Phase::GroundFloor) != Reject::None) {
        return false;
    }
    state_.phase = Phase::Completed;
    isPresented_ = false;
    Persist();
    return true;
}

bool RunDirector::Persist() {
    saveIsCurrent_ = store_.Save(state_);
    return saveIsCurrent_;
}

bool RunDirector::RetrySave() {
    return hasRun_ && (saveIsCurrent_ || Persist());
}

std::string RunDirector::JournalCsv() const {
    std::string csv = "visite,etage,tirage,presente,repli,force,issue,correct,destination,secondes\n";
    for (const JournalEntry& e : journal_) {
        const Commitment& c = e.commitment;
        csv += std::to_string(c.visitId) + ',' + std::to_string(c.level) + ',' +
               (e.drawn.empty() ? "normal" : e.drawn) + ',' + (c.presented.empty() ? "normal" : c.presented) +
               ',' + (e.fallback ? "1" : "0") + ',' + (e.forced ? "1" : "0") + ',' +
               (c.route == Route::Return ? "RETOUR" : "DESCENTE") + ',' + (c.correct ? "1" : "0") + ',' +
               std::to_string(c.destination) + ',' + std::to_string(e.seconds) + '\n';
    }
    return csv;
}

#if defined(MALL8_DEV)
bool RunDirector::DevForce(int level, const std::string& anomalyId) {
    if (!hasRun_ || level < 1 || level > kTopFloor || anomalyId.size() > kMaxSavedIdBytes) {
        return false;
    }
    if (!anomalyId.empty() && std::none_of(catalog_.begin(), catalog_.end(), [&anomalyId](const AnomalyRef& entry) {
            return entry.id == anomalyId;
        })) {
        return false;
    }
    state_.phase = Phase::Evaluated;
    OpenVisit(level, anomalyId);
    state_.visit.forced = true;
    return Persist();
}
#endif

}  // namespace mall8
