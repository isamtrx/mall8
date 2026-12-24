from Mall8Atrium import build_court_abyss, build_court_fountain, build_court_level, build_court_roof
from Mall8Exit import build_bench, build_directory, build_exit, build_showcase, build_shutter, detail
from Mall8Gallery import build_fluorescent_fixture
from Mall8Service import build_service_connector, service_wall_sections
from Mall8Storefronts import storefront


WEST, EAST = 480, 1710
SOUTH, NORTH = 690, 2110
HOLE_WEST, HOLE_EAST = 780, 1340
HOLE_SOUTH, HOLE_NORTH = 920, 1830
FLOOR_HEIGHT = 320
MOUTH_HALF_WIDTH = 119
PALE = (230, 226, 210)
DARK = (2, 15, 17)


def floor_height(floor):
    return FLOOR_HEIGHT * (floor - 7)


def flight(floor):
    if floor % 2:
        return HOLE_WEST, HOLE_EAST, 1070, 0
    return HOLE_EAST, HOLE_WEST, 1660, 180


def deck(box, label, region, z, surface, *, collision=True, hidden=False):
    west, east, south, north = region
    return box(label, ((west + east) / 2, (south + north) / 2, z - 20),
               (east - west, north - south, 40), surface, collision=collision,
               hidden=hidden, cast_shadow=False)


def side_wall(box, label, start, end, z, surface, height=310):
    x0, y0 = start
    x1, y1 = end
    center = ((x0 + x1) / 2, (y0 + y1) / 2, z + height / 2)
    return box(label, center, (abs(x1 - x0) or 18, abs(y1 - y0) or 18, height), surface)


def guardrail(box, post, label, start, end, z, surfaces, *, post_spacing=None, handrail_material=None):
    x0, y0 = start
    x1, y1 = end
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    center = ((x0 + x1) / 2, (y0 + y1) / 2)
    box(f"Collision {label}", (*center, z + 78), (dx or 5, dy or 5, 156),
        hidden=True, cast_shadow=False)
    box(f"Vitrage {label}", (*center, z + 53), (dx or 1.4, dy or 1.4, 101),
        surfaces["glass"], collision=False, cast_shadow=False)
    post(f"Main courante {label}", (x0, y0, z + 106), (x1, y1, z + 106), 3.0,
         surfaces["frame"] if handrail_material is None else handrail_material)
    post(f"Lisse basse {label}", (x0, y0, z + 5), (x1, y1, z + 5), 1.85, surfaces["frame"])
    if post_spacing:
        panels = max(1, round(max(dx, dy) / post_spacing))
        post_positions = ((index + 0.5) / panels for index in range(panels))
    else:
        post_positions = (0.22, 0.50, 0.78) if max(dx, dy) >= 530 else (0.5,)
    for t in post_positions:
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        post(f"Montant {label}", (x, y, z), (x, y, z + 106), 2.1, surfaces["frame"])


def gaps_at(floor, edge):
    lanes = []
    if 1 <= floor <= 7:
        start, _, lane, _ = flight(floor)
        if start == edge:
            lanes.append(lane)
    if 1 <= floor < 7:
        _, end, lane, _ = flight(floor + 1)
        if end == edge:
            lanes.append(lane)
    return sorted(lanes)


def ring_side_wall_sections(floor):
    continuous = ((SOUTH, NORTH),)
    if floor == 8:
        return ((946, NORTH),), continuous
    if floor == 0:
        return service_wall_sections(floor, SOUTH, NORTH), ((SOUTH, 964), (1176, NORTH))
    if floor % 2:
        return service_wall_sections(floor, SOUTH, NORTH), continuous
    return continuous, service_wall_sections(floor, SOUTH, NORTH)


