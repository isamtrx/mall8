"""Deepen the two shallow shops, sharpen the floor and import the footsteps in the approved map. Nothing else changes."""
import sys
import tempfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import unreal
import CreateEscalator as esc
import CreateMall8Demo as demo
import CreateMall8Lot1 as lot1
import Mall8DemoValidation as validation
import Mall8Meshes as meshes

demo.unreal, demo.esc, demo.lot1, demo.meshes = unreal, esc, lot1, meshes
with tempfile.TemporaryDirectory(prefix="_Fabrication-", dir=demo.DEMO_FILES) as work:
    demo.import_demo_assets(demo.footsteps(), Path(work), ticket=False)
surfaces = demo.material_set()
assert esc.levels.load_level(demo.MAP), demo.MAP
before = list(esc.actors.get_all_level_actors())
known = {actor.get_path_name() for actor in before}
demo.curtain_store(surfaces)
demo.register_store(surfaces)
fresh = [actor for actor in esc.actors.get_all_level_actors() if actor.get_path_name() not in known]
labels = Counter(actor.get_actor_label() for actor in fresh)
stale = [actor for actor in before if actor.get_actor_label() in labels]
counts = Counter(actor.get_actor_label() for actor in stale)
assert all(counts[label] <= labels[label] for label in counts), {k: (v, labels[k]) for k, v in counts.items() if v > labels[k]}
unreal.log(f"MALL8_SHOPS replaced={len(stale)} added={len(fresh) - len(stale)} new={sorted(set(labels) - set(counts))}")
assert esc.actors.destroy_actors(stale)

if (demo.PROJECT / "SourceArt/PBR/Tiles040/Tiles040_4K-JPG_Color.jpg").is_file():
    sharp, old = demo.floor_material(), surfaces["floor"].get_path_name()
    changed = 0
    for actor in esc.actors.get_all_level_actors():
        for component in actor.get_components_by_class(unreal.StaticMeshComponent):
            for index, material in enumerate(component.get_materials()):
                if material and material.get_path_name() == old:
                    component.set_material(index, sharp)
                    changed += 1
    assert changed > 10, changed
    unreal.log(f"MALL8_FLOOR changed={changed} material={sharp.get_path_name()}")
validation.check_scene(unreal, esc, demo.PROJECT, demo.MARKERS, demo.AUDIO_POSITIONS, demo.TAG)
assert esc.levels.save_current_level(), demo.MAP
unreal.log(f"MALL8_DEMO_SAVED {demo.MAP} shops")
