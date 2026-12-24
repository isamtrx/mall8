"""Verify the native Mall8 Wasm route in an already running Chrome preview.

The stage must supply the matching -Mall8TestSequence in UECommandLine.txt.
Telemetry guides keyboard navigation and makes every physical choice observable.
Use --art-captures on each build with the same sequence to compare fixed views.
Use --atrium-captures on builds with the extended atrium to record the new court.
Use --storefront-captures for matched shop window and floor shots.
Use --physical-checks on builds with grounded decisions, reversible stairs and service vestibules.
Use --motor-checks to qualify powered stairs as part of the full physical route.
"""

import argparse
from base64 import b64encode
import re
from dataclasses import dataclass
from importlib import import_module
from math import atan2, cos, degrees, dist, radians, sin
from pathlib import Path
from time import monotonic

from playwright.sync_api import sync_playwright

from verify_mall8_camera import verify_camera
from verify_mall8_motor import MotorChecks


CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
DEFAULT_SEQUENCE = "N,E,G,A,N,N,N,N"
ANOMALIES = {"N": "normal", "E": "escalator", "G": "gallery", "A": "atrium"}
MARKER = re.compile(r"\bMALL8 (FLOOR|POSE|CHOICE|RESET|WIN|ASCEND|BELT|CAMERA) (.*)")
FIELD = re.compile(r"\b([a-z][a-z_]*)=([^\s,]+)")


@dataclass(frozen=True)
class Event:
    kind: str
    data: dict[str, str]

    def matches(self, kind, expected):
        return self.kind == kind and all(self.data.get(key) == str(value) for key, value in expected.items())


class Trace:
    def __init__(self, page):
        self.page = page
        self.events = []
        page.on("console", self.on_console)

    def on_console(self, message):
        match = MARKER.search(message.text)
        if match:
            self.events.append(Event(match[1], dict(FIELD.findall(match[2]))))

    def found(self, kind, after=0, **expected):
        return next((event for event in reversed(self.events[after:]) if event.matches(kind, expected)), None)

    def wait(self, kind, after=0, timeout=5.0, **expected):
        deadline = monotonic() + timeout
        while monotonic() < deadline:
            if event := self.found(kind, after, **expected):
                return event
            self.page.wait_for_timeout(50)
        notes = [event for event in self.events[after:] if event.kind != "POSE"][-8:]
        raise AssertionError(f"Missing native event {kind} {expected}. Recent transitions: {notes}")


