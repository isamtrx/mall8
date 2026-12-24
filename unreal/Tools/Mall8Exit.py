import math

from Mall8Gallery import build_fluorescent_fixture


EXIT_Y = 1070
PALE = (230, 226, 210)


def detail(box, label, center, size, surface, *, yaw=0):
    return box(label, center, size, surface, yaw=yaw, collision=False, cast_shadow=False)


def build_directory(box, surfaces, x, y, z, direction=1):
    detail(box, "Cadre du plan du centre", (x, y, z + 148), (4.4, 49, 65), surfaces["steel"])
    face = x - direction * 2.45
    detail(box, "Fond du plan du centre", (face, y, z + 148), (0.8, 44, 60), surfaces["plinth"])
    detail(box, "En-tête du plan du centre", (face - direction, y, z + 172), (0.9, 44, 12), surfaces["trim"])
    for row in range(4):
        height = z + 156 - row * 10
        detail(box, "Pictogramme du plan", (face - direction, y + 14, height),
               (0.95, 4.5, 4.5), surfaces["trim"])
        detail(box, "Ligne du plan", (face - direction, y - 3, height),
               (0.95, 25 - row % 2 * 4, 2.25), surfaces["frame"])


def build_bench(box, surfaces, x, y, z, width=146):
    for slat in range(5):
        center = (x + (slat - 2) * 7.8, y, z + 43.5)
        detail(box, "Lame de banc en bois", center, (7.2, width, 3.2), surfaces["wood"])
    for side in (-1, 1):
        detail(box, "Piétement de banc", (x, y + side * (width / 2 - 13), z + 21.3),
               (37, 7, 42.6), surfaces["frame"])
        detail(box, "Patin de banc", (x, y + side * (width / 2 - 13), z + 1),
               (41, 12, 2), surfaces["steel"])


def build_showcase(box, post, spot, surfaces, label, x, y, z, *, direction=1, width=108, depth=53):
    """Make a shallow fully modeled shop display in front of an existing solid wall."""
    frame = surfaces["frame"]
    steel = surfaces["steel"]
    stone = surfaces["showcase_plinth"]
    back = x + direction * depth
    center = x + direction * (depth / 2)
    detail(box, f"{label} enduit du fond", (back, y, z + 115), (3, width, 230), surfaces["wall"])
    detail(box, f"{label} vitrage", (x, y, z + 115), (0.8, width - 7, 218), surfaces["shop_glass"])
    for side in (-1, 1):
        edge = y + side * (width / 2)
        detail(box, f"{label} retour", (center, edge, z + 115), (depth, 4, 230), surfaces["wall"])
        detail(box, f"{label} montant", (x - direction, edge, z + 115), (9, 6, 235), frame)
    detail(box, f"{label} socle", (center, y, z + 10), (depth + 4, width + 6, 20), frame)
    detail(box, f"{label} faux plafond", (center, y, z + 226), (depth + 4, width + 6, 8), frame)

    left = y - 0.225 * width
    right = y + 0.225 * width
    detail(box, f"{label} podium haut", (center, left, z + 39), (31, 35, 57), stone)
    detail(box, f"{label} podium bas", (center, right, z + 27), (31, 35, 33), stone)
    for low, high, radius in ((67, 83, 8.5), (83, 91, 6.2), (91, 98, 3.3)):
        post(f"{label} vase", (center, left, z + low), (center, left, z + high), radius, stone)
    for drift, rise in ((-9, 26), (3, 32), (11, 24), (-4, 39)):
        post(f"{label} rameau", (center, left, z + 95), (center, left + drift, z + 95 + rise),
             0.34, surfaces["wood"])
        post(f"{label} bourgeon", (center, left + drift, z + 95 + rise),
             (center, left + drift, z + 97 + rise), 0.98, surfaces["white"])

    for low, high, radius, surface in (
        (43.8, 46, 9.5, steel), (46, 76, 1.55, steel),
        (76, 79.5, 12, surfaces["marker"]), (79.5, 84, 11, stone),
        (84, 87.5, 8.4, stone), (87.5, 89.2, 4.3, stone),
    ):
        post(f"{label} lampe", (center, right, z + low), (center, right, z + high),
             radius, surface)

    for display_y in (left, right):
        detail(box, f"{label} projecteur", (x + direction * 11, display_y, z + 217),
               (8, 8, 8), steel)
        detail(box, f"{label} diffuseur", (x + direction * 11, display_y, z + 212.5),
               (5, 5, 1.2), surfaces["marker"])
        spot(f"{label} accent chaud", (x + direction * 11, display_y, z + 211),
             1540, 226, pitch=-84, yaw=0 if direction == 1 else 180, outer=29)


