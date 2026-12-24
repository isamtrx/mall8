"""Prepare the local Poly Haven planter as one UV-preserving Unreal static mesh.

Run with Blender --background --factory-startup --python-exit-code 1 --python
this script. Material slots are placeholders for Unreal's texture setup.
"""

import json
from pathlib import Path

import bpy


ROOT = Path(__file__).resolve().parents[1] / "SourceArt" / "Models" / "PottedPlant"
SOURCE = ROOT / "Source.gltf"
NAME = "SM_Mall8Plant"
TARGET_HEIGHT_CM = 140.0
FACE_TARGETS = {"pot": 2400, "pebbles": 2000, "stem": 2200, "leaves": 16400}


def select_only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def triangle_count(mesh):
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)


def bounds(objects):
    return [
        [min(vertex.co[i] for obj in objects for vertex in obj.data.vertices) for i in range(3)],
        [max(vertex.co[i] for obj in objects for vertex in obj.data.vertices) for i in range(3)],
    ]


def prepare_part(obj, target, slot):
    select_only(obj)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    before = triangle_count(obj.data)
    modifier = obj.modifiers.new(name="Mall8 triangle budget", type="DECIMATE")
    modifier.ratio = min(1.0, target / before)
    modifier.use_collapse_triangulate = True
    result = bpy.ops.object.modifier_apply(modifier=modifier.name)
    assert result == {"FINISHED"}, f"Unable to simplify {obj.name}"
    obj.data.validate(clean_customdata=False)
    assert obj.data.uv_layers.active, f"Missing UV map on {obj.name}"

    obj.data.materials.clear()
    obj.data.materials.append(slot)
    for polygon in obj.data.polygons:
        polygon.material_index = 0
    return {"source_triangles": before, "output_triangles": triangle_count(obj.data)}


def main():
    assert SOURCE.is_file(), f"Missing plant source: {SOURCE}"
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    assert bpy.ops.import_scene.gltf(filepath=str(SOURCE), merge_vertices=True) == {"FINISHED"}

    parts = {
        obj.name.rsplit("_", 1)[-1]: obj for obj in bpy.context.scene.objects
        if obj.type == "MESH"
    }
    assert set(parts) == set(FACE_TARGETS), f"Unexpected plant parts: {list(parts)}"
    planter = bpy.data.materials.new(name="Planter")
    foliage = bpy.data.materials.new(name="Foliage")
    reduced = {
        kind: prepare_part(parts[kind], target, foliage if kind == "leaves" else planter)
        for kind, target in FACE_TARGETS.items()
    }
    pot_bounds = bounds((parts["pot"],))
    max_height = bounds(parts.values())[1][2]
    center_x = (pot_bounds[0][0] + pot_bounds[1][0]) / 2
    center_y = (pot_bounds[0][1] + pot_bounds[1][1]) / 2
    base = pot_bounds[0][2]
    height_scale = TARGET_HEIGHT_CM / (max_height - base)
    pebble_bounds = bounds((parts["pebbles"],))
    pebble_low, pebble_high = (corner[2] for corner in pebble_bounds)
    if pebble_low < base:
        # Fit the gravel under the rim without flattening any faces at the floor.
        gravel_scale = (pebble_high - base) / (pebble_high - pebble_low)
        for vertex in parts["pebbles"].data.vertices:
            vertex.co.z = base + (vertex.co.z - pebble_low) * gravel_scale

    for obj in parts.values():
        for vertex in obj.data.vertices:
            vertex.co.x = (vertex.co.x - center_x) * height_scale
            vertex.co.y = (vertex.co.y - center_y) * height_scale
            vertex.co.z = (vertex.co.z - base) * height_scale
        obj.data.update()

    select_only(parts["pot"], parts["pebbles"], parts["stem"], parts["leaves"])
    assert bpy.ops.object.join() == {"FINISHED"}
    plant = bpy.context.active_object
    plant.name = NAME
    plant.data.name = NAME
    slots = [slot.material.name for slot in plant.material_slots]
    assert slots == ["Planter", "Foliage"], slots
    total = triangle_count(plant.data)
    assert 16000 <= total <= 24000, total
    assert plant.data.uv_layers.active, "Joined plant has no UV map"
    extent = bounds((plant,))
    assert abs(extent[0][2]) < 0.001 and abs(extent[1][2] - TARGET_HEIGHT_CM) < 0.001

    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 0.01
    result = bpy.ops.export_scene.fbx(
        filepath=str(ROOT / f"{NAME}.fbx"), use_selection=True, object_types={"MESH"},
        axis_forward="-Y", axis_up="Z", global_scale=1.0, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_UNITS", mesh_smooth_type="FACE", bake_anim=False,
        path_mode="STRIP",
    )
    assert result == {"FINISHED"}, result
    print("MALL8_PLANT_GEOMETRY", json.dumps({
        "parts": reduced, "triangles": total, "bounds_blender_cm": extent,
        "uv": plant.data.uv_layers.active.name, "slots": slots,
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
