"""Render Worlds catalog thumbnails or a full-size outdoor layout still."""

from json import loads
from math import pi
from pathlib import Path
import re
from struct import unpack_from
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import surface_materials

OUT = ROOT / 'public' / 'luma-thumbnails'


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def import_library_model(scene, source):
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(source))
    accessories = {
        'survey-drone': ('survey-impeller','lumaRotorPivots',1),
        'survey-scout': ('survey-impeller','lumaRotorPivots',.83),
        'survey-relay': ('survey-impeller','lumaRotorPivots',.93),
        'service-rover': ('service-rover-wheel','lumaWheelPivots',1),
        'freight-rover': ('service-rover-wheel','lumaWheelPivots',1),
    }
    attachment = accessories.get(source.stem)
    if attachment:
        file, field, scale = attachment
        blob = source.read_bytes()
        model = loads(blob[20:20+unpack_from('<I',blob,12)[0]])
        for x,y,z in model['scenes'][0]['extras'][field]:
            previous = set(scene.objects)
            bpy.ops.import_scene.gltf(filepath=str(source.with_name(file+'.glb')))
            for obj in set(scene.objects)-previous:
                if obj.parent is None:
                    obj.location += Vector((x,-z,y))
                    obj.scale *= scale
    bpy.context.view_layer.update()
    return {obj for obj in set(scene.objects)-before if obj.visible_get()}


def place_models(scene, items):
    sources = {}
    corners = []
    for asset, x, z, rotation, *options in items:
        palette = options[0] if options else None
        elevation = options[1] if len(options)>1 else 0
        key = (asset, palette[1]['id'] if palette else None)
        if key not in sources:
            item = Path(asset)
            source = item if len(item.parts) > 1 else Path('luma-assets') / item
            imported = import_library_model(scene, ROOT / 'public' / source)
            if palette:
                slot_name, option = palette
                tinted = {}
                for obj in imported:
                    for slot in obj.material_slots:
                        material = slot.material
                        if not material or re.sub(r'\.\d{3}$','',material.name) != slot_name:
                            continue
                        if material not in tinted:
                            surface_materials.dress([material])
                            tinted[material] = surface_materials.tint_copy(material, option)
                        slot.link = 'OBJECT'
                        slot.material = tinted[material]
            collection = bpy.data.collections.new(Path(asset).stem)
            graph = bpy.context.evaluated_depsgraph_get()
            meshes = [obj.evaluated_get(graph) if any(mod.type == 'ARMATURE' for mod in obj.modifiers) else obj
                      for obj in imported if obj.type == 'MESH']
            bounds = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
            for obj in imported:
                for owner in tuple(obj.users_collection):
                    owner.objects.unlink(obj)
                collection.objects.link(obj)
            sources[key] = collection, bounds
        collection, bounds = sources[key]
        instance = bpy.data.objects.new(collection.name, None)
        scene.collection.objects.link(instance)
        instance.instance_type = 'COLLECTION'
        instance.instance_collection = collection
        instance.location = (x, -z, elevation)
        instance.rotation_euler.z = rotation * pi / 2
        bpy.context.view_layer.update()
        corners.extend(instance.matrix_world @ corner for corner in bounds)
    return corners


