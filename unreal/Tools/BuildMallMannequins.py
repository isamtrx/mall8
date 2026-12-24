import hashlib
from math import cos, sin, tau
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector


BUNDLE = Path(__file__).resolve().parents[1] / "SourceArt" / "Models" / "Mannequins"
SOURCE = BUNDLE / "FullMannequin_CC0.glb"
TARGET_HEIGHT = 1.65
NAMES = ("Mall8_BlouseSkirt", "Mall8_SleevelessDress", "Mall8_ShirtTrousers")


def material(name, color, roughness=.76):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return mat


def shell(name, profile, mat, *, side=0, pleats=0, neckline=0):
    sides = 48
    verts = []
    for index, (z, rx, ry, offset) in enumerate(profile):
        for step in range(sides):
            angle = tau * step / sides
            drape = pleats * (1 - index / (len(profile) - 1)) * sin(10 * angle + index * .24)
            drop = neckline * max(0, -sin(angle)) ** 7 if index == len(profile) - 1 else 0
            verts.append((side * offset + (rx + drape) * cos(angle), (ry + drape) * sin(angle), z - drop))
    faces = []
    for row in range(len(profile) - 1):
        for step in range(sides):
            following = (step + 1) % sides
            faces.append((row*sides + step, row*sides + following, (row+1)*sides + following, (row+1)*sides + step))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mat)
    mesh.update()
    uvs = mesh.uv_layers.new(name="ClothUV")
    for polygon in mesh.polygons:
        row, side_index = divmod(polygon.index, sides)
        corners = ((side_index/sides,row), ((side_index+1)/sides,row),
                   ((side_index+1)/sides,row+1), (side_index/sides,row+1))
        for loop, uv in zip(polygon.loop_indices, corners):
            uvs.data[loop].uv = (uv[0], uv[1] / (len(profile) - 1))
        polygon.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if "Sleeve" in name or "sleeve" in name or "Shirt" in name or "Blouse" in name:
        smooth = obj.modifiers.new("Rounded garment folds", "SUBSURF")
        smooth.levels = 1
    solidify = obj.modifiers.new("Finished fabric edge", "SOLIDIFY")
    solidify.thickness = .002
    return obj


def import_form():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1
    bpy.ops.import_scene.gltf(filepath=str(SOURCE))
    objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    points = [obj.matrix_world @ vert.co for obj in objects for vert in obj.data.vertices]
    low = Vector(tuple(min(point[axis] for point in points) for axis in range(3)))
    high = Vector(tuple(max(point[axis] for point in points) for axis in range(3)))
    if len(objects) != 2 or not (1.74 < high.z - low.z < 1.78):
        raise ValueError(f"Unexpected CC0 form: {len(objects)} meshes at size {high - low}")
    shift = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
    scale = TARGET_HEIGHT / (high.z - low.z)
    for obj in objects:
        world = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = Matrix.Identity(4)
        obj.data = obj.data.copy()
        for vert in obj.data.vertices:
            vert.co = (world @ vert.co - shift) * scale
        obj.data.update()
        is_base = max(vert.co.z for vert in obj.data.vertices) < .06
        obj.data.materials.clear()
        if is_base:
            obj.data.materials.append(material("PlinthWarmStone", (.42,.36,.25)))
        else:
            obj.data.materials.append(material("MannequinIvory", (.76,.70,.57), .53))
        obj.name = "Base" if is_base else "Ivory form"
    print(f"CC0 source dimensions in metres: {tuple(high - low)}; normalized to {TARGET_HEIGHT} m")
    return objects


SHIRT = [(.865,.174,.104,0), (.95,.150,.095,0), (1.04,.137,.092,0), (1.14,.161,.109,0),
         (1.25,.192,.118,0), (1.34,.192,.118,0), (1.411,.161,.100,0), (1.465,.057,.057,0)]
SLEEVE = [(.95,.051,.056,.222), (1.03,.052,.059,.220), (1.15,.058,.068,.216),
          (1.26,.062,.074,.211), (1.30,.060,.067,.204), (1.35,.043,.051,.145)]


def trim_body(form, variant):
    body = next(obj for obj in form if obj.name == "Ivory form")
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=0.00001)
    remaining = set(mesh.verts)
    parts = []
    while remaining:
        stack = [remaining.pop()]
        part = set(stack)
        while stack:
            vertex = stack.pop()
            neighbors = {edge.other_vert(vertex) for edge in vertex.link_edges} & remaining
            remaining.difference_update(neighbors)
            part.update(neighbors)
            stack.extend(neighbors)
        parts.append(part)
    assert len(parts) == 6, f"Six body parts expected after welding, found {len(parts)}"

    def remove_above(part, height):
        edges = {edge for vertex in part for edge in vertex.link_edges}
        faces = {face for vertex in part for face in vertex.link_faces}
        bmesh.ops.bisect_plane(
            mesh, geom=[*part, *edges, *faces], plane_co=(0, 0, height),
            plane_no=(0, 0, 1), clear_outer=True, clear_inner=False, dist=0.0001,
        )

    for part in parts:
        bottom = min(vertex.co.z for vertex in part)
        top = max(vertex.co.z for vertex in part)
        if bottom > 1.41:
            bmesh.ops.delete(mesh, geom=list(part), context="VERTS")
            continue
        if top < 0.86:
            remove_above(part, 0.14 if variant == NAMES[2] else 0.58)
        elif bottom > 0.83 and top < 1.39:
            if variant == NAMES[1]:
                side = 1 if sum(vertex.co.x for vertex in part) > 0 else -1
                for vertex in part:
                    shoulder = min(1.0, max(0.0, (vertex.co.z - 1.08) / 0.25))
                    vertex.co.x -= side * 0.028 * shoulder
            else:
                remove_above(part, 0.984)
        else:
            bmesh.ops.delete(mesh, geom=list(part), context="VERTS")

    bmesh.ops.recalc_face_normals(mesh, faces=list(mesh.faces))
    for face in mesh.faces:
        face.smooth = True
    mesh.to_mesh(body.data)
    mesh.free()
    body.data.update()