def build_shutter(box, surfaces, label, x, y, z, width, direction=1):
    detail(box, f"{label} rideau", (x, y, z + 119), (5, width, 222), surfaces["shutter"])
    for side in (-1, 1):
        detail(box, f"{label} coulisse", (x - direction * 3, y + side * (width / 2 + 2), z + 119),
               (9, 5, 230), surfaces["frame"])
    detail(box, f"{label} seuil", (x - direction * 2, y, z + 9), (12, width + 10, 8), surfaces["steel"])
    detail(box, f"{label} bandeau", (x - direction * 3, y, z + 254), (8, width + 12, 52), surfaces["trim"])


def open_door_leaf(box, post, surfaces, east, side, z):
    hinge = (east + 5.5, EXIT_Y + side * 94.0)
    tip = (east + 93.5, EXIT_Y + side * 81.5)
    dx, dy = tip[0] - hinge[0], tip[1] - hinge[1]
    span = math.hypot(dx, dy)
    angle = math.degrees(math.atan2(dy, dx))
    center = ((hinge[0] + tip[0]) / 2, (hinge[1] + tip[1]) / 2)
    frame = surfaces["frame"]
    steel = surfaces["steel"]
    label = f"Porte vitrée ouverte {side}"
    detail(box, f"{label} verre", (*center, z + 115), (span - 4.0, 1.25, 211),
           surfaces["glass"], yaw=angle)
    for x, y in (hinge, tip):
        detail(box, f"{label} profil vertical", (x, y, z + 115), (5.4, 4.4, 224),
               frame, yaw=angle)
    for height in (6.2, 224):
        detail(box, f"{label} traverse", (*center, z + height), (span + 4.3, 4.4, 4.8),
               frame, yaw=angle)
    for height in (30, 121, 198):
        detail(box, f"{label} charnière", (*hinge, z + height), (7.5, 5.3, 8),
               steel, yaw=angle)
    xh, yh = (tip[0] - 8.5, tip[1] - side * 9.2)
    post(f"{label} tirant", (xh, yh, z + 79), (xh, yh, z + 125), 1.5, steel)
    for height in (82, 122):
        post(f"{label} retour de tirant", (xh, yh, z + height),
             (xh, yh + side * 9.2, z + height), 1.3, steel)


