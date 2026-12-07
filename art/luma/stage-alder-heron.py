"""Place the animated heron on its shallows shelf and pack the Blender scene."""

from json import loads
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

scene=bpy.context.scene
design=loads((ROOT/'src/shared/luma-alder-heron.json').read_text())
creek=loads((ROOT/'src/shared/luma-alder-run.json').read_text())
with bpy.data.libraries.load(str(SOURCE/'alder-run.blend'),link=False) as (library,output):
    assert 'alder-reach' in library.collections
    output.collections=['alder-reach']
scene.collection.children.link(output.collections[0])
bpy.data.objects['alder-reach assembly'].location=(0,0,0)
bpy.data.objects['alder-blue-heron assembly'].location=(-.76,.61,creek['bed']+design['shelfHeight'])
bpy.data.objects['alder-heron-shelf assembly'].location=(-.76,.61,creek['bed'])

surface_materials.dress(bpy.data.materials,packed=True)
bpy.ops.file.pack_all()
# Give the authored current a richer reflectance for the rendered presentation.
water=bpy.data.materials.get('LUMA alder stream')
if water:
    shader=water.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(.051,.184,.170,1)
    shader.inputs['Roughness'].default_value=.33
    tree=water.node_tree
    texture=tree.nodes.new('ShaderNodeTexNoise')
    texture.inputs['Scale'].default_value=7.3
    texture.inputs['Detail'].default_value=2.8
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.24
    bump.inputs['Distance'].default_value=.022
    tree.links.new(texture.outputs['Fac'],bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])

# Leave the source shelf and current reusable while the presentation has its own two ripple crests.
scene.frame_set(round(design['strike']*24)+1)
bpy.context.view_layer.update()
strike=bpy.data.objects['HeronBeakTip'].matrix_world.translation
mat=bpy.data.materials.new('Silver creek disturbance')
shader=mat.node_tree.nodes['Principled BSDF']
shader.inputs['Base Color'].default_value=(.395,.595,.527,1)
shader.inputs['Metallic'].default_value=.20
shader.inputs['Roughness'].default_value=.31
for ring in range(2):
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,major_radius=1,
                                  minor_radius=.025,location=(strike.x,strike.y,creek['waterLevel']+.012+ring*.003))
    crest=bpy.context.object
    crest.name=f'Wake crest {ring+1}'
    crest.data.materials.append(mat)
    for face in crest.data.polygons:
        face.use_smooth=True
    start=round(24*(design['strike']+ring*.16))+1
    finish=round(24*(design['strike']+design['rippleSeconds']))+1
    for frame,size in ((1,.0001),(start-1,.0001),(start,.055),(finish-5,.44-ring*.11),(finish,.0001),(241,.0001)):
        crest.scale=(size,size,.29*size)
        crest.keyframe_insert(data_path='scale',frame=frame)

silt=bpy.data.materials.get('Moist silt and fine gravel')
if silt:
    tree=silt.node_tree
    shader=tree.nodes['Principled BSDF']
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=43
    noise.inputs['Detail'].default_value=3.8
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.126,.107,.075,1)
    ramp.color_ramp.elements[1].color=(.309,.270,.184,1)
    bump=tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.16
    bump.inputs['Distance'].default_value=.008
    tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
    tree.links.new(ramp.outputs['Color'],shader.inputs['Base Color'])
    tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])

studio=next(collection for collection in scene.collection.children if collection.hide_viewport)
ground=next(obj for obj in studio.objects if obj.type=='MESH')
ground.location.z=creek['bed']-.018
mat=bpy.data.materials.new('Neutral sage backdrop for Alder')
bsdf=mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value=(.402,.485,.406,1)
bsdf.inputs['Roughness'].default_value=.86
ground.data.materials[0]=mat
focus=Vector((-.78,.46,.37))
scene.camera.location=(4.2,-5.4,2.98)
scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
scene.camera.data.ortho_scale=3.18
scene.render.resolution_x=1560
scene.render.resolution_y=1074
scene.cycles.samples=56
scene.frame_set(21)
args=sys.argv[sys.argv.index('--')+1:]
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(args[0]).resolve()),compress=True)
if len(args)>1:
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(Path(args[1]).resolve())
    bpy.ops.render.render(write_still=True)
