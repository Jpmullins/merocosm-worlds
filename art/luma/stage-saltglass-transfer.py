"""Pack the Tideglass berth with a sample handoff timed to the gantry's action."""

from json import loads
from math import atan2, cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

config=loads((ROOT/'src/shared/luma-harbor-transfer.json').read_text())
harbor=loads((ROOT/'src/shared/luma-saltglass.json').read_text())
scene=bpy.context.scene
layout=loads((ROOT/'src/shared/luma-site-layouts.json').read_text())['saltglass-transfer-berth']['items']
positions={entry['asset']:entry for entry in layout}
gantry=positions[config['gantry']]
dock=positions['luma/saltglass-service-dock']
rack=positions[config['rack']]


def place(name,x,z,y,angle=0):
    root=bpy.data.objects[name+' assembly']
    root.location=(x-gantry['x'],gantry['z']-z,y)
    root.rotation_euler.z=angle
    return root


names=['saltglass-survey-skiff','saltglass-service-dock']
with bpy.data.libraries.load(str(SOURCE/'saltglass-skiff.blend'),link=False) as (source,target):
    assert all(name in source.collections for name in names)
    target.collections=names
for collection in target.collections:
    scene.collection.children.link(collection)

place('saltglass-service-dock',dock['x'],dock['z'],harbor['dock']['bottom'],dock['rotation']*pi/2)
# Match the first Catmull-Rom tangent of the closed patrol circuit.
course=harbor['skiff']['course']
dx,dz=course[1][0]-course[-1][0],course[1][1]-course[-1][1]
turn=dock['rotation']*pi/2
course_x=course[0][0]*cos(turn)+course[0][1]*sin(turn)
course_z=-course[0][0]*sin(turn)+course[0][1]*cos(turn)
yaw=atan2(dx,dz)+turn
boat=place('saltglass-survey-skiff',dock['x']+course_x,dock['z']+course_z,harbor['tide']-.179,yaw)
place(gantry['asset'].split('/')[1],gantry['x'],gantry['z'],config['mount'])
place(rack['asset'].split('/')[1],rack['x'],rack['z'],config['mount'])

root=bpy.data.objects[config['cassette'].split('/')[1]+' assembly']
head=bpy.data.objects['SaltglassCassetteCoupler']
seat=config['boatSeat']
lift=config['seconds']['couple']
release=config['seconds']['released']
arrival=config['seconds']['raised']
across=config['seconds']['across']
scene.frame_set(1)
bpy.context.view_layer.update()
pickup=boat.matrix_world@Vector((seat[0],-seat[2],seat[1]+.179))
parked=Vector((rack['x']-gantry['x'],gantry['z']-rack['z'],config['mount']+config['rackDeck']))
for frame in range(1,122):
    scene.frame_set(frame)
    second=(frame-1)/24
    if second<lift:
        root.location=pickup
        root.rotation_euler.z=yaw
    elif second<release:
        root.location=head.matrix_world.translation-Vector((0,0,config['gripHeight']))
        progress=max(0,min(1,(second-arrival)/(across-arrival)))
        root.rotation_euler.z=yaw+atan2(sin(-yaw),cos(-yaw))*progress
    else:
        root.location=parked
        root.rotation_euler.z=0
    root.keyframe_insert(data_path='location',frame=frame)
    root.keyframe_insert(data_path='rotation_euler',frame=frame)

surface_materials.dress(bpy.data.materials,packed=True)
bpy.ops.file.pack_all()
ground=next(obj for collection in scene.collection.children if collection.hide_viewport
            for obj in collection.objects if obj.type=='MESH' and obj.name.startswith('Plane'))
ground.location.z=harbor['tide']
water=bpy.data.materials.new('Soft afternoon water beneath the sample pier')
bsdf=water.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value=(.114,.302,.305,1)
bsdf.inputs['Roughness'].default_value=.275
bsdf.inputs['Metallic'].default_value=.22
noise=water.node_tree.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=12
noise.inputs['Detail'].default_value=3.2
bump=water.node_tree.nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.19
bump.inputs['Distance'].default_value=.052
water.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
water.node_tree.links.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
ground.data.materials[0]=water
focus=Vector((-.23,.26,1.14))
scene.camera.location=(-6.9,-8.6,5.35)
scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=8.8
scene.render.resolution_x=1560
scene.render.resolution_y=1074
scene.cycles.samples=52
scene.frame_set(58)
args=sys.argv[sys.argv.index('--')+1:]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
if len(args)>1:
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(Path(args[1]).resolve())
    bpy.ops.render.render(write_still=True)
