"""Stage the editable gate and sign alongside the existing LUMA tram."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('tram_platform_art', SOURCE/'build-tram-platform.py')
art = module_from_spec(spec)
spec.loader.exec_module(art)
form = art.form
args = sys.argv[sys.argv.index('--')+1:]

bpy.ops.wm.open_mainfile(filepath=str(SOURCE/'tram-platform.blend'))
scene = bpy.context.scene
with bpy.data.libraries.load(str(SOURCE/'campus-tram.blend'), link=False) as (library, imports):
    imports.collections = ['tram-station','tram-track','campus-tram']
for collection in imports.collections:
    scene.collection.children.link(collection)

for fixture in (form['gate'],form['signal']):
    collection = fixture['asset'].split('/')[1]
    root = bpy.data.objects[collection+' assembly']
    root.location = (fixture['side'],-fixture['along'],form['deck'])
    root.rotation_euler.z = fixture.get('turn',0)*pi/2

vehicle = bpy.data.objects['campus-tram assembly']
doors = [obj for obj in vehicle.children if obj.name.startswith('Door')]
scene.frame_set(1)
closed = [door.location.copy() for door in doors]
scene.frame_set(46)
opened = [door.location.copy() for door in doors]
vehicle.animation_data_clear()
art.model.keys(vehicle,'location', [(1,(2.5,4.8,.002)),(33,(2.5,0,.002)),(140,(2.5,0,.002)),(157,(2.5,-3.1,.002))])
for door,start,finish in zip(doors,closed,opened):
    door.animation_data_clear()
    if 'Left' not in door.name:
        door.location = start
        continue
    art.model.keys(door,'location', [(1,start),(33,start),(55,finish),(112,finish),(140,start),(157,start)])

for side in (-1,1):
    bed = bpy.data.objects.new('Linked track extension',None)
    bed.instance_type,bed.instance_collection = 'COLLECTION',bpy.data.collections['tram-track']
    bed.location.y = side*4
    scene.collection.objects.link(bed)

camera = scene.camera
camera.location = (-6.30,-4.32,3.85)
look = Vector((.96,-.59,1.25))
camera.rotation_euler = (look-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale = 7.85
scene.render.resolution_x,scene.render.resolution_y = 1600,1100
scene.cycles.samples = 48
art.base.surface_materials.dress(bpy.data.materials,packed=True)
scene.frame_set(84)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=args[0],compress=True)
if len(args)>1:
    scene.render.filepath=args[1]
    bpy.ops.render.render(write_still=True)
