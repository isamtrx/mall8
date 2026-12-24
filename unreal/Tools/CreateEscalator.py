import math
import sys
from pathlib import Path

import unreal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Mall8Deco import build_decor
from Mall8Gallery import (
    CEILING_Z, GUARDRAIL_PANE_TARGET, OPENING_END, OPENING_HALF_WIDTH, OPENING_START, UPPER_FLOOR_Z, build_gallery,
)
from Mall8Level import build_route
from Mall8Materials import mall_surfaces
from Mall8Meshes import escalator_step_mesh, place_escalator, place_figure, place_plant

MAP = "/Game/Mall8/Escalator"
RISE = 320.0
RUN = 560.0
PITCH = math.degrees(math.atan2(-RISE, RUN))
ANGLE = math.radians(PITCH)
RAMP_LENGTH = math.hypot(RUN, RISE)
GENERATED_TAG = unreal.Name("Mall8Escalator")

assets = unreal.get_editor_subsystem(unreal.EditorAssetSubsystem)
levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
cylinder = unreal.load_asset("/Engine/BasicShapes/Cylinder.Cylinder")
text_material = unreal.load_asset("/Engine/EngineMaterials/UnlitText.UnlitText")
assert cube and cylinder


def spawn(actor_class, label, center, rotation=None):
    actor = actors.spawn_actor_from_class(
        actor_class, unreal.Vector(*center), rotation or unreal.Rotator()
    )
    assert actor, f"Could not create {label}"
    actor.set_actor_label(label)
    actor.set_editor_property("tags", [GENERATED_TAG])
    return actor


def mark(actor, *labels, hidden=False):
    tags = list(actor.get_editor_property("tags"))
    tags.extend(unreal.Name(label) for label in labels)
    actor.set_editor_property("tags", tags)
    if hidden:
        actor.set_actor_hidden_in_game(True)
    return actor


def spawn_point(floor, center, yaw=0, pitch=-12.5):
    actor_class = unreal.PlayerStart if floor == 8 else unreal.TargetPoint
    point = spawn(actor_class, f"Départ niveau {floor}", center, unreal.Rotator(pitch=pitch, yaw=yaw))
    mark(point, f"Mall8.Spawn.{floor}")


def return_arrival(floor, center, yaw=90, pitch=0):
    point = spawn(unreal.TargetPoint, f"Réception du sas au niveau {floor}", center,
                  unreal.Rotator(pitch=pitch, yaw=yaw))
    mark(point, f"Mall8.ReturnArrival.{floor}")


def trigger(label, center, extent):
    region = spawn(unreal.TriggerBox, label, center)
    component = region.get_component_by_class(unreal.BoxComponent)
    assert component, f"Zone de passage introuvable : {label}"
    component.set_box_extent(unreal.Vector(*extent), True)
    component.set_collision_profile_name("Trigger")
    component.set_editor_property("generate_overlap_events", True)
    mark(region, f"Mall8.{label}")
    return region


def shape(label, center, size, surface, rotation, mesh, collision, hidden, cast_shadow):
    actor = spawn(unreal.StaticMeshActor, label, center, rotation)
    actor.set_actor_scale3d(unreal.Vector(*(value / 100.0 for value in size)))
    component = actor.static_mesh_component
    component.set_static_mesh(mesh)
    component.set_collision_profile_name("BlockAll" if collision else "NoCollision")
    component.set_cast_shadow(cast_shadow and not hidden)
    if surface:
        component.set_material(0, surface)
    if hidden:
        actor.set_actor_hidden_in_game(True)
    return actor


def box(label, center, size, surface=None, *, pitch=0.0, yaw=0.0, collision=True, hidden=False,
        cast_shadow=True, mesh=None):
    rotation = unreal.Rotator(pitch=pitch, yaw=yaw)
    return shape(label, center, size, surface, rotation, mesh or cube, collision, hidden, cast_shadow)


def post(label, start, end, radius, surface, *, collision=False, cast_shadow=False):
    center = tuple((start[index] + end[index]) / 2.0 for index in range(3))
    direction = tuple(end[index] - start[index] for index in range(3))
    length = math.hypot(*direction)
    if length <= 0.01:
        return
    rotation = unreal.MathLibrary.make_rot_from_z(unreal.Vector(*direction))
    return shape(
        label, center, (2 * radius, 2 * radius, length + 0.30), surface, rotation, cylinder,
        collision, False, cast_shadow,
    )


