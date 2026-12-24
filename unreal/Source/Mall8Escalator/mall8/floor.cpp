#include "mall8/floor.h"

#include <algorithm>

namespace mall8 {
namespace {

double Ramp(double value) { return std::min(1.0, std::max(0.0, value)); }

constexpr double kImpulsePeriod = 0.6;
constexpr double kImpulseMove = 0.3;
constexpr double kTicketSeconds = 4.0;

}  // namespace

std::string PillarLabel(int level) { return level <= kStreetFloor ? "RDC" : std::to_string(level); }

std::string LowerLandingLabel(int level, const std::string& anomalyId) {
    return PillarLabel(anomalyId == "A01" ? level : level - 1);
}

double CurtainLowered(double seconds) {
    if (seconds < 0) {
        return 0;
    }
    double covered = 0;
    for (int impulse = 0; impulse < 3; ++impulse) {
        covered += (0.5 / 3.0) * Ramp((seconds - impulse * kImpulsePeriod) / kImpulseMove);
    }
    return covered;
}

double TicketUnrolled(double seconds) { return Ramp(seconds / kTicketSeconds); }

bool TicketMotorRunning(double seconds) { return seconds >= 0 && seconds < kTicketSeconds; }

bool VisitSequencer::Present() {
    if (!director_.HasRun() || director_.State().phase == Phase::Completed) {
        return false;
    }
    director_.InvalidatePresentation(director_.State().visit.id);
    Teardown();
    if (dirty_) return false;
    const std::uint64_t visitId = director_.State().visit.id;
    const int level = director_.State().visit.level;
    std::string anomaly = director_.AnomalyToPresent();
    if (!anomaly.empty() && !stage_.Resolve(anomaly)) {
        anomaly.clear();  // delivered as a normal visit and judged as one
    }
    stage_.ApplyNormal(level);
    if (!anomaly.empty() && !stage_.ApplyAnomaly(anomaly, level)) {
        stage_.StopEvents();
        const bool restored = stage_.RestoreProperties();
        stage_.DestroyTemporaries();
        if (!restored) {
            dirty_ = true;
            return false;
        }
        stage_.ApplyNormal(level);
        anomaly.clear();
    }
    stage_.ArmEvents(visitId);
    dirty_ = true;
    return director_.ConfirmPresented(visitId, anomaly);
}

Verdict VisitSequencer::Commit(std::uint64_t visitId, Route route, double visitSeconds) {
    return director_.Commit(visitId, route, visitSeconds);
}

void VisitSequencer::Teardown() {
    director_.InvalidatePresentation(director_.State().visit.id);
    if (!dirty_) {
        return;
    }
    stage_.StopEvents();
    const bool restored = stage_.RestoreProperties();
    stage_.DestroyTemporaries();
    if (!restored) return;
    dirty_ = false;
}

}  // namespace mall8
