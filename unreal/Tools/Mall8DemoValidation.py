"""Validate actors in the generated Unreal world before saving it."""
import json
import math


def check_scene(unreal, esc, project, markers, audio_positions, prefix):
    indexed = {}
    editor_anchors = set()
    for actor in esc.actors.get_all_level_actors():
        for tag in actor.get_editor_property("tags"):
            name = str(tag)
            editor_anchors.add(name)
            if name.startswith(prefix):
                indexed.setdefault(name[len(prefix):], []).append(actor)
    for name, (point, yaw) in markers.items():
        (actor,) = indexed[name]
        assert isinstance(actor, unreal.TargetPoint), name
        location = actor.get_actor_location()
        assert math.dist((location.x, location.y, location.z), point) < 0.04, name
        delta = (actor.get_actor_rotation().yaw - yaw + 180) % 360 - 180
        assert abs(delta) < 0.1, name
    for key in ("FloorSign", "LowerSign", "Announce"):
        assert indexed[key] and all(isinstance(actor, unreal.TextRenderActor) for actor in indexed[key]), key
    for key in ("Manikin", "ManikinCollision", "Curtain", "Ticket", "TicketShort"):
        (actor,) = indexed[key]
        assert isinstance(actor, unreal.StaticMeshActor), key
    assert indexed["ManikinCollision"][0].get_attach_parent_actor() is None
    assert all(len(indexed[key]) > 1 for key in ("Basin", "Void", "LearnSign"))
    for key in audio_positions:
        (actor,) = indexed[f"Audio.{key}"]
        assert isinstance(actor, unreal.AmbientSound)
        component = actor.get_editor_property("audio_component")
        assert component.get_editor_property("sound") and not component.get_editor_property("auto_activate"), key
    catalogue = project / "SourceArt" / "Production" / "Anomalies"
    sources = sorted(catalogue.glob("A0[1-6].json"))
    assert len(sources) == 6, "Six fiches de production sont nécessaires au contrôle des ancrages."
    for source in sources:
        required = set(json.loads(source.read_text(encoding="utf-8-sig"))["editorRequiredAnchors"])
        assert required <= editor_anchors, (source.name, required - editor_anchors)
    declared = set(json.loads((catalogue / "ancrages.json").read_text(encoding="utf-8-sig"))["anchors"])
    assert declared <= editor_anchors, declared - editor_anchors
    unreal.log("MALL8_DEMO_TAGS " + json.dumps({key: len(found) for key, found in indexed.items()}, sort_keys=True))


