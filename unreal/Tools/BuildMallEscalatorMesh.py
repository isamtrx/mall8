"""Build the original Mall8 escalator visual meshes with Blender in background mode.

Run Blender with --background --factory-startup --python-exit-code 1 --python
this script. The fabrication coordinates below use Unreal centimetres, with the
upper nose at (0, 0, 320), the lower nose at (560, 0, 0), and no imported collision.
"""

import json
import math
import sys
from pathlib import Path


RUN = 560.0
RISE = 320.0
STEPS = 18
HALF_WIDTH = 101.5
GROOVE_WIDTH = 186.0
GROOVE_COUNT = 90
RAIL_Y = 110.0
LANDING_START = -104.0
LANDING_END = RUN + 96.0
OUTPUT = Path(__file__).resolve().parents[1] / "SourceArt" / "Models" / "Escalator"


class MeshPart:
    def __init__(self, name, materials=None):
        self.name = f"SM_Mall8Escalator_{name}"
        self.materials = materials or (name,)
        self.vertices = []
        self.faces = []
        self.smooth = []
        self.material_indices = []
        self.arc_uvs = {}

    def append(self, vertices, faces, smooth=False, material=0):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        for face in faces:
            self.faces.append(tuple(offset + index for index in face))
            self.smooth.append(smooth)
            self.material_indices.append(material)

    def box(self, bounds, *, material=0):
        x0, x1, y0, y1, z0, z1 = bounds
        vertices = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        self.append(vertices, ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4),
                              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), material=material)

    def loft(self, rings, smooth=False, *, arc_uv=False):
        size = len(rings[0])
        faces = []
        vertices = [point for ring in rings for point in ring]
        for i in range(len(rings) - 1):
            lo, hi = i * size, (i + 1) * size
            for j in range(size):
                nxt = (j + 1) % size
                faces.append((lo + j, lo + nxt, hi + nxt, hi + j))
        if arc_uv:
            distance = 0.0
            previous = None
            for ring_index, ring in enumerate(rings):
                center = tuple(sum(coordinates[axis] for coordinates in ring) / size for axis in range(3))
                if previous is not None:
                    distance += math.dist(previous, center)
                previous = center
                offset = len(self.vertices) + ring_index * size
                for vertex in range(size):
                    self.arc_uvs[offset + vertex] = (distance / 100, vertex / size)
        self.append(vertices, faces, smooth)
        first = len(self.vertices) - len(vertices)
        end = first + len(vertices) - size
        self.faces.extend((tuple(reversed(range(first, first + size))), tuple(range(end, end + size))))
        self.smooth.extend((False, False))
        self.material_indices.extend((0, 0))

    def bounds(self):
        return [
            [round(min(row[axis] for row in self.vertices), 3) for axis in range(3)],
            [round(max(row[axis] for row in self.vertices), 3) for axis in range(3)],
        ]

    def triangles(self):
        return sum(len(face) - 2 for face in self.faces)


def floor_height(x):
    return RISE * (1.0 - min(max(x, 0.0), RUN) / RUN)


def hermite_height(x, x0, x1, z0, z1, slope0, slope1):
    span = x1 - x0
    t = (x - x0) / span
    t2, t3 = t * t, t * t * t
    return (
        (2 * t3 - 3 * t2 + 1) * z0 + (t3 - 2 * t2 + t) * span * slope0
        + (-2 * t3 + 3 * t2) * z1 + (t3 - t2) * span * slope1
    )


def handrail_height(x):
    incline = -RISE / RUN
    if x < 0:
        return hermite_height(x, LANDING_START, 0, RISE + 47, RISE + 108, 1.45, incline)
    if x > RUN:
        return hermite_height(x, RUN, LANDING_END, 108, 42, incline, -1.02)
    return floor_height(x) + 108


def circle_profile(width, height, height_offset, power=1.0):
    points = []
    for i in range(16):
        angle = math.tau * i / 16
        c, s = math.cos(angle), math.sin(angle)
        points.append((width * math.copysign(abs(c) ** power, c),
                       height_offset + height * math.copysign(abs(s) ** power, s)))
    return points