def escalator_point(local, origin, yaw):
    direction = -1 if yaw == 180 else 1
    return (origin[0] + direction * local[0], origin[1] + direction * local[1], origin[2] + local[2])


def incline(label, lateral, height, size, surface=None, *, origin=(0, 0, 0), yaw=0,
            collision=True, hidden=False, cast_shadow=True):
    center = (RUN / 2.0, lateral, RISE / 2.0 + height)
    if hidden:
        center = (RUN / 2.0 - math.sin(ANGLE) * height, lateral, RISE / 2.0 + math.cos(ANGLE) * height)
    return box(label, escalator_point(center, origin, yaw), size, surface, pitch=PITCH, yaw=yaw, collision=collision,
               hidden=hidden, cast_shadow=cast_shadow)


def sign(text, center, yaw, size, color):
    actor = spawn(unreal.TextRenderActor, text, center, unreal.Rotator(yaw=yaw))
    component = actor.get_editor_property("text_render")
    component.set_text(text)
    component.set_world_size(size)
    component.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    component.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
    red, green, blue = color
    component.set_text_render_color(unreal.Color(r=red, g=green, b=blue, a=255))
    if text_material:
        component.set_text_material(text_material)
    return actor


def spot(label, center, intensity, radius, *, pitch=-90, yaw=0, outer=55, warm=True, tint=None):
    light = spawn(unreal.SpotLight, label, center, unreal.Rotator(pitch=pitch, yaw=yaw))
    component = light.get_component_by_class(unreal.SpotLightComponent)
    component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    component.set_editor_property("cast_shadows", False)
    component.set_editor_property("use_inverse_squared_falloff", False)
    component.set_editor_property("light_falloff_exponent", 2.8)
    component.set_attenuation_radius(radius)
    component.set_inner_cone_angle(outer * 0.58)
    component.set_outer_cone_angle(outer)
    component.set_intensity(intensity * 0.00032)
    rgb = tint if tint is not None else (1.0, 0.89, 0.74) if warm else (0.95, 0.98, 1.0)
    component.set_light_color(unreal.LinearColor(*rgb, 1.0))


def build_escalator(surfaces, origin=(0, 0, 0), yaw=0, *, flight_id):
    from BuildMallEscalatorMesh import HALF_WIDTH, LANDING_END, LANDING_START, RAIL_Y, handrail_height

    # The walkable top crosses both combs at their level and overlaps each flat deck.
    ramp = incline("Collision continue", 0, -10, (RAMP_LENGTH + 3, 2 * HALF_WIDTH + 4, 20),
                   origin=origin, yaw=yaw, hidden=True)
    place_escalator(spawn, surfaces, origin, yaw)
    belt = spawn(unreal.Mall8EscalatorBelt, f"Escalator motorisé du {flight_id}",
                 escalator_point((0, 0, RISE), origin, yaw), unreal.Rotator(yaw=yaw))
    belt.set_editor_property("flight_id", flight_id)
    belt.set_editor_property("support_actor", ramp)
    belt.set_editor_property("tread_material", surfaces["steps"])
    belt.set_editor_property("edge_material", surfaces["yellow"])
    belt.set_editor_property("step_mesh", escalator_step_mesh())
    incline("Capot inférieur de la volée", 0, -25.5, (RAMP_LENGTH - 9, 210, 12),
            surfaces["frame"], origin=origin, yaw=yaw, collision=False, cast_shadow=False)
    landing_panels = (
        (LANDING_START + 2.0, -63.0, RISE), (-65.0, 9.0, RISE),
        (RUN - 6.0, RUN + 59.0, 0.0), (RUN + 57.0, LANDING_END - 2.0, 0.0),
    )
    for side in (-1, 1):
        lateral = side * RAIL_Y
        incline("Profil de sous-face", side * 103.5, -22, (RAMP_LENGTH - 13, 5, 6),
                surfaces["steel"], origin=origin, yaw=yaw, collision=False, cast_shadow=False)
        incline(f"Protection escalator {side}", lateral, 45, (RAMP_LENGTH + 3, 5, 109),
                origin=origin, yaw=yaw, hidden=True)
        for index, (start, end, deck) in enumerate(landing_panels):
            midpoint = (start + end) / 2
            bottom = deck - 5.0
            top = handrail_height(midpoint) - 3.0
            center = escalator_point((midpoint, lateral, (top + bottom) / 2), origin, yaw)
            box(f"Protection d’extrémité {side} {index}", center, (end - start, 5, top - bottom),
                yaw=yaw, hidden=True, cast_shadow=False)
        for index in (range(8) if flight_id == 8 else (0, 3, 7)):
            x = 21.0 + index * 69.5
            z = RISE * (1.0 - x / RUN)
            center = escalator_point((x, side * (RAIL_Y + 5), z + 25.95), origin, yaw)
            box(f"Éclairage latéral {side} {index}", center, (10.5, 3.4, 0.6),
                surfaces["marker"], pitch=PITCH, yaw=yaw, collision=False, cast_shadow=False)
    return belt