def retail_head():
    # A neutral mannequin silhouette with a tapered jaw and a smooth crown.
    ivory = material("MannequinIvory", (.76, .70, .57), .39)
    profile = [
        (1.451, .037, .033, 0), (1.466, .046, .054, 0),
        (1.482, .053, .070, 0), (1.503, .065, .077, 0),
        (1.526, .074, .083, 0), (1.551, .080, .086, 0),
        (1.578, .079, .083, 0), (1.602, .073, .076, 0),
        (1.622, .062, .067, 0), (1.638, .043, .048, 0),
        (1.648, .021, .023, 0), (1.652, .001, .001, 0),
    ]
    head = shell("Smooth molded head", profile, ivory)
    for vertex in head.data.vertices:
        lower_face = max(0.0, 1.559 - vertex.co.z) / 0.108
        vertex.co.y -= 0.025 * lower_face
    head.data.update()
    return head


def outfit(name):
    if name == NAMES[0]:
        top = material("CreamBlouse", (.69,.59,.43))
        skirt = material("CharcoalSkirt", (.042,.035,.030))
        return [
            shell("Blouse", [(.924,.158,.099,0), *SHIRT[1:]], top, neckline=.024),
            *[shell("Sleeve", SLEEVE, top, side=side) for side in (-1, 1)],
            shell("Pleated skirt", [(.55,.21,.128,0),(.62,.205,.126,0),(.73,.19,.12,0),
                  (.84,.181,.113,0),(.967,.154,.100,0)], skirt, pleats=.009),
            shell("Waistband", [(.931,.161,.104,0),(.969,.159,.103,0)], skirt),
        ]
    if name == NAMES[1]:
        dress = material("DarkDress", (.024,.022,.021))
        profile = [(.55,.238,.14,0),(.64,.222,.135,0),(.78,.198,.124,0),(.88,.181,.111,0), *SHIRT[1:]]
        return [shell("Sleeveless dress", profile, dress, pleats=.011, neckline=.047)]
    top = material("LightShirt", (.69,.73,.75))
    trousers = material("BeigeTrousers", (.40,.34,.25))
    legs = [(.118,.058,.063,.080),(.20,.059,.062,.081),(.38,.063,.065,.082),
            (.56,.076,.078,.082),(.72,.090,.100,.081),(.823,.093,.108,.077)]
    return [
        shell("Shirt", SHIRT, top, neckline=.036),
        *[shell("Long sleeve", SLEEVE, top, side=side) for side in (-1,1)],
        *[shell("Trouser leg", legs, trousers, side=side, pleats=.002) for side in (-1,1)],
        shell("Trouser waist", [(.774,.172,.108,0),(.835,.174,.106,0),(.915,.157,.093,0)], trousers),
    ]


def export(name):
    form = import_form()
    trim_body(form, name)
    neck = shell("Ivory neck", [(1.394, .052, .050, 0), (1.441, .050, .048, 0),
                                (1.488, .044, .044, 0)], material("MannequinIvory", (.76,.70,.57), .39))
    pieces = form + [neck, retail_head()] + outfit(name)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in pieces:
        obj.select_set(True)
    # Apply each thickness, then join the static meshes at their shared origin.
    for obj in pieces:
        bpy.context.view_layer.objects.active = obj
        for modifier in tuple(obj.modifiers):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.context.view_layer.objects.active = form[0]
    bpy.ops.object.join()
    form[0].name = name
    output = BUNDLE / (name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=str(output), use_selection=True, axis_forward="-Y", axis_up="Z",
        apply_unit_scale=True, object_types={"MESH"}, bake_anim=False, mesh_smooth_type="FACE",
    )
    if output.read_bytes()[:18] != b"Kaydara FBX Binary":
        raise ValueError(f"Invalid FBX export: {output}")
    print(f"{name}: {output.stat().st_size} bytes, {len(form[0].data.vertices)} vertices")


if __name__ == "__main__":
    for name in NAMES:
        export(name)
    (BUNDLE / "PROVENANCE.md").write_text(
        "# Mall8 storefront figures\n\n"
        "Full mannequin form by 3D Assets, CC0 1.0, AI-assisted source.\n\n"
        "Source https://3dassets.dev/assets/clothing-rail-and-wardrobe-mannequin-full-form-e937795f\n\n"
        "GLB https://cdn.3dassets.dev/assets/35473/v1/model.glb\n\n"
        f"SHA-256 {hashlib.sha256(SOURCE.read_bytes()).hexdigest()}\n\n"
        "Fitted garment meshes and a smooth neutral mannequin head modeled for Mall8 with BuildMallMannequins.py. "
        "FBX Z-up, -Y faces the visitor. Import in Unreal with Convert Scene and Force Front XAxis to face +X.\n",
        encoding="utf-8",
    )