class Player:
    def __init__(self, page, trace, physical=None, motor=None):
        self.page = page
        self.trace = trace
        self.physical = physical
        self.motor = motor
        self.mouse_anchor = None
        self.mouse_gains = (0.175, -0.175)

    def capture_pointer(self):
        locked = "document.pointerLockElement?.id === 'canvas'"
        if self.page.evaluate(locked):
            return
        self.page.bring_to_front()
        canvas = self.page.locator("#canvas")
        for _ in range(3):
            self.page.wait_for_timeout(1200)
            canvas.click(position={"x": 640, "y": 360}, timeout=12000)
            self.page.wait_for_timeout(500)
            if self.page.evaluate(locked):
                return
        state = self.page.evaluate("""({
            active: document.hasFocus(),
            cover: document.querySelector('#cover')?.hidden,
            wants: !!window.Module?.ueWebPage?.wanted,
            lock: document.pointerLockElement?.id,
        })""")
        raise AssertionError(f"Pointer lock failed: {state}")

    @staticmethod
    def angle_delta(target, current):
        return (target - current + 180) % 360 - 180

    def look(self, floor, yaw, pitch):
        """Aim by trusted Chrome mouse input and measure the resulting camera pose."""
        locked = self.page.evaluate("document.pointerLockElement?.id === 'canvas'")
        self.capture_pointer()
        if not locked or self.mouse_anchor is None:
            canvas = self.page.locator("#canvas").bounding_box()
            if canvas is None:
                raise AssertionError("The Wasm canvas is not visible")
            self.mouse_anchor = (canvas["x"] + 640, canvas["y"] + 360)
        pose = self.trace.wait("POSE", floor=floor)
        for _ in range(22):
            current = (float(pose.data["yaw"]), float(pose.data["pitch"]))
            desired = (self.angle_delta(yaw, current[0]), self.angle_delta(pitch, current[1]))
            if max(abs(delta) for delta in desired) <= 3:
                return current

            dx, dy = (max(-155, min(155, round(delta / gain))) if abs(delta) > 2 else 0
                      for delta, gain in zip(desired, self.mouse_gains))
            self.mouse_anchor = (self.mouse_anchor[0] + dx, self.mouse_anchor[1] + dy)
            self.page.mouse.move(*self.mouse_anchor, steps=2)
            self.page.wait_for_timeout(225)
            pose = self.trace.wait("POSE", len(self.trace.events), floor=floor)
            measured = (self.angle_delta(float(pose.data["yaw"]), current[0]),
                        self.angle_delta(float(pose.data["pitch"]), current[1]))
            self.mouse_gains = tuple(
                movement / distance if abs(distance) >= 6 and 0.06 <= abs(movement / distance) <= 0.4 else gain
                for movement, distance, gain in zip(measured, (dx, dy), self.mouse_gains)
            )
        raise AssertionError(f"Floor {floor}: camera did not reach yaw {yaw}, pitch {pitch}; last pose {pose}")

    def look_toward(self, floor, x, y, pitch):
        pose = self.trace.wait("POSE", floor=floor)
        yaw = degrees(atan2(y - float(pose.data["y"]), x - float(pose.data["x"])))
        self.look(floor, yaw, pitch)

    def walk_to(self, floor, target, *, stop=None, tolerance=22):
        """Use only the public movement keyboard mappings to reach a waypoint."""
        deadline = monotonic() + 16
        pose = None
        while monotonic() < deadline:
            if stop and stop():
                return
            pose = self.trace.wait("POSE", floor=floor, timeout=2.0)
            x, y, yaw = (float(pose.data[key]) for key in ("x", "y", "yaw"))
            dx, dy = target[0] - x, target[1] - y
            moving_belt = self.motor is not None and pose.data.get("belt", "0") != "0"
            reach = max(15, tolerance) if moving_belt else tolerance
            if max(abs(dx), abs(dy)) <= reach:
                return

            angle = radians(yaw)
            forward = dx * cos(angle) + dy * sin(angle)
            right = -dx * sin(angle) + dy * cos(angle)
            if abs(forward) >= abs(right):
                key, distance = ("w" if forward > 0 else "s"), abs(forward)
            else:
                key, distance = ("d" if right > 0 else "a"), abs(right)

            minimum_pulse = 32
            if moving_belt:
                movement_x = {"w": cos(angle), "s": -cos(angle), "d": -sin(angle), "a": sin(angle)}
                if movement_x[key] * float(pose.data["belt_vx"]) < -20:
                    minimum_pulse = 110
            duration_ms = min(300, max(minimum_pulse, round(distance * 1.45)))
            self.page.keyboard.down(key)
            try:
                remaining = duration_ms
                while remaining > 0 and not (stop and stop()):
                    step = min(45, remaining)
                    self.page.wait_for_timeout(step)
                    remaining -= step
            finally:
                self.page.keyboard.up(key)

            if stop and stop():
                return
            self.trace.wait("POSE", after=len(self.trace.events), timeout=2.0)
        raise AssertionError(f"Floor {floor}: could not walk to {target}; last pose {pose}")

    @staticmethod
    def stair_layout(floor):
        if floor == 8:
            return 0, 560, 0, 1
        if floor % 2:
            return 780, 1340, 1070, 1
        return 1340, 780, 1660, -1

    def prepare(self, floor, previous_action):
        if previous_action != "descend":
            return
        physical = self.physical is not None
        west_x = 625 if physical else 640
        east_x = 1495 if physical else 1470
        tolerance = 9 if physical else 22
        if floor == 7:
            entry_x = west_x if physical else 650
            corner_y = 750 if physical else 730
            waypoints = ((810, 0), (810, corner_y), (entry_x, corner_y), (entry_x, 1070))
        else:
            landing_x, from_y, to_y = (west_x, 1660, 1070) if floor % 2 else (east_x, 1070, 1660)
            waypoints = ((landing_x, from_y), (landing_x, to_y))
        for waypoint in waypoints:
            self.walk_to(floor, waypoint, tolerance=tolerance)

    def approach_stair(self, floor, variant, *, turnaround):
        start, _, lane, direction = self.stair_layout(floor)
        approach = (start - 80 * direction, lane)
        yaw = 0 if direction == 1 else 180
        self.walk_to(floor, approach, tolerance=9)
        self.look(floor, yaw, -12.5)
        if variant != "normal" or not turnaround:
            return

        top = self.trace.wait("POSE", floor=floor)
        checkpoint = len(self.trace.events)
        self.walk_to(floor, (start + 185 * direction, lane), tolerance=9)
        mid = self.trace.wait("POSE", floor=floor)
        self.walk_to(floor, approach, tolerance=9)
        back = self.trace.wait("POSE", floor=floor)
        self.physical["turnarounds"].append(
            {"floor": floor, "top": top.data, "mid": mid.data, "back": back.data}
        )
        drop = float(top.data["z"]) - float(mid.data["z"])
        recovery = abs(float(back.data["z"]) - float(top.data["z"]))
        if self.trace.found("CHOICE", checkpoint) or not 75 <= drop <= 135 or recovery > 6:
            raise AssertionError(
                f"Floor {floor}: crossing part of the stair and reversing must preserve the floor. "
                f"Drop {drop:.2f} cm, height difference after reversing {recovery:.2f} cm."
            )

    def check_landing(self, event):
        floor = int(event.data["floor"])
        _, foot, _, direction = self.stair_layout(floor)
        beyond_foot = (float(event.data["x"]) - foot) * direction
        lower_deck_z = 320 * (floor - 8)
        height_above_deck = float(event.data["z"]) - lower_deck_z
        self.physical["landings"].append({
            **event.data, "beyond_foot_cm": round(beyond_foot, 2), "height_above_deck_cm": round(height_above_deck, 2)
        })
        if beyond_foot < 30 or abs(height_above_deck - 98.15) > 6:
            raise AssertionError(
                f"Floor {floor}: DESCEND must be at least 30 cm beyond the foot on the lower deck. "
                f"Observed {beyond_foot:.2f} cm beyond, capsule centre {height_above_deck:.2f} cm above the deck."
            )

    @staticmethod
    def service_layout(floor):
        if floor == 8:
            return -723, 0, -400
        if floor == 0 or floor % 2:
            return 286, 1070, 625
        return 1904, 1660, 1495

    def approach_service(self, floor):
        x, entry_y, _ = self.service_layout(floor)
        checkpoint = len(self.trace.events)
        self.walk_to(floor, (x, entry_y), tolerance=9)
        self.look(floor, 90, 0)
        self.walk_to(floor, (x, entry_y + 82), tolerance=9)
        if any(event.kind != "POSE" for event in self.trace.events[checkpoint:]):
            raise AssertionError(f"Floor {floor}: a transition was recorded before the service threshold")
        return x, entry_y + 191

    def leave_service(self, floor):
        x, entry_y, interior_x = self.service_layout(floor)
        checkpoint = len(self.trace.events)
        self.walk_to(floor, (x, entry_y + 344), tolerance=9)
        self.walk_to(floor, (interior_x, entry_y + 344), tolerance=9)
        if floor == 0:
            self.walk_to(floor, (1495, entry_y + 344), tolerance=9)
            interior_x = 1495
        self.walk_to(floor, (interior_x, entry_y), tolerance=9)
        if any(event.kind != "POSE" for event in self.trace.events[checkpoint:]):
            raise AssertionError(f"Floor {floor}: unexpected transition while leaving the receiving vestibule")
        self.physical["service_exits"].append(self.trace.wait("POSE", floor=floor).data)

    def check_service_arrival(self, choice, arrival):
        floor = int(arrival.data["floor"])
        x, entry_y, _ = self.service_layout(floor)
        self.physical["service_arrivals"].append({"choice": choice.data, "arrival": arrival.data})
        arrival_x, arrival_y, arrival_z = (float(arrival.data[axis]) for axis in ("x", "y", "z"))
        if (abs(arrival_x - x) > 22 or not 134 <= arrival_y - entry_y <= 171
                or abs(arrival_z - (320 * (floor - 7) + 98.15)) > 4):
            raise AssertionError(f"Floor {floor}: expected receipt inside its service vestibule, got {arrival}")
        for axis in ("yaw", "pitch"):
            if abs(self.angle_delta(float(arrival.data[axis]), float(choice.data[axis]))) > 2:
                raise AssertionError(f"Floor {floor}: passing the threshold changed the camera's {axis}")

    def check_top_ascent(self, variants):
        checkpoint = len(self.trace.events)
        transition = {"from": 7, "to": 8}
        stop = lambda: self.trace.found("ASCEND", checkpoint, **transition)
        self.walk_to(7, (-130, 0), stop=stop)
        ascent = self.trace.wait("ASCEND", checkpoint, **transition)
        expect_floor(self.trace, 8, variants, after=checkpoint)
        if self.trace.found("CHOICE", checkpoint):
            raise AssertionError("Climbing from 7 to 8 should restore the floor without recording a choice")
        self.walk_to(8, (-130, 0), tolerance=12)
        top = self.trace.wait("POSE", after=checkpoint, floor=8)
        self.physical["ascents"].append({"ascent": ascent.data, "upper_landing": top.data})
        if float(ascent.data["x"]) > -30 or abs(float(top.data["z"]) - 418.15) > 6:
            raise AssertionError(f"Expected to return physically to the floor 8 upper landing: {ascent}, {top}")

    def choose(self, floor, variant, *, intended_error=False, before_service=None):
        action = "descend" if (variant == "normal") != intended_error else "return"
        if action == "return" and self.physical is not None:
            target = self.approach_service(floor)
            if before_service is not None:
                before_service()
        elif floor == 8:
            target = (690, 0) if action == "descend" else (-500, 0)
        elif floor % 2:
            target = (1450, 1070) if action == "descend" else (470, 1070)
        else:
            target = (655, 1660) if action == "descend" else (1665, 1660)

        checkpoint = len(self.trace.events)
        self.walk_to(floor, target, stop=lambda: self.trace.found("CHOICE", checkpoint))
        event = self.trace.wait("CHOICE", checkpoint, floor=floor, action=action, correct=int(not intended_error))
        if self.physical is not None:
            if action == "descend":
                self.check_landing(event)
            else:
                x, entry_y, _ = self.service_layout(floor)
                if abs(float(event.data["x"]) - x) > 22 or not 112 <= float(event.data["y"]) - entry_y <= 155:
                    raise AssertionError(f"Floor {floor}: RETURN must register inside the vestibule: {event}")
        return action, checkpoint

