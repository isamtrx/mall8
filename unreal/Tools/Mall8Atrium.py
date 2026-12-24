import math

from Mall8Exit import detail


COURT_WEST, COURT_EAST = 650, 1550
COURT_NEAR, COURT_FAR = 2110, 4710
OUTER_WEST, OUTER_EAST, OUTER_FAR = 260, 1900, 5030
FOUNTAIN_X, FOUNTAIN_Y = 1100, 3800
COURT_X, COURT_Y = 1100, 3410
SIDE_FIXTURE_Y = (2380, 3220, 4160)
BAY_PITCH = 470
BAY_CENTERS = tuple(2410 + BAY_PITCH * index for index in range(6))
TEXTILE_BAYS = ((8, -1, 3820), (5, 1, 3820))


def build_shop_window(box, post, spot, figure, planter, surfaces, label, x, front, y, z,
                      direction, floor, homeware):
    glass_width = BAY_PITCH - 11
    back = x + direction * 77
    depth = abs(back - front)
    center_x = (back + front) / 2
    detail(box, f"{label} doublage de vitrine", (back - direction * 8, y, z + 118),
           (5, glass_width, 228), surfaces["wall"])
    detail(box, f"{label} vitrage", (front, y, z + 119), (1.1, glass_width, 226), surfaces["shop_glass"])
    detail(box, f"{label} joint central de vitrine", (front, y, z + 119),
           (1.9, 2.4, 227), surfaces["steel"])
    for offset in (-glass_width / 2, glass_width / 2):
        detail(box, f"{label} retour de vitrine", (center_x, y + offset, z + 118),
               (depth, 5, 226), surfaces["wall"])
    detail(box, f"{label} faux plafond de vitrine", (center_x, y, z + 232),
           (depth, glass_width, 4), surfaces["frame"])
    detail(box, f"{label} plateau d’exposition", (center_x, y, z + 7),
           (depth - 1, glass_width, 14), surfaces["plinth"])

    if (floor, direction, y) not in TEXTILE_BAYS:
        figure_yaw = 0 if direction == -1 else 180
        prop_x = x + direction * 22
        figure(floor % 3, (prop_x, y - 104, z + 14), figure_yaw + 8)
        if homeware and planter is not None:
            detail(box, f"{label} socle en pierre", (prop_x, y + 102, z + 27),
                   (65, 81, 26), surfaces["plinth"])
            planter((prop_x, y + 102, z + 40), 0.61)
        else:
            figure((floor + 1) % 3, (prop_x + direction * 12, y + 102, z + 14), figure_yaw - 12)

    track_x = front + direction * 21
    detail(box, f"{label} rail d’éclairage", (track_x, y, z + 228.8),
           (4.5, glass_width - 48, 3.2), surfaces["frame"])
    for offset in (-104, 104):
        head_y = y + offset
        head = (track_x + direction * 2.1, head_y, z + 218)
        post(f"{label} tête de projecteur", (track_x, head_y, z + 227.4),
             head, 3.4, surfaces["steel"])
        post(f"{label} lentille de projecteur", head,
             (head[0] + direction * 0.36, head_y, z + 216.4), 2.6, surfaces["marker"])
        spot(f"{label} éclairage de vitrine", (head[0], head_y, z + 216),
             2050, 312, pitch=-76, yaw=(180 if direction == -1 else 0),
             outer=50, tint=(1.0, 0.83, 0.62))


def build_shopfronts(box, post, spot, figure, planter, surfaces, label, x, z, direction, floor):
    front = x - direction * 47
    length = BAY_PITCH * len(BAY_CENTERS)
    center_y = (BAY_CENTERS[0] + BAY_CENTERS[-1]) / 2
    detail(box, f"{label} bandeau des commerces", (front, center_y, z + 251),
           (9, length, 37), surfaces["trim"])
    detail(box, f"{label} linteau des commerces", (front + direction * 14, center_y, z + 231),
           (39, length, 5), surfaces["frame"])
    detail(box, f"{label} seuil des commerces", (front + direction * 22, center_y, z + 5),
           (53, length, 10), surfaces["frame"])
    first_jamb = BAY_CENTERS[0] - BAY_PITCH / 2
    box(f"{label} collision au nu des boutiques", (front, center_y, z + 134.5),
        (1.0, length, 269.0), hidden=True, cast_shadow=False)
    for index in range(len(BAY_CENTERS) + 1):
        y = first_jamb + BAY_PITCH * index
        detail(box, f"{label} montant des commerces", (front, y, z + 135),
               (9, 9.5, 269), surfaces["steel"])
    display_bays = (1, 3) if (floor + (direction == 1)) % 2 == 0 else (2, 4)
    for index, y in enumerate(BAY_CENTERS):
        if index in display_bays:
            build_shop_window(box, post, spot, figure, planter, surfaces, label, x, front, y, z,
                              direction, floor, homeware=index == display_bays[1])
        else:
            detail(box, f"{label} rideau métallique", (front + direction * 4.7, y, z + 120),
                   (3.4, BAY_PITCH - 8, 221), surfaces["shutter"])


