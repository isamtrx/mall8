#pragma once

#include <cstdint>
#include <string>

#include "mall8/director.h"

namespace mall8 {

// Signage is always derived from the logical level, never remembered from the previous visit.
std::string PillarLabel(int level);
std::string LowerLandingLabel(int level, const std::string& anomalyId);

// Event timelines as pure functions of the seconds elapsed since the trigger (< 0: not triggered).
// Durations are starting values, to be tuned on screen with the sound.
double CurtainLowered(double seconds);  // A04: share of the opening covered, ends at 0.5
double TicketUnrolled(double seconds);  // A06: 0 short ticket, 1 strip on the floor
bool TicketMotorRunning(double seconds);

// What the Unreal floor must implement.
class IFloorStage {
public:
    virtual ~IFloorStage() = default;
    virtual bool Resolve(const std::string& anomalyId) = 0;  // resources and anchors available
    virtual void ApplyNormal(int level) = 0;
    // True only when the anomaly is visibly installed; false selects normal fallback.
    virtual bool ApplyAnomaly(const std::string& anomalyId, int level) = 0;
    virtual void ArmEvents(std::uint64_t visitId) = 0;
    virtual void StopEvents() = 0;  // animations, sounds, timers, subscriptions
    virtual bool RestoreProperties() = 0;  // false blocks presentation/commit until restoration succeeds
    virtual void DestroyTemporaries() = 0;
};

class VisitSequencer {
public:
    VisitSequencer(RunDirector& director, IFloorStage& stage) : director_(director), stage_(stage) {}

    bool Present();  // normal state, then anomaly, then events; tears down first if needed
    Verdict Commit(std::uint64_t visitId, Route route, double visitSeconds = 0);
    void Teardown();  // call once the replaced actors are out of sight
    bool NeedsTeardown() const { return dirty_; }

private:
    RunDirector& director_;
    IFloorStage& stage_;
    bool dirty_ = false;
};

}  // namespace mall8