def expect_floor(trace, floor, variants, *, after=0):
    variant = {"anomaly": variants[8 - floor]} if floor else {}
    return trace.wait("FLOOR", after, floor=floor, **variant)


def capture_observation(run, player, trace, floor, variant):
    if (floor, variant) not in ((7, "escalator"), (6, "gallery"), (5, "atrium"), (5, "normal")):
        return
    pose = trace.wait("POSE", floor=floor)
    original_view = (float(pose.data["yaw"]), float(pose.data["pitch"]))
    if floor == 7:
        player.walk_to(floor, (710, 1070))
        player.look_toward(floor, 1596, 1198, -19)
        player.page.wait_for_timeout(350)
        run.capture(player.page, "anomalie-escalator-numero-repete")
    elif floor == 6:
        player.look_toward(floor, 1362, 1714, -20)
        player.page.wait_for_timeout(350)
        run.capture(player.page, "anomalie-mannequin-galerie")
    else:
        player.walk_to(floor, (650, 1375))
        player.walk_to(floor, (733, 1375))
        player.look(floor, 0, -55)
        label = "anomalie-atrium-sans-fond" if variant == "atrium" else "balcon-atrium-normal"
        player.page.wait_for_timeout(350)
        run.capture(player.page, label)
        player.walk_to(floor, (650, 1375))
        player.walk_to(floor, (650, 1070))
    player.look(floor, *original_view)