def build_ring(box, post, spot, surfaces, floor):
    z = floor_height(floor)
    label = f"Atrium {floor}"
    stone = surfaces["gallery_floor"]
    wall = surfaces["wall"]
    for zone, region in (
        ("ouest", (WEST, HOLE_WEST + 2, SOUTH, NORTH)),
        ("est", (HOLE_EAST - 2, EAST, SOUTH, NORTH)),
        ("sud", (HOLE_WEST, HOLE_EAST, SOUTH, HOLE_SOUTH)),
        ("nord", (HOLE_WEST, HOLE_EAST, HOLE_NORTH, NORTH)),
    ):
        deck(box, f"{label} balcon {zone}", region, z, stone)
        if floor > 0:
            west, east, south, north = region
            box(f"{label} sous-face acoustique {zone}",
                ((west + east) / 2, (south + north) / 2, z - 40.7),
                (east - west, north - south, 1.4), surfaces["ceiling"],
                collision=False, cast_shadow=False)

    if floor > 0:
        edge_z = z - 20
        for edge_x in (HOLE_WEST + 2.7, HOLE_EAST - 2.7):
            box(f"{label} chant de dalle à l’about",
                (edge_x, (HOLE_SOUTH + HOLE_NORTH) / 2, edge_z),
                (1.2, HOLE_NORTH - HOLE_SOUTH + 3, 39.9), wall,
                collision=False, cast_shadow=False)
        for edge_y in (HOLE_SOUTH + 0.7, HOLE_NORTH - 0.7):
            box(f"{label} chant de dalle latéral",
                ((HOLE_WEST + HOLE_EAST) / 2, edge_y, edge_z),
                (HOLE_EAST - HOLE_WEST + 3, 1.2, 39.9), wall,
                collision=False, cast_shadow=False)

    south_walls = ((WEST, 705), (925, EAST)) if floor == 7 else ((WEST, EAST),)
    west_walls, east_walls = ring_side_wall_sections(floor)
    for start, end in south_walls:
        side_wall(box, f"{label} mur sud", (start, SOUTH), (end, SOUTH), z, wall)
    for start, end in west_walls:
        side_wall(box, f"{label} mur ouest", (WEST, start), (WEST, end), z, wall)
    for start, end in east_walls:
        side_wall(box, f"{label} mur est", (EAST, start), (EAST, end), z, wall)

    if floor:
        for side in (HOLE_SOUTH, HOLE_NORTH):
            guardrail(box, post, f"{label} rive {side}", (HOLE_WEST, side), (HOLE_EAST, side), z, surfaces)
        for edge in (HOLE_WEST, HOLE_EAST):
            ends = [(HOLE_SOUTH, HOLE_NORTH)]
            cursor = HOLE_SOUTH
            gaps = gaps_at(floor, edge)
            if gaps:
                ends = []
                for lane in gaps:
                    ends.append((cursor, lane - MOUTH_HALF_WIDTH))
                    cursor = lane + MOUTH_HALF_WIDTH
                ends.append((cursor, HOLE_NORTH))
            for start, end in ends:
                guardrail(box, post, f"{label} about {edge}", (edge, start), (edge, end), z, surfaces)

    for x, y in ((610, 1060), (610, 1700), (1520, 1110), (1520, 1720)):
        build_fluorescent_fixture(box, surfaces, f"{label} cassette", x, y, z + 276, 56, 49)
    for x, y in ((610, 1260), (1520, 1510)):
        spot(f"{label} éclairage du balcon", (x, y, z + 266), 1900, 480, outer=62)