def render(items, output, hero=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 48 if hero else 10
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'AgX'
    scene.render.resolution_x, scene.render.resolution_y = (1500, 1033) if hero else (360, 248)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG' if hero else 'WEBP'
    if not hero:
        scene.render.image_settings.quality = 88
    world = bpy.data.worlds.new('Overcast daylight')
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes['Background'].inputs[0].default_value = (.64, .78, .83, 1)
    world.node_tree.nodes['Background'].inputs[1].default_value = .62
    corners = place_models(scene, items)
    surface_materials.dress(bpy.data.materials)
    low = Vector(tuple(min(point[i] for point in corners) for i in range(3)))
    high = Vector(tuple(max(point[i] for point in corners) for i in range(3)))
    center = (low + high) / 2
    size = max(high - low)
    bpy.ops.mesh.primitive_plane_add(size=size * 50, location=(center.x, center.y, low.z - .003 * size))
    floor = bpy.data.materials.new('Neutral sage sweep')
    bsdf = floor.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (.32, .40, .37, 1)
    bsdf.inputs['Roughness'].default_value = .88
    bpy.context.object.data.materials.append(floor)
    for placement, power, color in [
        ((-1.3, -1.75, 2.65), 170, (1, .90, .77)),
        ((1.55, 2.0, 2.25), 186, (.69, .89, 1)),
    ]:
        bpy.ops.object.light_add(type='AREA', location=center + Vector(placement) * size)
        light = bpy.context.object
        light.data.energy, light.data.size, light.data.color = power * size ** 2, size * 2.1, color
        aim(light, center)
    bpy.ops.object.camera_add(location=center + Vector((1.78, -2.90, 1.97)) * size)
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    aim(scene.camera, center)
    view = scene.camera.rotation_euler.to_matrix()
    projected = [view.transposed() @ (point - center) for point in corners]
    xmin, xmax = min(point.x for point in projected), max(point.x for point in projected)
    ymin, ymax = min(point.y for point in projected), max(point.y for point in projected)
    scene.camera.location += view @ Vector(((xmin + xmax) / 2, (ymin + ymax) / 2, 0))
    aspect = scene.render.resolution_x / scene.render.resolution_y
    scene.camera.data.ortho_scale = max(xmax - xmin, (ymax - ymin) * aspect) * 1.15
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    registry = ROOT / 'src' / 'shared' / 'room-furnishing-catalog.ts'
    ids = re.findall(r"^  'luma/([a-z-]+)':", registry.read_text(), re.MULTILINE)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    kit = loads((ROOT / 'src' / 'shared' / 'luma-site-kit.json').read_text())
    if args[:1] in (['--site-layouts'], ['--hero']):
        layouts = loads((ROOT / 'src' / 'shared' / 'luma-site-layouts.json').read_text())
        published = loads((ROOT / 'src' / 'shared' / 'luma-published-assets.json').read_text())
        alder = loads((ROOT / 'src' / 'shared' / 'luma-alder-run.json').read_text())
        saltglass = loads((ROOT / 'src' / 'shared' / 'luma-saltglass.json').read_text())
        sweep = loads((ROOT / 'src' / 'shared' / 'luma-sweeper-court.json').read_text())
        ferry = loads((ROOT / 'src' / 'shared' / 'luma-tide-ferry.json').read_text())
        beds = {asset: channel['bed'] for channel in (alder,saltglass) for asset in channel['cuts']}
        beds[saltglass['dock']['asset']] = saltglass['dock']['bottom']
        beds[saltglass['sealLedge']['asset']] = saltglass['bed']
        beds['luma/tide-ferry-crossing'] = ferry['basinBottom'] + .03
        outdoor = {**kit, **published['outdoor']}
        hero = args[0] == '--hero'
        names = [args[1]] if hero else (args[1:] or layouts)
        for name in names:
            layout = layouts[name]['items']
            elevations = {**beds, **({'luma/pebble-charging-dock': sweep['surface']}
                                    if any(item['asset'] == 'luma/sweeper-court' for item in layout) else {})}
            items = [(outdoor[item['asset']]['file'], item['x'], item['z'], item['rotation'],
                      surface_materials.site_finish(outdoor[item['asset']],item.get('finish')),
                      elevations.get(item['asset'],0)) for item in layout]
            render(items, Path(args[2]).resolve() if hero else OUT / ('layout-' + name + '.webp'), hero)
    elif args[:1] == ['--asset-hero']:
        if not re.fullmatch('[a-z-]+', args[1]):
            raise ValueError(f'Unexpected asset ID {args[1]}')
        render([(args[1]+'.glb',0,0,0)],Path(args[2]).resolve(),True)
    elif args[:1] == ['--gallery']:
        manifest = loads((ROOT / 'src/shared/luma-gallery.json').read_text())
        for group, entries in manifest.items():
            for id in entries:
                name = id.removeprefix('luma/')
                if args[1:] and name not in args[1:]:
                    continue
                directory = 'character-assets' if group == 'crew' else 'luma-assets'
                render([(directory+'/'+name+'.glb',0,0,0)], OUT/(name+'.webp'))
    else:
        names = [Path(entry['file']).stem for entry in kit.values()] if args == ['--site-kit'] else args or ids
        for name in names:
            if not re.fullmatch('[a-z-]+', name):
                raise ValueError(f'Unexpected furnishing ID {name}')
            render([(name + '.glb', 0, 0, 0)], OUT / (name + '.webp'))