def art_frame(run, player, floor, label, poses, *, settle_ms=350):
    player.page.wait_for_timeout(settle_ms)
    pose = player.trace.wait("POSE", after=len(player.trace.events), floor=floor)
    captured_at = monotonic()
    path = run.capture(player.page, label)
    fields = {axis: float(pose.data[axis]) for axis in ("x", "y", "z", "yaw", "pitch")}
    for axis in ("yaw", "pitch"):
        fields[axis] = round(player.angle_delta(fields[axis], 0), 2)
    poses.append({"label": label, "floor": floor, **fields})
    return path, fields, captured_at


def art_views(run, player, floor, poses):
    if floor == 8:
        art_frame(run, player, floor, "art-depart-8", poses)
        player.walk_to(floor, (-147, -281), tolerance=10)
        player.look(floor, -6, -6)
        art_frame(run, player, floor, "art-galerie-8", poses)
        player.look(floor, 0, -12.5)
        for waypoint in ((-305, -281), (-305, 817), (650, 817)):
            player.walk_to(floor, waypoint)
        player.walk_to(floor, (1025, 838), tolerance=10)
        player.look(floor, 93, -48)
        art_frame(run, player, floor, "art-atrium-depuis-le-8", poses)
        player.look(floor, 0, -12.5)
        for waypoint in ((650, 817), (-305, 817), (-305, 0), (-148, 0)):
            player.walk_to(floor, waypoint)
    elif floor == 4:
        player.walk_to(floor, (1470, 1390), tolerance=10)
        player.look(floor, 201, -20)
        art_frame(run, player, floor, "art-niveau-intermediaire-4", poses)
        player.look(floor, 180, -12.5)
        player.walk_to(floor, (1470, 1660))