def add_wayfinding(surfaces):
    span = OPENING_END - OPENING_START
    x = OPENING_START + 2.0 * span / math.ceil(span / GUARDRAIL_PANE_TARGET)
    y = -OPENING_HALF_WIDTH - 50.0
    base = UPPER_FLOOR_Z
    radius = 44.0
    post("Pilier du 8", (x, y, base), (x, y, CEILING_Z), radius,
         surfaces["column"], collision=True, cast_shadow=True)
    post("Plinthe du 8", (x, y, base), (x, y, base + 14.0), radius + 1.0, surfaces["steel"])
    # Put the number on the inside quadrant so it stays visible at the comb approach.
    facing = math.atan2(-y, -148.0 - x) - math.radians(35.0)
    number_x = x + (radius + 0.6) * math.cos(facing)
    number_y = y + (radius + 0.6) * math.sin(facing)
    sign("8", (number_x, number_y, base + 191.0), math.degrees(facing), 101, (2, 15, 17))
    box("Pilier du 7 adossé au fond", (1068, 216, 145), (108, 108, 288), surfaces["column"], mesh=cylinder)
    box("Plinthe du 7", (1068, 216, 7), (110, 110, 14), surfaces["steel"],
        mesh=cylinder, collision=False)
    mark(sign("7", (1013.2, 216, 145), 180, 83, (2, 15, 17)), "Mall8.Repeat.8")
    box("Panneau Sortie", (731.5, 18, 293), (5, 188, 35), surfaces["trim"], collision=False)
    sign("SORTIE", (727.7, 2, 293), 180, 21, (216, 212, 199))
    post("Flèche verticale", (727.8, 78, 301), (727.8, 78, 284), 1.9, surfaces["white"])
    post("Flèche gauche", (727.8, 71, 291), (727.8, 78, 284), 1.75, surfaces["white"])
    post("Flèche droite", (727.8, 85, 291), (727.8, 78, 284), 1.75, surfaces["white"])
    # Returning upstairs remains legible from the center of the escalator.
    box("Repère retour du 8", (-516.5, 151, 522), (4.5, 82, 71), surfaces["trim"], collision=False)
    sign("8", (-512.7, 151, 522), 0, 46, (216, 212, 199))


def grade_scene():
    volume = spawn(unreal.PostProcessVolume, "Contraste et lumière de la galerie", (0, 0, 320))
    volume.set_editor_property("unbound", True)
    settings = volume.get_editor_property("settings")
    values = {
        "color_saturation": unreal.Vector4(1, 1, 1, 0.96),
        "color_contrast": unreal.Vector4(1, 1, 1, 1.10),
        "color_gain_highlights": unreal.Vector4(1.0, 0.994, 0.98, 0.98),
        "bloom_intensity": 0.23,
        "vignette_intensity": 0.16,
    }
    for name, value in values.items():
        settings.set_editor_property(f"override_{name}", True)
        settings.set_editor_property(name, value)
    volume.set_editor_property("settings", settings)


def add_planter(surfaces, point, scale):
    x, y, z = point
    place_plant(spawn, surfaces, point, scale)
    box("Bac de galerie en inox", (x, y, z + 24 * scale), (67 * scale, 67 * scale, 48 * scale),
        surfaces["steel"], mesh=cylinder, collision=False, cast_shadow=False)
    box("Terreau du bac", (x, y, z + 48.4 * scale), (63 * scale, 63 * scale, 0.9 * scale),
        surfaces["wood"], mesh=cylinder, collision=False, cast_shadow=False)


def configure_level_lighting():
    editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    settings = unreal.GameplayStatics.get_actor_of_class(world, unreal.WorldSettings)
    assert settings, "Réglages de lumière du niveau introuvables"
    settings.set_editor_property("force_no_precomputed_lighting", True)


