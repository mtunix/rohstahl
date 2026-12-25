"""Everything that needs Blender: materials, objects, labels, exporting and saving.

Works only inside Blender. One Blender unit is one metre.
"""

import re
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector

from .mesh import Mesh

CM = 0.01
LABEL_COLLECTION = "Labels"


def clear():
    """Starts with a completely empty file."""
    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0  # no .blend1 backups
    bpy.context.scene.name = "New Blades"
    bpy.context.scene.unit_settings.length_unit = "CENTIMETERS"


def add_collection(name: str, parent=None):
    collection = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(collection)
    return collection


def add_object(name: str, mesh: Mesh, collection):
    """Turns a kit mesh into a Blender object at the origin."""
    vertex_numbers, vertices, faces = {}, [], []
    for triangle in mesh.triangles:
        face = []
        for point in triangle.points:
            key = tuple(round(value, 3) for value in point)
            if key not in vertex_numbers:
                vertex_numbers[key] = len(vertices)
                x, y, z = point
                # Half a turn around x: the games want the cutting edge on the other side.
                vertices.append((x * CM, -y * CM, -z * CM))
            face.append(vertex_numbers[key])
        faces.append(face)

    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)

    sheets = sorted({triangle.sheet for triangle in mesh.triangles})
    for sheet in sheets:
        data.materials.append(_material(sheet))

    uv_layer = data.uv_layers.new(name="UVMap")
    for polygon, triangle in zip(data.polygons, mesh.triangles):
        polygon.material_index = sheets.index(triangle.sheet)
        for loop, (u, v) in zip(polygon.loop_indices, triangle.texture_points):
            uv_layer.data[loop].uv = (u, 1 - v)

    if data.validate():
        raise ValueError(f"{name} has invalid faces")

    new_object = bpy.data.objects.new(name, data)
    collection.objects.link(new_object)
    return new_object


def add_label(text: str, x: float, y: float, size: float = 0.05, align: str = "LEFT"):
    """Adds a line of text. Labels cannot be selected, so they never end up in an export."""
    collection = bpy.data.collections.get(LABEL_COLLECTION) or add_collection(LABEL_COLLECTION)
    collection.hide_select = True
    data = bpy.data.curves.new(f"Label {text}", "FONT")
    data.body = text
    data.size = size
    data.align_x = align
    data.align_y = "CENTER"
    data.materials.append(_label_material())
    label = bpy.data.objects.new(f"Label {text}", data)
    label.location = (x, y, 0)
    collection.objects.link(label)


def export_3ds(target, file: Path):
    """Writes one object as .3DS for the games, with the add-on KrxImpExp."""
    if not hasattr(bpy.types, "EXPORT_SCENE_OT_krx3dsexp"):
        raise RuntimeError("Please install the Blender add-on KrxImpExp and switch it on.")
    bpy.ops.object.select_all(action="DESELECT")
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    bpy.ops.export_scene.krx3dsexp(filepath=str(file))


def save(file: Path):
    """Saves the scene, seen from above, without the folder names of this computer."""
    _look_from_above()
    bpy.ops.wm.save_as_mainfile(filepath=str(file), compress=False, relative_remap=False, copy=True)
    home_folder = re.escape(str(Path.home()).encode()) + rb"[^\0]*"
    content = re.sub(home_folder, lambda match: b"\0" * len(match[0]), file.read_bytes())
    file.write_bytes(content)


def _material(sheet: str):
    """A material that shows a texture sheet. The games only look at the name of the texture."""
    if sheet in bpy.data.materials:
        return bpy.data.materials[sheet]

    image = bpy.data.images.new(f"{sheet}.TGA", 1, 1)
    image.source = "FILE"
    image.filepath_raw = f"//../Textures/{sheet}.TGA"

    material = bpy.data.materials.new(sheet)
    material.diffuse_color = (0.5, 0.5, 0.5, 1)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Roughness"].default_value = 1
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.location = (-300, 300)
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    return material


def _label_material():
    """Light grey, so that the labels can be read on Blender's dark background."""
    name = "Label"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material = bpy.data.materials.new(name)
    material.diffuse_color = (0.8, 0.8, 0.8, 1)
    return material


def _look_from_above():
    """Sets up the 3D view so that the file opens with everything in sight and textured."""
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.update()
    corners = [item.matrix_world @ Vector(corner) for item in bpy.data.objects for corner in item.bound_box]
    left, right = min(corner.x for corner in corners), max(corner.x for corner in corners)
    bottom, top = min(corner.y for corner in corners), max(corner.y for corner in corners)

    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            space = area.spaces.active
            space.shading.type = "SOLID"
            space.shading.color_type = "TEXTURE"
            space.shading.light = "FLAT"
            space.overlay.show_floor = False
            space.overlay.show_axis_x = space.overlay.show_axis_y = False
            space.clip_start = 0.001
            view = space.region_3d
            view.view_perspective = "ORTHO"
            view.view_rotation = Quaternion((1, 0, 0, 0))
            view.view_location = ((left + right) / 2, (bottom + top) / 2, 0)
            view.view_distance = max(0.8 * (right - left), 1.2 * (top - bottom))  # fits a wide window
