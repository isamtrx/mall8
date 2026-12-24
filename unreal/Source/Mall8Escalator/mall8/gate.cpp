#include "mall8/gate.h"

#include <cmath>

namespace mall8 {
namespace {

double Dot(const Vec3& a, const Vec3& b) { return a.x * b.x + a.y * b.y + a.z * b.z; }

Vec3 Minus(const Vec3& a, const Vec3& b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }

}  // namespace

double SignedDistance(const GatePlane& plane, const Vec3& point) {
    return Dot(Minus(point, plane.center), plane.forward);
}

int CrossingDirection(const GatePlane& plane, const Vec3& from, const Vec3& to) {
    const double a = SignedDistance(plane, from);
    const double b = SignedDistance(plane, to);
    // "Beyond" is strictly positive, so resting on the plane cannot count twice.
    if ((a > 0) == (b > 0)) {
        return 0;
    }
    const double t = a / (a - b);
    const Vec3 hit = {from.x + (to.x - from.x) * t, from.y + (to.y - from.y) * t,
                      from.z + (to.z - from.z) * t};
    const Vec3 offset = Minus(hit, plane.center);
    if (std::fabs(Dot(offset, plane.right)) > plane.halfWidth || std::fabs(offset.z) > plane.halfHeight) {
        return 0;
    }
    return b > 0 ? 1 : -1;
}

void DecisionGate::BeginVisit() {
    hasPrevious_ = false;
    armed_ = false;
    fired_ = false;
}

void DecisionGate::Teleported() {
    hasPrevious_ = false;
    armed_ = false;
}

bool DecisionGate::Update(const Vec3& capsuleCentre) {
    const bool fire = hasPrevious_ && armed_ && !fired_ &&
                      CrossingDirection(plane_, previous_, capsuleCentre) > 0;
    // Armed only once the player has been clearly on the approach side: a spawn inside the
    // service passage, or the walk out of it, never counts as a return.
    if (SignedDistance(plane_, capsuleCentre) < -armDistance_) {
        armed_ = true;
    }
    previous_ = capsuleCentre;
    hasPrevious_ = true;
    fired_ = fired_ || fire;
    return fire;
}

void PassageTrigger::BeginVisit() {
    hasPrevious_ = false;
    fired_ = false;
}

bool PassageTrigger::Update(const Vec3& capsuleCentre) {
    const bool fire = hasPrevious_ && !fired_ && CrossingDirection(plane_, previous_, capsuleCentre) != 0;
    previous_ = capsuleCentre;
    hasPrevious_ = true;
    fired_ = fired_ || fire;
    return fire;
}

}  // namespace mall8
