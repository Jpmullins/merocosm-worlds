"""Stage the editable packing line and bake a continuous Blender preview cycle."""

from json import loads
from math import ceil, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

design=loads((ROOT/'src/shared/luma-orchard-packing.json').read_text())
layout=loads((ROOT/'src/shared/luma-site-layouts.json').read_text())['orchard-packing-line']['items']
scene=bpy.context.scene
fps=scene.render.fps
phases=[]
duration=0

for item in layout:
    asset=item['asset']
    name=asset.removeprefix('luma/')
    collection=bpy.data.collections[name]
    assembly=bpy.data.objects[name+' assembly']
    if asset not in design['stations']:
        tray=assembly
        continue
    phase=design['stations'][asset]
    lift_name={'intake':'OrchardIntakeLift','outfeed':'OrchardCollectionLift'}.get(phase['kind'])
    phases.append((duration,item,phase,bpy.data.objects.get(lift_name) if lift_name else None))
    assembly.location=(item['x'],-item['z'],0)
    assembly.rotation_euler.z=item['rotation']*pi/2
    for obj in collection.objects:
        if not obj.animation_data or not obj.animation_data.action:
            continue
        animation=obj.animation_data
        action,slot=animation.action,animation.action_slot
        animation.action=None
        track=animation.nla_tracks.new()
        strip=track.strips.new(action.name,round(duration*fps)+1,action)
        strip.action_slot=slot
        strip.extrapolation='HOLD'
    duration+=phase['duration']

scene.frame_end=ceil((duration+1.9)*fps)+1
for frame in range(1,scene.frame_end+1):
    t=(frame-1)/fps
    scene.frame_set(frame)
    if t < duration:
        start,item,phase,lift=next(record for record in reversed(phases) if record[0] <= t)
        age=t-start
        poses=phase['tray']
        index=next((i for i,key in enumerate(poses) if key[0] > age),None)
        a,z,h=poses[index-1 if index is not None else -1]
        b,v,y=poses[index if index is not None else -1]
        fraction=(age-a)/(b-a) if b>a else 0
        blend=fraction*fraction*(3-2*fraction)
        height=poses[0][2]+lift.location.z if lift else h+(y-h)*blend
        tray.location=(0,-item['z']-z-(v-z)*blend,height)
        tray.scale=(1,1,1)
    else:
        tray.scale=(.0001,.0001,.0001)
    tray.keyframe_insert(data_path='location',frame=frame)
    tray.keyframe_insert(data_path='scale',frame=frame)

surface_materials.dress(bpy.data.materials,packed=True)
bpy.ops.file.pack_all()
focus=Vector((0,0,.69))
scene.camera.location=(11.4,-8.7,8.8)
scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=11.4
scene.render.resolution_x=1560
scene.render.resolution_y=944
scene.cycles.samples=52
scene.frame_set(round(8.90*fps)+1)
args=sys.argv[sys.argv.index('--')+1:]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
if len(args)>1:
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(Path(args[1]).resolve())
    bpy.ops.render.render(write_still=True)