def dress_ring(box, post, spot, surfaces, floor):
    z = floor_height(floor)
    exposure = 1 if floor % 2 == 0 else -1
    front = EAST - 62 if exposure == 1 else WEST + 62
    opposite = WEST + 22 if exposure == 1 else EAST - 22
    showcase_y = 1715 if floor % 2 else 1420
    shutter_y = 1715 if floor == 0 else 1438
    build_showcase(box, post, spot, surfaces, f"Vitrine chaude du niveau {floor}", front, showcase_y, z,
                   direction=exposure, width=118, depth=49)
    build_shutter(box, surfaces, f"Commerce fermé du niveau {floor}", opposite, shutter_y, z, 183,
                  direction=-exposure)
    detail(box, "Bandeau alu de la vitrine", (front - exposure, showcase_y, z + 249),
           (10, 128, 37), surfaces["trim"])
    west_walls, east_walls = ring_side_wall_sections(floor)
    plinths = [("ouest", WEST + 11, west_walls)]
    if floor > 0:
        plinths.append(("est", EAST - 11, east_walls))
    for side, x, sections in plinths:
        for near, far in sections:
            near = max(near, SOUTH + 8.5)
            far = min(far, NORTH - 8.5)
            detail(box, f"Plinthe {side} de balcon", (x, (near + far) / 2, z + 6),
                   (3, far - near, 12), surfaces["steel"])

    pilasters = [(EAST - 18, 1828)]
    if floor < 8:
        pilasters.append((WEST + 18, 820))
    pillar_height = 308.0 if floor == 8 else 280.0
    for x, y in pilasters:
        post("Pilastre circulaire de l’atrium", (x, y, z), (x, y, z + pillar_height), 27, surfaces["column"],
             collision=True)
        post("Plinthe circulaire de l’atrium", (x, y, z), (x, y, z + 12), 28.5, surfaces["steel"])
    if floor in (0, 4, 7):
        build_bench(box, surfaces, WEST + 72, 1962, z, 137)
        build_directory(box, surfaces, WEST + 13, 1847, z, direction=-1)


def build_connections(box, spot, sign, surfaces):
    floor7 = floor_height(7)
    floor8 = floor_height(8)
    wall = surfaces["wall"]
    stone = surfaces["gallery_floor"]
    trim = surfaces["trim"]
    ceiling = surfaces["ceiling"]

    deck(box, "Coursive du 8 vers l’atrium", (-412, 490, 687, 947), floor8, stone)
    side_wall(box, "Coursive du 8 rive nord", (-412, 947), (480, 947), floor8, wall)
    side_wall(box, "Coursive du 8 rive ouest", (-421, 695), (-421, 947), floor8, wall)
    box("Coursive du 8 plafond", (38.5, 817, 640), (903, 260, 24), ceiling,
        collision=False, cast_shadow=False)
    box("Coursive du 8 diffuseur", (-250, 806, 625), (63, 48, 3), surfaces["white"],
        collision=False, cast_shadow=False)
    spot("Coursive du 8 éclairage", (-250, 806, 605), 1600, 444, outer=64)
    box("Entrée de l’atrium depuis le 8", (-302, 679, 545), (184, 4, 36), trim, collision=False)
    sign("ATRIUM", (-302, 675.9, 545), -90, 23, PALE)

    deck(box, "Coursive du 7 vers l’atrium", (705, 925, 545, 695), floor7, stone)
    side_wall(box, "Coursive du 7 rive ouest", (703, 550), (703, SOUTH), floor7, wall, height=272)
    side_wall(box, "Coursive du 7 rive est", (927, 550), (927, SOUTH), floor7, wall, height=272)
    box("Coursive du 7 plafond", (815, 621, 277), (220, 152, 14), ceiling,
        collision=False, cast_shadow=False)
    box("Entrée de l’atrium depuis le 7", (815, 536, 232), (201, 4, 32), trim, collision=False)
    sign("ATRIUM  /  ESCALIERS", (815, 533.2, 232), -90, 15, PALE)
    box("Direction des escalators au palier 7", (989, 345, 222), (7, 152, 32), trim,
        collision=False, cast_shadow=False)
    sign("ESCALIERS  >", (984.5, 345, 222), 180, 17, PALE)
    spot("Coursive du 7 éclairage", (812, 625, 256), 1450, 300, outer=66)


