"""Author the 24-dock LUMA Survey Hub and its interchangeable apron."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_hub_facade_kit', SOURCE/'build-campus.py')
campus = module_from_spec(spec)
spec.loader.exec_module(campus)
kit = campus.kit
box, disc, slab, letters = kit.box, kit.disc, campus.slab, campus.letters


def canopy_panel(name, front, back, outline, material):
    kit.profile(name, outline, (front+back)/2, back-front, material, .038)


def workshop(detail):
    slab('Rounded ash-aggregate foundation',0,0,.089,13.8,8,.178,.53,stone)
    slab('Silanized work floor',.71,.05,.202,11.75,7.38,.088,.40,deck)
    box('Rear glazed maintenance wall',(.85,2.93,1.57),(10.77,.23,2.67),dark,.05)
    for x in (-4.5,6.2):
        box('Gasketed satin gable backing',(x,.21,1.20),(.18,5.37,1.97),dark,.046)
        for y in (-1.71,-.37,.97,2.31):
            box('Side observation panel',(x+.04,y,1.66),(.177,1.24,.82),glass,.045)
    box('Interior rear clerestory',(.85,2.81,2.82),(10.45,.19,.61),glass,.036)
    for x in (-4.6,-2.45,-.30,1.85,4.0,6.15):
        box('Clerestory ceramic divider',(x,2.72,2.81),(.077,.12,.66),ivory,.013)

    for center in (-2.59,1.01,4.61):
        outline = [(center-1.91,2.52),(center-1.86,3.25),(center-1.13,3.85),
                   (center+.59,4.08),(center+1.67,3.66),(center+1.89,2.70)]
        canopy_panel('Porcelain folded roof cowl',-3.47,3.43,
                     outline + [(x,z-.17) for x,z in reversed(outline)],ivory)
        canopy_panel('Sea-glass rolled canopy lip',-3.56,-3.43,
                     [(x,z-.13) for x,z in outline] + [(x,z-.36) for x,z in reversed(outline)],sage)
        canopy_panel('Translucent front clerestory',-2.81,-2.62,
                     [(x,z-.34) for x,z in outline] + [(center+1.7,2.55),(center-1.83,2.55)],glass)
        for dx in (-1.72,1.72):
            box('Sand-cast portal leg',(center+dx,-2.68,1.38),(.237,.32,2.29),sage,.047)
            box('Chamfered portal base shoe',(center+dx,-2.68,.317),(.346,.408,.141),champagne,.032)
        box('Equipment bay lintel',(center,-2.74,2.535),(3.47,.35,.196),dark,.045)
        box('Recessed neutral task light',(center,-2.64,2.428),(2.72,.065,.027),warm,.01)
        slab('Tapered workshop threshold',center,-3.38,.145,3.30,1.03,.142,.137,deck)
        for dx in (-.91,.91):
            box('Set-in service rail',(center+dx,-.48,.254),(.064,5.31,.041),champagne,.014)
        slab('Bay storage counter',center,2.02,.68,2.33,1.16,.86,.155,sage)
        slab('Replaceable laminated worktop',center,2.02,1.133,2.45,1.24,.089,.139,timber)
        for k in range(3):
            x = center+(k-1)*.72
            box('Individual parts drawer',(x,1.434,.76),(.68,.055,.44),ivory,.037)
            if detail:
                box('Inset drawer pull',(x,1.391,.844),(.229,.043,.036),champagne,.011)
        if detail:
            sign = {-2.59:'01  INSPECT',1.01:'02  SERVICE',4.61:'03  CALIBRATE'}[center]
            letters(sign,center,-2.932,2.552,.108,ivory)
            for dx in (-1.17,1.17):
                for index in range(4):
                    box('Ceramic threshold insert',(center+dx,-3.04-index*.153,.225),
                        (.174,.074,.015),peach,.007)
            for side in (-1,1):
                for y in (-1.80,-.80,.20,1.20,2.20):
                    box('Seamed solar glass', (center+(.08 if side<0 else .71),y,4.062 if side<0 else 4.055),
                        (.55,.925,.044),solar,.015).rotation_euler.y = -.13 if side<0 else .32
            for y in (-1.80,-.80,.20,1.20,2.20):
                box('Recessed panel silver edge',(center+.375,y,4.08),(.022,.925,.019),champagne,.006)
            for j in range(5):
                box('Herringbone rear acoustic slat',(center+(j-2)*.28,2.787,1.81),(.114,.097,.81),timber,.014).rotation_euler.y = .17
    x = -5.7
    slab('Rounded flight reception enclosure',x,.35,1.50,2.28,6.78,2.59,.36,ivory)
    slab('Apricot reception canopy',x,.22,2.853,2.40,7.12,.162,.40,peach)
    box('Thermally broken vestibule frame',(x,-3.04,1.403),(1.94,.14,2.24),dark,.090)
    box('Glazed sliding lobby door',(-6.04,-3.127,1.384),(1.04,.095,2.06),glass,.060)
    box('Narrow lobby side light',(-5.165,-3.125,1.384),(.59,.085,2.06),glass,.068)
    box('Vestibule privacy band',(-6.04,-3.182,1.377),(1.015,.025,.18),sage,.03)
    box('Bronze lobby door pull',(-5.718,-3.202,1.376),(.043,.059,.281),champagne,.012)
    box('Wayfinding sign backing',(x,-3.251,2.662),(2.091,.235,.287),peach,.059)
    box('Entry wash light',(x,-3.35,2.519),(1.48,.092,.031),warm,.011)
    slab('Mineral reception stoop',x,-3.485,.161,2.11,.94,.126,.13,stone)
    box('Reception sash',(-6.819,.05,1.763),(.098,5.34,.91),glass,.070)
    for y in (-2.18,-1.30,-.42,.46,1.34,2.22):
        box('Rounded external sun fin',(-6.84,y,1.773),(.105,.077,1.031),sage,.029)
    box('Weather mast foot',(-5.16,.85,2.996),(.48,.48,.141),dark,.08)
    box('Weather sensor stem',(-5.16,.85,3.465),(.097,.097,.885),champagne,.022)
    disc('Layered weather sensor base',(-5.16,.85,3.926),.161,.103,ivory)
    for height in (4.002,4.064,4.126):
        disc('Radiation shield fins',(-5.16,.85,height),.133,.042,ivory)
    box('Roof wind sensor',(-5.16,.85,4.30),(.082,.082,.28),sage,.026)
    for angle in (0,2*pi/3,4*pi/3):
        arm = box('Wind sensor arm',(-5.16+.145*cos(angle),.85+.145*sin(angle),4.34),(.29,.033,.036),champagne,.013)
        arm.rotation_euler.z = angle
        disc('Wind sensor cup',(-5.16+.284*cos(angle),.85+.284*sin(angle),4.36),.075,.12,peach)
    if detail:
        letters('LUMA  SURVEY',x,-3.378,2.681,.128,dark)
        letters('FLIGHT RECEPTION',x,-3.181,.73,.092,ivory)
        for y in (-2.20,-.99,.22,1.43,2.64):
            box('Flush mineral rain conductor',(-6.55,y,2.931),(.108,.71,.041),champagne,.011)


def hub_apron():
    slab('Unified aggregate landing deck',0,0,.044,17.16,11.50,.088,.315,stone)
    for row in range(4):
        z = (1.5-row)*2.74
        for column in range(6):
            x = (column-2.5)*2.74
            slab('Removable grit-surface apron tile',x,z,.109,2.67,2.67,.054,.095,deck if row%2 else shaded)
            for sign in (-1,1):
                box('Sintered tie-down frame',(x+sign*1.28,z-.78,.118),(.077,.119,.035),champagne,.009)
        for side in (-1,1):
            slab('Contrast lane name plate',side*8.20,z,.114,.44,.86,.06,.08,dark)
            label = letters(chr(ord('A')+row),side*8.20,z-.08,.157,.265,ivory)
            label.rotation_euler.x = 0
    for x in (-8.44,8.44):
        for j in range(14):
            box('Continuous stripe with expansion gaps',(x,(j-6.5)*.77,.115),(.074,.677,.058),peach,.012)
    for y in (-5.50,5.50):
        box('Cream perimeter alignment bar',(0,y,.116),(15.77,.077,.056),ivory,.012)
        for j in range(6):
            box('Pad column datum',((j-2.5)*2.74,y,.133),(.227,.14,.016),sage,.006)


def place_collection(source, name, location):
    instance = bpy.data.objects.new(name,None)
    bpy.context.scene.collection.objects.link(instance)
    instance.instance_type = 'COLLECTION'
    instance.instance_collection = source
    instance.location = location


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm satin porcelain','EFEADA',.40,.06)
    sage = rgb('Milled celadon alloy','83AD9B',.33,.19)
    peach = rgb('Apricot ceramic','E3A17D',.39,.10)
    stone = rgb('Fine mineral aggregate','B9C0AD',.75,.07)
    deck = rgb('Traction floor warm slate','768884',.72,.11)
    shaded = rgb('Traction floor sage slate','879A8F',.67,.11)
    dark = rgb('Marine gasket and signs','324B4B',.48,.10)
    timber = rgb('Ash service joinery','BB9371',.63,.06)
    champagne = rgb('Brushed champagne fixings','C4BB9D',.34,.48)
    glass = rgb('Smoked green insulated glazing','4E7D7A',.25,.42)
    solar = rgb('Mottled blue-green photovoltaic skin','365F68',.30,.46)
    warm = rgb('White task light diffuser','FFF3D0',.37,.06,1.12)
    scene = bpy.context.scene
    scene.name = 'LUMA Survey Hub'
    models = {
        'survey-hub': lambda: workshop(True), 'survey-hub-overview': lambda: workshop(False),
        'survey-hub-apron': hub_apron,
    }
    with TemporaryDirectory(prefix='merocosm-survey-hub-') as path:
        kit.OUTPUT = Path(path)
        for name, build in models.items():
            collection = bpy.data.collections.new(name)
            scene.collection.children.link(collection)
            bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
            build()
            for obj in collection.objects:
                for modifier in obj.modifiers:
                    if modifier.type == 'BEVEL' and name.endswith('-overview'):
                        modifier.segments = 1
            datum = bpy.data.objects.new('UV datum',None)
            collection.objects.link(datum)
            surface_materials.lay_out_uvs([(collection,datum,False)])
            bpy.data.objects.remove(datum,do_unlink=True)
            kit.export(name,list(collection.objects))
            run(['npx','--yes','@gltf-transform/cli@4.2.1','optimize',
                 str(kit.OUTPUT/f'{name}.glb'),str(kit.LIBRARY/f'{name}.glb'),
                 '--instance','false','--compress','false','--simplify','false',
                 '--texture-compress','false','--palette','false','--prune-attributes','false'],check=True)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    surface_materials.dress(bpy.data.materials, packed=True)
    for name in ('survey-hub-overview','survey-hub-apron'):
        scene.collection.children.unlink(bpy.data.collections[name])
        bpy.data.collections[name].use_fake_user = True
    place_collection(bpy.data.collections['survey-hub-apron'],'Integrated 24-dock apron',(3.75,-10.42,.03))
    for file, name in [('survey-charge-pad','Charging pad'),('flight-controller','Flight controller')]:
        before = set(scene.objects)
        bpy.ops.import_scene.gltf(filepath=str(kit.LIBRARY/f'{file}.glb'))
        source = bpy.data.collections.new(name)
        for obj in set(scene.objects)-before:
            for owner in tuple(obj.users_collection):
                owner.objects.unlink(obj)
            source.objects.link(obj)
        if file == 'survey-charge-pad':
            for row in range(4):
                for column in range(6):
                    place_collection(source,f'Dock {chr(65+row)}{column+1}',
                                     (3.75+(column-2.5)*2.74,-10.42+(1.5-row)*2.74,.166))
        else:
            place_collection(source,'Apron charge controller',(11.82,-5.05,.166))
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location = (2.6,-6.8,1.10)
        view.region_3d.view_distance = 32
        view.region_3d.view_rotation = Vector((-13,22,-17)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-hub.blend'))
