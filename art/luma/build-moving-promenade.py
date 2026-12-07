"""Author the modular moving promenade, its covered transfer deck, and its sloped landing."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
spec=spec_from_file_location('luma_promenade_modeling',SOURCE/'build-lantern-court.py')
base=module_from_spec(spec)
spec.loader.exec_module(base)
model,kit=base.model,base.kit
box,slab,disc,tube,letters=base.box,base.slab,base.disc,base.tube,base.letters
shared=SOURCE.parents[1]/'src/shared'
design=loads((shared/'luma-moving-promenade.json').read_text())
path=loads((shared/'luma-walkways.json').read_text())
pitch=design['treadPitch']
deck=path['deckHeight']
front=(pi/2,0,0)


def comb(y, direction):
    slab('Champagne comb plate at the running tread',0,y+direction*.170,.217,1.50,.41,.036,.048,champagne)
    slab('Flush stationary lip at the deck joint',0,y+direction*.358,.198,1.47,.124,.074,.018,champagne)
    for i in range(25):
        box('Interlocking safety comb tooth',((i-12)*.054,y+direction*.017,.235),(.038,.157,.012),apricot,.003)
    for x in (-.685,.685):
        disc('Captive brass fastener at the transfer plate',(x,y+direction*.215,.239),.023,.014,bronze)


def moving_walk():
    for x in (-.966,.966):
        slab('Limestone side sill enclosing the conveyor bed',x,0,.089,.664,6.0,.178,.23,stone)
        slab('Recessed sea-glass fascia',x,0,.220,.527,5.84,.116,.224,palette)
        outline=[(-2.75,.226),(-2.75,.423),(-2.57,.682),(-2.25,.846),(-1.94,.891),(1.94,.891),
                 (2.25,.846),(2.57,.682),(2.75,.423),(2.75,.226)]
        kit.extrusion('Clear blue-green glass in the long balustrade',outline,.044,glass,
                      lambda y,z,d:(x+d,y,z),.021)
        tube('Deep spruce hand rail with rolled end returns',
             [(x,y,z) for y,z in outline[1:-1]],.054,ink)
        tube('Champagne lip beneath the handrail',
             [(x,y,z-.075) for y,z in outline[1:-1]],.023,champagne)
        for y in (-2.27,-.83,.83,2.27):
            tube('Slender double-sided support for the glazed balustrade',
                 [(x+.075,y,.210),(x+.066,y+.028,.320),(x+.028,y+.077,.575),(x,y+.100,.745)],.037,bronze)
            slab('Radiused foot of a handrail bracket',x+.039,y,.277,.240,.161,.082,.056,cream)
        for y in (-2.28,-1.95,1.95,2.28):
            box('Recessed opal lane marker',(x*.812,y,.241),(.027,.172,.026),opal,.010)
    slab('Covered return path beneath the circulating belt',0,0,.082,1.67,5.9,.164,.166,ink)
    slab('Dark recessed tray immediately under the moving treads',0,0,.147,1.40,5.57,.106,.19,ink)
    comb(-2.58,-1)
    comb(2.58,1)
    for x in (-1.036,1.036):
        box('Rounded porcelain access panel under the drive rollers',(x,-2.20,.359),(.181,.53,.282),cream,.075)
        letters('RIDE',x,-2.475,.359,.075,ink)
        for offset in (-.065,.065):
            disc('Carved directional stud ahead of the moving tread',(x+offset,-2.505,.281),.020,.013,opal,front)

    def treads():
        for i in range(-14,14):
            y=i*pitch+.1
            slab('Chamfered brushed alloy carrier tread',0,y,.199,1.425,.190,.062,.016,metal)
            ribs=[(-.675,.224),(.675,.224),(.675,.230)]
            for centre in (j*.064 for j in range(10,-11,-1)):
                ribs.extend([(centre+.021,.230),(centre+.013,.236),(centre-.013,.236),(centre-.021,.230)])
            ribs.append((-.675,.230))
            kit.extrusion('Molded traction mat with raised rubber ribs',ribs,.166,rubber,
                          lambda x,z,d:(x,y+d,z),0)
            for x in (-.666,.666):
                box('Fine celadon index in the moving tread edge',(x,y,.233),(.021,.131,.006),index,.002)
    belt=model.component('PromenadeTreads',(0,0,0),treads)
    model.keys(belt,'location',[(1,(0,0,0)),(1+design['framesPerTread'],(0,pitch,0))])
    animation=belt.animation_data
    for curve in animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'


def transfer_shelter():
    slab('Honed limestone waiting terrace',0,0,.060,4.72,3.0,.120,.25,stone)
    slab('Ash landing surface laid to the standard walkway height',0,0,.179,4.62,3.0,.112,.22,wood)
    for i in range(-7,8):
        box('Routed joint in the ash waiting platform',(0,i*.192,.236),(4.42,.009,.006),ink,.002)
    for x in (-.79,.78):
        for y in (-1.36,1.36):
            for shift in (-.055,0,.055):
                box('Quiet enamel index at the passenger transfer joint',(x,y+shift,.237),(.098,.023,.008),champagne,.007)
    for y in (-1.03,1.03):
        slab('Solar canopy pedestal in glazed enamel',1.989,y,.304,.301,.494,.142,.132,palette)
        tube('Lean ash-and-porcelain support for the curved pavilion',
             [(1.989,y,.324),(2.064,y,.810),(2.067,y,1.585),(1.965,y,2.206),(1.597,y,2.750)],.117,cream)
        tube('Slender bronze tendon in the bent pavilion frame',
             [(1.914,y,.548),(1.986,y,1.099),(1.980,y,1.818),(1.856,y,2.283),(1.551,y,2.705)],.039,bronze)
        tube('Cantilever canopy spar',[(-1.258,y,2.554),(-.660,y,2.668),(.729,y,2.856),
             (1.540,y,2.794),(2.105,y,2.646)],.093,cream)
    section=[(-1.32,2.549),(-.76,2.659),(.13,2.801),(.92,2.905),(1.59,2.859),(2.148,2.659),
             (2.114,2.555),(1.533,2.737),(.89,2.788),(.13,2.695),(-.74,2.547),(-1.31,2.445)]
    for i,y in enumerate((-.986,0,.986)):
        kit.extrusion('Pressed porcelain petal shading the transfer platform',section,.948,cream if i!=1 else fog,
                      lambda x,z,d:(x,y+d,z),.032)
    tube('Fine bronze canopy drip edge',[(-1.308,y,2.541) for y in (-1.427,-.94,-.46,0,.46,.94,1.427)],.026,champagne)
    tube('Opal wayfinding line beneath the overhang',[(-.55,y,2.579) for y in (-1.387,-.46,.46,1.387)],.021,opal)
    for y in (-.735,.735):
        slab('Sculpted glazed frame at each end of the waiting settee',1.531,y,.394,.619,.248,.398,.12,palette)
    for x in (1.210,1.351,1.493,1.635,1.776):
        box('Satin ash slat across the curved waiting seat',(x,0,.606),(0.122,1.84,.075),wood,.031)
    for z,x in ((.836,1.816),(.987,1.853),(1.138,1.897)):
        box('Ash slat along the angled waiting bench back',(x,0,z),(.075,1.81,.128),wood,.033)
    box('Bronze bracket clamped around the shelter post',(1.97,-1.130,1.526),(.312,.248,.143),bronze,.031)
    sign=[(x+1.819,z) for x,z in kit.rounded_outline(.396,.533,.107,1.544)]
    kit.profile('Enamel wayfinding panel across the shelter post',sign,-1.190,.124,palette,.018)
    letters('WALK',1.819,-1.256,1.609,.087,ink)
    letters('ON',1.819,-1.256,1.460,.081,ink)


def landing():
    points=[(-point['z'],point['y']) for point in path['landing']]
    outline=[(-2.0,0),(2.0,0),*reversed(points)]
    kit.extrusion('Graded ash ramp flush with the walkway deck',outline,2.56,wood,
                  lambda y,z,d:(d,y,z),.005)
    for y,height in points[1:-1]:
        box('Fine routed slip-resistant band on the ramp',(0,y,height+.003),(1.83,.022,.006),ink,.003)
    for x in (-1.078,1.078):
        outline=[(-1.98,.039),(-1.94,.299),(-1.678,.464),(-1.27,.524),
                 (.89,.638),(1.53,.591),(1.93,.370),(1.98,.041)]
        kit.extrusion('Swept low landing kerb in glazed enamel',outline,.269,palette,
                      lambda y,z,d:(x+d,y,z),.048)
        tube('Bronze grip rail cut into the landing cheek',
             [(x,y,z+.009) for y,z in outline[1:-1]],.031,champagne)
        for y in (-1.44,.64,1.49):
            box('Soft opal crossing inset on the inner ramp cheek',(x*.87,y,.322),(.035,.168,.029),opal,.008)
    for i in range(14):
        disc('Raised champagne tactile stud at the top landing',((i-6.5)*.127,-1.616,.239),.027,.014,champagne)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    cream=rgb('Warmed porcelain roof and guards','F1EBDC',.36,.16)
    fog=rgb('Early fog glazed porcelain','DEE9DF',.38,.08)
    palette=rgb('Promenade glazed enamel','FFFFFF',.34,.22)
    stone=rgb('Honed silvery limestone','CEC6B0',.69,.11)
    wood=rgb('Satin blonde ash terrace timber','B89466',.64,.09)
    ink=rgb('Deep spruce conveyor gaskets','284044',.46,.18)
    rubber=rgb('Dark graphite grippy grooved rubber','34474B',.70,.08)
    metal=rgb('Brushed muted titanium tread fixture','626F6D',.47,.49)
    champagne=rgb('Brushed pale champagne trim','CDB386',.38,.54)
    bronze=rgb('Satin natural bronze','B49769',.41,.55)
    index=rgb('Quiet green enamel tread index','81BBA6',.36,.28)
    apricot=rgb('Muted apricot safety glaze','D39A73',.41,.18)
    opal=rgb('Diffused opal guide strip','E3F0D8',.32,.08,.71)
    glass=rgb('Sea-glass promenade balustrade','92B9B6',.26,.12)
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.34
    glass.surface_render_method='DITHERED'
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Moving Promenade',design['framesPerSecond'],1+design['framesPerTread']
    b=model.assembly('promenade-moving-walk',moving_walk,(0,0,0))
    t=model.assembly('promenade-transfer-deck',transfer_shelter,(0,4.5,0))
    l=model.assembly('promenade-landing',landing,(0,-5,0))
    base.surface_materials.lay_out_uvs([b,t,l])
    model.studio()
    focus=Vector((0,.14,.91))
    scene.camera.location=(10.9,-14.8,9.7)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=12.7
    scene.render.resolution_x,scene.render.resolution_y=1620,1070
    scene.cycles.samples=44
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'moving-promenade.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        l[1].rotation_euler.z=pi
        base.surface_materials.dress(bpy.data.materials,packed=True)
        glaze=palette.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        glaze.default_value=rgb('Studio celadon','8ab9a5',.34).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        scene.frame_set(4)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