def build_route(surfaces, *, box, post, spot, escalator, sign, figure, mark, spawn_point, trigger,
                return_arrival, planter=None):
    build_connections(box, spot, sign, surfaces)
    for floor in range(8, -1, -1):
        z = floor_height(floor)
        build_ring(box, post, spot, surfaces, floor)
        build_service_connector(box, spot, sign, deck, trigger, return_arrival, surfaces, floor, z)
        dress_ring(box, post, spot, surfaces, floor)
        build_court_level(box, post, spot, deck, side_wall, guardrail, surfaces, floor, z, WEST, EAST,
                          figure=figure, planter=planter)
        storefront(box, spot, figure, surfaces, f"Commerce du fond {floor}", (1110, 5005),
                   290, z, "upper", 1, display=floor in (0, 4, 8))
        storefront(box, spot, figure, surfaces, f"Rideau du fond {floor}", (504, 5001),
                   238, z, "upper", 1)
        if floor > 0:
            for x in (627, 1547):
                top = z + (309 if floor == 8 else 279)
                post("Suspente de la plaque atrium", (x, 1936, z + 244), (x, 1936, top),
                     0.85, surfaces["steel"])
                detail(box, "Plaque d’accès à l’atrium", (x, 1936, z + 228), (147, 5, 32), surfaces["trim"])
                sign("ATRIUM", (x, 1932.7, z + 228), -90, 21, PALE)

    box("Verrière et plafond de l’atrium", ((WEST + EAST) / 2, (SOUTH + NORTH) / 2, 640),
        (EAST - WEST, NORTH - SOUTH, 24), surfaces["ceiling"], collision=False, cast_shadow=False)
    build_court_roof(box, surfaces, 640)
    ground = floor_height(0)
    deck(box, "RDC sous les escalators", (HOLE_WEST, HOLE_EAST, HOLE_SOUTH, HOLE_NORTH),
         ground, surfaces["gallery_floor"])
    build_court_fountain(box, post, spot, deck, mark, surfaces, ground)
    build_court_abyss(box, mark, surfaces, ground)
    exit_numeral = build_exit(box, post, spot, sign, trigger, deck, side_wall, surfaces, ground, EAST,
                              planter=planter)

    spawn_point(8, (-148, 0, 431))
    trigger("Descend.8", (670, 0, 91), (34, 111, 92))
    trigger("Ascend.8", (-100, 0, 411), (24, 104, 92))
    mark(figure(1, (-16, 49, 320), 180), "Mall8.Mannequin.8", hidden=True)
    spawn_point(0, (1488, 1070, floor_height(0) + 111), pitch=0)

    for floor in range(7, 0, -1):
        start, end, lane, yaw = flight(floor)
        direction = 1 if yaw == 0 else -1
        z = floor_height(floor)
        lower = floor_height(floor - 1)
        escalator(surfaces, (start, lane, lower), yaw, flight_id=floor)
        spawn_point(floor, (start - 146 * direction, lane, z + 111), yaw=yaw)
        trigger(f"Descend.{floor}", (end + 108 * direction, lane, lower + 91), (32, 111, 92))
        trigger(f"Ascend.{floor}", (start - 100 * direction, lane, z + 91), (24, 104, 92))
        mark(figure(floor % 3, (start - 22 * direction, lane + 54, z), (yaw + 180) % 360),
             f"Mall8.Mannequin.{floor}", hidden=True)

        numeral = exit_numeral
        if floor > 1:
            pillar_x = EAST - 15 if direction > 0 else WEST + 15
            pillar_y = lane + (128 if direction > 0 else -112)
            post(f"Pilastre en bas du {floor}", (pillar_x, pillar_y, lower),
                 (pillar_x, pillar_y, lower + 280), 33, surfaces["column"], collision=True)
            numeral = sign(str(floor - 1), (pillar_x - 34 * direction, pillar_y, lower + 132),
                           (yaw + 180) % 360, 84, DARK)
        mark(numeral, f"Mall8.Repeat.{floor}")
        board_x = start - 55 * direction
        board_y = lane - 165
        for offset in (-55, 55):
            post("Suspente de la plaque de direction", (board_x, board_y + offset, z + 245),
                 (board_x, board_y + offset, z + 280), 0.9, surfaces["steel"])
        box("Plaque de direction", (board_x, board_y, z + 228), (5, 151, 34),
            surfaces["trim"], collision=False)
        sign("SORTIE", (board_x - 3.2 * direction, board_y, z + 228),
             (yaw + 180) % 360, 23, PALE)