def measure_frame_changes(page, frames, crops):
    encoded = [b64encode(path.read_bytes()).decode("ascii") for path in frames]
    comparisons = page.evaluate("""async ({ frames, crops }) => {
        const surface = new OffscreenCanvas(1280, 720);
        const context = surface.getContext('2d', { willReadFrequently: true });
        const samples = [];
        for (const frame of frames) {
            const bytes = Uint8Array.from(atob(frame), char => char.charCodeAt(0));
            const bitmap = await createImageBitmap(new Blob([bytes], { type: 'image/png' }));
            if (bitmap.width !== 1280 || bitmap.height !== 720) {
                throw new Error('Motion comparisons require 1280x720 evidence.');
            }
            context.drawImage(bitmap, 0, 0);
            samples.push(Object.fromEntries(Object.entries(crops).map(([name, rect]) =>
                [name, context.getImageData(...rect).data])));
            bitmap.close();
        }
        return samples.slice(1).map((current, frame) => Object.fromEntries(
            Object.entries(current).map(([name, bytes]) => {
                const prior = samples[frame][name];
                let sum = 0;
                let changed = 0;
                for (let i = 0; i < bytes.length; i += 4) {
                    const deltas = [0, 1, 2].map(channel => Math.abs(bytes[i + channel] - prior[i + channel]));
                    sum += deltas[0] + deltas[1] + deltas[2];
                    if (Math.max(...deltas) >= 4) changed++;
                }
                return [name, {
                    mean_delta: +(sum / (bytes.length * 0.75)).toFixed(4),
                    changed_pct: +(400 * changed / bytes.length).toFixed(2),
                }];
            })
        ));
    }""", {"frames": encoded, "crops": crops})
    return comparisons


def measure_fountain_pixels(page, frames):
    # The locked 1280x720 fountain framing puts moving water at x639, y365.
    crops = {"water": [610, 345, 60, 40], "stone": [608, 430, 60, 40]}
    return crops, measure_frame_changes(page, frames, crops)


def capture_fountain_motion(run, player, floor, poses, reference, witness):
    frames = [reference]
    for index, wait in ((2, 220), (3, 490)):
        frames.append(art_frame(run, player, floor, f"fontaine-mouvement-{index}", poses, settle_ms=wait))

    reference_pose = reference[1]
    reference_time = reference[2]
    witnesses = []
    for path, pose, timestamp in frames:
        movement = dist([pose[axis] for axis in ("x", "y", "z")],
                        [reference_pose[axis] for axis in ("x", "y", "z")])
        angle = max(abs(player.angle_delta(pose[axis], reference_pose[axis])) for axis in ("yaw", "pitch"))
        witnesses.append({"image": path.name, "elapsed_ms": round(1000 * (timestamp - reference_time)),
                          "position_delta_cm": round(movement, 3), "angle_delta_deg": round(angle, 3)})
    witness["frames"] = witnesses
    if any(item["position_delta_cm"] > 0.05 or item["angle_delta_deg"] > 0.02 for item in witnesses):
        raise AssertionError(f"Fountain camera moved during its capture: {witnesses}")

    crops, comparisons = measure_fountain_pixels(player.page, [path for path, _, _ in frames])
    witness.update(crops=crops, comparisons=comparisons)
    if not any(pair["water"]["mean_delta"] > max(0.35, 3 * pair["stone"]["mean_delta"])
               and pair["water"]["changed_pct"] >= 3 for pair in comparisons):
        raise AssertionError(f"No localized rendered water motion measured: {comparisons}")