def build_court_fixture(box, post, surfaces, label, x, y, z, floor):
    detail(box, f"{label} boîtier de cassette", (x, y, z + 277.6), (69, 54, 3.4), surfaces["frame"])
    detail(box, f"{label} diffuseur de cassette", (x, y, z + 276), (64, 49, 1.6), surfaces["white"])
    if floor == 8:
        for offset in (-18, 18):
            post(f"{label} suspente de cassette", (x, y + offset, z + 279),
                 (x, y + offset, z + 309), 0.8, surfaces["steel"])


def build_court_end_lamps(box, spot, surfaces, label, z):
    for x in (810, 1370):
        detail(box, f"{label} applique de fond", (x, 5014, z + 220), (21, 14.6, 12), surfaces["steel"])
        detail(box, f"{label} verre d’applique", (x, 5005.9, z + 217.1), (16, 2, 5.2), surfaces["marker"])
        spot(f"{label} lumière de l’applique", (x, 4983, z + 228), 2820, 315, pitch=-62,
             yaw=90, outer=52, tint=(1.0, 0.86, 0.71))


def build_court_level(box, post, spot, deck, side_wall, guardrail, surfaces, floor, z, old_west,
                      old_east, *, figure, planter=None):
    label = f"Grand atrium {floor}"
    stone, wall = surfaces["gallery_floor"], surfaces["atrium_wall"]
    for name, region in (
        ("ouest", (OUTER_WEST, COURT_WEST, COURT_NEAR, COURT_FAR)),
        ("est", (COURT_EAST, OUTER_EAST, COURT_NEAR, COURT_FAR)),
        ("fond", (OUTER_WEST, OUTER_EAST, COURT_FAR, OUTER_FAR)),
    ):
        deck(box, f"{label} sol {name}", region, z, stone)
        if floor > 0:
            west, east, near, far = region
            detail(box, f"{label} sous-face {name}",
                   ((west + east) / 2, (near + far) / 2, z - 40.7),
                   (east - west, far - near, 1.4), surfaces["ceiling"])

    for start, end in (
        ((OUTER_WEST, OUTER_FAR), (OUTER_EAST, OUTER_FAR)),
        ((OUTER_WEST, COURT_NEAR), (old_west - 8, COURT_NEAR)),
        ((old_east + 8, COURT_NEAR), (OUTER_EAST, COURT_NEAR)),
    ):
        side_wall(box, f"{label} mur de galerie", start, end, z, wall, height=322)

    if floor > 0:
        for side, start, end in (
            ("proche", (COURT_WEST, COURT_NEAR), (COURT_EAST, COURT_NEAR)),
            ("ouest", (COURT_WEST, COURT_NEAR), (COURT_WEST, COURT_FAR)),
            ("est", (COURT_EAST, COURT_NEAR), (COURT_EAST, COURT_FAR)),
            ("fond", (COURT_WEST, COURT_FAR), (COURT_EAST, COURT_FAR)),
        ):
            guardrail(box, post, f"{label} rive {side}", start, end, z, surfaces,
                      post_spacing=209, handrail_material=surfaces["steel"])
            x, y = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2
            span = (abs(end[0] - start[0]) or 3.2, abs(end[1] - start[1]) or 3.2)
            detail(box, f"{label} bandeau de balcon {side}", (x, y, z - 22),
                   (*span, 41), surfaces["atrium_fascia"])
            detail(box, f"{label} profil inférieur {side}", (x, y, z - 38),
                   (span[0] + 1.5, span[1] + 1.5, 3.5), surfaces["steel"])

    facade_near = BAY_CENTERS[0] - BAY_PITCH / 2
    facade_far = BAY_CENTERS[-1] + BAY_PITCH / 2
    wall_y = (COURT_NEAR + OUTER_FAR) / 2
    for outer, direction in ((OUTER_WEST, -1), (OUTER_EAST, 1)):
        box(f"{label} collision du mur de galerie", (outer, wall_y, z + 161),
            (18, OUTER_FAR - COURT_NEAR, 322), hidden=True, cast_shadow=False)
        detail(box, f"{label} fond de galerie des commerces", (outer + direction * 61, wall_y, z + 161),
               (18, OUTER_FAR - COURT_NEAR, 322), wall)
        for near, far in ((COURT_NEAR, facade_near), (facade_far, OUTER_FAR)):
            detail(box, f"{label} retour maçonné des commerces",
                   (outer + direction * 28, (near + far) / 2, z + 161),
                   (74, far - near, 322), wall)
        build_shopfronts(box, post, spot, figure, planter, surfaces, label, outer - 16 * direction,
                         z, direction, floor)
    # The upper ceiling is the mall shell. Lower shafts meet the next deck.
    pillar_height = 308.0 if floor == 8 else 280.0
    for x in (353, 1807):
        for y in (2645, 3585, 4525):
            post(f"{label} pilier", (x, y, z), (x, y, z + pillar_height), 29, surfaces["column"],
                 collision=True)
            post(f"{label} plinthe de pilier", (x, y, z), (x, y, z + 12), 30, surfaces["steel"])

    for x in (430, 1738):
        for y in SIDE_FIXTURE_Y:
            build_court_fixture(box, post, surfaces, label, x, y, z, floor)
            spot(f"{label} éclairage de la galerie", (x, y, z + 265), 2520, 514, outer=64)
    for x in (720, 1470):
        build_court_fixture(box, post, surfaces, label, x, 4875, z, floor)
        spot(f"{label} éclairage de fond", (x, 4875, z + 265), 2480, 509, outer=64)
    build_court_end_lamps(box, spot, surfaces, label, z)


