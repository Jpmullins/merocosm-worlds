"""Export selected LUMA source collections, measure the models, and render catalog thumbnails."""

from importlib.util import module_from_spec, spec_from_file_location
from json import dumps, loads
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
SOURCE = Path(__file__).resolve().parent
spec = spec_from_file_location('luma_thumbnails', SOURCE / 'render-furnishing-thumbnails.py')
thumbnails = module_from_spec(spec)
spec.loader.exec_module(thumbnails)


def mesh_bounds(objects):
    graph = bpy.context.evaluated_depsgraph_get()
    # Imported skinned vertices are in bind space. Measure their evaluated pose at the scene's opening frame.
    meshes = (obj.evaluated_get(graph) if any(mod.type == 'ARMATURE' for mod in obj.modifiers) else obj
              for obj in objects if obj.type == 'MESH')
    points = (obj.matrix_world @ vertex.co for obj in meshes for vertex in obj.data.vertices)
    try:
        first = next(points)
    except StopIteration:
        raise ValueError('Collection has no exportable mesh geometry') from None
    low, high = first.copy(), first.copy()
    for point in points:
        for axis in range(3):
            low[axis] = min(low[axis], point[axis])
            high[axis] = max(high[axis], point[axis])
    return low, high


def batch_static(objects, name, parent=None):
    geometry = [obj for obj in objects if obj.type in {'MESH', 'CURVE', 'FONT'}]
    if any(obj.type == 'ARMATURE' or obj.animation_data or obj.constraints for obj in objects):
        raise ValueError(f'{name} has rigging or animation and cannot be batched as a static model')
    if any(getattr(obj.data, 'shape_keys', None) or obj.data.animation_data for obj in geometry):
        raise ValueError(f'{name} uses animated geometry and cannot be batched as a static model')
    if not geometry:
        raise ValueError(f'{name} has no static geometry to batch')
    if len(geometry) == 1:
        mesh = geometry[0]
        if mesh.type == 'MESH' and not mesh.modifiers and mesh.parent == parent:
            return [mesh]
    bpy.ops.object.select_all(action='DESELECT')
    for obj in geometry:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = sorted(geometry, key=lambda obj: obj.name)[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    model = bpy.context.object
    matrix = model.matrix_world.copy()
    model.parent = parent
    model.matrix_world = matrix
    model.name = name + ' geometry'
    bpy.ops.object.material_slot_remove_unused()
    return [model]


def batch_rigid_parts(objects, name, names):
    anchors = {obj.name: obj for obj in objects if obj.type == 'EMPTY' and obj.name in names}
    if set(anchors) != set(names):
        raise ValueError(f'{name} is missing rigid part anchors: {set(names) - set(anchors)}')
    if any((obj.type == 'ARMATURE' or obj.animation_data or obj.constraints) and obj not in anchors.values() for obj in objects):
        raise ValueError(f'{name} needs a preserved anchor for every moving rigid part')
    groups = {parent: [] for parent in [None, *(anchors[key] for key in names)]}
    deforming = []
    for obj in objects:
        if obj.type not in {'MESH', 'CURVE', 'FONT'}:
            continue
        parent = obj.parent
        while parent not in groups:
            parent = parent.parent
        if obj.type == 'MESH' and obj.data.shape_keys:
            # Keep vertex order and the shape key action when batching the surrounding hardware.
            world = obj.matrix_world.copy()
            obj.parent = parent
            obj.matrix_world = world
            deforming.append(obj)
        else:
            groups[parent].append(obj)
    return [*anchors.values(), *deforming, *(merged for parent, geometry in groups.items() if geometry
                                 for merged in batch_static(geometry, parent.name if parent else name, parent))]


def export_asset(entry, source_file, model):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    with bpy.data.libraries.load(str(source_file), link=False) as (source, target):
        name = entry['collection']
        if name not in source.collections:
            raise ValueError(f'{source_file.name} has no collection named {name!r}')
        target.collections = [name]
    collection, = target.collections
    collection.hide_viewport = False
    collection.hide_render = False
    linked = [library.filepath for library in bpy.data.libraries
              if Path(bpy.path.abspath(library.filepath)).resolve() != source_file]
    unpacked = [image.name for image in bpy.data.images if image.source in {'FILE', 'TILED'} and not image.packed_file]
    if linked or unpacked:
        raise ValueError(f'{name} needs local data and packed textures. External resources: {linked + unpacked}')
    scene.collection.children.link(collection)
    objects = set(collection.all_objects)
    if any(obj.parent and obj.parent not in objects for obj in objects):
        raise ValueError(f'{name} needs all of its parent objects inside its source collection')
    if any(obj.instance_type == 'COLLECTION' for obj in objects):
        raise ValueError(f'{name} contains linked instances. Make them real inside the collection before publishing.')
    timeline = entry.get('timeline')
    if timeline:
        scene.name = timeline['name']
        scene.frame_start, scene.frame_end = timeline['first'], timeline['last']
        scene.render.fps = timeline['fps']
    scene.frame_set(scene.frame_start)
    bpy.context.view_layer.update()
    lights = [obj for obj in objects if obj.type == 'LIGHT'] if entry.get('lightSources') else []
    if entry.get('batchStatic'):
        objects = batch_static(objects, name)
    elif entry.get('rigidParts'):
        objects = batch_rigid_parts(objects, name, entry['rigidParts'])
    # Authoring-only cameras and lights can share a source file with the asset.
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(obj.type not in {'LIGHT', 'CAMERA'})
    for obj in lights:
        obj.select_set(True)
    has_morphs = any(getattr(obj.data, 'shape_keys', None) for obj in objects)
    has_wind_weights = any(obj.type == 'MESH' and '_LUMA_WIND' in obj.data.attributes for obj in objects)
    bpy.ops.export_scene.gltf(filepath=str(model), use_selection=True, export_apply=not has_morphs,
                              export_attributes=has_wind_weights,
                              export_lights=bool(lights), export_import_convert_lighting_mode='RAW',
                              export_animation_mode='SCENE' if timeline else 'ACTIONS',
                              export_anim_scene_split_object=False, export_frame_range=bool(timeline),
                              export_anim_slide_to_zero=True, export_current_frame=True)


def center_and_measure(model):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(model))
    scene = bpy.context.scene
    scene.frame_set(scene.frame_start)
    bpy.context.view_layer.update()
    # The importer creates hidden widget meshes for bones. Ignore those authoring helpers.
    objects = [obj for obj in scene.objects if obj.visible_get()]
    low, high = mesh_bounds(objects)
    size = high - low
    triangles = sum(len(obj.data.loop_triangles) for obj in objects if obj.type == 'MESH')
    return {'width': size.x, 'depth': size.y, 'height': size.z, 'triangles': triangles,
            'offset': [-(low.x + high.x) / 2, -low.z, (low.y + high.y) / 2]}


def main(request):
    work = loads(request.read_text())
    records = []
    for entry in work['entries']:
        stem = entry['id'].split('/')[-1]
        print(f'Publishing {entry["id"]} from {entry["collection"]}', flush=True)
        model = request.parent / (stem + '.glb')
        export_asset(entry, Path(work['blend']), model)
        records.append(center_and_measure(model))
    # The caller writes the glTF origin before these files are placed in Worlds.
    (request.parent / 'geometry.json').write_text(dumps(records))
    for entry in work['entries']:
        stem = entry['id'].split('/')[-1]
        thumbnails.render([(request.parent / (stem + '.glb'), 0, 0, 0)], request.parent / (stem + '.webp'))


if __name__ == '__main__':
    main(Path(sys.argv[sys.argv.index('--') + 1]))