def add_keyboard_aliases():
    context = unreal.load_asset("/Game/Input/IMC_Default")
    layout = context.get_editor_property("default_key_mappings")
    mappings = list(layout.get_editor_property("mappings"))
    by_key = {
        str(mapping.get_editor_property("key").get_editor_property("key_name")): mapping
        for mapping in mappings
    }
    for source, aliases in {"W": ("Z", "Up"), "A": ("Q", "Left"), "S": ("Down",), "D": ("Right",)}.items():
        original = by_key[source]
        for alias in aliases:
            if alias in by_key:
                continue
            key = unreal.Key()
            key.set_editor_property("key_name", unreal.Name(alias))
            mapping = unreal.EnhancedActionKeyMapping()
            mapping.set_editor_property("key", key)
            for name in ("action", "modifiers", "triggers"):
                mapping.set_editor_property(name, original.get_editor_property(name))
            mappings.append(mapping)
    if len(mappings) != len(by_key):
        layout.set_editor_property("mappings", mappings)
        context.set_editor_property("default_key_mappings", layout)
        assert assets.save_loaded_asset(context), "Could not save the keyboard mappings"
    unreal.log("MALL8_INPUT_READY ZQSD WASD arrows")


def create_level():
    from Mall8Storefronts import build_storefronts

    if assets.does_asset_exist(MAP):
        assert levels.load_level(MAP), "The escalator level could not be reopened"
        previous = [
            actor for actor in actors.get_all_level_actors()
            if GENERATED_TAG in actor.get_editor_property("tags")
        ]
        if previous:
            assert actors.destroy_actors(previous), "Could not replace the generated geometry"
    else:
        assert levels.new_level(MAP, is_partitioned_world=False), "The escalator level could not be created"
    configure_level_lighting()
    surfaces = mall_surfaces()
    build_gallery(box, post, spot, surfaces)

    def dressed(index, point, yaw):
        place_figure(spawn, surfaces, index, point, yaw)

    build_storefronts(box, post, spot, dressed, surfaces)
    belts = [build_escalator(surfaces, flight_id=8)]

    def build_route_flight(flight_surfaces, point, yaw, *, flight_id):
        belts.append(build_escalator(flight_surfaces, point, yaw, flight_id=flight_id))

    add_wayfinding(surfaces)
    add_planter(surfaces, (548, 442, 320), 1.08)
    add_planter(surfaces, (918, 285, 0), 0.66)
    build_route(
        surfaces, box=box, post=post, spot=spot, escalator=build_route_flight,
        sign=sign, figure=lambda index, point, yaw: place_figure(spawn, surfaces, index, point, yaw),
        mark=mark, spawn_point=spawn_point, trigger=trigger, return_arrival=return_arrival,
        planter=lambda point, scale=1: add_planter(surfaces, point, scale),
    )
    build_decor(spawn, surfaces, box=box, sign=sign, spot=spot)
    assert sorted(belt.get_editor_property("flight_id") for belt in belts) == list(range(1, 9))
    assert all(belt.get_editor_property(field) for belt in belts
               for field in ("step_mesh", "support_actor", "tread_material", "edge_material"))
    unreal.log("MALL8_MOTORIZED motors=8 flight_ids=1,2,3,4,5,6,7,8 steps=8 supports=8 handrails=8")

    light = spawn(unreal.DirectionalLight, "Éclairage diffus", (0, 0, 780), unreal.Rotator(pitch=-48, yaw=-29))
    light_component = light.get_component_by_class(unreal.DirectionalLightComponent)
    light_component.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    light_component.set_editor_property("cast_shadows", True)
    light_component.set_dynamic_shadow_distance_movable_light(1300.0)
    light_component.set_dynamic_shadow_cascades(1)
    light_component.set_intensity(0.32)
    light_component.set_light_color(unreal.LinearColor(0.97, 0.98, 1.0, 1.0))
    grade_scene()
    assert levels.save_current_level(), "The escalator level could not be saved"
    unreal.log(f"MALL8_LEVEL_READY {MAP}")


if __name__ == "__main__":
    create_level()
    try:
        add_keyboard_aliases()
    except (AttributeError, KeyError, TypeError, RuntimeError) as error:
        unreal.log_warning(f"MALL8_INPUT_DEFAULT {error}")
