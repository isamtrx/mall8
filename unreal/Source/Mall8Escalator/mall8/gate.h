#pragma once

namespace mall8 {

struct Vec3 {
    double x = 0;
    double y = 0;
    double z = 0;
};

// A vertical rectangle in the world, in centimetres. `forward` and `right` are unit and horizontal.
struct GatePlane {
    Vec3 center;
    Vec3 forward;  // the direction that counts as leaving
    Vec3 right;
    double halfWidth = 0;
    double halfHeight = 0;
};

double SignedDistance(const GatePlane& plane, const Vec3& point);

// +1: the segment crosses the rectangle along `forward`; -1: against it; 0: no crossing.
int CrossingDirection(const GatePlane& plane, const Vec3& from, const Vec3& to);

// DESCENTE and RETOUR thresholds. Feed it the capsule centre, once per movement update.
class DecisionGate {
public:
    DecisionGate(const GatePlane& plane, double armDistance) : plane_(plane), armDistance_(armDistance) {}

    void BeginVisit();  // call once the new visit is presented
    void Teleported();  // the next sample starts a fresh path
    bool Update(const Vec3& capsuleCentre);  // true at most once per visit
    bool Armed() const { return armed_; }

private:
    GatePlane plane_;
    double armDistance_;
    Vec3 previous_;
    bool hasPrevious_ = false;
    bool armed_ = false;
    bool fired_ = false;
};

// Floor joint that starts an event: either direction, walking forwards or backwards, once per visit.
class PassageTrigger {
public:
    explicit PassageTrigger(const GatePlane& plane) : plane_(plane) {}
    void BeginVisit();
    void Teleported() { hasPrevious_ = false; }
    bool Update(const Vec3& capsuleCentre);

private:
    GatePlane plane_;
    Vec3 previous_;
    bool hasPrevious_ = false;
    bool fired_ = false;
};

}  // namespace mall8