def build_night_street(box, post, spot, deck, surfaces, z, planter):
    floor = surfaces["exterior_floor"]
    wall = surfaces["outside_wall"]
    sky = surfaces["outside_sky"]
    dark = surfaces["frame"]
    steel = surfaces["steel"]
    # All parts beyond the playable terrace remain real volumes in front of the night enclosure.
    deck(box, "Trottoir extérieur prolongeant le parvis", (2368, 2650, 305, 1840), z - 1, floor, collision=False)
    deck(box, "Voirie de nuit", (2638, 2990, 260, 1880), z - 13, dark, collision=False)
    deck(box, "Trottoir opposé", (2982, 3320, 218, 1980), z - 1, floor, collision=False)
    detail(box, "Bordure de rue", (2638, 1070, z - 6), (12, 1575, 12), wall)
    detail(box, "Bordure opposée", (2989, 1070, z - 6), (12, 1630, 12), wall)

    for y in (947, 1070, 1196):
        post("Borne inox du trottoir", (2420, y, z + 2), (2420, y, z + 86), 6.5, steel)
        post("Chapeau de borne", (2420, y, z + 86), (2420, y, z + 88), 6.15, steel)
    for i, y in enumerate((657, 1268, 1545), 1):
        x = 2780 if i == 2 else 3008
        post("Candélabre de ville", (x, y, z), (x, y, z + 319), 3.6, dark)
        post("Console du candélabre", (x, y, z + 315), (x - 26, y, z + 315), 2.8, dark)
        detail(box, "Vasque de candélabre", (x - 26, y, z + 313), (20, 13, 6), dark)
        detail(box, "Diffuseur du candélabre", (x - 26, y, z + 310), (14, 8, 1.4), surfaces["marker"])
        spot("Éclairage de rue", (x - 26, y, z + 307), 3020, 460, outer=58,
             warm=False, tint=(0.80, 0.84, 1.0))

    for i, (x, y, width, height) in enumerate(((3210, 537, 408, 532),
            (3230, 1039, 568, 729), (3200, 1570, 459, 582)), 1):
        front = x - 112
        detail(box, "Immeuble en face du centre", (x, y, z + height / 2),
               (224, width, height), wall)
        detail(box, "Corniche d’immeuble", (front - 4.0, y, z + height - 19),
               (14, width + 8, 12), dark)
        for row in range(3):
            height_window = z + 127 + row * 139
            for col in range(4):
                window_y = y + (col - 1.5) * width / 5
                lit = (2 * row + col + i) % 5 == 0
                detail(box, "Tableau de fenêtre", (front - 1.4, window_y, height_window),
                       (4, 40, 62), dark)
                detail(box, "Vitre d’immeuble", (front - 4.2, window_y, height_window),
                       (2, 28, 49), surfaces["outside_window"] if lit else sky)
        detail(box, "Rebord du soubassement", (front - 5, y, z + 61),
               (16, width, 8), dark)

    if planter:
        planter((3045, 788, z), 1.55)
        planter((3045, 1330, z), 1.70)
    for y in (672, 1463):
        detail(box, "Muret bas de jardinière côté rue", (3044, y, z + 18),
               (79, 182, 36), wall)
        detail(box, "Terre de jardinière côté rue", (3044, y, z + 36.3),
               (72, 174, 0.6), dark)

    # The unlit enclosure is farther than the buildings and touches the street beneath the horizon.
    detail(box, "Horizon bleu nuit", (3580, 1070, z + 470), (12, 3440, 982), sky)
    for y in (-655, 2795):
        detail(box, "Retour de l’horizon", (2700, y, z + 470), (1780, 12, 982), sky)
    detail(box, "Ciel nocturne au-dessus du parvis", (2715, 1070, z + 960),
           (1750, 3462, 12), sky)
    deck(box, "Assise extérieure jusqu’à l’horizon", (2046, 3574, -650, 2790), z - 26,
         floor, collision=False)


