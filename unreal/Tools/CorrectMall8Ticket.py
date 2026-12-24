"""Reimport the A06 ribbon and turn it towards the gallery in the approved map. Nothing else changes."""
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import unreal
import CreateEscalator as esc
import CreateMall8Demo as demo

demo.unreal, demo.esc = unreal, esc
with tempfile.TemporaryDirectory(prefix="_Fabrication-", dir=demo.DEMO_FILES) as work:
    demo.import_demo_assets({}, Path(work))
assert esc.levels.load_level(demo.MAP), demo.MAP
actors = esc.actors.get_all_level_actors()
(ticket,) = [actor for actor in actors if actor.actor_has_tag("Mall8.Demo.Ticket")]
before = ticket.get_actor_location()
ticket.set_actor_rotation(unreal.Rotator(roll=0, pitch=0, yaw=demo.TICKET_YAW), False)
assert ticket.get_actor_location().is_near_equal(before, 0.01)
box = ticket.static_mesh_component.static_mesh.get_bounding_box()
corners = [ticket.get_actor_transform().transform_location(unreal.Vector(x, y, z))
           for x in (box.min.x, box.max.x) for y in (box.min.y, box.max.y) for z in (box.min.z, box.max.z)]
low = [min(getattr(p, axis) for p in corners) for axis in "xyz"]
high = [max(getattr(p, axis) for p in corners) for axis in "xyz"]
unreal.log(f"MALL8_TICKET low={low} high={high} actors={len(actors)}")
# In front of the counter, behind the glass, from the roller to the floor.
assert abs(low[1] + 350) < 1 and abs(high[1] + 316) < 1, (low, high)
assert abs(low[2] - demo.DECK) < 1 and abs(high[2] - demo.DECK - 128) < 1, (low, high)
assert high[0] - low[0] < 40, (low, high)
assert esc.levels.save_current_level(), demo.MAP
unreal.log(f"MALL8_DEMO_SAVED {demo.MAP} ticket")
