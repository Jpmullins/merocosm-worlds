"""Author the LUMA Link airborne relay and its lower-detail fleet model."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_scout_modeling', SOURCE / 'build-survey-scout.py')
scout = module_from_spec(spec)
spec.loader.exec_module(scout)
kit, aircraft = scout.kit, scout.aircraft
box, disc, letters = scout.box, scout.disc, scout.letters
brace, cowling, rim = scout.brace, scout.cowling, scout.rim
PIVOTS = ((-.682,-.463,.079),(.682,-.463,.079),(-.575,.472,.088),(.575,.472,.088))
FAN_SCALE = .93


def relay(detail):
    cowling('Porcelain composite high-endurance body', [
        (-.691,.089,.061,.046),(-.632,.115,.247,.109),(-.481,.142,.383,.137),
        (-.159,.144,.413,.150),(.248,.137,.347,.139),(.558,.095,.246,.106),(.671,.074,.084,.054),
    ], ivory, detail)
    cowling('Dark elastomer battery sled', [
        (-.530,.015,.091,.032),(-.393,-.001,.268,.068),(-.141,-.024,.354,.088),
        (.254,-.017,.306,.091),(.502,-.007,.172,.056),(.574,.026,.059,.023),
    ], deep, detail)
    cowling('Swept ceramic-sage maintenance panel', [
        (-.489,.220,.075,.023),(-.336,.257,.284,.058),(.106,.273,.306,.061),
        (.372,.224,.245,.046),(.518,.163,.146,.036),(.555,.130,.055,.025),
    ], sage, detail)
    # A shallow overmoulded radome keeps the roof compact and identifies the relay at a glance.
    disc('Twin isolation pads under the radome', (0,-.123,.344),.303,.052,deep)
    rim('Chamfered aluminum radome flange',(0,-.123,.379),.290,.229,.049,alloy,detail)
    radome = disc('Low lavender glazed radome',(0,-.123,.425),.274,.102,lavender)
    radome.scale.y = .93
    disc('Field-replaceable porcelain cap',(0,-.123,.478),.209,.021,ivory)
    if detail:
        for i in range(12):
            angle = i*pi/6
            x, y = .269*cos(angle), -.123+.269*sin(angle)
            disc('Captive flange bolt',(x,y,.406),.012,.014,alloy)
        for angle in (pi/6,5*pi/6,3*pi/2):
            glass = box('Thin jade uplink indicator',(.155*cos(angle),-.123+.155*sin(angle),.491),(.103,.021,.009),signal,.004)
            glass.rotation_euler.z = angle+pi/2
        disc('Top cap serial seal',(0,-.123,.491),.049,.014,sage)
    for side in (-1,1):
        x = side*.213
        box('Replaceable common charging skid',(side*.255,.048,-.146),(.098,.701,.092),deep,.029)
        box('Porcelain skid fork',(side*.255,.071,-.077),(.077,.152,.123),ivory,.022)
        box('Rear signal blade socket',(x,.386,.239),(.109,.109,.089),deep,.022)
        blade = box('Rounded rear diversity antenna',(x+side*.026,.454,.400),(.074,.037,.284),ivory,.017)
        blade.rotation_euler = (-.22, side*.26, side*.11)
        marker = box('Enamel antenna tip',(x+side*.058,.484,.530),(.072,.040,.050),lavender,.016)
        marker.rotation_euler = blade.rotation_euler
        if detail:
            for i in range(4):
                box('Inset avionics exhaust slot',(side*.213,.190+i*.046,.311),(.028,.015,.009),deep,.004)
            for y in (-.488,.335):
                disc('Recessed cowling service screws',(x,y,.229),.015,.019,alloy)
    for i,(x,y,z) in enumerate(PIVOTS):
        side = -1 if x < 0 else 1
        brace('Swept fork main spar',(side*.251,y*.58,.087),(x,y,z-.056),.146,.083,ivory)
        rim('Low guarded rotor duct',(x,y,z),.272,.213,.111,ivory,detail)
        rim('Glazed inlet side marker',(x,y,z+.058),.266,.217,.028,lavender if i<2 else sage,detail)
        rim('Elastomer impact collar',(x,y,z-.058),.265,.234,.033,deep,detail)
        disc('Anodized direct-drive hub',(x,y,z-.035),.071,.103,deep)
        if detail:
            for theta in (pi/6,5*pi/6,3*pi/2):
                brace('Curved intake stator',(x,y,z-.039),(x+.225*cos(theta),y+.225*sin(theta),z-.039),.036,.029,alloy)
            box('Shielded wingtip position light',(x+side*.263,y-.035,z+.005),(.044,.091,.047),signal if side>0 else amber,.012)
        else:
            disc('Far-field fan silhouette',(x,y,z+.019),.193,.019,deep)
    kit.profile('Recessed command receiver mask',kit.rounded_outline(.320,.121,.051,.052),-.649,.122,deep,.026)
    for x in (-.086,.086):
        disc('Iris of the navigation receiver',(x,-.692,.110),.040,.026,alloy,(pi/2,0,0))
        if detail:
            disc('Warm coated navigation lens',(x,-.711,.110),.027,.015,amber,(pi/2,0,0))
    if detail:
        box('Inset ceramic identity plate',(0,-.651,.206),(.256,.064,.052),ivory,.017)
        letters('LINK',0,-.690,.205,.041,deep)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Link airborne relay',49,24
    rgb = kit.material
    ivory = rgb('Warmed pearl composite','F2ECE1',.33,.11)
    sage = rgb('Glazed mineral green avionics','85AFA5',.34,.15)
    lavender = rgb('Mineral lavender relay radome','ABA8C8',.35,.16)
    deep = rgb('Deep marine elastomer','354B52',.52,.15)
    alloy = rgb('Champagne anodized hardware','C5B9A5',.30,.63)
    signal = rgb('White jade uplink lens','ADE9DC',.26,.22,1.13)
    amber = rgb('Apricot navigation glass','F8D5AA',.29,.22,1.05)
    aircraft.graphite, aircraft.alloy = deep, alloy
    body = scout.place_collection('survey-relay',lambda: relay(True))
    distant = scout.place_collection('survey-relay-overview',lambda: relay(False))
    distant.hide_viewport = distant.hide_render = True
    impeller = scout.place_collection('Relay impeller assembly',aircraft.impeller)
    scene.collection.children.unlink(impeller)
    for index, point in enumerate(PIVOTS):
        rotor = bpy.data.objects.new(f'Relay rotor {index+1}',None)
        body.objects.link(rotor)
        rotor.location, rotor.scale = point,(FAN_SCALE,)*3
        rotor.instance_type, rotor.instance_collection = 'COLLECTION',impeller
        for frame in range(1,50,3):
            rotor.rotation_euler.z = (1 if index in (0,3) else -1)*2*pi*(frame-1)/12
            rotor.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
    scout.studio()
    scene.camera.data.ortho_scale = 2.47
    scene.camera.rotation_euler = (Vector((0,-.02,.12))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[body.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_distance = 3.8
        view.region_3d.view_rotation = Vector((-2.8,4.75,-3.39)).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-relay.blend'))
    if '--' in sys.argv and (arguments := sys.argv[sys.argv.index('--')+1:]):
        scene.render.filepath = arguments[0]
        bpy.ops.render.render(write_still=True)
    scout.publish(body,True,PIVOTS)
    scout.publish(distant,False)