def build_exit(box, post, spot, sign, trigger, deck, side_wall, surfaces, z, east, planter=None):
    wall, steel, trim = (surfaces[key] for key in ("wall", "steel", "trim"))
    deck(box, "RDC vestibule", (east - 8, 2050, 894, 1246), z, surfaces["gallery_floor"])
    deck(box, "Parvis de la sortie", (2045, 2370, 870, 1270), z, surfaces["exterior_floor"])
    for y in (889, 1251):
        side_wall(box, "Mur du vestibule", (east - 2, y), (2048, y), z, wall)
    for y in (867, 1273):
        side_wall(box, "Bordure paysagère du parvis", (2046, y), (2370, y), z,
                  surfaces["outside_wall"], height=98)
    box("Limite physique du parvis", (2372, 1070, z + 54), (18, 400, 108),
        hidden=True, cast_shadow=False)
    detail(box, "Bordure basse du parvis côté rue", (2372, 1070, z + 6.0),
           (20, 400, 12.0), surfaces["outside_wall"])

    detail(box, "Plafond du vestibule", ((east + 2051) / 2, EXIT_Y, z + 291),
           (2053 - east, 365, 24), surfaces["ceiling"])
    detail(box, "Sous-face de l’auvent", (2134, EXIT_Y, z + 291),
           (168, 416, 24), surfaces["outside_wall"])
    detail(box, "Façade haute du centre côté rue", (2041, EXIT_Y, z + 627),
           (43, 3462, 666), surfaces["outside_wall"])
    detail(box, "Bandeau de façade au-dessus de l’auvent", (2066, EXIT_Y, z + 325),
           (18, 1230, 25), trim)
    for side in (-1, 1):
        y = 889 if side < 0 else 1251
        detail(box, "Plinthe inox du vestibule", ((east + 2050) / 2, y - side * 10, z + 7),
               (338, 3.8, 14), steel)
        outer_y = EXIT_Y + side * 965
        detail(box, "Retour de façade sur rue", (2046, outer_y, z + 148),
               (30, 1528, 296), surfaces["outside_wall"])

    for y in (955, 1185):
        box("Montant de la sortie", (east + 4, y, z + 120), (22, 14, 240), steel)
    pier_x, pier_y = east - 15, EXIT_Y + 140
    box("Pilastre maçonné de la sortie", (pier_x, pier_y, z + 140),
        (46, 30, 280), surfaces["column"])
    detail(box, "Plinthe du pilastre de la sortie", (pier_x - 0.4, pier_y, z + 6),
           (46, 31, 12), steel)
    numeral = sign("0", (pier_x - 23.6, pier_y, z + 132), 180, 74, (2, 15, 17))
    box("Linteau de la sortie", (east + 4, EXIT_Y, z + 251), (24, 248, 20), steel)
    detail(box, "Vitrage d’imposte", (east + 9, EXIT_Y, z + 264.2),
           (1.1, 222, 11), surfaces["glass"])
    detail(box, "Traverse d’imposte", (east + 8, EXIT_Y, z + 271),
           (9.5, 232, 3), steel)
    for side in (-1, 1):
        open_door_leaf(box, post, surfaces, east, side, z)

    detail(box, "Sous-face du bandeau de sortie", (east + 35, EXIT_Y, z + 238.4),
           (63, 206, 3), surfaces["ceiling"])
    for row in (east + 18.0, east + 48.0):
        for offset in range(-84, 85, 24):
            detail(box, "Diffuseur encastré sous le bandeau",
                   (row, EXIT_Y + offset, z + 236.7),
                   (7.5, 15.5, 0.66), surfaces["white"])
    detail(box, "Plaque de la sortie du centre", (east - 13, EXIT_Y, z + 266),
           (7, 257, 39), trim)
    sign("SORTIE", (east - 17.4, EXIT_Y, z + 266), 180, 34, PALE)
    detail(box, "Tapis d’entrée encastré", (1699.5, EXIT_Y, z + 0.29),
           (107, 192, 0.56), surfaces["entry_mat"])
    for x in (1646, 1753):
        detail(box, "Profil du tapis", (x, EXIT_Y, z + 0.43), (1.6, 193, 0.8), steel)

    build_shutter(box, surfaces, "Commerce à gauche de la sortie", 1693, 758, z, 126)
    build_showcase(box, post, spot, surfaces, "Vitrine à gauche de la sortie", 1657, 865, z,
                   width=80, depth=47)
    detail(box, "Bandeau de la vitrine de sortie", (1658, 865, z + 252),
           (13, 91, 49), trim)
    if planter:
        planter((1636, 1525, z), 1.11)

    fixtures = ((1640, 900, 276), (1640, EXIT_Y, 276), (1640, 1255, 276),
                (1790, EXIT_Y, 273), (1950, EXIT_Y, 273))
    for i, (x, y, height) in enumerate(fixtures, 1):
        build_fluorescent_fixture(box, surfaces, f"Luminaire de sortie {i}", x, y, z + height, 56, 49)
        spot("Lumière chaude de sortie", (x, y, z + height - 8), 2240, 374, outer=56)

    spot("Rebond froid de l’auvent", (2145, EXIT_Y, z + 270), 3850, 535, outer=70,
         warm=False, tint=(0.60, 0.76, 1.0))
    build_night_street(box, post, spot, deck, surfaces, z, planter)
    trigger("Exit", (1870, EXIT_Y, z + 91), (31, 102, 94))
    return numeral
