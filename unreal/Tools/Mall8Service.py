from Mall8Gallery import build_fluorescent_fixture


HALF_MOUTH = 94
SECOND_MOUTH = 344
INNER_DEPTH = 96
OUTER_DEPTH = 292
TURN_DEPTH = (INNER_DEPTH + OUTER_DEPTH) / 2
RETURN_POSITION = 168
ARRIVAL_POSITION = 136


def service_layout(floor):
    if floor == 8:
        return -529, 0, -1
    if floor == 0 or floor % 2:
        return 480, 1070, -1
    return 1710, 1660, 1


def service_wall_sections(floor, start, end):
    _, lane, _ = service_layout(floor)
    return (
        (start, lane - HALF_MOUTH),
        (lane + HALF_MOUTH, lane + SECOND_MOUTH - HALF_MOUTH),
        (lane + SECOND_MOUTH + HALF_MOUTH, end),
    )


def build_service_connector(box, spot, sign, deck, trigger, return_arrival, surfaces, floor, z):
    wall_x, lane, direction = service_layout(floor)
    label = f"Sas de service du {floor}"
    stone = surfaces["service_floor"]
    wall = surfaces["service_wall"]
    steel = surfaces["steel"]
    trim = surfaces["trim"]
    pale = (230, 226, 210)

    def x(depth):
        return wall_x + direction * depth

    def room(name, depth_start, depth_end, near, far):
        west, east = sorted((x(depth_start), x(depth_end)))
        deck(box, f"{label} sol {name}", (west, east, near, far), z, stone)
        box(f"{label} plafond {name}", ((west + east) / 2, (near + far) / 2, z + 287),
            (east - west, far - near, 22), wall, collision=False, cast_shadow=False)

    def cross_wall(name, depth_start, depth_end, y):
        west, east = sorted((x(depth_start), x(depth_end)))
        box(f"{label} mur {name}", ((west + east) / 2, y, z + 141),
            (east - west, 12, 282), wall)

    def side_wall(name, depth, near, far):
        box(f"{label} mur {name}", (x(depth), (near + far) / 2, z + 141),
            (12, far - near, 282), wall)

    first_end = lane + HALF_MOUTH
    second_start = lane + SECOND_MOUTH - HALF_MOUTH
    second_end = lane + SECOND_MOUTH + HALF_MOUTH
    near = lane - HALF_MOUTH
    room("entrée", -12, OUTER_DEPTH, near, first_end)
    room("transfert", INNER_DEPTH, OUTER_DEPTH, first_end, second_start)
    room("sortie", -12, OUTER_DEPTH, second_start, second_end)
    cross_wall("extérieur de l’entrée", -9, OUTER_DEPTH + 12, near - 6)
    cross_wall("angle de l’entrée", -9, INNER_DEPTH, first_end + 6)
    cross_wall("angle de sortie", -9, INNER_DEPTH, second_start - 6)
    cross_wall("extérieur de la sortie", -9, OUTER_DEPTH + 12, second_end + 6)
    side_wall("aveugle du transfert", INNER_DEPTH - 6, first_end, second_start)
    side_wall("du fond", OUTER_DEPTH + 6, near - 12, second_end + 12)

    for portal, y in (("entrée", lane), ("sortie", lane + SECOND_MOUTH)):
        box(f"{label} linteau {portal}", (x(0), y, z + 272), (29, 2 * HALF_MOUTH, 82), wall)
        for side in (-1, 1):
            box(f"{label} huisserie {portal}", (x(-1), y + side * (HALF_MOUTH + 3), z + 116),
                (26, 6, 232), steel, collision=False, cast_shadow=False)
    for depth, y in ((98, lane), (TURN_DEPTH, lane + RETURN_POSITION),
                     (TURN_DEPTH, lane + SECOND_MOUTH), (98, lane + SECOND_MOUTH)):
        build_fluorescent_fixture(box, surfaces, label, x(depth), y, z + 274, 47, 42)
        spot(f"{label} éclairage", (x(depth), y, z + 266), 1900, 344, outer=59)

    box(f"{label} repère du coude de sortie", (x(TURN_DEPTH), second_end - 3.3, z + 218),
        (130, 6.6, 33), trim, collision=False, cast_shadow=False)
    sign("GALERIE", (x(TURN_DEPTH), second_end - 7, z + 218), -90, 19, pale)
    if floor > 0:
        box(f"{label} plaque demi-tour", (x(-16), lane, z + 249), (5, 151, 33), trim,
            collision=False, cast_shadow=False)
        sign("DEMI-TOUR", (x(-19), lane, z + 249), 0 if direction == -1 else 180, 21, pale)
        trigger(f"Return.{floor}", (x(TURN_DEPTH), lane + RETURN_POSITION, z + 91), (98, 6, 92))
    if floor < 8:
        return_arrival(floor, (x(TURN_DEPTH), lane + ARRIVAL_POSITION, z + 98.15), yaw=90)