def extended_atrium_views(run, player, floor, variant, poses, *, side_view=False, fountain_motion=None,
                          storefront_captures=False):
    if floor not in (8, 5):
        return
    pose = player.trace.wait("POSE", floor=floor)
    original_view = (float(pose.data["yaw"]), float(pose.data["pitch"]))
    if floor == 8:
        approach = ((-305, 0), (-305, 817), (640, 817))
        retreat = ((640, 817), (-305, 817), (-305, 0), (-148, 0))
    else:
        approach = ((640, 1070),)
        retreat = approach

    for waypoint in (*approach, (640, 2047)):
        player.walk_to(floor, waypoint)
    if floor == 8:
        player.walk_to(floor, (815, 2063), tolerance=9)
        player.look(floor, 81, -34)
        art_frame(run, player, floor, "grand-atrium-vue-ample-8", poses)

    player.walk_to(floor, (1100, 2063), tolerance=9)
    player.look(floor, 90, -57 if floor == 8 else -48)
    kind = "sans-fond" if variant == "atrium" else "fontaine"
    reference = art_frame(run, player, floor, f"grand-atrium-{kind}-{floor}", poses)
    if floor == 8 and fountain_motion is not None:
        capture_fountain_motion(run, player, floor, poses, reference, fountain_motion)
    if floor == 8 and (side_view or storefront_captures):
        player.walk_to(floor, (640, 2047))
        player.walk_to(floor, (595, 2047))
        player.walk_to(floor, (555, 2370), tolerance=9)
        player.look(floor, 76, -10)
        art_frame(run, player, floor, "grand-atrium-galerie-ouest-8", poses)
        if storefront_captures:
            # Stay west of the column at (521, 2600) on the way to the window.
            player.walk_to(floor, (430, 2370))
            player.walk_to(floor, (430, 2815))
            player.walk_to(floor, (485, 2815), tolerance=9)
            player.look(floor, 158, -9)
            art_frame(run, player, floor, "galerie-ouest-vitrine-8", poses)
            player.walk_to(floor, (455, 2730), tolerance=9)
            player.look(floor, 106, -24)
            art_frame(run, player, floor, "galerie-ouest-reflets-8", poses)
            player.walk_to(floor, (430, 2730))
            player.walk_to(floor, (430, 2370))
        player.walk_to(floor, (595, 2047))

    player.look(floor, *original_view)
    for waypoint in ((640, 2047), *retreat):
        player.walk_to(floor, waypoint)


