"""Compose the editable Alder shoal with the same fish paths as Worlds."""

from json import dumps, loads
from pathlib import Path
from subprocess import check_output
from math import atan2, cos, sin, sqrt
import sys

import bpy
from mathutils import Vector


SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'alder-shoal.blend'))
scene=bpy.context.scene
design=loads((ROOT/'src/shared/luma-alder-heron.json').read_text())
creek=loads((ROOT/'src/shared/luma-alder-run.json').read_text())
layout=loads((ROOT/'src/shared/luma-site-layouts.json').read_text())['alder-minnow-shoal']['items']
shelf=next(item for item in layout if item['asset']==design['shelf'])

with bpy.data.libraries.load(str(SOURCE/'alder-heron.blend'),link=False) as (library,output):
    output.collections=['alder-blue-heron','alder-heron-shelf']
for assembly in output.collections:
    scene.collection.children.link(assembly)
    mount=design['shelfHeight'] if assembly.name=='alder-blue-heron' else 0
    bpy.data.objects[assembly.name+' assembly'].location=(shelf['x'],-shelf['z'],creek['bed']+mount)

template=bpy.data.collections['alder-minnow']
scene.collection.children.unlink(template)
bpy.data.objects['alder-shoal-pool assembly'].location=(0,0,0)
fish=bpy.data.collections.new('Nine minnow paths from Worlds')
scene.collection.children.link(fish)
for obj in template.objects:
    if obj.type!='MESH' or not obj.data.shape_keys:
        continue
    shape=obj.data.shape_keys.animation_data
    for layer in shape.action.layers:
        for track in layer.strips:
            for fcurve in track.channelbag(shape.action_slot).fcurves:
                fcurve.modifiers.new('CYCLES')

scene.frame_set(round(design['strike']*24)+1)
bpy.context.view_layer.update()
contact=bpy.data.objects['HeronBeakTip'].matrix_world.translation.copy()
delay=.055*sqrt(contact.x**2+contact.y**2)/2.65
source=(ROOT/'build/src/ui/luma-alder-shoal.js').as_uri()
timeline=f"""
import {{ Vector3 }} from 'three';
import {{ shoalPosition, fishPerShoal }} from {dumps(source)};
const p = new Vector3(), lead = new Vector3();
const firstStrike = {design['strike']+delay};
const schools = Array.from({{length: fishPerShoal}}, (_, index) =>
  Array.from({{length: 121}}, (_, frame) => {{
    const t=frame/12, age=t-firstStrike;
    shoalPosition(index,t,age,p);
    shoalPosition(index,t+.038,age+.038,lead);
    return [frame*2+1,p.x,-p.z,p.y,Math.atan2(lead.x-p.x,lead.z-p.z)];
  }}));
process.stdout.write(JSON.stringify(schools));
"""
paths=loads(check_output(['node','--input-type=module','-e',timeline],cwd=ROOT,text=True))
for index,path in enumerate(paths):
    minnow=bpy.data.objects.new(f'Swimming Alder minnow {index+1:02d}',None)
    fish.objects.link(minnow)
    minnow.instance_type,minnow.instance_collection='COLLECTION',template
    minnow.scale=(.81+.052*((index*5)%7),)*3
    previous_yaw=path[0][-1]
    for frame,x,y,z,yaw in path:
        yaw=previous_yaw+atan2(sin(yaw-previous_yaw),cos(yaw-previous_yaw))
        minnow.location=(x,y,z)
        minnow.rotation_euler.z=yaw
        minnow.keyframe_insert(data_path='location',frame=frame)
        minnow.keyframe_insert(data_path='rotation_euler',frame=frame)
        previous_yaw=yaw

surface_materials.dress(bpy.data.materials,packed=True)
water=bpy.data.materials['LUMA alder shoal']
shader=water.node_tree.nodes.get('Principled BSDF')
shader.inputs['Alpha'].default_value=.28
shader.inputs['Roughness'].default_value=.30
sand=bpy.data.materials['Scalloped sand in the alder shallows']
tree=sand.node_tree
shader=tree.nodes.get('Principled BSDF')
voronoi=tree.nodes.new('ShaderNodeTexVoronoi')
voronoi.feature='DISTANCE_TO_EDGE'
voronoi.inputs['Scale'].default_value=12
ramp=tree.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.013
ramp.color_ramp.elements[0].color=(.469,.413,.297,1)
ramp.color_ramp.elements[1].position=.15
ramp.color_ramp.elements[1].color=(.338,.287,.192,1)
tree.links.new(voronoi.outputs['Distance'],ramp.inputs[0])
tree.links.new(ramp.outputs[0],shader.inputs['Base Color'])

studio=bpy.data.collections['Daylit transit product studio']
ground=next(obj for obj in studio.objects if obj.type=='MESH')
ground.location.z=creek['bed']-.018
camera=scene.camera
camera.location=(2.95,-4.09,6.72)
aim=Vector((-.05,-.15,.13))
camera.rotation_euler=(aim-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=4.79
scene.render.resolution_x,scene.render.resolution_y=1560,1060
scene.cycles.samples=48
scene.frame_end=241
scene.frame_set(172)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
if len(args)>1:
    scene.render.filepath=args[1]
    bpy.ops.render.render(write_still=True)
