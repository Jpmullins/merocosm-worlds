"""Compare the Merocosm facade finishes on four editable Blender assemblies."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from pathlib import Path
from re import sub
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_arcade', SOURCE / 'build-architecture-kit.py')
arcade = module_from_spec(spec)
spec.loader.exec_module(arcade)

catalog = loads((SOURCE.parents[1] / 'src/shared/luma-facade-finishes.json').read_text())
roles = {name: role for role, names in catalog['materials'].items() for name in names}


@cache
def coated_material(source, finish):
    role = roles.get(sub(r'\.\d{3}$', '', source.name))
    if not role:
        return source
    palette = catalog['finishes'][finish]
    swatch = palette['colors'][role][1:]
    srgb = [int(swatch[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in srgb) + (1,)
    material = source.copy()
    material.name = f"{palette['name']} · {source.name}"
    material.diffuse_color = linear
    socket = material.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    if material.node_tree.nodes.get('LUMA albedo'):
        socket.links[0].from_node.inputs[2].default_value = linear
    else:
        socket.default_value = linear
    return material


@cache
def coated_collection(source, finish):
    collection = bpy.data.collections.new(f"{source.name} · {catalog['finishes'][finish]['name']}")
    collection.instance_offset = source.instance_offset
    copies = {obj: obj.copy() for obj in source.objects}
    for obj, copy in copies.items():
        collection.objects.link(copy)
        if obj.parent in copies:
            copy.parent = copies[obj.parent]
        if obj.instance_collection:
            copy.instance_collection = coated_collection(obj.instance_collection, finish)
        for slot in copy.material_slots:
            if slot.material:
                material = coated_material(slot.material, finish)
                if material != slot.material:
                    slot.link = 'OBJECT'
                    slot.material = material
    for child in source.children:
        collection.children.link(coated_collection(child, finish))
    return collection


def build(output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'LUMA Facade Finishes'
    with bpy.data.libraries.load(str(SOURCE / 'market-kit.blend'), link=False) as (_, target):
        target.collections = ['market-hall']
    hall, = target.collections
    arcade.surface_materials.dress(bpy.data.materials, packed=True)
    arcade.model.studio()

    exhibits = bpy.data.collections.new('Finish samples')
    scene.collection.children.link(exhibits)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[exhibits.name]
    focus = Vector((0, -.1, 2.64))
    camera = scene.camera
    camera.location = focus + Vector((12, -31, 25))
    camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.ortho_scale = 28.7
    right = Vector((31, 12, 0)).normalized()
    back = Vector((-12, 31, 0)).normalized()
    stone = arcade.kit.material('Pale limestone exhibit plinth', 'BFC4B6', .72)
    plaque = arcade.kit.material('Chalk ceramic nameplates', 'F2EDE0', .49)
    ink = arcade.kit.material('Smoked petrol lettering', '38484C', .48)
    finishes = ['original', *catalog['finishes']]
    for index, finish in enumerate(finishes):
        collection = hall if finish == 'original' else coated_collection(hall, finish)
        name = 'Original' if finish == 'original' else catalog['finishes'][finish]['name']
        collection.asset_mark()
        collection.asset_data.description = f'Ribbon market hall with the {name} facade finish'
        x, y, _ = right * (-6.85 if index % 2 == 0 else 6.85) + back * (7.2 if index < 2 else -7.2)
        arcade.instance(exhibits, collection, name, (x, y, 0))
        arcade.slab(f'{name} exhibit plinth', x, y - .4, -.24, 11.75, 4.9, .24, .22, stone)
        arcade.box(f'{name} ceramic nameplate', (x, y - 2.79, .245), (2.42, .17, .49), plaque, .07)
        arcade.letters(name, x, y - 2.887, .25, .345, ink)

    for lamp in (obj for obj in scene.objects if obj.type == 'LIGHT'):
        lamp.location *= 2.05
        lamp.rotation_euler = (focus - lamp.location).to_track_quat('-Z', 'Y').to_euler()
        lamp.data.size *= 2.2
        lamp.data.energy *= 3.7

    scene.render.resolution_x, scene.render.resolution_y = 1740, 1160
    scene.cycles.samples = 36
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.shading.color_type = 'MATERIAL'
                view.region_3d.view_location = focus
                view.region_3d.view_distance = 31
                view.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
    output.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = '//LUMA Facade Finishes.png'
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output / 'LUMA Facade Finishes.blend'), compress=True)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    build(Path(sys.argv[sys.argv.index('--') + 1]).resolve())