def rounded_cap(ring, slope, direction):
    center = tuple(sum(vertex[i] for vertex in ring) / len(ring) for i in range(3))
    hypotenuse = math.hypot(slope, 1)
    tangent = (1 / hypotenuse, 0, slope / hypotenuse)
    return [
        [tuple(center[i] + direction * offset * tangent[i] + factor * (p[i] - center[i])
               for i in range(3)) for p in ring]
        for offset, factor in ((2.8, 0.81), (4.4, 0.32))
    ]


def rail_rings(profile, center_y, rounded=False):
    samples = [LANDING_START + 104 * i / 24 for i in range(25)]
    samples.extend((RUN,))
    samples.extend(RUN + 96 * i / 24 for i in range(1, 25))
    rings = []
    for x in samples:
        lo, hi = max(LANDING_START, x - 0.01), min(LANDING_END, x + 0.01)
        slope = (handrail_height(hi) - handrail_height(lo)) / (hi - lo)
        normal_x = -slope / math.hypot(slope, 1)
        normal_z = 1 / math.hypot(slope, 1)
        z = handrail_height(x)
        rings.append([(x + normal_x * h, center_y + y, z + normal_z * h) for y, h in profile])
    if rounded:
        rings = rounded_cap(rings[0], 1.45, -1)[::-1] + rings + rounded_cap(rings[-1], -1.02, 1)
    return rings


def add_rail_assembly(parts):
    rubber, steel, glass = (parts[name] for name in ("Rubber", "Steel", "Glass"))
    rubber_section = circle_profile(6.7, 4.65, 1.7, 0.73)
    track_section = circle_profile(7.25, 4.5, -4.7, 0.64)
    skirt_section = [(-8.5, -25), (19, -25), (28, -13), (28, 4), (25, 14),
                     (17, 23), (7, 26), (-4, 24), (-8.5, 18)]
    skirt_samples = [LANDING_START, -93, -78, -55, -28, 0, RUN, 588, 616, 634, LANDING_END]
    glass_joints = [LANDING_START, 0, 70, 140, 210, 280, 350, 420, 490, RUN, LANDING_END]

    for side in (-1, 1):
        y = side * RAIL_Y
        rubber.loft(rail_rings(rubber_section, y, rounded=True), smooth=True, arc_uv=True)
        steel.loft(rail_rings(track_section, y), smooth=True)

        profile = [(side * u, v) for u, v in skirt_section]
        if side < 0:
            profile.reverse()
        rings = []
        for x in skirt_samples:
            distance_to_tip = min(x - LANDING_START, LANDING_END - x)
            taper = 0.58 + 0.42 * min(distance_to_tip / 44, 1)
            rings.append([(x, y + u * taper, floor_height(x) + v * taper) for u, v in profile])
        steel.loft(rings)

        for start, end in zip(glass_joints, glass_joints[1:]):
            subdivisions = 8 if start < 0 or end > RUN else 1
            first, final = start + 0.36, end - 0.36
            pane = []
            for i in range(subdivisions + 1):
                x = first + (final - first) * i / subdivisions
                z0 = floor_height(x) + 19.5
                z1 = handrail_height(x) - 7.6
                pane.append([(x, y - 0.31, z0), (x, y + 0.31, z0),
                             (x, y + 0.31, z1), (x, y - 0.31, z1)])
            glass.loft(pane)


def tread_profile(crest):
    pitch = GROOVE_WIDTH / GROOVE_COUNT
    yield (-GROOVE_WIDTH / 2, crest - 0.61)
    for i in range(GROOVE_COUNT):
        y = -GROOVE_WIDTH / 2 + i * pitch
        yield (y + 0.23 * pitch, crest)
        yield (y + 0.74 * pitch, crest)
        yield (y + pitch, crest - 0.61)


def add_step(tread):
    half_depth = RUN / (2 * STEPS)
    x0, x1 = -half_depth + 0.08, half_depth - 0.08
    tread.box((x0, x1, -HALF_WIDTH, HALF_WIDTH, -22, -0.63))
    profile = list(tread_profile(0))
    vertices = [(x, y, h) for x in (x0, x1) for y, h in profile]
    count = len(profile)
    tread.append(vertices, [(i, count + i, count + i + 1, i + 1) for i in range(count - 1)])
    tread.box((x1 - 0.7, x1 + 0.07, -93.8, 93.8, -1.17, -0.24))
    for side in (-1, 1):
        y = side * 97.0
        tread.box((x0, x1, y - 4.5, y + 4.5, -0.64, -0.12))
        tread.box((x0 + 0.22, x1 - 0.1, y - 1.65, y + 1.65, -0.15, 0), material=1)