def build_court_roof(box, surfaces, z):
    center_y = (COURT_NEAR + OUTER_FAR) / 2
    for west, east, near, far in (
        (OUTER_WEST, COURT_WEST, COURT_NEAR, OUTER_FAR),
        (COURT_EAST, OUTER_EAST, COURT_NEAR, OUTER_FAR),
        (COURT_WEST, COURT_EAST, COURT_FAR, OUTER_FAR),
    ):
        detail(box, "Plafond périphérique du grand atrium", ((west + east) / 2, (near + far) / 2, z),
               (east - west, far - near, 24), surfaces["ceiling"])
    dark = surfaces["frame"]
    detail(box, "Ciel derrière la verrière", (COURT_X, center_y, z + 225),
           (COURT_EAST - COURT_WEST + 80, OUTER_FAR - COURT_NEAR + 32, 24), surfaces["outside_sky"])
    for x in (COURT_WEST, COURT_EAST):
        detail(box, "Costière longitudinale", (x, COURT_Y, z + 101),
               (24, COURT_FAR - COURT_NEAR + 12, 226), dark)
    for y in (COURT_NEAR, COURT_FAR):
        detail(box, "Pignon de verrière", (COURT_X, y, z + 101),
               (COURT_EAST - COURT_WEST + 18, 24, 226), dark)

    nodes = ((650, 48), (766, 127), (919, 173), (1100, 191), (1281, 173), (1434, 127), (1550, 48))
    for (x0, h0), (x1, h1) in zip(nodes, nodes[1:]):
        slope = (h1 - h0) / (x1 - x0)
        tilt = math.degrees(math.atan(slope))
        length = math.hypot(x1 - x0, h1 - h0)
        center = ((x0 + x1) / 2, COURT_Y, z + (h0 + h1) / 2)
        box("Verre cintré de la verrière", center, (length + 4, COURT_FAR - COURT_NEAR, 1.2),
            surfaces["glass"], pitch=tilt, collision=False, cast_shadow=False)
        detail(box, "Longeron de la verrière", (x0, COURT_Y, z + h0),
               (4.4, COURT_FAR - COURT_NEAR, 5.6), surfaces["steel"])
        for y in range(2285, 4701, 419):
            box("Arceau de la verrière", (center[0], y, center[2]), (length + 5, 7.5, 9.0),
                dark, pitch=tilt, collision=False, cast_shadow=False)


