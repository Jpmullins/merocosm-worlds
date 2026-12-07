"""Build a compact LUMA flight outpost, four-pad apron and rotating roof beacon."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def model_tools(name):
    spec = spec_from_file_location(name, SOURCE / (name + '.py'))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tram = model_tools('build-campus-tram')
yard = model_tools('build-flight-yard')
kit = tram.kit
box, disc, slab, letters = tram.box, tram.disc, tram.slab, tram.letters


def outpost():
    slab('Radiused mineral outpost footing',0,0,.111,6.22,4.71,.222,.48,stone)
    slab('Marine elastomer wall sill',0,.095,.283,5.63,4.10,.200,.426,deep)
    slab('Continuous ivory composite wall',0,.14,1.372,5.61,4.04,2.145,.42,ivory)
    slab('Shadow joint under floating roof',0,.093,2.392,5.60,4.11,.345,.397,deep)
    slab('Swept sea-glass fascia',0,0,2.663,6.19,4.59,.287,.457,sage)
    slab('Quartz roof edge cap',0,.02,2.821,6.03,4.46,.144,.446,ivory)
    slab('Inset utility roof deck',-.05,.16,2.921,5.58,4.03,.108,.362,sage)
    slab('Long recessed solar bed',-.60,.22,2.985,3.66,2.93,.101,.226,deep)
    for column in range(5):
        x = -.60+(column-2)*.666
        for row in (-1,1):
            y = .22+row*.585
            box('Blue-green laminated solar cell',(x,y,3.033),(.609,1.093,.037),solar,.010)
            for part in range(1,6):
                box('Silkscreened PV bus line',(x,y+(part-3)*.167,3.054),(.558,.012,.006),mist,.002)
            for dx in (-.19,.19):
                box('Thin-film current collector',(x+dx,y,3.055),(.010,1.006,.006),mist,.002)
    slab('Satin HVAC enclosure',2.035,.03,3.039,.978,1.10,.161,.157,ivory)
    for i in range(6):
        box('Precision cut roof vent',(2.035,(i-2.5)*.138,3.128),(.621,.049,.019),deep,.009)
    disc('Flush beacon mount',(2.18,.94,3.022),.278,.092,deep)
    for x in (-2.55,2.55):
        for y in (-1.70,1.73):
            disc('Roof captive screw',(x,y,2.983),.048,.025,metal)

    # Front glass and sliding service door fit within the swept wall panels.
    box('Panoramic glazing gasket',(-1.266,-1.892,1.490),(2.67,.144,1.46),deep,.14)
    box('Cool triple pane glazing',(-1.266,-1.982,1.510),(2.46,.114,1.261),glass,.093)
    for x in (-1.690,-.854):
        box('Recessed glazing mullion',(x,-2.045,1.519),(.069,.061,1.20),deep,.019)
    for x in (-2.086,-1.27,-.45):
        box('Protected sky reflection',(x,-2.048,1.969),(.655,.026,.058),mist,.018)
    slab('Rebated sill under the observation windows',-1.266,-1.961,.807,2.803,.289,.12,.118,ivory)
    box('Airlock inset rounded frame',(1.378,-1.894,1.354),(1.94,.168,2.06),deep,.138)
    box('Sliding ceramic access leaf',(1.381,-1.998,1.350),(1.66,.114,1.86),sage,.087)
    box('Dark inset airlock glazing',(1.380,-2.070,1.575),(1.41,.043,1.163),glass,.061)
    box('Central aluminum door seal',(1.378,-2.098,1.362),(.071,.049,1.779),metal,.010)
    for x in (1.196,1.565):
        box('Recessed safety grip',(x,-2.106,1.257),(.069,.041,.25),ivory,.018)
    slab('Low access threshold',1.378,-2.174,.162,2.09,.355,.121,.115,sage)
    slab('Sculpted entry canopy',1.368,-1.984,2.408,2.505,.727,.217,.161,apricot)
    box('Inset illuminated wayfinding strip',(1.368,-2.358,2.418),(1.924,.043,.132),deep,.031)
    letters('FIELD OUTPOST',1.368,-2.384,2.420,.089,ivory)
    box('Soft entry downlight',(1.355,-2.151,2.288),(.670,.089,.041),lamp,.014)
    box('Charge status terminal',(2.537,-1.924,1.353),(.237,.14,.384),ivory,.041)
    box('Terminal blue glass',(2.537,-2.005,1.389),(.170,.027,.233),glass,.024)
    for i in range(3):
        box('Power terminal status line',(2.537,-2.025,1.348+i*.051),(.102,.014,.021),lamp,.004)

    for side in (-1,1):
        x = side*2.816
        box('Gasket under the service panel',(x,.459,1.513),(.14,2.262,1.285),deep,.11)
        box('Anodized access panel',(x+side*.073,.459,1.513),(.062,2.051,1.131),sage,.10)
        for i in range(8):
            y = .363+(i-3.5)*.214
            box('Precision extruded intake louver',(x+side*.109,y,1.616),(.053,.096,.615),deep,.028)
            box('Ceramic vertical sunshade',(x+side*.151,y,.746),(.107,.088,.278),ivory,.022)
    for x in (-1.53,1.54):
        box('Rear battery-case access gasket',(x,2.127,1.199),(1.64,.101,1.35),deep,.096)
        box('Warm composite battery service cover',(x,2.185,1.198),(1.46,.07,1.16),sage,.087)
        box('Recessed vertical service catch',(x+.411,2.228,1.242),(.099,.038,.258),metal,.025)


def apron():
    slab('Pale mineral field apron casting',0,0,.042,6.50,6.36,.084,.295,stone)
    for x in (-1.37,1.37):
        for y in (-1.37,1.37):
            slab('Chamfered anthracite landing deck',x,y,.110,2.646,2.646,.052,.157,shade)
            for dx in (-1.198,1.198):
                for dy in (-1.191,1.191):
                    box('Flush glazed alignment marker',(x+dx,y+dy,.133),(.153,.080,.020),apricot,.015)
    for x in (-3.115,3.115):
        box('Long amber apron edge',(x,0,.113),(.075,5.60,.060),apricot,.012)
        for i in range(7):
            box('Recessed drainless wash joint',(x*.956,(i-3)*.79,.092),(.104,.368,.027),deep,.010)
        for y in (-2.77,2.77):
            disc('Sealed amber perimeter guide light',(x*.948,y,.127),.090,.034,lamp)
    for y in (-3.034,3.034):
        box('Porcelain end approach stripe',(0,y,.113),(5.28,.079,.059),ivory,.013)
    letters('04',-.61,-3.077,.129,.082,ivory)


def beacon():
    disc('Porcelain LED drum pedestal',(0,0,.065),.232,.13,ivory)
    disc('Anodized split guard collar',(0,0,.171),.205,.095,metal)
    disc('Rounded axle enclosure',(0,0,.227),.155,.058,deep)

    def head():
        disc('Cool ceramic rotor barrel',(0,0,.342),.149,.261,deep)
        for side in (-1,1):
            disc('Ceramic lens ferrule',(0,side*.108,.349),.146,.102,ivory,(pi/2,0,0))
            disc('Apricot glazed signal lens',(0,side*.168,.349),.103,.058,apricot,(pi/2,0,0))
            disc('Warm focused inner emitter',(0,side*.193,.349),.067,.016,lamp,(pi/2,0,0))
        disc('Rounded enamel crown',(0,0,.499),.171,.060,sage)
        disc('Sealed calibration point',(0,0,.537),.038,.017,ivory)

    return tram.component('FieldBeaconRotor',(0,0,.24),head)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm quartz ceramic','F1ECE1',.33,.08)
    stone = rgb('Stippled pale aggregate','BAC0AF',.75,.05)
    deep = rgb('Deep gray-green seal material','354C50',.51,.14)
    sage = rgb('LUMA jade enamel powder coat','83AEA1',.35,.17)
    glass = rgb('Blue-green window laminate','437480',.24,.36)
    shade = rgb('Textured inset apron finish','657D79',.69,.12)
    solar = rgb('Deep turquoise photovoltaic laminate','395962',.31,.39)
    mist = rgb('Cool sky reflection and PV metallization','719DA7',.34,.31)
    apricot = rgb('Glazed pale terracotta signage','E2A67B',.36,.10)
    metal = rgb('Champagne anodized hardware','C5B79C',.32,.55)
    lamp = rgb('Creamy LED lens','F3DEB1',.29,.15,1.2)
    yard.frame, yard.shell, yard.shade, yard.enamel = deep, ivory, shade, sage
    yard.metal, yard.lamp, yard.warning, yard.ivory, yard.glass = metal, lamp, apricot, ivory, glass
    site, site_root, _ = tram.assembly('field-outpost',outpost,(0,0,0))
    deck, deck_root, _ = tram.assembly('field-apron',apron,(1.1,-5.6,0))
    tower, tower_root, rotor = tram.assembly('field-beacon',beacon,(2.18,.94,3.068))
    for x in (-.27,2.47):
        for y in (-4.23,-6.97):
            tram.assembly(f'Charge dock {x} {y}',yard.charger,(x,y,.136))
    tram.assembly('Apron controller',yard.controller,(-1.72,-3.16,.136))
    with bpy.data.libraries.load(str(SOURCE/'survey-scout.blend'),link=False) as (_, imported):
        imported.collections = ['survey-scout']
    example = bpy.data.collections.new('Scout shown on the apron')
    bpy.context.scene.collection.children.link(example)
    docked = bpy.data.objects.new('Docked LUMA Scout',None)
    example.objects.link(docked)
    docked.location = (-.27,-6.97,.136+.273+.192)
    docked.instance_type, docked.instance_collection = 'COLLECTION', imported.collections[0]
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA field outpost',97,24
    tram.keys(rotor,'rotation_euler',[(1,(0,0,0)),(97,(0,0,4*pi))])
    curves = rotor.animation_data.action.layers[0].strips[0].channelbag(rotor.animation_data.action_slot).fcurves
    for curve in curves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'
    tram.studio()
    focus = Vector((.10,-2.56,.96))
    scene.camera.location = (9.5,-13.2,10.6)
    scene.camera.data.ortho_scale = 15.20
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[site.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location, view.region_3d.view_distance = focus, 13.1
        view.region_3d.view_rotation = (focus-scene.camera.location).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'field-outpost.blend'))
    if '--' in sys.argv and (arguments := sys.argv[sys.argv.index('--')+1:]):
        scene.render.filepath = arguments[0]
        bpy.ops.render.render(write_still=True)
    tram.publish(site,site_root)
    tram.publish(deck,deck_root)
    tram.publish(tower,tower_root,(rotor,))