def add_combs(steel):
    for x, z, direction in ((-10, RISE, 1), (RUN + 10, 0, -1)):
        steel.box((x - 10, x + 10, -HALF_WIDTH + 1.0, HALF_WIDTH - 1.0, z - 0.64, z + 0.38))
        clear_tread = GROOVE_WIDTH / GROOVE_COUNT
        endpoint = x + 13.2 * direction
        join = x + 9.7 * direction
        left, right = sorted((endpoint, join))
        for index in range(GROOVE_COUNT):
            y = -GROOVE_WIDTH / 2 + (index + 0.08) * clear_tread
            low, high = y - 0.35, y + 0.35
            bottom, top = z - 0.36, z + 0.17
            tooth = [
                (left, low, bottom), (right, low, bottom), (right, high, bottom), (left, high, bottom),
                (left, low, top), (right, low, top), (right, high, top), (left, high, top),
            ]
            # The back is embedded in the comb plate and the enclosed underbody hides the bottom.
            nose = (1, 2, 6, 5) if direction > 0 else (3, 0, 4, 7)
            steel.append(tooth, ((4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), nose))


def build_parts():
    parts = {name: MeshPart(name) for name in ("Rubber", "Steel", "Glass")}
    parts["Step"] = MeshPart("Step", ("Treads", "Yellow"))
    add_rail_assembly(parts)
    add_combs(parts["Steel"])
    add_step(parts["Step"])
    assert sum(part.triangles() for part in parts.values()) < 20_000
    return parts


def export_fbx(bpy, part):
    mesh = bpy.data.meshes.new(part.name)
    # Blender uses -Y forward and Z up. The FBX scene conversion maps forward to Unreal +X.
    mesh.from_pydata([(y, -x, z) for x, y, z in part.vertices], [], part.faces)
    assert not mesh.validate(), f"Invalid mesh data for {part.name}"
    mesh.update()
    for material in part.materials:
        mesh.materials.append(bpy.data.materials.new(material))
    uvs = mesh.uv_layers.new(name="UVMap")
    for polygon, smooth, material in zip(mesh.polygons, part.smooth, part.material_indices):
        polygon.use_smooth = smooth
        polygon.material_index = material
        normal_axis = max(range(3), key=lambda i: abs(polygon.normal[i]))
        u, v = [i for i in range(3) if i != normal_axis]
        vertex_ids = [mesh.loops[index].vertex_index for index in polygon.loop_indices]
        if part.arc_uvs:
            coordinates = [part.arc_uvs[index] for index in vertex_ids]
            seam = max(v_value for _, v_value in coordinates) - min(v_value for _, v_value in coordinates)
            if seam > 0.5 and len(coordinates) == 4:
                coordinates = [(arc, v_value + (1.0 if v_value < 0.5 else 0.0))
                               for arc, v_value in coordinates]
        else:
            coordinates = [(mesh.vertices[index].co[u] / 100, mesh.vertices[index].co[v] / 100)
                           for index in vertex_ids]
        for loop_index, uv in zip(polygon.loop_indices, coordinates):
            uvs.data[loop_index].uv = uv

    obj = bpy.data.objects.new(part.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    result = bpy.ops.export_scene.fbx(
        filepath=str(OUTPUT / f"{part.name}.fbx"), use_selection=True,
        object_types={"MESH"}, axis_forward="-Y", axis_up="Z",
        global_scale=1.0, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
        mesh_smooth_type="FACE", bake_anim=False,
    )
    assert result == {"FINISHED"}, f"Export failed for {part.name}: {result}"
    obj.select_set(False)


def main():
    import bpy

    bpy.ops.object.select_all(action="DESELECT")
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.01
    OUTPUT.mkdir(parents=True, exist_ok=True)

    parts = build_parts()
    selected = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else tuple(parts)
    assert selected and all(name in parts for name in selected), f"Invalid mesh selection {selected}"
    for name in selected:
        export_fbx(bpy, parts[name])
    print("MALL8_MESH_GEOMETRY", json.dumps({
        part.name: {"bounds_cm": part.bounds(), "triangles": part.triangles()}
        for part in parts.values()
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