def build_court_fountain(box, post, spot, deck, mark, surfaces, z):
    hole = (COURT_WEST, COURT_EAST, COURT_NEAR, COURT_FAR)
    normal_tags = tuple(f"Mall8.AtriumBottom.{floor}" for floor in range(1, 9))
    deck(box, "RDC collision sous le grand atrium", hole, z, None, hidden=True)
    mark(deck(box, "RDC dallage du grand atrium", hole, z, surfaces["gallery_floor"], collision=False),
         *normal_tags)
    for label, low, high, radius, surface, collision in (
        ("Anneau de pierre incrusté", 0.15, 0.55, 252, "trim", False),
        ("Margelle de la fontaine", 0.5, 35, 223, "atrium_basin", True),
        ("Eau de la fontaine", 35, 36, 206, "atrium_water", False),
        ("Socle du jet de fontaine", 36, 48, 17, "plinth", False),
        ("Jet central de la fontaine", 48, 115, 2.5, "atrium_jet", False),
    ):
        made = post(label, (FOUNTAIN_X, FOUNTAIN_Y, z + low), (FOUNTAIN_X, FOUNTAIN_Y, z + high),
                    radius, surfaces[surface], collision=collision)
        mark(made, *normal_tags)
    for degrees in range(0, 360, 60):
        angle = math.radians(degrees)
        dx, dy = math.cos(angle), math.sin(angle)
        curve = ((18, 46), (32, 74), (53, 81), (72, 66), (87, 36))
        for (r0, h0), (r1, h1) in zip(curve, curve[1:]):
            jet = post("Arc d’eau de la fontaine", (FOUNTAIN_X + r0 * dx, FOUNTAIN_Y + r0 * dy, z + h0),
                       (FOUNTAIN_X + r1 * dx, FOUNTAIN_Y + r1 * dy, z + h1), 0.91, surfaces["atrium_jet"])
            mark(jet, *normal_tags)
    for offset in (-237, 237):
        x = FOUNTAIN_X + offset
        spot("Éclairage de la fontaine", (x, FOUNTAIN_Y, z + 282), 5100, 555, pitch=-61,
             yaw=0 if offset < 0 else 180, outer=40, tint=(0.80, 0.89, 0.95))


def build_court_abyss(box, mark, surfaces, z):
    tags = tuple(f"Mall8.Atrium.{floor}" for floor in range(1, 9))
    for x in (COURT_WEST - 31, COURT_EAST + 31):
        mark(box("Paroi latérale du puits profond", (x, COURT_Y, z - 1030), (27, 2690, 2110),
                 surfaces["trim"], collision=False, cast_shadow=False), *tags, hidden=True)
    for y in (COURT_NEAR - 31, COURT_FAR + 31):
        mark(box("Paroi de fond du puits profond", (COURT_X, y, z - 1030), (974, 27, 2110),
                 surfaces["trim"], collision=False, cast_shadow=False), *tags, hidden=True)
    for index in range(1, 7):
        level = z - index * 320
        wall_surface = surfaces["steel"] if index < 3 else surfaces["frame"]
        for x in (COURT_WEST + 23, COURT_EAST - 23):
            mark(box("Coursive latérale du puits profond", (x, COURT_Y, level + 29), (78, 2601, 58),
                     wall_surface, collision=False, cast_shadow=False), *tags, hidden=True)
            if index < 4:
                for y in (2780, 3620, 4380):
                    mark(box("Lueur de galerie du puits profond", (x, y, level + 27), (78.6, 48, 3),
                             surfaces["outside_window"], collision=False, cast_shadow=False),
                         *tags, hidden=True)
        for y in (COURT_NEAR + 24, COURT_FAR - 24):
            mark(box("Coursive transversale du puits profond", (COURT_X, y, level + 29), (900, 78, 58),
                     wall_surface, collision=False, cast_shadow=False), *tags, hidden=True)
