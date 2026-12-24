"""Checks for the motorized escalator, driven by browser input and native telemetry."""

from math import hypot, isfinite


BELT_SPEED = 50.0
RUN = 560.0
RISE = 320.0
FLIGHT_LENGTH = hypot(RUN, RISE)
STEP_PERIOD = FLIGHT_LENGTH / (18 * BELT_SPEED)
TRANSITIONS = {"FLOOR", "CHOICE", "ASCEND", "WIN", "RESET"}


def measured_velocity(first, last):
    elapsed = float(last["t"]) - float(first["t"])
    if elapsed <= 0:
        raise AssertionError("Escalator samples must have increasing simulation times")
    return tuple((float(last[axis]) - float(first[axis])) / elapsed for axis in ("x", "y", "z"))


class MotorChecks:
    def __init__(self):
        self.evidence = {"rides": [], "uphill": [], "rails": [], "frames": [], "pixel_motion": {}}

    @staticmethod
    def read_pose(player, floor, *, after=0):
        data = player.trace.wait("POSE", after=after, floor=floor).data
        expected = ("t", "belt", "s", "belt_vx", "belt_vz", "phase", "grounded")
        missing = [key for key in expected if key not in data]
        if missing:
            raise AssertionError(f"Native motor trace is missing {missing}")
        if not all(isfinite(float(data[key])) for key in expected):
            raise AssertionError(f"Invalid native motor trace: {data}")
        return data

    def observe(self, player, floor, *, belt, duration):
        cursor = len(player.trace.events)
        first = self.read_pose(player, floor, after=cursor)
        last = first
        while float(last["t"]) - float(first["t"]) < duration:
            if int(last["belt"]) != belt or last["grounded"] != "1":
                raise AssertionError(f"Floor {floor}: expected grounded contact with belt {belt}: {last}")
            cursor = len(player.trace.events)
            next_pose = self.read_pose(player, floor, after=cursor)
            if float(next_pose["t"]) <= float(last["t"]):
                raise AssertionError(f"Floor {floor}: native motor trace stopped advancing")
            last = next_pose
        if int(last["belt"]) != belt or last["grounded"] != "1":
            raise AssertionError(f"Floor {floor}: lost expected grounded contact with belt {belt}: {last}")
        return first, last

    @staticmethod
    def expect_no_transition(player, checkpoint):
        unexpected = [event for event in player.trace.events[checkpoint:] if event.kind in TRANSITIONS]
        if unexpected:
            raise AssertionError(f"The escalator moved the player without committing a choice: {unexpected}")

    @staticmethod
    def hold_key(player, key, seconds):
        player.page.keyboard.down(key)
        try:
            player.page.wait_for_timeout(seconds * 1000)
        finally:
            player.page.keyboard.up(key)

    @staticmethod
    def check_still(first, last):
        deltas = [abs(float(last[axis]) - float(first[axis])) for axis in ("x", "y", "z")]
        if max(deltas) > 2.5:
            raise AssertionError(f"The fixed floor carried the player: {first}, {last}")

    def check_drift(self, player, floor, direction, *, duration=0.85):
        first, last = self.observe(player, floor, belt=floor, duration=duration)
        if any(abs(float(pose.get("cam_offset_z", 0))) > 0.01 for pose in (first, last)):
            raise AssertionError(f"Passive escalator motion caused a walking camera offset: {first}, {last}")
        vx, vy, vz = measured_velocity(first, last)
        expected_x = direction * BELT_SPEED * RUN / FLIGHT_LENGTH
        expected_z = -BELT_SPEED * RISE / FLIGHT_LENGTH
        timed = float(last["t"]) - float(first["t"])
        belt_speed = (float(last["s"]) - float(first["s"])) / timed
        telemetry = (float(last["belt_vx"]), float(last["belt_vz"]))
        observation = {"first": first, "last": last, "measured_cm_s": [vx, vy, vz], "belt_cm_s": belt_speed}
        if (abs(vx - expected_x) > 6 or abs(vy) > 3 or abs(vz - expected_z) > 6
                or abs(belt_speed - BELT_SPEED) > 7 or abs(telemetry[0] - expected_x) > 2
                or abs(telemetry[1] - expected_z) > 2):
            raise AssertionError(f"Floor {floor}: incorrect hands-off motion, expected X/Z {expected_x:.1f}/{expected_z:.1f}: {observation}")
        return observation

    def check_uphill(self, player, floor, direction):
        before = self.read_pose(player, floor)
        self.hold_key(player, "s", 0.29)
        player.page.wait_for_timeout(360)
        after = self.read_pose(player, floor, after=len(player.trace.events))
        local_up = (float(before["x"]) - float(after["x"])) * direction
        rise = float(after["z"]) - float(before["z"])
        if int(after["belt"]) != floor or local_up < 22 or rise < 9:
            raise AssertionError(f"Floor {floor}: uphill input could not overcome the belt: {before}, {after}")
        resumed = self.check_drift(player, floor, direction, duration=0.65)
        self.evidence["uphill"].append({"floor": floor, "before": before, "after": after, "after_release": resumed})

    def check_rails(self, player, floor, lane, direction):
        for key, side in (("a", -direction), ("d", direction)):
            self.hold_key(player, key, 0.66)
            pose = self.read_pose(player, floor, after=len(player.trace.events))
            distance = (float(pose["y"]) - lane) * side
            self.evidence["rails"].append({"floor": floor, "side": side, "pose": pose, "distance_cm": distance})
            if int(pose["belt"]) != floor or not 38 <= distance <= 81:
                raise AssertionError(f"Floor {floor}: rail must stop the player on the escalator: {pose}")
        player.walk_to(floor, (float(pose["x"]) + 15 * direction, lane), tolerance=15)

    def ride_to_landing(self, player, floor):
        start, foot, lane, direction = player.stair_layout(floor)
        player.look(floor, 0 if direction == 1 else 180, -12.5)
        checkpoint = len(player.trace.events)
        player.walk_to(floor, (start + 164 * direction, lane), tolerance=15)
        player.trace.wait("BELT", checkpoint, action="enter", flight=floor)
        player.page.wait_for_timeout(420)
        entry = self.check_drift(player, floor, direction)

        if not self.evidence["uphill"] or floor == 6:
            self.check_uphill(player, floor, direction)
            self.check_rails(player, floor, lane, direction)

        player.trace.wait("BELT", checkpoint, timeout=45, action="leave", flight=floor)
        first, last = self.observe(player, floor, belt=0, duration=0.7)
        self.expect_no_transition(player, checkpoint)
        self.check_still(first, last)
        offset = (float(last["x"]) - foot) * direction
        expected_z = 320 * (floor - 8) + 98.15
        result = {"floor": floor, "drift": entry, "landing": last, "past_foot_cm": offset}
        self.evidence["rides"].append(result)
        if not -8 <= offset <= 32 or abs(float(last["z"]) - expected_z) > 6:
            raise AssertionError(f"Floor {floor}: passive ride must stop on the landing before the choice: {result}")

    def capture_sequence(self, run, player, label, position, yaw, pitch):
        player.walk_to(8, position, tolerance=9)
        player.look(8, yaw, pitch)
        player.page.wait_for_timeout(450)
        first, last = self.observe(player, 8, belt=0, duration=0.65)
        self.check_still(first, last)
        frames = []
        poses = []
        for index in range(5):
            pose = self.read_pose(player, 8, after=len(player.trace.events))
            path = run.capture(player.page, f"escalator-moteur-{label}-{index + 1}")
            self.evidence["frames"].append({"file": path.name, **pose})
            frames.append(path)
            poses.append(pose)
            if int(pose["belt"]) != 0:
                raise AssertionError(f"The motion camera must stand off the belt: {pose}")
            for axis in ("x", "y", "z"):
                if abs(float(pose[axis]) - float(first[axis])) > 0.10:
                    raise AssertionError(f"Fixed motion camera translated between captures: {first}, {pose}")
            for axis in ("yaw", "pitch"):
                if abs(player.angle_delta(float(pose[axis]), float(first[axis]))) > 0.08:
                    raise AssertionError(f"Fixed motion camera rotated between captures: {first}, {pose}")

        for before, after in zip(poses, poses[1:]):
            elapsed = float(after["t"]) - float(before["t"])
            actual = float(after["phase"]) - float(before["phase"])
            phase_error = (actual - elapsed / STEP_PERIOD + 0.5) % 1 - 0.5
            if elapsed <= 0 or abs(phase_error) > 0.12:
                raise AssertionError(f"Escalator animation phase did not follow simulation time: {before}, {after}")
        return frames

    def capture(self, run, player, measure_changes):
        wide = self.capture_sequence(run, player, "fixe", (-125, 0), 0, -31)
        crops = {"treads": [575, 420, 130, 230], "stone": [24, 100, 95, 65]}
        comparisons = measure_changes(player.page, wide, crops)
        self.evidence["pixel_motion"]["wide"] = {"crops": crops, "comparisons": comparisons}
        if not any(item["treads"]["mean_delta"] > max(0.30, 2 * item["stone"]["mean_delta"])
                   and item["treads"]["changed_pct"] >= 2 for item in comparisons):
            raise AssertionError(f"No localized rendered tread motion measured: {comparisons}")

        close = self.capture_sequence(run, player, "main-courante", (-43, 30), 8, -31)
        crops = {"right_rail_area": [770, 340, 330, 200], "stone": [24, 100, 95, 65]}
        self.evidence["pixel_motion"]["close"] = {
            "crops": crops, "comparisons": measure_changes(player.page, close, crops)
        }

        player.look(8, 0, -12.5)
        rear_aisle = -190
        for waypoint in ((rear_aisle, 30), (rear_aisle, 305), (206, 305)):
            player.walk_to(8, waypoint, tolerance=9)
        first, last = self.observe(player, 8, belt=0, duration=0.65)
        self.check_still(first, last)
        self.evidence["side_gallery"] = {"first": first, "last": last}
        for waypoint in ((rear_aisle, 305), (rear_aisle, 0)):
            player.walk_to(8, waypoint, tolerance=9)
