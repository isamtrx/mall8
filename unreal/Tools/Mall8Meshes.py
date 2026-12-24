from pathlib import Path

import unreal


MODELS = Path(__file__).resolve().parents[1] / "SourceArt" / "Models"
DESTINATION = "/Game/Mall8/Meshes"
ASSETS = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)

RAIL_PARTS = {
    "Rubber": "moving_handrail",
    "Steel": "steel",
    "Glass": "glass",
}
FIGURE_FILES = ("Mall8_BlouseSkirt", "Mall8_SleevelessDress", "Mall8_ShirtTrousers")
FIGURE_SLOTS = {
    "mannequinivory": "mannequin",
    "plinthwarmstone": "plinth",
    "creamblouse": "cream",
    "charcoalskirt": "charcoal",
    "darkdress": "charcoal",
    "lightshirt": "shirt",
    "beigetrousers": "trousers",
}


def escalator_axes_valid(mesh, filename):
    bounds = mesh.get_bounds()
    extent = bounds.box_extent
    if filename == "SM_Mall8Escalator_Step":
        return 15.4 < extent.x < 15.7 and 101 < extent.y < 102 and abs(bounds.origin.z + extent.z) < 0.075
    return 250 < extent.x < 410 and 95 < extent.y < 150 and 225 < bounds.origin.x < 335


def import_mesh(group, filename):
    source = MODELS / group / f"{filename}.fbx"
    assert source.is_file(), f"FBX introuvable : {source}"
    asset_path = f"{DESTINATION}/{filename}"
    exists = ASSETS.does_asset_exist(asset_path)
    asset_file = MODELS.parents[1] / "Content" / "Mall8" / "Meshes" / f"{filename}.uasset"
    if exists:
        existing = unreal.load_asset(asset_path)
        needs_axis_repair = group == "Escalator" and not escalator_axes_valid(existing, filename)
        if not needs_axis_repair and asset_file.is_file() and source.stat().st_mtime_ns <= asset_file.stat().st_mtime_ns:
            return existing
        if group == "Escalator":
            # The legacy FBX reimporter reads settings saved on the mesh during an unattended reimport.
            previous = existing.get_editor_property("asset_import_data")
            if isinstance(previous, unreal.FbxStaticMeshImportData):
                for name in ("convert_scene", "convert_scene_unit", "force_front_x_axis"):
                    previous.set_editor_property(name, True)

    ui = unreal.FbxImportUI()
    for name in ("import_as_skeletal", "import_animations", "import_materials", "import_textures",
                 "automated_import_should_detect_type"):
        ui.set_editor_property(name, False)
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    data = ui.get_editor_property("static_mesh_import_data")
    for name in ("combine_meshes", "convert_scene", "convert_scene_unit", "force_front_x_axis",
                 "generate_lightmap_u_vs"):
        data.set_editor_property(name, True)
    data.set_editor_property("build_nanite", False)
    data.set_editor_property("auto_generate_collision", False)
    data.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)

    task = unreal.AssetImportTask()
    for name, value in {
        "filename": str(source),
        "destination_path": DESTINATION,
        "destination_name": filename,
        "automated": True,
        "save": True,
        "replace_existing": exists,
        "replace_existing_settings": exists,
        "factory": unreal.FbxFactory(),
        "options": ui,
    }.items():
        task.set_editor_property(name, value)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    imported = [obj for obj in task.get_objects() if isinstance(obj, unreal.StaticMesh)]
    assert len(imported) == 1, f"Un seul maillage attendu pour {filename}, import={len(imported)}"
    mesh = imported[0]
    bounds = mesh.get_bounds()
    if group == "Escalator":
        assert escalator_axes_valid(mesh, filename), f"Orientation FBX inattendue {filename} : {bounds}"
    unreal.log(f"MALL8_MESH {filename} origin={bounds.origin} extent={bounds.box_extent}")
    return mesh


def place_mesh(spawn, name, mesh, point, yaw, *, scale=1.0, cast_shadow=True):
    actor = spawn(unreal.StaticMeshActor, name, point, unreal.Rotator(yaw=yaw))
    actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    component = actor.static_mesh_component
    component.set_static_mesh(mesh)
    component.set_collision_profile_name("NoCollision")
    component.set_cast_shadow(cast_shadow)
    return component


def assign_slots(mesh, component, material_keys, surfaces):
    seen = set()
    for index, slot in enumerate(mesh.get_editor_property("static_materials")):
        name = str(slot.get_editor_property("material_slot_name")).casefold()
        assert name in material_keys, f"Matériau inconnu {mesh.get_name()} : {name}"
        component.set_material(index, surfaces[material_keys[name]])
        seen.add(name)
    assert seen, f"Maillage sans matériau {mesh.get_name()}"


def place_escalator(spawn, surfaces, point=(0, 0, 0), yaw=0):
    for part, surface in RAIL_PARTS.items():
        mesh = import_mesh("Escalator", f"SM_Mall8Escalator_{part}")
        component = place_mesh(spawn, f"Escalator {part}", mesh, point, yaw,
                               cast_shadow=part in {"Rubber", "Steel"})
        component.set_material(0, surfaces[surface])
        assert component.get_material(0) == surfaces[surface], f"Matériau d’escalator absent : {part}"


def escalator_step_mesh():
    mesh = import_mesh("Escalator", "SM_Mall8Escalator_Step")
    slots = {str(slot.get_editor_property("material_slot_name")).casefold()
             for slot in mesh.get_editor_property("static_materials")}
    assert slots == {"treads", "yellow"}, f"Sections du giron : {slots}"
    return mesh


def place_figure(spawn, surfaces, index, point, yaw):
    mesh = import_mesh("Mannequins", FIGURE_FILES[index])
    height = mesh.get_bounds().box_extent.z * 2
    assert 155 < height < 175, f"Taille de mannequin inattendue : {height}"
    component = place_mesh(spawn, f"Mannequin de vitrine {index + 1}", mesh, point, yaw)
    assign_slots(mesh, component, FIGURE_SLOTS, surfaces)
    return component.get_owner()


def place_plant(spawn, surfaces, point, scale=1.0):
    mesh = import_mesh("PottedPlant", "SM_Mall8Plant")
    height = mesh.get_bounds().box_extent.z * 2
    assert 130 < height < 150, f"Taille de plante inattendue : {height}"
    component = place_mesh(spawn, "Plante de galerie", mesh, point, 0, scale=scale)
    assign_slots(mesh, component, {"planter": "steel", "foliage": "leaves"}, surfaces)
