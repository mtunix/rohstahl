"""Makes the pictures of the homepage. Needs Blender.

    node kit/export_models.mjs builder/index.html <models>
    blender --background --factory-startup --python kit/build_pictures.py -- <models> homepage/pictures

After the two folders you can give the names of single swords, for example `vipers-bite`. Every sword gets
two pictures: `-wall` upright and `-side` lying and larger. In both all swords have the same scale. The swords
in LEADS also get a very large one at an angle for the top of the page.
"""

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

WALL_PIXELS_PER_CM = 7
SIDE_PIXELS_PER_CM = 12
MARGIN = 0.6  # cm around the sword
LEADS = ["crawlers-bite"]


def main():
    arguments = sys.argv[sys.argv.index("--") + 1 :]
    models_folder, output, only = Path(arguments[0]), Path(arguments[1]).resolve(), arguments[2:]
    models = json.loads((models_folder / "models.json").read_text(encoding="utf-8"))
    textures = json.loads((models_folder / "textures.json").read_text(encoding="utf-8"))
    textures = {sheet: (models_folder / file).resolve() for sheet, file in textures.items()}
    camera = prepare_scene()
    materials = {}
    for name in only or models:
        sword = add_sword(name, models[name], textures, materials)
        points = [point for triangle in models[name] for point in triangle["points"]]
        take_upright(camera, points, output / f"{name}-wall.webp")
        take_lying(camera, points, output / f"{name}-side.webp")
        if name in LEADS:
            take_lead(camera, points, output / f"{name}-lead.webp")
        bpy.data.objects.remove(sword)


def prepare_scene():
    """Soft light from the sky, a warm lamp from the upper left and a cooler one from the lower right."""
    scene = bpy.context.scene
    for thing in list(bpy.data.objects):
        bpy.data.objects.remove(thing)
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 1
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.quality = 86
    scene.view_settings.view_transform = "Standard"

    scene.world = bpy.data.worlds.new("sky")
    scene.world.use_nodes = True
    sky = next(node for node in scene.world.node_tree.nodes if node.type == "BACKGROUND")
    sky.inputs["Color"].default_value = (0.74, 0.76, 0.8, 1)
    sky.inputs["Strength"].default_value = 0.9
    add_lamp(direction=(0.35, -0.75, -1), strength=2.6, colour=(1, 0.95, 0.87))
    add_lamp(direction=(-0.5, 0.8, -0.7), strength=1.2, colour=(0.82, 0.9, 1))

    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.clip_end = 5000
    scene.collection.objects.link(camera)
    scene.camera = camera
    return camera


def add_lamp(direction, strength, colour):
    lamp = bpy.data.lights.new("lamp", "SUN")
    lamp.energy = strength
    lamp.color = colour
    lamp.angle = 0.1
    thing = bpy.data.objects.new("lamp", lamp)
    thing.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(thing)


def in_scene(point):
    """The blade points to the right and the front of the sword to the camera."""
    x, y, z = point
    return (-x, -y, z)


def add_sword(name, triangles, textures, materials):
    corners = [in_scene(point) for triangle in triangles for point in triangle["points"]]
    faces = [(first, first + 1, first + 2) for first in range(0, len(corners), 3)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], faces)

    sheets = sorted({triangle["sheet"] for triangle in triangles})
    for sheet in sheets:
        if sheet not in materials:
            materials[sheet] = make_material(sheet, textures[sheet])
        mesh.materials.append(materials[sheet])
    places = mesh.uv_layers.new().data
    for polygon, triangle in zip(mesh.polygons, triangles):
        polygon.material_index = sheets.index(triangle["sheet"])
        for loop, (u, v) in zip(polygon.loop_indices, triangle["texture"]):
            places[loop].uv = (u, 1 - v)

    sword = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(sword)
    return sword


def make_material(sheet, texture):
    material = bpy.data.materials.new(sheet)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    surface = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
    surface.inputs["Roughness"].default_value = 0.62
    surface.inputs["Metallic"].default_value = 0.08
    picture = nodes.new("ShaderNodeTexImage")
    picture.image = bpy.data.images.load(str(texture))
    material.node_tree.links.new(picture.outputs["Color"], surface.inputs["Base Color"])
    return material


def take_lying(camera, points, path):
    take_flat(camera, points, SIDE_PIXELS_PER_CM, path, is_upright=False)


def take_upright(camera, points, path):
    take_flat(camera, points, WALL_PIXELS_PER_CM, path, is_upright=True)


def take_flat(camera, points, pixels_per_cm, path, is_upright):
    """From straight ahead and without perspective, so that all swords have the same scale."""
    spots = [in_scene(point) for point in points]
    ends = [(min(spot[axis] for spot in spots) - MARGIN, max(spot[axis] for spot in spots) + MARGIN) for axis in (0, 1)]
    length, width = (math.ceil((end - start) * pixels_per_cm) for start, end in ends)
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = length / pixels_per_cm
    camera.location = (sum(ends[0]) / 2, sum(ends[1]) / 2, 1000)
    camera.rotation_euler = (0, 0, math.radians(-90) if is_upright else 0)
    save_picture(path, *((width, length) if is_upright else (length, width)))


def take_lead(camera, points, path):
    """At an angle, with the hilt in front."""
    end = max(point[0] for point in points)
    middle = Vector((19 - end / 2, 0, 0))  # a little towards the hilt
    camera.data.type = "PERSP"
    camera.data.lens = 50
    camera.location = middle + Vector((-1.1, -1.27, 1.7)) * (end + 40) * 0.88
    camera.rotation_euler = (middle - camera.location).to_track_quat("-Z", "Y").to_euler()
    save_picture(path, 2000, 1100)


def save_picture(path, width, height):
    render = bpy.context.scene.render
    render.resolution_x = width
    render.resolution_y = height
    render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


main()
