"""Convert the retained decoration sources to static meshes in Unreal centimetres."""

import json
import re
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1] / "SourceArt" / "Models" / "Decor"
SOURCE = ROOT / "Source"
FILES = {
    "Textiles": "Etalage-textile-etude.glb",
    "Bench": "Banc-de-galerie.glb",
    "Directory": "Totem-plan-du-centre.glb",
    "Recycling": "Borne-tri-trois-flux.glb",
    "Cleaning": "Chariot-entretien.glb",
    "Kiosk": "Kiosque-vitre.glb",
    "Coffee": "CoffeeCart_01/CoffeeCart_01_1k.gltf",
}
SLOTS = {
    "Textiles": {
        "metal": "Steel", "timber": "ShopOak", "grey": "ShopPaint", "dark": "Frame",
        "shell": "FabricIvory", "navy": "FabricNavy", "rust": "FabricRust",
        "sage": "FabricSage", "ochre": "FabricOchre",
    },
    "Bench": {"surface": "ShopOak", "metal": "Steel", "dark": "Frame"},
    "Directory": {"dark": "Frame", "metal": "Steel", "accent": "Trim", "glass": "DirectoryInk"},
    "Recycling": {"dark": "Frame", "surface": "ShopOak", "carcass": "ShopPaint", "metal": "Steel"},
    "Cleaning": {"carcass": "CleaningBlue", "metal": "Steel", "dark": "Frame",
                 "accent": "CleaningYellow", "soft": "FabricIvory", "surface": "ShopPaint"},
    "Kiosk": {"dark": "Frame", "surface": "ShopOak", "carcass": "Trim", "metal": "Steel",
              "glass": "ShopGlass", "accent": "ShopPaint"},
    "Coffee": {"CoffeeCart_01_cart": "CoffeeCart", "CoffeeCart_01_props": "CoffeeProps",
               "CoffeeCart_01_mugs": "CoffeeMugs"},
}
SHIRTS = ("FabricIvory", "FabricSage", "FabricIvory", "FabricNavy", "FabricOchre")


def role_for(asset, obj, raw_slot):
    base = re.sub(r"\.\d+$", "", raw_slot)
    if asset == "Textiles" and base == "shell":
        if obj.name.startswith("shirt-on-hanger"):
            index = re.search(r"\.(\d+)$", obj.name)
            return SHIRTS[int(index.group(1)) % len(SHIRTS)] if index else SHIRTS[0]
        if obj.name.startswith("folded-stock-shelving"):
            return "ShopPaint"
    return SLOTS[asset][base]


def bounds(points):
    return tuple(tuple(round(reduce(coordinate[index] for coordinate in points), 4) for index in range(3))
                 for reduce in (min, max))


def surface_uv(asset, role, points, normal, panel):
    diagonal = max(range(3), key=lambda index: abs(normal[index]))
    if role == "DirectoryInk":
        low, high = panel
        x_span, z_span = max(0.01, high[0] - low[0]), max(0.01, high[2] - low[2])
        return [((1.0 if normal.y > 0 else 0.0) + (-1 if normal.y > 0 else 1) * (x - low[0]) / x_span,
                 (z - low[2]) / z_span) for x, _, z in points]
    denominator = 0.26 if role.startswith("Fabric") else 0.5
    axes = tuple(index for index in range(3) if index != diagonal)
    return [(point[axes[0]] / denominator, point[axes[1]] / denominator) for point in points]


def export_mesh(name, source):
    existing_objects = set(bpy.data.objects)
    units = bpy.context.scene.unit_settings
    units.scale_length = 1.0
    bpy.ops.import_scene.gltf(filepath=str(source))
    units.scale_length = 0.01
    stage = set(bpy.data.objects) - existing_objects
    objects = sorted((obj for obj in stage if obj.type == "MESH"), key=lambda obj: obj.name)
    assert objects, source
    positions = {obj: [obj.matrix_world @ vertex.co for vertex in obj.data.vertices] for obj in objects}
    low, high = bounds([vertex for points in positions.values() for vertex in points])
    center_x, center_y = ((low[i] + high[i]) / 2 for i in range(2))
    panel_bounds = None
    if name == "Directory":
        panel_bounds = bounds([vertex for obj, points in positions.items()
                               if any(material and material.name.startswith("glass") for material in obj.data.materials)
                               for vertex in points])

    vertices, faces, slots, polygon_slots, loop_uvs, loop_normals = [], [], [], [], [], []
    for obj in objects:
        original = obj.data
        points = positions[obj]
        normal_transform = obj.matrix_world.to_3x3().inverted_safe().transposed()
        start = len(vertices)
        vertices.extend(((point.x - center_x) * 100, (point.y - center_y) * 100, (point.z - low[2]) * 100)
                        for point in points)
        original_uv = original.uv_layers.active
        for polygon in original.polygons:
            faces.append(tuple(start + index for index in polygon.vertices))
            raw_slot = original.materials[polygon.material_index].name
            role = role_for(name, obj, raw_slot)
            if role not in slots:
                slots.append(role)
            polygon_slots.append(slots.index(role))
            if name == "Coffee":
                assert original_uv, "Le chariot café exige ses UV d’origine"
                loop_uvs.extend(tuple(original_uv.data[index].uv) for index in polygon.loop_indices)
            else:
                normal = normal_transform @ polygon.normal
                loop_uvs.extend(surface_uv(name, role, [points[index] for index in polygon.vertices],
                                           normal, panel_bounds))
            loop_normals.extend((normal_transform @ original.corner_normals[index].vector).normalized()
                                for index in polygon.loop_indices)

    asset = f"SM_Mall8Deco_{name}"
    mesh = bpy.data.meshes.new(asset)
    mesh.from_pydata(vertices, [], faces)
    assert not mesh.validate(), f"Maillage corrigé par Blender : {asset}"
    mesh.update()
    for role in slots:
        material = bpy.data.materials.get(role) or bpy.data.materials.new(role)
        mesh.materials.append(material)
    for polygon, material in zip(mesh.polygons, polygon_slots):
        polygon.material_index = material
        polygon.use_smooth = True
    uvs = mesh.uv_layers.new(name="UVMap")
    for loop, uv in zip(uvs.data, loop_uvs):
        loop.uv = uv
    mesh.normals_split_custom_set(loop_normals)
    obj = bpy.data.objects.new(asset, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.fbx(
        filepath=str(ROOT / f"{asset}.fbx"), use_selection=True, object_types={"MESH"},
        axis_forward="-Y", axis_up="Z", global_scale=1.0, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", bake_anim=False,
    )
    assert result == {"FINISHED"}, asset
    record = {
        "file": asset, "source": str(source.relative_to(ROOT)),
        "bounds_cm_x_forward": bounds([(-y, x, z) for x, y, z in vertices]),
        "triangles": sum(len(face) - 2 for face in faces), "slots": slots,
    }
    print("MALL8_DECOR_MESH", json.dumps(record, ensure_ascii=False), flush=True)
    for old in (*stage, obj):
        bpy.data.objects.remove(old, do_unlink=True)
    return record


def main():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    units = bpy.context.scene.unit_settings
    units.system = "METRIC"
    units.scale_length = 0.01
    records = [export_mesh(name, SOURCE / filename) for name, filename in FILES.items()]
    (ROOT / "mesh-inventory.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