def play_route(run, player, trace, label, variants, *, fail_at_one=False,
               visual_captures=False, art_poses=None, atrium_poses=None, atrium_side_view=False,
               fountain_motion=None, storefront_captures=False):
    previous_action = None
    for floor in range(8, 0, -1):
        variant = variants[8 - floor]
        player.prepare(floor, previous_action)
        floor_label = f"{label}-etage-{floor}-{variant}"
        if player.physical is not None:
            player.approach_stair(floor, variant, turnaround=not fail_at_one)
            art_frame(run, player, floor, floor_label, player.physical["numeral_poses"])
        else:
            player.page.wait_for_timeout(350)
            run.capture(player.page, floor_label)
        if art_poses is not None:
            art_views(run, player, floor, art_poses)
        if visual_captures and (atrium_poses is None or floor != 5):
            capture_observation(run, player, trace, floor, variant)
        if atrium_poses is not None:
            extended_atrium_views(run, player, floor, variant, atrium_poses,
                                  side_view=atrium_side_view, fountain_motion=fountain_motion,
                                  storefront_captures=storefront_captures)
        if player.motor is not None and variant == "normal" and not fail_at_one:
            player.motor.ride_to_landing(player, floor)

        intentional_error = fail_at_one and floor == 1
        def capture_service_entry():
            art_frame(run, player, floor, f"{label}-sas-avant-choix-{floor}", player.physical["service_poses"])

        previous_action, checkpoint = player.choose(
            floor, variant, intended_error=intentional_error, before_service=capture_service_entry
        )
        if intentional_error:
            trace.wait("RESET", checkpoint, reason="error", **{"from": 1})
            respawn = expect_floor(trace, 8, variants, after=checkpoint)
            if player.physical is not None:
                player.physical["reset"] = respawn.data
                if abs(float(respawn.data["x"]) + 148) > 9 or abs(float(respawn.data["y"])) > 9:
                    raise AssertionError(f"Expected a restart on the main landing at floor 8: {respawn}")
            player.page.wait_for_timeout(350)
            run.capture(player.page, "erreur-au-1-retour-au-8")
            return

        arrival = expect_floor(trace, floor - 1, variants, after=checkpoint)
        if player.physical is not None:
            if previous_action == "return":
                choice = trace.wait("CHOICE", checkpoint, floor=floor, action="return", correct=1)
                player.check_service_arrival(choice, arrival)
                art_frame(run, player, floor - 1, f"{label}-sas-reception-{floor - 1}", player.physical["service_poses"])
                player.leave_service(floor - 1)
            elif floor == 8 and not fail_at_one:
                art_frame(run, player, 7, f"{label}-palier-7-apres-choix", player.physical["numeral_poses"])
                player.check_top_ascent(variants)
                art_frame(run, player, 8, f"{label}-remontee-7-au-8", player.physical["numeral_poses"])
                _, checkpoint = player.choose(8, variant)
                expect_floor(trace, 7, variants, after=checkpoint)
        print(f"{label}: {floor} -> {floor - 1}, {variant}, {previous_action}", flush=True)

    if art_poses is not None:
        player.walk_to(0, (1400, 1082), tolerance=10)
        player.look(0, 0, -8)
        art_frame(run, player, 0, "art-hall-et-porte", art_poses)
    elif visual_captures:
        player.look(0, 0, 0)
    player.page.wait_for_timeout(350)
    run.capture(player.page, "rez-de-chaussee")
    checkpoint = len(trace.events)
    player.walk_to(0, (1835, 1070), stop=lambda: trace.found("WIN", checkpoint))
    win = trace.wait("WIN", checkpoint, floor=0)
    if player.physical is not None:
        player.physical["win"] = win.data
        if float(win.data["x"]) < 1720:
            raise AssertionError(f"Exit declared before the visitor crossed the vestibule entrance: {win.data}")
    if art_poses is not None:
        player.walk_to(0, (1790, 1070), tolerance=10)
        player.look(0, 0, 0)
        art_frame(run, player, 0, "art-porte-franchie", art_poses)
        player.walk_to(0, (2150, 1070), tolerance=10)
        art_frame(run, player, 0, "art-parvis-nocturne", art_poses)
    elif visual_captures:
        player.walk_to(0, (1870, 1070))
    player.page.wait_for_timeout(350)
    run.capture(player.page, "sortie-atteinte")


def parse_sequence(value):
    tokens = tuple(token.strip().upper() for token in value.split(","))
    if len(tokens) != 8 or any(token not in ANOMALIES for token in tokens):
        raise argparse.ArgumentTypeError("Provide eight comma-separated N/E/G/A tokens from floor 8 to 1.")
    return tokens


