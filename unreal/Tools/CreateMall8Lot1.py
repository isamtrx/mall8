"""Generate the native Mall8 production reference bay as a separate Unreal level."""

import math
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from CreateEscalator import (
    GENERATED_TAG, actors, assets, box, build_escalator, configure_level_lighting, levels, mark, post, sign, spawn,
)
from Mall8Gallery import build_air_grille, build_fluorescent_fixture
from Mall8Materials import EDITOR, make_surface, scanned_material
from Mall8Meshes import assign_slots, import_mesh, place_figure, place_mesh, place_plant

MAP = "/Game/Mall8/Production/Lot1"
DECK = 320
CEILING = 640
FRONT = -1000
NOSE = 0
SHOP_Y = -300
EDGE_Y = 200
BACK = 1470
FAR_Y = 1510
FAR_WALK = 294
ROOF_END = BACK + 323
GROUND = DECK - 8 * 320
FOUNTAIN = (815, 1240)
ARRIVAL = (-925, 148, DECK + 98.15)
CREAM = (239, 234, 215)
DARK = (3, 26, 29)
FIXTURE_Z = CEILING - 2.4
FIXTURE_SIZE = (115, 53)
STORE_SIGNS = ("MAISON", "LIBRAIRIE", "MODE", "PAPETERIE", "CHAUSSURES", "OPTICIEN")
GALLERY_FIXTURES = tuple((x, -82 if index % 2 else 65) for index, x in enumerate(
    (-905, -625, -345, -65, 216, 496, 776, 1056, 1337)
))
TEXTILE_SLOTS = {
    "steel": "steel", "shopoak": "oak", "shoppaint": "paint", "frame": "frame",
    "fabricivory": "cream", "fabricnavy": "charcoal", "fabricrust": "rust",
    "fabricsage": "sage", "fabricochre": "trousers",
}
MATERIALS = {
    "steps": "M_Steps", "yellow": "M_TreadEdge", "moving_handrail": "M_MovingHandrail",
    "marker": "M_StepLight", "plinth": "M_MannequinPlinth", "leaves": "M_LeavesScan",
    "oak": "M_Mall8Deco_Oak", "cream": "MI_Mall8Deco_FabricIvory", "charcoal": "MI_Mall8Deco_FabricNavy",
    "shirt": "MI_Mall8Deco_FabricIvory", "trousers": "MI_Mall8Deco_FabricOchre",
    "sage": "MI_Mall8Deco_FabricSage", "rust": "MI_Mall8Deco_FabricRust", "paint": "M_Mall8Deco_Paint",
    "directory": "M_Mall8Deco_DirectoryInk",
}


def solid(label, center, size, material):
    return box(label, center, size, material, collision=False)


def slab(label, x0, x1, y0, y1, z, materials, collision=True):
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    footprint = (x1 - x0, y1 - y0)
    box(label, (x, y, z - 18), (*footprint, 36), materials["slab_edge"], collision=collision)
    # Distribute the polished finish only over the walkable face.
    box(f"{label} parement carrelé", (x, y, z + 0.04), (*footprint, 0.20),
        materials["floor"], collision=False, cast_shadow=False)


def load_material(name):
    asset = unreal.load_asset(f"/Game/Mall8/Materials/{name}")
    assert asset, f"Matériau Mall8 requis : {name}"
    return asset


