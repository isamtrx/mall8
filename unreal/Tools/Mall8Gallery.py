import math


START_X = -520.0
END_X = 2120.0
OPENING_START = 5.0
OPENING_END = 735.0
OPENING_HALF_WIDTH = 236.0
GUARDRAIL_PANE_TARGET = 132.0
GALLERY_HALF_WIDTH = 690.0
UPPER_FLOOR_Z = 320.0
CEILING_Z = 628.0


def build_guardrail(box, post, surfaces, label, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    panes = math.ceil(length / GUARDRAIL_PANE_TARGET)
    midpoint = ((start[0] + end[0]) / 2.0, (start[1] + end[1]) / 2.0)

    def dimensions(span, thickness, height):
        return (span, thickness, height) if dx else (thickness, span, height)

    box(
        f"Collision {label}", (*midpoint, UPPER_FLOOR_Z + 58),
        dimensions(length + 4, 5, 116), None, hidden=True, cast_shadow=False,
    )
    for z, radius in ((328.0, 2.1), (427.0, 3.3)):
        post(f"Lisse {label}", (*start, z), (*end, z), radius, surfaces["steel"])

    for index in range(panes):
        t = (index + 0.5) / panes
        x, y = start[0] + dx * t, start[1] + dy * t
        box(
            f"Vitre {label} {index + 1}", (x, y, 377.5),
            dimensions(length / panes - 3.2, 1.5, 95), surfaces["glass"],
            collision=False, cast_shadow=False,
        )

    for index in range(panes + 1):
        t = index / panes
        x, y = start[0] + dx * t, start[1] + dy * t
        post(f"Montant {label} {index + 1}", (x, y, 320), (x, y, 427), 1.8, surfaces["steel"])


def build_fluorescent_fixture(box, surfaces, label, x, y, z, width, depth):
    box(f"{label} cassette", (x, y, z + 1.35), (width + 4, depth + 4, 2.7), surfaces["frame"],
        collision=False, cast_shadow=False)
    box(f"{label} diffuseur", (x, y, z), (width, depth, 1.15), surfaces["white"],
        collision=False, cast_shadow=False)
    for offset in (-depth / 6, depth / 6):
        box(f"{label} joint de diffuseur", (x, y + offset, z - 0.62),
            (width, 0.48, 0.16), surfaces["steel"], collision=False, cast_shadow=False)


def build_air_grille(box, surfaces, center):
    x, y, z = center
    box("Cadre bouche de ventilation", (x, y, z), (53, 26, 2), surfaces["frame"],
        collision=False, cast_shadow=False)
    for offset in range(-9, 10, 3):
        box("Ailette de ventilation", (x, y + offset, z - 1.03), (48, 1.05, 0.6),
            surfaces["steel"], collision=False, cast_shadow=False)


def build_gallery_end(box, surfaces):
    wall = surfaces["wall"]
    steel = surfaces["steel"]
    frame = surfaces["frame"]
    trim = surfaces["trim"]
    shutter = surfaces["shutter"]

    # Depth comes from the opening in front of the existing end wall.
    for side in (-1, 1):
        box(f"Retour de la galerie en face {side}", (1997, side * 228, 461),
            (244, 22, 282), wall, collision=False, cast_shadow=False)
        box(f"Montant de la galerie en face {side}", (1874, side * 228, 461),
            (16, 29, 282), frame, collision=False, cast_shadow=False)
    box("Retombée de la galerie en face", (1878, 0, 598), (40, 480, 60), wall,
        collision=False, cast_shadow=False)
    box("Bandeau de la galerie en face", (1855, 0, 574), (6, 480, 24), trim,
        collision=False, cast_shadow=False)

    for index, (y, width) in enumerate(((-441, 316), (0, 404), (423, 288)), 1):
        label = f"Façade en fond de galerie {index}"
        box(f"{label} rideau", (2111, y, 440), (11, width, 226), shutter,
            collision=False, cast_shadow=False)
        box(f"{label} bandeau", (2099, y, 575), (16, width + 10, 34), trim,
            collision=False, cast_shadow=False)
        box(f"{label} seuil", (2104, y, 327), (26, width + 12, 14), steel,
            collision=False, cast_shadow=False)
        for side in (-1, 1):
            box(f"{label} guide {side}", (2101, y + side * (width / 2 + 3), 442),
                (17, 7, 236), frame, collision=False, cast_shadow=False)


def build_service_panel(box, surfaces, label, center, size, handle_center, handle_size):
    box(label, center, size, surfaces["frame"], collision=False, cast_shadow=False)
    box(f"{label} poignée", handle_center, handle_size, surfaces["steel"],
        collision=False, cast_shadow=False)


def build_gallery(box, post, spot, surfaces):
    stone = surfaces["stone"]
    wall = surfaces["wall"]
    ceiling = surfaces["ceiling"]
    width = GALLERY_HALF_WIDTH * 2
    depth = END_X - START_X
    middle_x = (START_X + END_X) / 2

    box("Palier haut et galerie d’approche", (-259, 0, 300), (522, width, 40), stone)
    box("Galerie haute en face de la trémie", (1427.5, 0, 300), (1385, width, 40), stone)
    box("Palier bas", (849, 0, -20), (586, 1100, 40), stone)

    for side in (-1, 1):
        box(
            f"Sol galerie haute {side}", (367.5, side * 463, 300),
            (735, 454, 40), stone,
        )
        box(
            f"Sol galerie basse latérale {side}", (278, side * 393, -20),
            (556, 314, 40), stone,
        )
        upper_segments = ((START_X, -412), (-192, END_X)) if side > 0 else ((START_X, END_X),)
        lower_segments = ((0, 705), (925, 1080)) if side > 0 else ((0, 1080),)
        for left, right in upper_segments:
            box(
                f"Fond latéral niveau 8 {side}", ((left + right) / 2, side * 687, 474),
                (right - left, 20, 308), wall,
            )
        for left, right in lower_segments:
            box(
                f"Fond latéral niveau 7 {side}", ((left + right) / 2, side * 549, 145),
                (right - left, 16, 290), wall,
            )
        build_guardrail(
            box, post, surfaces, f"trémie longitudinale {side}",
            (OPENING_START, side * OPENING_HALF_WIDTH), (OPENING_END, side * OPENING_HALF_WIDTH),
        )
        build_guardrail(
            box, post, surfaces, f"retour du palier haut {side}",
            (OPENING_START, side * 118), (OPENING_START, side * OPENING_HALF_WIDTH),
        )

    build_guardrail(
        box, post, surfaces, "trémie en face",
        (OPENING_END, -OPENING_HALF_WIDTH), (OPENING_END, OPENING_HALF_WIDTH),
    )
    box(
        "Face du pont de la galerie haute", (742, 0, 291.5),
        (14, 472, 57), wall, collision=False,
    )
    for z in (265.5, 317.0):
        box("Profil du fascia", (733.5, 0, z), (3.4, 472, 2.4), surfaces["frame"],
            collision=False, cast_shadow=False)
    for y in (-169, 169):
        box("Joint vertical du fascia", (734.7, y, 291), (1.0, 0.8, 49), surfaces["frame"],
            collision=False, cast_shadow=False)
    box(
        "Sous-face au palier 7", (887, 0, 272),
        (304, 1098, 8), ceiling, collision=False, cast_shadow=False,
    )
    box("Fond derrière les commerces du 7", (1132, 0, 135), (22, 1114, 270), wall)
    for near, far in ((-690, -94), (94, 250), (438, 690)):
        box("Fond niveau 8 arrière", (-529, (near + far) / 2, 474),
            (20, far - near, 308), wall)
    box("Fond niveau 8 en face", (2129, 0, 474), (20, width, 308), wall)
    build_gallery_end(box, surfaces)
    build_service_panel(
        box, surfaces, "Coffret de service du 8", (-517, 478, 450), (5, 34, 43),
        (-513, 487, 450), (3, 2, 8),
    )
    build_service_panel(
        box, surfaces, "Coffret de service du 7", (677, 539, 132), (41, 5, 54),
        (690, 535, 131), (2, 3, 11),
    )
    box(
        "Plafond continu niveau 8", (middle_x, 0, CEILING_Z + 12),
        (depth, width, 24), ceiling, collision=False, cast_shadow=False,
    )

    # These are the shared jamb axes of the five right-hand storefronts.
    for index, x in enumerate((552.5, 917.5, 1282.5, 1647.5, 2012.5), 1):
        post(
            f"Colonne galerie de droite {index}", (x, 545, UPPER_FLOOR_Z),
            (x, 545, CEILING_Z), 31, surfaces["column"], collision=True,
        )

    panel_centers = [(x, y) for x in range(-340, 2120, 360) for y in (-360, 360)]
    panel_centers.extend(((20, 0), (740, 0), (1460, 0)))
    for index, (x, y) in enumerate(panel_centers, 1):
        build_fluorescent_fixture(box, surfaces, f"Plafonnier niveau 8 {index}", x, y, 625, 56, 49)
    for index, y in enumerate((-330, -100, 145, 365), 1):
        build_fluorescent_fixture(box, surfaces, f"Plafonnier niveau 7 {index}", 804, y, 266, 51, 41)

    for x, y in ((-158, -491), (560, 486), (917, -486), (1641, 486)):
        build_air_grille(box, surfaces, (x, y, CEILING_Z - 1.1))

    upper_spots = ((-340, -360, 1240), (-340, 360, 1240), (20, 0, 1740),
                   (380, -360, 2280), (740, 360, 2300), (1100, -360, 1910),
                   (1460, 360, 1710), (1820, -360, 1360))
    for index, (x, y, strength) in enumerate(upper_spots, 1):
        spot(f"Lumière galerie haute {index}", (x, y, 618), strength, 490, outer=61, warm=False)
    for index, y in enumerate((-330, -100, 145, 365), 1):
        spot(f"Lumière du palier bas {index}", (804, y, 261), 1420, 368, outer=57, warm=False)
