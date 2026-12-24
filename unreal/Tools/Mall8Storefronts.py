import math


def storefront(box, spot, dressed, surfaces, label, center, width, base, orientation, side,
               display=False, yaw=0, open_front=False):
    wall_normal = center[1] if orientation == "upper" else center[0]
    span_center = center[0] if orientation == "upper" else center[1]
    cosine, sine = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def position(span, offset, z):
        distance = wall_normal + side * offset
        if orientation == "upper":
            return (span_center + span * cosine - side * offset * sine,
                    wall_normal + span * sine + side * offset * cosine, base + z)
        return (distance, span_center + span, base + z)

    def section(name, span, offset, z, span_size, depth, height, surface, *,
                collision=False, cast_shadow=False):
        dimensions = ((span_size, depth, height) if orientation == "upper"
                      else (depth, span_size, height))
        return box(f"{label} {name}", position(span, offset, z), dimensions, surface,
                   yaw=yaw, collision=collision, cast_shadow=cast_shadow)

    if display:
        if open_front:
            section("rideau relevé", 0, -14, 224, width, 9.0, 20, surfaces["shutter"])
        else:
            section("vitrage", 0, -22, 124, width + 2, 0.7, 217,
                    surfaces["shop_glass"], collision=True)
            for span in (-width * 0.167, width * 0.167):
                section("joint de vitrage", span, -22.6, 126, 0.65, 1.15, 211, surfaces["frame"])
                section("profil inox des vantaux", span, -23.1, 126, 2.8, 2.8, 210, surfaces["steel"])
        section("champ arrière en enduit", 0, 111, 124, width + 7, 12, 248, surfaces["wall"],
                collision=open_front, cast_shadow=True)
        section("plateforme d’exposition", 0, 43, 12, width, 134, 16, surfaces["showcase_plinth"],
                collision=open_front, cast_shadow=True)
        section("plafond de vitrine", 0, 43, 238, width, 134, 8, surfaces["frame"])
        section("rail d’éclairage en aluminium", 0, 27, 232.5, width - 18, 5, 3.2, surfaces["steel"])
        if not open_front:
            section("console basse de présentation", 0, 93, 65, width * 0.74, 25, 4, surfaces["wood"])
            for leg_side in (-1, 1):
                section("pied de console", leg_side * width * 0.33, 93, 42, 3.2, 20, 43,
                        surfaces["frame"])
        for wall_edge in (-1, 1):
            section("retour de vitrine", wall_edge * (width / 2.0), 43, 124, 9.0, 134, 230,
                    surfaces["wall"], collision=open_front, cast_shadow=True)
        facing = yaw - 90 * side if orientation == "upper" else 180
        for index, (span, setback, tilt) in enumerate(((-width * 0.285, 33, 10), (0, 61, 0),
                                                       (width * 0.285, 48, -12))):
            if not open_front:
                section("socle de mannequin en pierre", span, setback, 23, 55, 55, 6,
                        surfaces["showcase_plinth"])
                dressed(index, position(span, setback, 26), facing + tilt)
            section("tige du spot sur rail", span, 27, 230, 2.5, 2.5, 5.8, surfaces["steel"])
            section("corps du spot", span, 27, 225, 7, 8.5, 6, surfaces["frame"])
            section("diffuseur du spot", span, 27, 221.5, 5.2, 6, 1.0, surfaces["marker"])
            spot(f"{label} spot {index + 1}", position(span, 27, 220), 2540, 282,
                 pitch=-80, yaw=facing + 180, outer=31, tint=(1.0, 0.84, 0.63))
    else:
        section("rideau métallique", 0, 0, 124, width, 16, 248, surfaces["shutter"],
                collision=True, cast_shadow=True)

    for edge in (-1, 1):
        section("montant acier", edge * (width / 2 + 3), -21, 122, 7, 11, 243, surfaces["frame"])
        if display:
            section("tableau", edge * (width / 2 + 4), -9, 119, 8, 24, 230, surfaces["wall"])
        else:
            section("guide de rideau", edge * (width / 2 - 4), -10, 128, 5, 6, 223, surfaces["steel"])
    section("seuil inox", 0, -20, 10, width + 16, 14, 14, surfaces["steel"])
    section("joint souple du seuil", 0, -23.2, 17.2, width + 6, 3.1, 1.7, surfaces["frame"])
    section("montant supérieur", 0, -20, 234, width + 16, 12, 8, surfaces["frame"])
    section("bandeau vert", 0, -15, 263, width + 16, 14, 49, surfaces["trim"])


def build_storefronts(box, post, spot, dressed, surfaces):
    left_gallery = (
        (-352, 278, False), (-58, 274, False), (260, 331, True),
    )
    for index, (x, width, display) in enumerate(left_gallery, 1):
        storefront(box, spot, dressed, surfaces, f"Façade gauche du 8 {index}",
                   (x, -550), width, 320, "upper", -1, display=display)
    storefront(box, spot, dressed, surfaces, "Prêt-à-porter du 8",
               (584, -550), 294, 320, "upper", -1, display=True, open_front=True)
    storefront(box, spot, dressed, surfaces, "Vitrine du 8", (820, -358), 300, 320, "upper", -1, True, yaw=33)
    for index, (x, width) in enumerate(((1255, 334), (1620, 369), (2000, 368)), 1):
        storefront(box, spot, dressed, surfaces, f"Rideau gauche {index}", (x, -360), width, 320, "upper", -1)
    for index, x in enumerate((370, 735, 1100, 1465, 1830), 1):
        storefront(box, spot, dressed, surfaces, f"Rideau droite {index}", (x, 545), 347, 320, "upper", 1)

    storefront(box, spot, dressed, surfaces, "Vitrine du 7", (1000, -211), 270, 0, "lower", 1, True)
    storefront(box, spot, dressed, surfaces, "Rideau du 7", (1000, 49), 230, 0, "lower", 1)
    for y in (-444, 428):
        box("Tableau latéral du palier 7", (1004, y, 133), (26, 192, 266), surfaces["wall"],
            collision=False, cast_shadow=False)
        box("Plinthe de boutique au palier 7", (988, y, 8), (8, 192, 16), surfaces["frame"],
            collision=False, cast_shadow=False)

