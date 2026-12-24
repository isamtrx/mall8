"""Read-only survey of the approved demo map. Writes a JSON file and never saves the level."""
import json
import os

import unreal

MAP = "/Game/Mall8/Demo/Mall8Demo"
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert levels.load_level(MAP), MAP
rows = []
textures = {}
for actor in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    center, extent = actor.get_actor_bounds(False)
    place, turn = actor.get_actor_location(), actor.get_actor_rotation()
    row = {"label": actor.get_actor_label(), "class": actor.get_class().get_name(),
           "tags": [str(tag) for tag in actor.tags], "at": [place.x, place.y, place.z], "yaw": turn.yaw,
           "low": [center.x - extent.x, center.y - extent.y, center.z - extent.z],
           "high": [center.x + extent.x, center.y + extent.y, center.z + extent.z],
           "hidden": actor.get_editor_property("hidden"), "collision": actor.get_actor_enable_collision()}
    for component in actor.get_components_by_class(unreal.StaticMeshComponent):
        mesh = component.static_mesh
        row["mesh"] = mesh.get_path_name() if mesh else None
        row["blocks"] = str(component.get_collision_enabled())
        row["materials"] = [m.get_path_name() if m else None for m in component.get_materials()]
        for material in component.get_materials():
            if material and material.get_path_name() not in textures:
                used = unreal.MaterialEditingLibrary.get_used_textures(material.get_base_material())
                textures[material.get_path_name()] = [
                    [t.get_path_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y()]
                    for t in used if isinstance(t, unreal.Texture2D)]
    text = actor.get_component_by_class(unreal.TextRenderComponent)
    if text:
        row["text"] = str(text.get_editor_property("text"))
        row["textSize"] = text.get_editor_property("world_size")
        font = text.get_editor_property("font")
        row["font"] = font.get_path_name() if font else None
        row["fontCache"] = str(font.get_editor_property("font_cache_type")) if font else None
    sound = actor.get_component_by_class(unreal.AudioComponent)
    if sound:
        wave = sound.get_editor_property("sound")
        row["sound"] = wave.get_path_name() if wave else None
        row["autoActivate"] = sound.get_editor_property("auto_activate")
        if isinstance(wave, unreal.SoundWave):
            row["seconds"] = wave.get_editor_property("duration")
            row["loop"] = wave.get_editor_property("looping")
    rows.append(row)
with open(os.environ["MALL8_SURVEY"], "w", encoding="utf-8") as stream:
    json.dump({"map": MAP, "actors": rows, "textures": textures}, stream, ensure_ascii=False, indent=1)
unreal.log(f"MALL8_SURVEY actors={len(rows)}")
