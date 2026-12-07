"""Lay out the assembled Forum court and pack an editable presentation scene."""

from json import loads
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0,str(SOURCE))
import surface_materials

layout=loads((ROOT/'src/shared/luma-site-layouts.json').read_text())['forum-shade-court']['items']
scene=bpy.context.scene
sources=set()
for index,item in enumerate(layout):
    name=item['asset'].removeprefix('luma/')
    source=bpy.data.collections[name]
    sources.add(source)
    parent=bpy.data.collections.new(f'{name} · {index+1}')
    scene.collection.children.link(parent)
    copies={}
    for obj in source.objects:
        clone=obj.copy()
        parent.objects.link(clone)
        copies[obj]=clone
    for obj,clone in copies.items():
        clone.parent=copies.get(obj.parent)
    anchor=copies[bpy.data.objects[name+' assembly']]
    anchor.location=(item['x'],-item['z'],0)
    anchor.rotation_euler.z=item['rotation']*pi/2

for source in sources:
    scene.collection.children.unlink(source)
surface_materials.dress(bpy.data.materials,packed=True)
bpy.ops.file.pack_all()

focus=Vector((0,.45,1.40))
scene.camera.location=(8.2,-12.9,6.37)
scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=10.84
scene.render.resolution_x=1560
scene.render.resolution_y=1000
scene.cycles.samples=56
scene.frame_set(46)
args=sys.argv[sys.argv.index('--')+1:]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
if len(args)>1:
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(Path(args[1]).resolve())
    bpy.ops.render.render(write_still=True)
