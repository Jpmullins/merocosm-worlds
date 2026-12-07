"""Build the porcelain Moon Gate, its lanterns and the moving bronze medallion."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_moon_gate_modeling', SOURCE/'build-lantern-court.py')
kit_source = module_from_spec(spec)
spec.loader.exec_module(kit_source)
model, kit = kit_source.model, kit_source.kit
slab, disc, box, tube = kit_source.slab, kit_source.disc, kit_source.box, kit_source.tube


def arch_path(width, rise):
    return [(width*cos(pi*i/48),1.73+rise*sin(pi*i/48)) for i in range(49)]


def arch(name, outer, inner, depth, y, material, bevel):
    outside, inside = arch_path(*outer), arch_path(*inner)
    outline = [(outer[0],.30),*outside,(-outer[0],.30),(-inner[0],.30),
               *reversed(inside),(inner[0],.30)]
    kit.profile(name,outline,y,depth,material,bevel)


def gate():
    for x in (-1.86,1.86):
        slab('Honed stone pier footing',x,0,.092,.87,1.03,.184,.17,stone)
        slab('Bronze isolation plinth',x,0,.250,.731,.857,.197,.125,bronze)
    arch('Continuous double-walled porcelain shell',(2.19,2.37),(1.56,1.58),.544,0,pearl,.077)
    arch('Recessed glazed enamel ribbon',(2.137,2.297),(1.755,1.895),.051,-.260,enamel,.021)
    arch('Rear glazed enamel ribbon',(2.137,2.297),(1.755,1.895),.051,.260,enamel,.021)
    for y in (-.298,.298):
        contour = arch_path(1.637,1.687)
        tube('Fine curved bronze bead around the opening',[(1.637,y,.385),
             *((x,y,z) for x,z in contour),(-1.637,y,.385)],.019,bronze)

    # The ash tiles are cut against the same ellipse as the enamel ribbon.
    for side in (-1,1):
        for index in range(8):
            angle = .115+.145*index
            profile = [(side*width*cos(angle+offset),1.73+height*sin(angle+offset))
                       for width,height,offset in [(1.805,1.958,-.026),(2.086,2.244,-.018),
                                                   (2.086,2.244,.018),(1.805,1.958,.026)]]
            kit.profile('Radial ash inlay cut to the ceramic curve',profile,-.292,.033,wood,.010)
        x = side*1.926
        slab('Recessed ash service plate',x,-.296,1.015,.264,.067,1.251,.031,wood)
        for offset in (-.069,0,.069):
            box('Bronze strip in the service plate',(x+offset,-.334,1.015),(.016,.022,.972),bronze,.007)
        for z in (.471,1.566):
            disc('Set screw at each end of the plate',(x,-.345,z),.026,.012,bronze,(pi/2,0,0))
        x = side*1.63
        slab('Porcelain shroud on the wayfinding sconce',x,.0,1.820,.271,.633,.321,.103,pearl)
        slab('Bronze frame around the glowing opal',x,.0,1.683,.268,.589,.101,.103,bronze)
        slab('Glowing frosted opal lens',x,.0,1.626,.243,.540,.090,.095,warm)
        kit_source.practical('Warm gate sconce',(side*1.50,0,1.548),8,5.2)

    for y, angle in ((-.279,pi/2),(.279,-pi/2)):
        badge = kit.rounded_outline(.876,.407,.112,3.806)
        kit.profile('Rounded crown badge in graphite ceramic',badge,y*1.15,.099,carbon,.022)
        disc('Fixed champagne bronze medallion frame',(0,y*1.27,3.806),.218,.047,bronze,(angle,0,0))
        disc('Glazed enamel field inside the medallion frame',(0,y*1.39,3.806),.184,.031,enamel,(angle,0,0))

    # A slow moving crest turns on its own axle above the pedestrian opening.
    def crest():
        for y in (-.415,.415):
            crescent = [(0,.142),(-.064,.127),(-.117,.089),(-.145,.031),(-.140,-.043),
                        (-.096,-.103),(-.026,-.134),(.046,-.128),(.105,-.088),(.130,-.040),
                        (.072,-.065),(.011,-.057),(-.031,-.022),(-.049,.033),(-.038,.092)]
            kit.profile('Carved opal crescent',[(x,z+3.806) for x,z in crescent],y,.044,warm,.008)
            disc('Single bronze navigation star',(.074,y,3.860),.034,.049,bronze,(pi/2,0,0))

    motion = model.component('MoonMedallionAxle',(0,0,3.806),crest)
    model.keys(motion,'rotation_euler',[(1,(0,-.30,0)),(73,(0,.30,0)),(145,(0,-.30,0))])
    motion.animation_data.action.name = 'Moon crest drift'


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite','EFE7D7',.34,.10)
    enamel = rgb('LUMA colorway enamel','EDEAE2',.33,.20)
    stone = rgb('Limestone composite in warm gray','D1C5B1',.70,.06)
    wood = rgb('Ash service joinery','A87F58',.54)
    bronze = rgb('Milled champagne bronze','C6A682',.37,.54)
    carbon = rgb('Matte graphite service rubber','303D49',.53,.11)
    warm = rgb('Warm opal glass diffuser','FFE6B6',.29,.04,1.18)
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA Moon Gate',24,145
    assembly = model.assembly('moon-gate',gate,(0,0,0))
    kit_source.surface_materials.lay_out_uvs([assembly])
    model.studio()
    focus = Vector((0,0,2.05))
    scene.camera.location = (6.7,-12.8,5.3)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 5.72
    scene.render.resolution_x,scene.render.resolution_y = 1350,1150
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'moon-gate.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        kit_source.surface_materials.dress(bpy.data.materials)
        enamel.diffuse_color = (.238,.465,.401,1)
        shader = enamel.node_tree.nodes.get('Principled BSDF')
        if shader is not None:
            shader.inputs['Base Color'].default_value = enamel.diffuse_color
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
