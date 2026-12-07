"""Build the four-face dock annunciator and the pedestrian overlook rail."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_dispatch_modeling', SOURCE / 'build-lantern-court.py')
source = module_from_spec(spec)
spec.loader.exec_module(source)
model, kit = source.model, source.kit
box, disc, slab, tube, letters = source.box, source.disc, source.slab, source.tube, source.letters

GLYPHS = (
    (((-.047,-.024),(-.047,.026),(.047,.026),(.047,-.024),(-.047,-.024)),),
    (((-.051,-.032),(0,.036),(.051,-.032)), ((0,.009),(0,-.040))),
    (((-.051,.029),(0,-.028),(.051,.029)), ((-.052,-.040),(.052,-.040))),
    (((-.046,-.032),(-.014,.035),(.021,.035),(.001,.003),(.044,.003),(.012,-.037)),),
)


def glyph(index, point, mat):
    for path in GLYPHS[index]:
        tube('Recessed status pictogram', [point(x, z) for x, z in path], .0075, mat)


def drum(center):
    before = set(bpy.context.collection.objects)
    x, y, z = center
    box('Molded square indicator drum',center,(.248,.151,.151),graphite,.022)
    disc('Stainless steel drum shaft',center,.024,.284,bronze,(0,pi/2,0))
    for index, mat in enumerate(signals):
        angle = -index * pi / 2
        plate = box('Chamfered opal status face',(x,y-.076*cos(angle),z-.076*sin(angle)),
                    (.220,.020,.112),mat,.007)
        plate.rotation_euler.x = angle

        def point(u, v):
            return (x+u, y-.089*cos(angle)-v*sin(angle), z-.089*sin(angle)+v*cos(angle))

        glyph(index,point,indigo)
        for u in (-.079,.079):
            tube('Small inset registration mark',[point(u,-.032),point(u,.032)],.0037,indigo)
    parts = sorted(set(bpy.context.collection.objects)-before,key=lambda obj: obj.name)
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    bpy.context.object.name = 'Shared four-face dispatch drum'


def board():
    slab('Honed limestone dispatch plinth',0,.012,.079,3.12,1.14,.157,.245,stone)
    slab('Recessed elastic isolator',0,.063,.161,2.92,.746,.064,.149,graphite)
    for x in (-1.18,1.18):
        side = [(-.292,.172),(.328,.172),(.389,.338),(.302,.632),(.164,.931),(.156,2.376),
                (.043,2.528),(-.123,2.550),(-.236,2.419),(-.182,1.082),(-.272,.654)]
        kit.extrusion('Swept porcelain cast pylon',side,.263,porcelain,lambda y,z,d:(x+d,y,z),.055)
        tube('Bronze bonded seam following the cast pylon',[(x,-.267,.244),(x,-.239,.674),
             (x,-.147,1.103),(x,-.195,2.376),(x,-.127,2.473)],.017,bronze)
        for y in (-.233,.220):
            disc('Flush pylon anchor washer',(x,y,.208),.036,.011,bronze)
        box('Color-matched maintenance hatch',(x,.302,.441),(.153,.053,.372),celadon,.036)

    kit.profile('Radius cast ceramic annunciator enclosure',kit.rounded_outline(2.925,1.362,.228,1.819),.043,.436,celadon,.079)
    kit.profile('Fine champagne bronze rim around the face',kit.rounded_outline(2.805,1.186,.145,1.833),-.164,.120,bronze,.046)
    kit.profile('Indigo recessed instrument face',kit.rounded_outline(2.713,1.100,.114,1.831),-.224,.075,indigo,.036)
    kit.profile('Brushed header rail for the gilt inscription',kit.rounded_outline(2.541,.148,.048,2.250),-.267,.060,graphite,.026)
    letters('LUMA  /  FLIGHT DISPATCH',-.19,-.304,2.248,.090,porcelain)
    letters('DOCKS 01–24',.954,-.304,2.245,.042,celadon)
    box('Fine bronze divider between the drum bank and legend',(.697,-.269,1.793),(.019,.041,.799),bronze,.008)
    for side in (-1,1):
        for z in (1.353,2.299):
            disc('Blackened captive faceplate fastener',(1.324*side,-.273,z),.021,.023,graphite,(pi/2,0,0))

    for index, label in enumerate(('READY','IN FLIGHT','RETURN','CHARGE')):
        h = 2.035 - index*.173
        box('Fixed signal color reference',(.830,-.281,h),(.141,.040,.110),signals[index],.013)
        glyph(index,lambda x,z:(.830+x,-.305,h+z),indigo)
        letters(label,1.074,-.299,h,.048,porcelain)

    for slot in range(24):
        row,column = divmod(slot,6)
        x, z = -.290+(column-2.5)*.307, 2.070-row*.219
        box('Recessed socket rim in the faceplate',(x,-.261,z),(.283,.056,.189),graphite,.022)
        for side in (-1,1):
            disc('Small exposed bearing collar',(x+.126*side,-.327,z),.026,.018,bronze,(0,pi/2,0))
        box('Numbered indigo socket tab',(x,-.295,z-.104),(.086,.108,.035),indigo,.009)
        letters(f'{slot+1:02d}',x,-.353,z-.104,.038,porcelain)
        if slot == 0:
            center = (x,-.346,z)
            joint = model.component('DispatchDrum01', center, lambda:drum(center))
            drum_parts = list(joint.children)
        else:
            center = (x,-.346,z)
            joint = model.anchor(f'DispatchDrum{slot+1:02d}', center)
            for obj in drum_parts:
                copy = obj.copy()
                bpy.context.collection.objects.link(copy)
                copy.parent = joint

        delay = row*7+column*2
        keys = [(1,0),(14+delay,0),(25+delay,pi/2),(63+delay,pi/2),
                (74+delay,pi),(106+delay,pi),(117+delay,pi*1.5),(150+delay,pi*1.5),
                (161+delay,pi*2),(193,pi*2)]
        model.keys(joint,'rotation_euler',[(frame,(angle,0,0)) for frame,angle in keys])

    shade = [(-.487,2.400),(-.456,2.483),(-.273,2.572),(.050,2.569),(.279,2.463),
             (.285,2.390),(.213,2.378),(.016,2.482),(-.241,2.490),(-.416,2.402)]
    kit.extrusion('Formed porcelain rain hood with downturned drip lip',shade,2.901,porcelain,lambda y,z,d:(d,y,z),.028)
    tube('Chamfered celadon rain guard',( (-1.413,-.457,2.418),(0,-.468,2.413),(1.413,-.457,2.418)),.032,celadon)
    box('Diffused opal downlight above the announcement',(0,-.380,2.437),(2.392,.047,.020),opal,.009)
    source.practical('Warm dispatch face wash',(0,-.75,2.342),7.3,3.0)

    slab('Recessed rear service port',0,.257,1.632,1.86,.149,.375,.072,graphite)
    for x in (-.816,.816):
        for z in (1.503,1.755):
            disc('Captive screw at the service port',(x,.337,z),.023,.015,bronze,(pi/2,0,0))
    for index in range(12):
        box('Angled vent finger behind the rotating drums',((index-5.5)*.106,.345,1.622),(.049,.024,.186),bronze,.008)
    tube('Receive antenna behind the rain hood',[(.883,.277,2.429),(.891,.297,2.616),(.956,.327,2.792)],.018,bronze)
    disc('Celadon tip on the radio aerial',(.958,.327,2.787),.026,.071,celadon,(0,.25,0))


def overlook():
    slab('Rounded mineral foot below the overlook',0,0,.063,3.91,.834,.126,.225,stone)
    for x in (-1.66,-.70,.70,1.66):
        tube('Continuous bronze safety rail upright',[(x,.118,.131),(x,.118,.391),(x,.082,.751),(x,.004,1.098)],.035,bronze)
        slab('Cast celadon stanchion shoe',x,.108,.169,.187,.338,.098,.078,celadon)
    for z,r,mat in ((.418,.026,bronze),(.750,.023,bronze),(1.108,.067,ash)):
        tube('Steam-bent ash leaning rail' if mat==ash else 'Bronze fall protection infill',
             [(-1.991,.158,z-.08),(-1.806,.069,z),(-1.51,.018,z),(1.51,.018,z),(1.806,.069,z),(1.991,.158,z-.08)],r,mat)
    kit.profile('Soft porcelain visitor boundary sign',kit.rounded_outline(1.311,.255,.069,.919),-.018,.072,celadon,.024)
    kit.profile('Inlaid dark enamel strip',kit.rounded_outline(1.242,.205,.055,.919),-.062,.037,indigo,.015)
    letters('SURVEY OVERLOOK',0,-.086,.953,.086,porcelain)
    letters('AIRCRAFT ACCESS ONLY BEYOND THE RAIL',0,-.086,.874,.032,porcelain)
    for x in (-.875,.875):
        kit.profile('Rounded side reflector in the pedestrian rail', [(x+u,z) for u,z in kit.rounded_outline(.185,.081,.035,.908)],-.017,.042,opal,.013)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = kit.material
    porcelain = material('Warm porcelain composite','EFE8D9',.40,.09)
    celadon = material('Satin sea-glass enamel','87B9AC',.35,.19)
    stone = material('Limestone composite in warm gray','BAB399',.75,.04)
    bronze = material('Milled champagne bronze','BAA17A',.41,.50)
    graphite = material('Soft graphite isolator','3F5253',.65,.09)
    indigo = material('Dark indigo instrument enamel','294451',.49,.08)
    ash = material('Ash service joinery','B78962',.56,.04)
    opal = material('Warm opal glass diffuser','FFE6AF',.32,.04,.73)
    signals = tuple(material(name,color,.37,.04,.33) for name,color in (
        ('Ready mint ceramic','A7E2BE'), ('In-flight glacier blue ceramic','9FD9FB'),
        ('Return apricot ceramic','FFBD9D'), ('Charge honey ceramic','F7D27D')))
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA Flight Dispatch',24,193
    assemblies = [model.assembly('survey-dispatch-board',board,(0,0,0)),
                  model.assembly('survey-overlook-rail',overlook,(3.83,.81,0))]
    source.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((2.0,.10,1.34))
    scene.camera.location=(6.28,-13.62,5.02)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=8.67
    scene.render.resolution_x,scene.render.resolution_y=1540,1100
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-dispatch.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        source.surface_materials.dress(bpy.data.materials)
        scene.frame_set(121)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            assemblies[1][0].hide_render=True
            focus=Vector((0,-.246,1.846))
            scene.camera.location=(2.6,-13.5,3.78)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=3.21
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
