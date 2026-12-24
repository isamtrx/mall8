"""Verify the Mall8 column retrofit by walking the Unreal Wasm level in Chrome."""

import argparse
from importlib import import_module
from pathlib import Path

from verify_mall8_motor import MotorChecks
from verify_wasm_route import CHROME, Player, Trace, art_frame, expect_floor, sync_playwright


NORMAL = ("normal",) * 8
COURT_PILLARS_Y = (2645, 3585, 4525)


def walk(player, floor, *waypoints):
    for point in waypoints:
        player.walk_to(floor, point, tolerance=9)


def check_column_row(player, x, *, north):
    waypoints = (2500, 2645, 2790, 3440, 3585, 3730, 4380, 4525, 4670)
    if not north:
        waypoints = tuple(reversed(waypoints))
    player.look(8, 90 if north else -90, 0)
    checkpoint = len(player.trace.events)
    walk(player, 8, *((x, y) for y in waypoints))
    poses = [event.data for event in player.trace.events[checkpoint:] if event.matches("POSE", {"floor":8})]
    result = []
    for row in COURT_PILLARS_Y:
        passing = [pose for pose in poses if abs(float(pose["y"]) - row) <= 75]
        if not passing:
            raise AssertionError(f"Missing traversal evidence near atrium column row {row}")
        lateral = max(abs(float(pose["x"]) - x) for pose in passing)
        if lateral > 21:
            raise AssertionError(f"Could not keep to the straight gallery axis {x} at row {row}. Drift {lateral:.1f} cm.")
        result.append({"row_y": row, "axis_x": x, "max_lateral_cm": round(lateral, 2), "samples": len(passing)})
    return result


def check_closed_frontage(run, player, evidence, *, side, surface, y):
    west = side == "west"
    axis_x, stopped_x, yaw = (435, 357.5, 180) if west else (1715, 1802.5, 0)
    walk(player, 8, (axis_x, y))
    player.look(8, yaw, 0)
    MotorChecks.hold_key(player, "w", 0.85)
    path, pose, _ = art_frame(run, player, 8, f"structure-{side}-{surface}-stop", evidence["poses"])
    evidence["storefront_stops"].append({"side": side, "surface": surface, "expected_x": stopped_x,
                                        "observed_x": pose["x"], "image": path.name})
    if abs(pose["x"] - stopped_x) > 8:
        raise AssertionError(f"The {side} {surface} stopped the player at X{pose['x']}, expected {stopped_x}±8 cm.")
    walk(player, 8, (axis_x, y))


def check_atrium(run, player, evidence):
    poses = evidence["poses"]
    player.look(8, 0, -12.5)
    art_frame(run, player, 8, "structure-depart-8", poses)
    walk(player, 8, (-80, 0))
    art_frame(run, player, 8, "structure-chiffres-8-et-7", poses)
    walk(player, 8, (-305, 0), (-305, 817), (625, 817), (625, 2047), (1100, 2047))
    player.look(8, 90, 3)
    art_frame(run, player, 8, "structure-axes-atrium", poses)
    walk(player, 8, (555, 2047), (555, 2250), (435, 2250), (435, 2430))
    player.look_toward(8, 353, 2645, 35)
    art_frame(run, player, 8, "structure-raccord-plafond-ouest", poses)
    evidence["corridors"]["west"] = check_column_row(player, 435, north=True)
    check_closed_frontage(run, player, evidence, side="west", surface="vitrine", y=2880)
    check_closed_frontage(run, player, evidence, side="west", surface="rideau", y=3350)
    walk(player, 8, (435, 4800), (1715, 4800))
    evidence["corridors"]["east"] = check_column_row(player, 1715, north=False)
    player.look_toward(8, 1807, 2645, 36)
    art_frame(run, player, 8, "structure-raccord-plafond-est", poses)
    check_closed_frontage(run, player, evidence, side="east", surface="vitrine", y=3350)
    check_closed_frontage(run, player, evidence, side="east", surface="rideau", y=2880)


def check_exit(run, player, evidence):
    walk(player, 8, (1715, 2250), (1630, 2250), (1630, 2047), (625, 2047), (625, 817), (-305, 817),
         (-305, 0), (-148, 0))
    previous_action = None
    for floor in range(8, 0, -1):
        player.prepare(floor, previous_action)
        if floor == 1:
            walk(player, 1, (700, 1070))
            player.look(1, 0, -12.5)
            art_frame(run, player, 1, "structure-chiffre-0-depuis-le-1", evidence["poses"])
        previous_action, checkpoint = player.choose(floor, "normal")
        expect_floor(player.trace, floor - 1, NORMAL, after=checkpoint)
    walk(player, 0, (1500, 1070), (1620, 1120))
    player.look(0, 0, 0)
    art_frame(run, player, 0, "structure-pilastre-0-et-porte", evidence["poses"])

    checkpoint = len(player.trace.events)
    walk(player, 0, (1780, 1120))
    if player.trace.found("WIN", checkpoint):
        raise AssertionError("The exit validated before the player entered the vestibule")
    art_frame(run, player, 0, "structure-porte-franchie-rive-nord", evidence["poses"])
    player.walk_to(0, (1870, 1120), stop=lambda: player.trace.found("WIN", checkpoint))
    arrived = player.trace.wait("WIN", checkpoint, floor=0)
    evidence["exit"] = arrived.data


def verify(url, output, runner, include_exit, headless=False):
    evidence = {"poses": [], "corridors": {}, "storefront_stops": []}
    with sync_playwright() as playwright, runner(
        output, metadata={"url": url, "fixture": "N,N,N,N,N,N,N,N", "structure": evidence}
    ) as run:
        launch_args = ["--enable-unsafe-webgpu"] if headless else []
        browser = run.launch(playwright, executable_path=str(CHROME), headless=headless, args=launch_args)
        page = run.new_page(browser, name="mall8-structure", viewport={"width":1280, "height":720})
        trace = Trace(page)
        response = page.goto(url, wait_until="domcontentloaded", timeout=60_000)
        if response is None or response.status >= 400:
            raise AssertionError(f"Preview page unavailable: {url}")
        page.wait_for_function("document.body.dataset.cover === 'lifted'", timeout=120_000)
        expect_floor(trace, 8, NORMAL)
        player = Player(page, trace, {"landings":[]}, MotorChecks())
        player.capture_pointer()
        check_atrium(run, player, evidence)
        if include_exit:
            check_exit(run, player, evidence)
        page.keyboard.press("Escape")
        page.wait_for_function("document.pointerLockElement === null", timeout=8_000)
    print(run.receipt_path)
    return run.status == "passed"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="Address of the already running Wasm preview")
    parser.add_argument("--output", required=True, type=Path, help="New evidence directory")
    parser.add_argument("--runner", required=True, help="Installed Python module exporting BrowserRun")
    parser.add_argument("--exit", action="store_true", help="Continue to the exit and test the northern approach")
    parser.add_argument("--headless", action="store_true", help="Run Chrome with an isolated pointer")
    args = parser.parse_args()
    passed = verify(args.url, args.output, import_module(args.runner).BrowserRun, args.exit, args.headless)
    raise SystemExit(0 if passed else 1)
