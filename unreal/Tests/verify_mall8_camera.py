"""Check the first-person view against native telemetry during real input."""


def verify_camera(run, player, evidence):
    page, trace = player.page, player.trace

    def pose(after=0):
        return trace.wait("POSE", after=after, floor=8).data

    def walk_samples():
        checkpoint = len(trace.events)
        page.keyboard.down("s")
        try:
            page.wait_for_timeout(590)
        finally:
            page.keyboard.up("s")
        return [
            event.data for event in trace.events[checkpoint:]
            if event.matches("POSE", {"floor": 8, "grounded": 1, "belt": 0})
            and float(event.data["cam_speed"]) > 75
        ]

    stationary = pose()
    player.look(8, 92, -33)
    aimed = pose(len(trace.events))
    for angle, expected in (("yaw", 92), ("pitch", -33)):
        if abs(player.angle_delta(float(aimed[f"cam_{angle}"]), expected)) > 4:
            raise AssertionError(f"Final camera did not follow {angle}: {aimed}")
    if any(abs(float(aimed[axis]) - float(stationary[axis])) > 2.5 for axis in ("x", "y", "z")):
        raise AssertionError(f"Looking around displaced the player: {stationary}, {aimed}")
    if abs(float(aimed["cam_offset_z"])) > 0.01:
        raise AssertionError(f"Looking in place caused a walking offset: {aimed}")
    evidence["fixed_camera"] = {"start": stationary, "aimed": aimed}

    player.look(8, 0, -12.5)
    natural = walk_samples()
    if len(natural) < 2:
        raise AssertionError(f"No natural camera walking samples: {natural}")
    offsets = [abs(float(sample["cam_offset_z"])) for sample in natural]
    if max(offsets) < 0.08 or max(offsets) > 1.01:
        raise AssertionError(f"Unexpected walking displacement: {natural}")
    page.wait_for_timeout(350)
    settled = pose(len(trace.events))
    if abs(float(settled["cam_offset_z"])) > 0.01:
        raise AssertionError(f"Camera did not settle at rest: {settled}")

    player.walk_to(8, (-148, 0), tolerance=13)
    checkpoint = len(trace.events)
    page.keyboard.press("b")
    trace.wait("CAMERA", checkpoint, mode="steady")
    if page.evaluate("localStorage.getItem('mall8-natural-camera')") != "0":
        raise AssertionError("The stable camera mode was not saved")
    stable = walk_samples()
    if len(stable) < 2 or any(abs(float(sample["cam_offset_z"])) > 0.01 for sample in stable):
        raise AssertionError(f"Stable mode still adds walking displacement: {stable}")
    checkpoint = len(trace.events)
    page.keyboard.press("b")
    trace.wait("CAMERA", checkpoint, mode="natural")
    if page.evaluate("localStorage.getItem('mall8-natural-camera')") != "1":
        raise AssertionError("The natural camera mode was not saved")
    player.walk_to(8, (-148, 0), tolerance=13)
    evidence["natural"] = natural
    evidence["settled"] = settled
    evidence["stable"] = stable

    # Use the aisle behind the handrails before crossing to the storefront.
    for point in ((-210, 0), (-210, -395), (278, -395)):
        player.walk_to(8, point, tolerance=12)
    player.look(8, -31, -8)
    run.capture(page, "galerie-8-boutique")
    evidence["storefront"] = pose(len(trace.events))
    player.look(8, 0, -12.5)
    for point in ((-210, -395), (-210, 0), (-148, 0)):
        player.walk_to(8, point, tolerance=12)