def verify(url, output, runner, sequence, skip_replay, visual_captures, art_captures, atrium_captures,
           atrium_side_view, fountain_motion_requested, storefront_captures=False, physical_checks=False,
           motor_checks=False, camera_checks=False, headless=False):
    variants = tuple(ANOMALIES[token] for token in sequence)
    if fountain_motion_requested and variants[0] == "atrium":
        raise ValueError("Floor 8 must show the basin for --fountain-motion.")
    art_poses = [] if art_captures else None
    atrium_poses = [] if any((atrium_captures, atrium_side_view, fountain_motion_requested,
                             storefront_captures)) else None
    fountain_motion = {} if fountain_motion_requested else None
    physical = {
        "landings": [], "turnarounds": [], "numeral_poses": [], "ascents": [],
        "service_arrivals": [], "service_poses": [], "service_exits": [],
    } if physical_checks or motor_checks else None
    motor = MotorChecks() if motor_checks else None
    camera = {} if camera_checks else None
    with (
        sync_playwright() as playwright,
        runner(
            output,
            metadata={"url": url, "fixture": ",".join(sequence), "input": "Chrome pointer lock and WASD",
                      "visual_captures": visual_captures, "art_poses": art_poses, "atrium_poses": atrium_poses,
                      "fountain_motion": fountain_motion, "storefront_captures": storefront_captures,
                      "physical_checks": physical, "motor_checks": motor.evidence if motor else None,
                      "camera_checks": camera},
            fail_on=("pageerror",),
        ) as run,
    ):
        launch_args = ["--enable-unsafe-webgpu"] if headless else []
        browser = run.launch(playwright, executable_path=str(CHROME), headless=headless, args=launch_args)
        page = run.new_page(browser, name="mall8-sortie-native", viewport={"width": 1280, "height": 720})
        if camera_checks:
            page.emulate_media(reduced_motion="no-preference")
        trace = Trace(page)
        response = page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        if response is None or response.status >= 400:
            raise AssertionError(f"Preview page unavailable: {url}")
        page.wait_for_function("document.body.dataset.cover === 'lifted'", timeout=120_000)
        expect_floor(trace, 8, variants)
        player = Player(page, trace, physical, motor)
        player.capture_pointer()
        if camera is not None:
            verify_camera(run, player, camera)
        if motor is not None:
            motor.capture(run, player, measure_frame_changes)
        play_route(run, player, trace, "reussite", variants,
                   visual_captures=visual_captures, art_poses=art_poses, atrium_poses=atrium_poses,
                   atrium_side_view=atrium_side_view, fountain_motion=fountain_motion,
                   storefront_captures=storefront_captures)

        if not skip_replay:
            checkpoint = len(trace.events)
            player.capture_pointer()
            page.keyboard.press("r", delay=90)
            trace.wait("RESET", checkpoint, reason="replay", **{"from": 0})
            expect_floor(trace, 8, variants, after=checkpoint)
            player.capture_pointer()
            play_route(run, player, trace, "rejeu", variants, fail_at_one=True)
        page.keyboard.press("Escape")
        page.wait_for_function("document.pointerLockElement === null", timeout=8_000)

    print(run.receipt_path)
    return run.status == "passed"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="URL of the already running Wasm preview")
    parser.add_argument("--output", required=True, type=Path, help="New evidence directory")
    parser.add_argument("--runner", required=True, help="Installed Python module exporting BrowserRun")
    parser.add_argument("--sequence", type=parse_sequence, default=DEFAULT_SEQUENCE,
                        help="Eight N/E/G/A tokens matching the staged UE command line")
    parser.add_argument("--skip-replay", action="store_true", help="Verify the successful route only")
    parser.add_argument("--visual-captures", action="store_true",
                        help="Also frame the anomalies, the atrium and the exit with player input")
    parser.add_argument("--art-captures", action="store_true",
                        help="Capture reproducible gallery, atrium, landing and exit views")
    parser.add_argument("--atrium-captures", action="store_true",
                        help="Walk to the extended atrium and capture its architecture and shaft")
    parser.add_argument("--atrium-side-view", action="store_true",
                        help="Also capture the west gallery at the established comparison pose")
    parser.add_argument("--fountain-motion", action="store_true",
                        help="Measure the rendered water change from three still-camera frames")
    parser.add_argument("--storefront-captures", action="store_true",
                        help="Also frame the west shop window and its gallery floor")
    parser.add_argument("--physical-checks", action="store_true",
                        help="Check reversible stairs, grounded landings, service vestibules, numerals and exit threshold")
    parser.add_argument("--motor-checks", action="store_true",
                        help="Verify hands-off rides, uphill input, the fixed-view motion series and the physical route")
    parser.add_argument("--camera-checks", action="store_true",
                        help="Measure the actual rendered camera, walking motion and stored stable mode")
    parser.add_argument("--headless", action="store_true",
                        help="Run Chrome with an isolated pointer and hardware rendering")
    args = parser.parse_args()
    passed = verify(args.url, args.output, import_module(args.runner).BrowserRun, args.sequence,
                    args.skip_replay, args.visual_captures, args.art_captures, args.atrium_captures,
                    args.atrium_side_view, args.fountain_motion, args.storefront_captures, args.physical_checks,
                    args.motor_checks, args.camera_checks, args.headless)
    raise SystemExit(0 if passed else 1)
