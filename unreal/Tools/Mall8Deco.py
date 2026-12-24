import json
import math
from pathlib import Path

import unreal

from Mall8Atrium import TEXTILE_BAYS
from Mall8Level import floor_height
from Mall8Materials import ASSETS, EDITOR, ROOT, import_texture, make_surface
from Mall8Meshes import assign_slots, import_mesh, place_mesh


SOURCE = Path("Models") / "Decor"
TEXTURES = SOURCE / "Textures"
COFFEE_TEXTURES = SOURCE / "Source" / "CoffeeCart_01" / "textures"
MATERIAL_DIRECTORY = ROOT + "/Materials"
GROUND_Z = floor_height(0)

# The origin and yaw refer to the centre of the base and to the public side.
# Only fixed furnishings in circulation space receive simple collision proxies.
PLACEMENTS = (
    ("Textiles", "Étalage de la boutique ouverte du 8", (584, -610, 340), 90, 1.0, False),
    *(("Textiles", f"Étalage textile de l’atrium au {floor}",
       (255 if direction < 0 else 1905, lane, floor_height(floor) + 14),
       0 if direction < 0 else 180, 1.0, False) for floor, direction, lane in TEXTILE_BAYS),
    ("Bench", "Banc de la galerie haute", (664, 486, 320), -90, 0.85, True),
    ("Directory", "Plan du centre à l’étage 8", (1445, 4960, 320), -90, 1.0, True),
    ("Directory", "Plan du centre dans le hall", (1685, 1283, GROUND_Z), 180, 0.82, True),
    ("Bench", "Banc du hall", (1664, 1405, GROUND_Z), 180, 0.85, True),
    ("Recycling", "Borne de tri du hall", (1674, 1645, GROUND_Z), 180, 1.0, True),
    ("Cleaning", "Chariot d’entretien rangé", (824, 4970, GROUND_Z), -90, 1.0, True),
    ("Coffee", "Chariot café de la galerie", (1585, 4966, GROUND_Z), -90, 0.84, True),
)


def pbr_material(name, color_map, normal_map, packed_map, *, fill=0.16, two_sided=False):
    path = f"{MATERIAL_DIRECTORY}/{name}"
    if ASSETS.does_asset_exist(path):
        material = unreal.load_asset(path)
        EDITOR.delete_all_material_expressions(material)
    else:
        material = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            name, MATERIAL_DIRECTORY, unreal.Material, unreal.MaterialFactoryNew(),
        )
    assert material
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    material.set_editor_property("tangent_space_normal", True)
    material.set_editor_property("two_sided", two_sided)
    compression = unreal.TextureCompressionSettings
    sampler = unreal.MaterialSamplerType
    prop = unreal.MaterialProperty

    color = EDITOR.create_material_expression(material, unreal.MaterialExpressionTextureSample, -580, 0)
    color.set_editor_property("texture", import_texture(f"T_{name}_Color", color_map))
    tint = EDITOR.create_material_expression(material, unreal.MaterialExpressionVectorParameter, -580, 250)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    tinted = EDITOR.create_material_expression(material, unreal.MaterialExpressionMultiply, -330, 0)
    assert EDITOR.connect_material_expressions(color, "RGB", tinted, "A")
    assert EDITOR.connect_material_expressions(tint, "", tinted, "B")
    assert EDITOR.connect_material_property(tinted, "", prop.MP_BASE_COLOR)
    ambient = EDITOR.create_material_expression(material, unreal.MaterialExpressionMultiply, -140, 0)
    ambient.set_editor_property("const_b", fill)
    assert EDITOR.connect_material_expressions(tinted, "", ambient, "A")
    assert EDITOR.connect_material_property(ambient, "", prop.MP_EMISSIVE_COLOR)

    normal = EDITOR.create_material_expression(material, unreal.MaterialExpressionTextureSample, -580, 505)
    normal.set_editor_property("texture", import_texture(
        f"T_{name}_Normal", normal_map, compression=compression.TC_NORMALMAP,
    ))
    normal.set_editor_property("sampler_type", sampler.SAMPLERTYPE_NORMAL)
    assert EDITOR.connect_material_property(normal, "RGB", prop.MP_NORMAL)

    packed = EDITOR.create_material_expression(material, unreal.MaterialExpressionTextureSample, -580, 805)
    packed.set_editor_property("texture", import_texture(f"T_{name}_ARM", packed_map, compression=compression.TC_MASKS))
    packed.set_editor_property("sampler_type", sampler.SAMPLERTYPE_MASKS)
    for channel, setting in (("R", prop.MP_AMBIENT_OCCLUSION), ("G", prop.MP_ROUGHNESS), ("B", prop.MP_METALLIC)):
        assert EDITOR.connect_material_property(packed, channel, setting)
    assert ASSETS.save_loaded_asset(material)
    return material


def material_tint(name, master, color):
    asset = f"MI_Mall8Deco_{name}"
    path = f"{MATERIAL_DIRECTORY}/{asset}"
    instance = unreal.load_asset(path) if ASSETS.does_asset_exist(path) else (
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            asset, MATERIAL_DIRECTORY, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew(),
        )
    )
    assert instance
    EDITOR.set_material_instance_parent(instance, master)
    assert EDITOR.set_material_instance_vector_parameter_value(instance, "Tint", unreal.LinearColor(*color, 1.0))
    assert ASSETS.save_loaded_asset(instance)
    return instance


