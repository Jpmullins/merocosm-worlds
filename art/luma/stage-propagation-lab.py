"""Compose the packaged seedling lab as an editable Blender scene."""

from json import loads
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

room=loads((ROOT/'src/shared/luma-seed-lab-room.json').read_text())
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'propagation-lab.blend'))
scene=bpy.context.scene
props=bpy.data.collections.new('Furnishings from Merocosm Worlds')
scene.collection.children.link(props)


def place(asset,x,z,rotation,width,height,scale=1,y=.19):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'public/luma-assets'/f'{asset}.glb'))
    objects=[obj for obj in bpy.data.objects if obj not in before]
    bounds=[obj.matrix_world @ Vector(corner) for obj in objects if obj.type=='MESH' for corner in obj.bound_box]
    mid=[(max(point[i] for point in bounds)+min(point[i] for point in bounds))/2 for i in (0,1)]
    base=min(point.z for point in bounds)
    spans=[max(point[i] for point in bounds)-min(point[i] for point in bounds) for i in range(3)]
    root=bpy.data.objects.new(asset+' placement',None)
    props.objects.link(root)
    pivot=bpy.data.objects.new(asset+' origin',None)
    props.objects.link(pivot)
    pivot.parent=root
    for obj in objects:
        for collection in tuple(obj.users_collection):
            collection.objects.unlink(obj)
        props.objects.link(obj)
        if not obj.parent:
            obj.parent=pivot
    pivot.location=(-mid[0],-mid[1],-base)
    root.rotation_euler.z=rotation*pi/2
    size=scale*width/max(spans[:2])
    root.scale=(size,size,scale*height/spans[2])
    root.location=(x,-z,y)


sizes={
    'seedling-rack': (3.06,2.91), 'cultivation-station': (2.37,1.95),
    'planter': (1.84,1.14), 'waiting-bench': (2.25,1.10),
}
place('floor-deck',0,0,0,10,.19,y=0)
place('panoramic-wall',0,-4.6,0,9.4,3.05)
for item in room:
    asset=item['asset'].split('/')[1]
    if asset in sizes:
        place(asset,item['x'],item['z'],item['rotation'],*sizes[asset],scale=item.get('scale',1))
        continue
    assembly=bpy.data.objects[asset+' assembly']
    assembly.location=(item['x'],-item['z'],.19)
    assembly.rotation_euler.z=item['rotation']*pi/2
    for obj in bpy.data.collections[asset].objects:
        animation=obj.animation_data
        if animation and animation.action:
            for layer in animation.action.layers:
                for strip in layer.strips:
                    for curve in strip.channelbag(animation.action_slot).fcurves:
                        curve.modifiers.new('CYCLES')

surface_materials.dress(bpy.data.materials,packed=True)
bpy.ops.file.pack_all()
camera=scene.camera
camera.location=(5.77,-10.6,6.30)
camera.rotation_euler=(Vector((-.09,.65,1.28))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=11.84
scene.frame_end=721
scene.frame_set(74)
scene.render.resolution_x,scene.render.resolution_y=1660,1060
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
if len(args)>1:
    scene.render.filepath=args[1]
    bpy.ops.render.render(write_still=True)