def create_clear_glass(name, color, surface_opacity):
    directory = "/Game/Mall8/Production/Materials"
    path = f"{directory}/{name}"
    if assets.does_asset_exist(path):
        material = unreal.load_asset(path)
        EDITOR.delete_all_material_expressions(material)
    else:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, directory, unreal.Material, unreal.MaterialFactoryNew(),
        )
    assert material
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    material.set_editor_property("translucency_lighting_mode",
                                 unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    material.set_editor_property("screen_space_reflections", True)
    prop = unreal.MaterialProperty

    tint = EDITOR.create_material_expression(material, unreal.MaterialExpressionConstant3Vector, -580, 0)
    tint.set_editor_property("constant", unreal.LinearColor(*color, 1.0))
    assert EDITOR.connect_material_property(tint, "", prop.MP_BASE_COLOR)
    roughness = EDITOR.create_material_expression(material, unreal.MaterialExpressionConstant, -580, 130)
    roughness.set_editor_property("r", 0.13)
    assert EDITOR.connect_material_property(roughness, "", prop.MP_ROUGHNESS)
    fresnel = EDITOR.create_material_expression(material, unreal.MaterialExpressionFresnel, -650, 310)
    fresnel.set_editor_property("exponent", 2.4)
    fresnel.set_editor_property("base_reflect_fraction", surface_opacity)
    fade = EDITOR.create_material_expression(material, unreal.MaterialExpressionMultiply, -350, 310)
    fade.set_editor_property("const_b", 0.40)
    assert EDITOR.connect_material_expressions(fresnel, "", fade, "A")
    tint_opacity = EDITOR.create_material_expression(material, unreal.MaterialExpressionAdd, -115, 310)
    tint_opacity.set_editor_property("const_b", 0.038)
    assert EDITOR.connect_material_expressions(fade, "", tint_opacity, "A")
    assert EDITOR.connect_material_property(tint_opacity, "", prop.MP_OPACITY)
    assert assets.save_loaded_asset(material)
    return material


def gallery_floor_reflection():
    # Keep the light attached to the ceiling when the real cassette leaves the screen.
    centers = ", ".join(f"float2({x:.1f}, {y:.1f})" for x, y in GALLERY_FIXTURES)
    count = len(GALLERY_FIXTURES)
    half_x, half_y = (size / 2 for size in FIXTURE_SIZE)
    return f"""
        float eyeHeight = Eye.z - Position.z;
        float bay = 1.0 - smoothstep(0.5, 1.0, abs(Position.z - {DECK:.1f}));
        bay *= step({SHOP_Y:.1f}, Position.y) * step(Position.y, {EDGE_Y:.1f});
        float2 hit = Position.xy + (Position.xy - Eye.xy) *
            (({FIXTURE_Z:.3f} - Position.z) / max(30.0, eyeHeight));
        hit += 7.0 * Normal.xy;
        const float2 centers[{count}] = {{ {centers} }};
        float energy = 0.0;
        float blur = 6.0 + Roughness * Roughness * 145.0 + min(12.0, length(hit - Position.xy) * 0.018);
        [unroll] for (int i = 0; i < {count}; ++i) {{
            float2 edge = max(0.0, abs(hit - centers[i]) - float2({half_x:.1f}, {half_y:.1f}));
            float2 offset = edge / blur;
            energy = max(energy, exp(-dot(offset, offset)));
        }}
        float grazing = 1.0 - saturate(dot(normalize(Eye - Position), Normal));
        float reflectance = lerp(0.24, 1.65, grazing * grazing);
        float mask = bay * smoothstep(0.72, 0.95, Normal.z) * smoothstep(35.0, 100.0, eyeHeight);
        return float3(1.0, 0.97, 0.90) * energy * reflectance * mask;
    """


def floor_surface(name, textures):
    # Eight scanned tiles over 480 cm give the 60 x 60 cm slab.
    return make_surface(
        name, None, 0.30, ambient=0.0, projection="floor",
        pattern="return (Position.xy + float2(1020.0, 300.0)) / 480.0;",
        texture_gain=(0.48, 0.46, 0.42), bump=0.18, ceiling_reflection=gallery_floor_reflection(),
        **textures,
    )


def make_materials():
    materials = {key: load_material(name) for key, name in MATERIALS.items()}
    floor_textures = scanned_material("Tiles040", "Mall8Lot1_Tiles040", "Tiles040_2K-JPG_Color.jpg",
                                     "Tiles040_2K-JPG_NormalDX.jpg", "Tiles040_2K-JPG_Roughness.jpg", 2048)
    # These three maps are used in the very first player view. Preload their mipmaps with the level.
    for texture in floor_textures.values():
        if not texture.get_editor_property("never_stream"):
            texture.set_editor_property("never_stream", True)
            assert assets.save_loaded_asset(texture)
    materials["floor"] = floor_surface("M_Mall8Lot1_Terrazzo", floor_textures)
    plaster = scanned_material("beige_wall_001", "Mall8Lot1_Plaster", "BaseColor.jpg",
                               "NormalDX.png", "Roughness.png", 2048)
    materials["wall"] = make_surface(
        "M_Mall8Lot1_Plaster", None, 0.62, ambient=0.035, texture_gain=(0.78, 0.75, 0.70),
        pattern="return float2(abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x, -Position.z) / 240.0;",
        bump=0.27, **plaster,
    )
    materials["slab_edge"] = make_surface(
        "M_Mall8Lot1_SlabEdge", None, 0.77, ambient=0.16, texture_gain=(0.86, 0.82, 0.75),
        pattern="return float2(abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x, -Position.z) / 210.0;",
        bump=0.16, projection="metal", **plaster,
    )
    materials["column"] = make_surface(
        "M_Mall8Lot1_Column", None, 0.52, ambient=0.14, texture_gain=(0.86, 0.84, 0.79),
        pattern="return float2(atan2(-Normal.y, -Normal.x) * 0.159155, -Position.z / 260.0);",
        projection="cylinder", bump=0.17, **plaster,
    )
    materials["steel"] = make_surface(
        "M_Mall8Lot1_BrushedSteel", None, 0.35, 0.76, ambient=0.0,
        pattern="""if (abs(Normal.z) > 0.69) return Position.xy / float2(65.0, 145.0);
                   return float2(abs(Normal.x) > abs(Normal.y) ? Position.y : Position.x, -Position.z)
                          / float2(65.0, 145.0);""",
        projection="metal", texture_gain=(0.69, 0.70, 0.70), bump=0.19,
        **scanned_material("Metal011", "Mall8Lot1_Steel", "Metal011_1K-PNG_Color.png",
                           "Metal011_1K-PNG_NormalDX.png", "Metal011_1K-PNG_Roughness.png"),
    )
    materials["ceiling"] = make_surface(
        "M_Mall8Lot1_AcousticCeiling", None, 0.83, ambient=1.84,
        pattern="""float2 unitTile = Position.xy / 60.0;
                   float2 edge = abs(frac(unitTile) - 0.5);
                   float scale = min(0.08, max(fwidth(unitTile.x), fwidth(unitTile.y)));
                   float joint = smoothstep(0.487 - scale, 0.499, max(edge.x,edge.y));
                   float grain = sin(Position.x * 4.1 + Position.y) * sin(Position.y * 3.1 - Position.x * 0.37);
                   float bounce = lerp(1.05, 0.82, smoothstep(-90.0, 205.0, Position.y));
                   return float3(0.58,0.56,0.52) * bounce * (1.0 - 0.33 * joint + 0.016 * grain);""",
    )
    materials["shutter"] = make_surface(
        "M_Mall8Lot1_RollingShutter", None, 0.47, 0.49, ambient=0.0,
        pattern="""float slat = Position.z / 4.5;
                   float detail = 1.0 - smoothstep(0.13,0.55,fwidth(slat));
                   float profile = cos(slat * 6.283185) - 0.55 * pow(saturate(cos(slat * 12.56637)), 3.0);
                   return float3(0.19,0.18,0.17) * (1.0 + detail * profile * 0.48);""",
    )
    materials["water"] = make_surface(
        "M_Mall8Lot1_BasinWater", None, 0.20, 0.24, ambient=0.04, animated_pattern=True,
        pattern="""float d = length(Position.xy - float2(815.0,1240.0));
                   float wave = 0.5 + 0.5 * sin(d * 0.23 - Time * 4.3);
                   return float3(0.041,0.096,0.091) * (1.0 + 0.18 * wave);""",
    )
    for key, tint, roughness, metallic in (
        ("frame", (0.068, 0.062, 0.057), 0.45, 0.34), ("trim", (0.013, 0.039, 0.035), 0.45, 0.06),
        ("fabricwall", (0.36, 0.30, 0.23), 0.81, 0.0), ("warmstone", (0.40, 0.34, 0.26), 0.52, 0.0),
        ("mannequin", (0.48, 0.46, 0.42), 0.49, 0.0),
    ):
        materials[key] = make_surface(f"M_Mall8Lot1_{key}", tint, roughness, metallic, ambient=0.0)
    materials["white"] = make_surface("M_Mall8Lot1_Diffuser", (3.15, 3.10, 2.98), 0.29, unlit=True)
    materials["exit_sign"] = make_surface("M_Mall8Lot1_ExitEnamel", (0.022, 0.061, 0.064), 0.56, unlit=True)
    materials["shop_ceiling"] = make_surface(
        "M_Mall8Lot1_ShopCeiling", (0.45, 0.42, 0.38), 0.86, ambient=1.18,
    )
    materials["balcony_ceiling"] = make_surface(
        "M_Mall8Lot1_BalconyCeiling", (0.67, 0.65, 0.60), 0.79, ambient=0.83,
    )
    materials["roof_glazing"] = make_surface(
        "M_Mall8Lot1_RoofMidnight", None, 0.45, unlit=True,
        pattern="""float variation = sin(Position.x / 174.0) * sin(Position.y / 340.0);
                   return float3(0.05,0.071,0.104) * (0.93 + 0.14 * variation);""",
    )
    materials["roof_structure"] = make_surface("M_Mall8Lot1_VaultRibs", (0.22, 0.245, 0.25), 0.42,
                                                metallic=0.22, ambient=1.26)
    materials["roof_sill"] = make_surface("M_Mall8Lot1_VaultSill", (0.50, 0.485, 0.447), 0.58,
                                           ambient=0.84)
    materials["display_back"] = make_surface(
        "M_Mall8Lot1_AtriumDisplay", (0.30, 0.29, 0.27), 0.83, ambient=0.24,
    )
    materials["jet"] = make_surface("M_Mall8Lot1_FountainJet", (0.73, 0.79, 0.73), 0.22, ambient=0.22)
    materials["glass"] = create_clear_glass("M_Mall8Lot1_GuardGlass", (0.36, 0.50, 0.46), 0.15)
    materials["shop_glass"] = create_clear_glass("M_Mall8Lot1_ShopGlass", (0.56, 0.60, 0.61), 0.075)
    return materials


def rectangle_light(label, center, width, length, lumens, radius, temperature, *, shadows=True):
    actor = spawn(unreal.RectLight, label, center, unreal.Rotator(pitch=-90))
    component = actor.get_component_by_class(unreal.RectLightComponent)
    component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    component.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
    component.set_editor_property("use_temperature", True)
    component.set_temperature(temperature)
    component.set_intensity(lumens)
    component.set_attenuation_radius(radius)
    component.set_editor_property("source_width", width)
    component.set_editor_property("source_height", length)
    component.set_editor_property("cast_shadows", shadows)
    return actor


def shop_spot(label, center, yaw, *, main=False):
    actor = spawn(unreal.SpotLight, label, center, unreal.Rotator(pitch=-68, yaw=yaw))
    component = actor.get_component_by_class(unreal.SpotLightComponent)
    component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    component.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
    component.set_editor_property("use_temperature", True)
    component.set_temperature(4550)
    component.set_intensity(130 if main else 110)
    component.set_attenuation_radius(405)
    component.set_inner_cone_angle(22)
    component.set_outer_cone_angle(47)
    component.set_source_radius(7.0)
    component.set_soft_source_radius(9.0)
    component.set_editor_property("cast_shadows", main)


def guardrail(label, start, end, z, materials):
    vector = (end[0] - start[0], end[1] - start[1])
    length = math.hypot(*vector)
    yaw = math.degrees(math.atan2(vector[1], vector[0]))
    count = max(1, round(length / 138))
    width = length / count

    def point(t, height):
        return (start[0] + vector[0] * t, start[1] + vector[1] * t, z + height)

    box(f"{label} blocage", point(0.5, 65), (length + 4, 3.8, 130),
        yaw=yaw, hidden=True, cast_shadow=False)
    post(f"{label} main courante", point(0, 108), point(1, 108), 3.1, materials["steel"],
         cast_shadow=True)
    post(f"{label} lisse au ras du sol", point(0, 6), point(1, 6), 2.0, materials["frame"])
    for index in range(count):
        t = (index + 0.5) / count
        box(f"{label} panneau en verre", point(t, 56.0), (width - 2.5, 1.15, 98),
            materials["glass"], yaw=yaw, collision=False, cast_shadow=False)
    for index in range(count + 1):
        t = index / count
        post(f"{label} montant", point(t, 3), point(t, 106), 1.8, materials["steel"])
        box(f"{label} sabot vissé", point(t, 2), (9, 8, 4), materials["steel"],
            yaw=yaw, collision=False)
        if z >= 0:
            for height in (18, 87):
                box(f"{label} pince inox", point(t, height), (7.5, 4, 4.8), materials["steel"],
                    yaw=yaw, collision=False)


def storefront(label, lo, hi, y, z, direction, materials, *, display=False, hero=False, depth=None):
    depth = depth or (226 if hero else 92)
    middle, width = (lo + hi) / 2, hi - lo
    shade = materials["frame"]
    warm = materials["fabricwall"]
    steel = materials["steel"]
    wall = materials["wall"]

    def layer(part, x, offset, height, size, surface, *, collision=False, shadow=True):
        return box(f"{label} {part}", (x, y + direction * offset, z + height), size, surface,
                   collision=collision, cast_shadow=shadow)

    layer("enseigne", middle, 0, 265, (width, 12, 49), materials["trim"])
    layer("joint de bandeau", middle, -5.5, 242, (width, 1.2, 1.8), steel)
    layer("retombée au plafond", middle, depth / 2, 303, (width, depth + 12, 34), wall)
    layer("profil bas", middle, 1, 7, (width, 18, 14), steel)
    layer("linteau", middle, 2, 236, (width, 19, 9.0), shade)
    for edge in (lo, hi):
        layer("montant périphérique", edge, 2, 125, (9.5, 19, 230), shade)
        layer("lame de jonction", edge, -7.9, 125, (2.1, 3.2, 230), steel)
    if not display:
        layer("tablier acier", middle, 10.8, 124, (width - 10, 7, 217), materials["shutter"], collision=True)
        layer("barre terminale", middle, 5.2, 16, (width - 12, 5, 5), steel)
        return

    layer("plancher pierre", middle, (depth + 4) / 2, 9, (width - 4, depth - 3, 18), materials["floor"])
    layer("fond opaque", middle, depth - 2, 124, (width, 10, 244), warm)
    layer("plafond intérieur", middle, depth / 2, 231, (width - 4, depth - 5, 6), materials["shop_ceiling"])
    for edge in (lo, hi):
        layer("joue de vitrine", edge, depth / 2, 123, (8, depth + 1, 229), warm)
    if hero:
        for index in range(1, 5):
            layer("joint du doublage", lo + index * width / 5, depth - 7.3, 125,
                  (0.7, 1.8, 213), shade)
        layer("socle du fond", middle, depth - 11, 24, (width - 20, 2.4, 12), steel)
    pane_count = 3 if hero else 1
    for index in range(pane_count):
        span = width / pane_count
        center = lo + span * (index + 0.5)
        layer("verre feuilleté", center, 1, 124, (span - 2.5, 1.2, 211.2),
              materials["shop_glass"], shadow=False)
        if index:
            layer("joint de verre", center - span / 2, 0.1, 124, (1.25, 2.1, 214), steel, shadow=False)
    layer("collision devanture", middle, 0, 124, (width - 5, 1.4, 215), None, collision=True, shadow=False
          ).set_actor_hidden_in_game(True)

    layer("rail d’éclairage", middle, 41, 225, (width - 30, 7, 4), steel)
    for index, fraction in enumerate((0.20, 0.49, 0.79) if hero else (0.30, 0.70)):
        x = lo + width * fraction
        layer("projecteur orienté", x, 41, 216, (6.2, 8, 12), shade)
        layer("diffuseur du spot", x, 42, 209.6, (5, 6, 1), materials["white"], shadow=False)
        if hero:
            shop_spot(f"{label} lumière {index + 1}", (x, y + direction * 46, z + 208.5),
                      90 * direction, main=index == 1)
            setback = (83, 106, 84)[index]
            pedestal = (9, 17, 7)[index]
            layer("piédestal pierre", x, setback, 18 + pedestal / 2, (59, 59, pedestal), materials["warmstone"])
            yaw = 90 * direction + (18, 30, -18)[index]
            place_figure(spawn, materials, index, (x, y + direction * setback, z + 18 + pedestal), yaw)
    if hero:
        rectangle_light(f"{label} lumière du fond", (middle + 44, y + direction * 174, z + 225),
                        65, 110, 98, 270, 4600, shadows=False)
        place_textiles("Portant au fond de la vitrine du 8", (middle + 55, y + direction * 172, z + 18),
                       -90 * direction, materials, scale=0.82)


def place_textiles(label, point, yaw, materials, *, scale=1.0, cast_shadow=True):
    mesh = import_mesh("Decor", "SM_Mall8Deco_Textiles")
    component = place_mesh(spawn, label, mesh, point, yaw, scale=scale, cast_shadow=cast_shadow)
    assign_slots(mesh, component, TEXTILE_SLOTS, materials)


def build_gallery_shell(materials):
    slab("Dalle supérieure, dix mètres étalon", FRONT, NOSE + 1, SHOP_Y, EDGE_Y, DECK, materials)
    slab("Promenade gauche de la volée", NOSE, 690, SHOP_Y, -118.5, DECK, materials)
    slab("Bord nord de la volée", NOSE, 690, 118.5, EDGE_Y, DECK, materials)
    slab("Pont visible au-delà de la volée", 689, BACK, SHOP_Y, EDGE_Y, DECK, materials)
    slab("Palier bas de la volée", 555, 945, SHOP_Y, EDGE_Y, 0, materials)
    solid("Sous-face du plafond acoustique", (268, -145, CEILING + 8),
          (2555, 710, 16), materials["ceiling"])
    box("Mur arrière du départ", (FRONT - 8, -50, DECK + 159),
        (16, 500, 318), materials["wall"])
    box("Limite de circulation de la travée", (BACK + 8, -50, DECK + 159),
        (16, 500, 318), hidden=True, cast_shadow=False)
    # Continue the architecture past the play boundary so it reads as part of a mall.
    slab("Fond visible de la galerie", BACK, BACK + 710, SHOP_Y, EDGE_Y, DECK, materials, collision=False)
    solid("Plafond du fond de galerie", (BACK + 365, -50, CEILING + 8), (730, 500, 16), materials["ceiling"])
    for y in (SHOP_Y - 136, EDGE_Y + 9):
        solid("Retour architectural du fond", (BACK + 355, y, DECK + 159), (710, 18, 318), materials["wall"])
    for index, (lo, hi) in enumerate(((BACK, BACK + 350), (BACK + 350, BACK + 710))):
        distant_storefront("Commerce en perspective", lo, hi, SHOP_Y, DECK, materials,
                           axis="side", display=index == 0, direction=-1)
    distant_storefront("Fond de galerie", -282, 180, BACK + 706, DECK, materials, axis="end", display=False)
    for x in (BACK + 165, BACK + 480):
        build_fluorescent_fixture(box, materials, "Cassette du fond", x, -60, FIXTURE_Z, *FIXTURE_SIZE)
        rectangle_light("Lumière du fond de galerie", (x, -60, CEILING - 7.5), 53, 115, 370, 490, 4650)
    solid("Façade du palier en bas", (946, -43, 134), (32, 500, 268), materials["wall"])
    solid("Soffite du palier bas", (840, -44, 269), (300, 512, 16), materials["ceiling"])
    box("Limite visible palier bas", (925, 0, 107), (19, 236, 214), materials["shutter"])
    box("Limite gauche palier bas", (747, SHOP_Y, 115), (391, 17, 230), materials["wall"])
    guardrail("Garde-corps à droite de la galerie", (FRONT, EDGE_Y), (BACK, EDGE_Y), DECK, materials)
    guardrail("Garde-corps du palier bas bord atrium", (555, EDGE_Y), (944, EDGE_Y), 0, materials)
    for y in (-118.5, 118.5):
        guardrail("Garde-corps du pourtour de la trémie", (231, y), (689, y), DECK, materials)
    guardrail("Garde-corps en bout de trémie", (689, -118.5), (689, 118.5), DECK, materials)
    for rear, near, z, display, name in (
        (-997, -557, DECK, True, "Vitrine du 8"), (-557, -131, DECK, True, "Commerce voisin"),
        (-131, 250, DECK, True, "Deuxième vitrine"), (250, 660, DECK, False, "Rideau suivant"),
        (660, 1060, DECK, False, "Commerce sur pont"), (1060, BACK - 2, DECK, False, "Dernière devanture"),
    ):
        storefront(name, rear, near, SHOP_Y, z, -1, materials, display=display,
                   hero=name == "Vitrine du 8")
    sign("LIGNE  /  PRÊT-À-PORTER", (-777, SHOP_Y + 7, DECK + 262), 90, 14, CREAM)
    sign("MAILLE  /  VÊTEMENTS", (-344, SHOP_Y + 7, DECK + 262), 90, 14, CREAM)
    sign("ATELIER  /  MAISON", (69, SHOP_Y + 7, DECK + 262), 90, 13, CREAM)
    place_textiles("Portants du commerce voisin", (-380, -353, DECK + 18), 90, materials, scale=0.86)
    place_figure(spawn, materials, 0, (-247, -352, DECK + 18), 112)
    rectangle_light("Éclairage du commerce voisin", (-326, -331, DECK + 223),
                    52, 124, 230, 270, 4650, shadows=False)
    place_textiles("Portant et linge en vitrine", (61, -357, DECK + 18), 90, materials)
    rectangle_light("Éclairage de la vitrine textile", (64, -344, DECK + 221), 55, 85, 280, 370, 4050)

    for x, y in GALLERY_FIXTURES:
        build_fluorescent_fixture(box, materials, "Cassette opale", x, y, FIXTURE_Z, *FIXTURE_SIZE)
        rectangle_light("Lumière de galerie", (x, y, CEILING - 7.5), 53, 115, 410, 580, 5000)
    build_air_grille(box, materials, (-620, -65, CEILING - 3.5))
    rectangle_light("Lumière du palier 7", (768, -10, 252), 57, 98, 430, 560, 4800)


def build_signage_and_furniture(materials):
    x, y, radius = -460, -145, 46
    post("Pilier étalon en pierre satinée", (x, y, DECK), (x, y, CEILING), radius, materials["column"],
         collision=True, cast_shadow=True)
    post("Plinthe protectrice en inox", (x, y, DECK + 0.05), (x, y, DECK + 12), radius + 1.1,
         materials["steel"], cast_shadow=True)
    facing = math.radians(146)
    sign("8", (x + (radius + 0.6) * math.cos(facing), y + (radius + 0.6) * math.sin(facing), DECK + 185),
         146, 104, DARK)

    x, y = -132, 26
    solid("Caisson double-face SORTIE", (x, y, DECK + 231), (9.5, 178, 39), materials["exit_sign"])
    solid("Filet inox bas", (x, y, DECK + 211.1), (10.4, 181, 2.1), materials["steel"])
    for offset in (-66, 66):
        post("Suspente du panneau", (x, y + offset, DECK + 250), (x, y + offset, CEILING), 0.95,
             materials["steel"])
    for side in (-1, 1):
        face, yaw = x + side * 5.35, 180 if side < 0 else 0
        sign("SORTIE", (face, y + side * 13, DECK + 231), yaw, 25, CREAM)
        arrow_y = y - side * 60
        bottom = (face, arrow_y, DECK + 223)
        for source in ((face, arrow_y, DECK + 242), (face, arrow_y - 6, DECK + 229),
                       (face, arrow_y + 6, DECK + 229)):
            post("Flèche de sortie", source, bottom, 1.1, materials["white"])
    # Keep the lower label inside the opening's sightline from the upper landing.
    solid("Plaque du palier inférieur", (911, -43, 145), (5, 96, 92), materials["exit_sign"])
    sign("7", (907, -43, 145), 180, 68, CREAM)

    bench = import_mesh("Decor", "SM_Mall8Deco_Bench")
    component = place_mesh(spawn, "Banc public, lattes de chêne", bench, (-555, -230, DECK), -90)
    assign_slots(bench, component, {"shopoak": "oak", "steel": "steel", "frame": "frame"}, materials)
    box("Collision du banc", (-555, -230, DECK + 22), (181, 70, 44),
        hidden=True, cast_shadow=False)
    directory = import_mesh("Decor", "SM_Mall8Deco_Directory")
    point, yaw = (-620, -125, DECK), -30
    component = place_mesh(spawn, "Plan public des étages", directory, point, yaw, scale=0.86)
    assign_slots(directory, component, {"frame": "frame", "steel": "steel", "trim": "trim",
                                      "directoryink": "directory"}, materials)
    box("Collision du plan public", (point[0], point[1], DECK + 99), (34, 74, 198),
        yaw=yaw, hidden=True, cast_shadow=False)
    face_yaw = 150
    angle = math.radians(face_yaw)
    normal = (math.cos(angle), math.sin(angle))
    right = (-normal[1], normal[0])

    def directory_point(depth, across, height):
        return (point[0] + normal[0] * depth + right[0] * across,
                point[1] + normal[1] * depth + right[1] * across, DECK + height)

    # Mount the level legend on the public-facing side of the existing totem.
    box("Plaque du plan des étages", directory_point(18, 0, 130), (1.3, 58, 120),
        materials["exit_sign"], yaw=face_yaw, collision=False, cast_shadow=False)
    sign("PLAN", directory_point(19, 0, 179), face_yaw, 11, CREAM)
    for floor in range(8, -1, -1):
        height = 76 + floor * 11
        sign(str(floor), directory_point(19, -17, height), face_yaw, 8.5, CREAM)
        width = 29 if floor == 8 else 23
        box("Repère sur le plan des étages", directory_point(19, 5, height), (0.5, width, 1.8),
            materials["white"], yaw=face_yaw, collision=False, cast_shadow=False)
    place_plant(spawn, materials, (-158, -242, DECK), 0.92)
    box("Collision du pot", (-158, -242, DECK + 22), (48, 47, 44),
        hidden=True, cast_shadow=False)
    place_plant(spawn, materials, (-912, -502, DECK + 18), 0.67)


def distant_storefront(label, lo, hi, front, z, materials, *, axis, display, direction=1, shop_name=None):
    span, width = (lo + hi) / 2, hi - lo

    def point(center, offset, height):
        position = (center, front + direction * offset, z + height)
        return (position[1], position[0], position[2]) if axis == "end" else position

    def section(part, center, offset, height, size, material):
        if axis == "end":
            size = (size[1], size[0], size[2])
        box(f"{label} {part}", point(center, offset, height), size, materials[material],
            collision=False, cast_shadow=False)

    section("bandeau", span, 2, 255, (width + 5, 11, 40), "trim")
    if shop_name:
        sign(shop_name, point(span, -7, 255), 180 if axis == "end" else -90 * direction, 15, CREAM)
    section("seuil", span, 2, 7, (width + 5, 15, 13), "steel")
    for jamb in (lo, hi):
        section("piédroit minéral", jamb, 13, 135, (12, 35, 270), "wall")
    if not display:
        section("rideau métallique en retrait", span, 17, 124, (width - 7, 7, 221), "shutter")
        return
    for offset in (-0.25, 0.25):
        section("vitrage", span + width * offset, 3, 124, (width / 2 - 7, 1.2, 222), "shop_glass")
    section("joint de vitrage", span, 2, 124, (3, 4, 222), "steel")
    section("fond de l’étalage", span, 117, 123, (width - 6, 8, 220), "display_back")
    for jamb in (lo + 7, hi - 7):
        section("joue de vitrine en retrait", jamb, 61, 124, (8, 115, 226), "display_back")
    section("rail lumineux", span, 12, 231, (width - 32, 4, 2), "white")
    section("plancher d’étalage", span, 58, 6, (width - 8, 111, 12), "warmstone")
    section("étagère", span - width * 0.24, 78, 70, (66, 45, 4), "oak")
    for index, material in enumerate(("cream", "sage", "charcoal")):
        section("textile plié", span - width * 0.24, 78, 76 + 5 * index, (47 - 4 * index, 30, 5), material)
    if z >= -640:
        yaw = 180 if axis == "end" else -90 * direction
        place_textiles(f"{label} articles exposés", point(span + width * 0.07, 69, 13), yaw,
                       materials, scale=0.62, cast_shadow=False)
    else:
        section("table haute d’exposition", span + width * 0.13, 69, 91, (130, 53, 6), "oak")
        for index, material in enumerate(("rust", "cream", "charcoal")):
            section("article exposé", span + width * 0.13 + (index - 1) * 32, 63, 107, (25, 27, 25), material)
    rectangle_light(f"{label} éclairage de la vitrine", point(span, 42, 216), 54, 100, 145, 300, 4550,
                    shadows=False)


def atrium_shell(materials):
    # Seven visible storeys plus the opposite deck of the current level.
    for floor in range(1, 9):
        z = GROUND + floor * 320
        slab("Balcon opposé", FRONT, BACK, FAR_Y, FAR_Y + FAR_WALK, z, materials, collision=False)
        slab("Balcon d’about", BACK - 1, ROOF_END, EDGE_Y, FAR_Y + FAR_WALK, z, materials, collision=False)
        solid("Plafond du balcon opposé", ((FRONT + BACK) / 2, FAR_Y + FAR_WALK / 2, z + 283),
              (BACK - FRONT, FAR_WALK, 8), materials["balcony_ceiling"])
        solid("Plafond du balcon d’about", ((BACK + ROOF_END) / 2, (EDGE_Y + FAR_Y + FAR_WALK) / 2, z + 283),
              (ROOF_END - BACK, FAR_Y + FAR_WALK - EDGE_Y, 8), materials["balcony_ceiling"])
        if floor == 7:
            for lo, hi in ((FRONT, 555), (945, BACK)):
                slab("Balcon sous la volée", lo, hi, SHOP_Y, EDGE_Y, z, materials, collision=False)
        elif floor < 7:
            slab("Balcon sous la volée", FRONT, BACK, SHOP_Y, EDGE_Y, z, materials, collision=False)
        guardrail("Balustrade opposée", (FRONT, FAR_Y), (BACK, FAR_Y), z, materials)
        guardrail("Balustrade d’about", (BACK, EDGE_Y), (BACK, FAR_Y), z, materials)
        for index, x in enumerate((-978, -560, -205, 241, 602, 1054)):
            front = FAR_Y + 207
            next_x = (-560, -205, 241, 602, 1054, BACK)[index]
            center = (x + next_x) / 2
            distant_storefront("Commerce côté atrium", x, next_x - 8, front, z, materials,
                               axis="side", display=(floor + index) % 3 != 1,
                               shop_name=STORE_SIGNS[(floor + index) % len(STORE_SIGNS)] if floor >= 6 else None)
            build_fluorescent_fixture(box, materials, "Cassette du balcon opposé", center, FAR_Y + 104, z + 275, 84, 45)
            post("Pilier de galerie distante", (x + 19, FAR_Y + 126, z),
                 (x + 19, FAR_Y + 126, z + 279), 22, materials["column"])
            rectangle_light("Éclairage de galerie opposée", (center, FAR_Y + 108, z + 271),
                            50, 83, 395, 430, 4700, shadows=False)
            if (index + 2 * floor) % 5 == 0:
                place_plant(spawn, materials, (x + 55, FAR_Y + 58, z), 0.79)
        for index, (lo, hi) in enumerate(((215, 624), (636, 1045), (1057, 1487))):
            y = (lo + hi) / 2
            distant_storefront("Commerce en tête d’atrium", lo, hi, BACK + 207, z, materials,
                               axis="end", display=(floor + index) % 3 != 0,
                               shop_name=STORE_SIGNS[(floor * 2 + index) % len(STORE_SIGNS)] if floor >= 6 else None)
            build_fluorescent_fixture(box, materials, "Cassette du fond de l’atrium", BACK + 121, y, z + 275, 51, 84)
            rectangle_light("Lumière d’about d’atrium", (BACK + 121, y, z + 270), 45, 68,
                            465, 440, 4700, shadows=False)
            if index < 2:
                post("Pilier en tête d’atrium", (BACK + 108, hi + 10, z),
                     (BACK + 108, hi + 10, z + 279), 23, materials["column"])
    slab("Dallage du rez-de-chaussée", FRONT, BACK + 330, EDGE_Y - 36, FAR_Y + 300, GROUND, materials,
         collision=False)
    for label, x, y, sx, sy in (
        ("Volume côté rue", (FRONT + ROOF_END) / 2, FAR_Y + 340, ROOF_END - FRONT + 21, 21),
        ("Volume du fond", ROOF_END + 12, 974, 18, 1658),
        ("Volume à l’autre bout", FRONT - 10, 976, 20, 1658),
    ):
        solid(label, (x, y, (GROUND + CEILING) / 2), (sx, sy, CEILING - GROUND), materials["wall"])
    build_vault(materials)

    x, y = FOUNTAIN
    post("Fond du bassin", (x, y, GROUND), (x, y, GROUND + 24), 144, materials["warmstone"],
         cast_shadow=True)
    post("Miroir d’eau", (x, y, GROUND + 24), (x, y, GROUND + 26), 133, materials["water"])
    for index in range(40):
        a = math.tau * index / 40
        b = a + math.tau / 40
        start = (x + math.cos(a) * 138, y + math.sin(a) * 138, GROUND + 27)
        end = (x + math.cos(b) * 138, y + math.sin(b) * 138, GROUND + 27)
        post("Margelle de la fontaine", start, end, 6.1, materials["warmstone"])
    for index, height in enumerate((125, 94, 90, 82, 77)):
        a = (index - 1) * 1.83
        r = 0 if index == 0 else 27
        start = (x + math.cos(a) * r, y + math.sin(a) * r, GROUND + 26)
        end = (x + math.cos(a) * (r + 9), y + math.sin(a) * (r + 7), GROUND + height)
        post("Jet de la fontaine", start, end, 1.5 if index else 2.3, materials["jet"])
    for lx, ly in ((x - 134, y - 152), (x + 141, y + 71), (x + 330, y - 302)):
        rectangle_light("Éclairage chaud du hall bas", (lx, ly, GROUND + 266), 80, 95, 840, 610, 4200)


def build_vault(materials):
    near, far = EDGE_Y + 59, FAR_Y + 160
    center_y, radius = (near + far) / 2, (far - near) / 2
    center_x, length = (FRONT + ROOF_END) / 2, ROOF_END - FRONT
    spring, rise = CEILING + 25, 490
    angles = tuple(math.radians(degrees) for degrees in range(10, 171, 10))
    section = [(center_y - radius * math.cos(angle), spring + rise * math.sin(angle)) for angle in angles]
    for y in (near, far):
        solid("Costière de verrière", (center_x, y, CEILING + 57), (length + 8, 41, 115), materials["roof_sill"])

    for (y0, z0), (y1, z1) in zip(section, section[1:]):
        tangent = math.hypot(y1 - y0, z1 - z0)
        pitch = math.degrees(math.atan2(z1 - z0, y1 - y0))
        y, z = (y0 + y1) / 2, (z0 + z1) / 2
        box("Vitrage segmenté de la voûte", (center_x, y, z), (tangent + 2, length, 2.4),
            materials["roof_glazing"], pitch=pitch, yaw=90, collision=False, cast_shadow=False)
        for x in (*range(FRONT + 12, ROOF_END, 320), ROOF_END - 6):
            box("Arceau en aluminium de la verrière", (x, y, z - 4.8), (tangent + 4, 9.0, 8.0),
                materials["roof_structure"], pitch=pitch, yaw=90, collision=False, cast_shadow=False)
        # Overlap the chord behind the interior ribs so the top of each rectangular pane stays hidden.
        bottom = CEILING + 8
        height = max(z0, z1) - bottom + 3
        solid("Vitrage du pignon", (ROOF_END, y, bottom + height / 2),
              (4, y1 - y0 + 1, height), materials["roof_glazing"])
        post("Montant de pignon", (ROOF_END - 3, y0, bottom), (ROOF_END - 3, y0, z0), 2.5, materials["roof_structure"])
    for y, z in section:
        post("Traverse longitudinale de verrière", (FRONT, y, z - 3), (ROOF_END, y, z - 3),
             2.3, materials["roof_structure"])


def configure_world():
    configure_level_lighting()
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    settings = unreal.GameplayStatics.get_actor_of_class(world, unreal.WorldSettings)
    settings.set_editor_property("default_game_mode", unreal.Mall8Lot1Mode.static_class())
    probe = unreal.load_asset("/Game/Mall8/Textures/T_RefletsInterieurs")
    if isinstance(probe, unreal.TextureCube):
        sky = spawn(unreal.SkyLight, "Rebond froid de la verrière", (98, 900, 750))
        fill = sky.get_component_by_class(unreal.SkyLightComponent)
        fill.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        fill.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        fill.set_cubemap(probe)
        fill.set_intensity(0.45)
    exposure = spawn(unreal.PostProcessVolume, "Exposition fixe travée étalon", (0, 0, 320))
    exposure.set_editor_property("unbound", True)
    postprocess = exposure.get_editor_property("settings")
    for key, value in (
        ("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL),
        ("auto_exposure_apply_physical_camera_exposure", False),
        ("auto_exposure_bias", -2.25),
        ("bloom_intensity", 0.16),
        ("motion_blur_amount", 0.0),
    ):
        postprocess.set_editor_property("override_" + key, True)
        postprocess.set_editor_property(key, value)
    exposure.set_editor_property("settings", postprocess)


def create_lot1():
    if assets.does_asset_exist(MAP):
        assert levels.load_level(MAP), "Impossible d’ouvrir la travée étalon."
        previous = [actor for actor in actors.get_all_level_actors()
                    if GENERATED_TAG in actor.get_editor_property("tags")]
        if previous:
            assert actors.destroy_actors(previous)
    else:
        assert levels.new_level(MAP, is_partitioned_world=False)
    configure_world()
    materials = make_materials()
    build_gallery_shell(materials)
    build_signage_and_furniture(materials)
    atrium_shell(materials)
    belt = build_escalator(materials, flight_id=8)
    for field in ("step_mesh", "support_actor", "tread_material", "edge_material"):
        assert belt.get_editor_property(field), field
    mark(spawn(unreal.PlayerStart, "Départ de la travée", ARRIVAL, unreal.Rotator(pitch=-3, yaw=-4)),
         "Mall8.Spawn.8")
    # Keep the acoustical sources tied to the architectural objects.
    from Mall8Lot1Audio import install_lot1_audio
    install_lot1_audio(spawn, motor_position=(35, 0, 290), vent_position=(-620, -65, 629))
    assert levels.save_current_level(), "Impossible d’enregistrer la travée étalon."
    unreal.log(f"MALL8_LOT1_READY {MAP} 1000x500x320cm tiles=60cm vollee=8")


if __name__ == "__main__":
    create_lot1()