def decor_surfaces(surfaces):
    wool = pbr_material("M_Mall8Deco_Wool", TEXTURES / "Wool-Color.jpg", TEXTURES / "Wool-NormalDX.jpg",
                        TEXTURES / "Wool-ARM.jpg", fill=0.24)
    palette = {
        "FabricIvory": (1.17, 1.10, 0.95),
        "FabricNavy": (0.25, 0.36, 0.53),
        "FabricSage": (0.55, 0.68, 0.53),
        "FabricRust": (0.82, 0.43, 0.27),
        "FabricOchre": (0.79, 0.64, 0.31),
    }
    decor = {role.casefold(): material_tint(role, wool, tint) for role, tint in palette.items()}
    decor.update(
        steel=surfaces["steel"], frame=surfaces["frame"], trim=surfaces["trim"],
        shopglass=surfaces["shop_glass"],
        shopoak=pbr_material("M_Mall8Deco_Oak", TEXTURES / "Oak-Color.jpg", TEXTURES / "Oak-NormalDX.jpg",
                             TEXTURES / "Oak-ARM.jpg"),
        shoppaint=make_surface("M_Mall8Deco_Paint", (0.33, 0.32, 0.28), 0.56, ambient=0.42),
        cleaningblue=make_surface("M_Mall8Deco_CleaningBlue", (0.035, 0.10, 0.14), 0.61, ambient=0.34),
        cleaningyellow=make_surface("M_Mall8Deco_CleaningYellow", (0.46, 0.31, 0.055), 0.63, ambient=0.28),
        directoryink=make_surface(
            "M_Mall8Deco_DirectoryInk", None, 0.40, ambient=0.39,
            texture=import_texture("T_Mall8Deco_Directory", TEXTURES / "Directory.png", clamp=True),
        ),
        coffeemugs=make_surface("M_Mall8Deco_CoffeeMugs", (0.55, 0.51, 0.43), 0.24, ambient=0.33),
    )
    for part in ("cart", "props"):
        decor["coffee" + part] = pbr_material(
            f"M_Mall8Deco_Coffee_{part}", COFFEE_TEXTURES / f"CoffeeCart_01_{part}_diff_1k.jpg",
            TEXTURES / f"Coffee-{part}-NormalDX.png", COFFEE_TEXTURES / f"CoffeeCart_01_{part}_arm_1k.jpg",
            fill=0.22, two_sided=True,
        )
    return decor


def build_decor(spawn, surfaces, *, box, sign, spot):
    source_directory = Path(__file__).resolve().parents[1] / "SourceArt" / SOURCE
    inventory = {row["file"]: row for row in json.loads(
        (source_directory / "mesh-inventory.json").read_text(encoding="utf-8")
    )}
    materials = decor_surfaces(surfaces)
    meshes = {}
    for asset, label, point, yaw, scale, collision in PLACEMENTS:
        filename = f"SM_Mall8Deco_{asset}"
        record = inventory[filename]
        low, high = record["bounds_cm_x_forward"]
        size = tuple(high[index] - low[index] for index in range(3))
        if asset not in meshes:
            mesh = import_mesh("Decor", filename)
            bounds = mesh.get_bounds()
            measured = bounds.box_extent
            assert all(math.isclose(extent * 2, reference, abs_tol=0.75)
                       for extent, reference in zip((measured.x, measured.y, measured.z), size)), (label, bounds)
            assert abs(bounds.origin.z - measured.z) < 0.75, (label, bounds)
            meshes[asset] = mesh
        mesh = meshes[asset]
        component = place_mesh(spawn, label, mesh, point, yaw, scale=scale, cast_shadow=False)
        assign_slots(mesh, component, {slot.casefold(): slot.casefold() for slot in record["slots"]}, materials)
        if collision:
            height = size[2] * scale
            center = (*point[:2], point[2] + height / 2)
            extents = (size[0] * scale, size[1] * scale, height)
            box(f"Collision {label}", center, extents, yaw=yaw, hidden=True, cast_shadow=False)

    # Two smaller volumes approximate the fixtures in the open shop.
    box("Collision portant de prêt-à-porter", (648.8, -606.8, 418.4), (122.8, 56, 156.8),
        hidden=True, cast_shadow=False)
    box("Collision rayonnage de prêt-à-porter", (507.8, -613.8, 440), (100, 45, 200),
        hidden=True, cast_shadow=False)
    sign("PRÊT-À-PORTER", (584, -527.2, 583), 90, 22, (230, 222, 200))
    cafe_z = GROUND_Z + 228
    box("Enseigne du café", (1585, 5018, cafe_z), (146, 6, 39), surfaces["trim"],
        collision=False, cast_shadow=False)
    sign("CAFÉ", (1585, 5014.4, cafe_z), -90, 24, (230, 222, 200))
    spot("Lumière du comptoir café", (1585, 4889, GROUND_Z + 263), 2300, 380,
         pitch=-67, yaw=90, outer=53, tint=(1.0, 0.85, 0.67))
    unreal.log(f"MALL8_DECOR meshes={len(meshes)} placements={len(PLACEMENTS)}")
