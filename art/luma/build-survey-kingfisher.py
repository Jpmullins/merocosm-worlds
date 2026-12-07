"""Build the LUMA Kingfisher shoreline mapping aircraft and its fleet meshes."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_scout_modeling', SOURCE/'build-survey-scout.py')
scout = module_from_spec(spec)
spec.loader.exec_module(scout)
kit, aircraft = scout.kit, scout.aircraft
box, disc, letters = scout.box, scout.disc, scout.letters
brace, cowling, rim = scout.brace, scout.cowling, scout.rim
slab = scout.slab
PIVOTS = ((-.707,-.404,.141),(.707,-.404,.141),(-.657,.506,.141),(.657,.506,.141))
FAN_SCALE = 1.04


def kingfisher(detail):
    cowling('Long glazed fuselage with a swept tail', [
        (-.829,.073,.051,.049),(-.737,.097,.201,.096),(-.503,.121,.263,.123),
        (-.177,.133,.284,.141),(.188,.162,.252,.125),(.518,.196,.172,.094),
        (.708,.202,.083,.057),(.846,.186,.021,.021),
    ], ivory, detail)
    cowling('Glazed kingfisher dorsal back', [
        (-.641,.182,.056,.027),(-.478,.218,.168,.063),(-.180,.244,.203,.080),
        (.167,.269,.173,.060),(.493,.258,.108,.044),(.692,.225,.044,.022)
    ], ocean, detail)
    cowling('Inset wide underside instrumentation bay', [
        (-.675,.024,.079,.041),(-.534,-.016,.171,.058),(-.279,-.024,.202,.073),
        (.113,-.014,.185,.057),(.442,.068,.073,.031)
    ], marine, detail)
    for side in (-1,1):
        x = side*.652
        # The fork joins both shrouds through a continuous curved float sponson.
        slab('Sweep of the marine sponson spine',x,.083,.044,.287,1.729,.146,.139,ivory)
        slab('Long blue spray guard inside each duct',x,.094,-.024,.270,1.53,.122,.132,ocean)
        slab('Replaceable marine landing runners',x,.104,-.156,.136,1.305,.072,.065,marine)
        for y in (-.415,.53):
            brace('Isolated runner post',(x,y,-.143),(x,y,-.035),.102,.096,alloy)
        brace('Swept forward aerofoil strut',(side*.168,-.329,.094),(x,-.011,.057),.184,.081,ivory)
        brace('Swept rear aerofoil strut',(side*.151,.447,.163),(x,.250,.048),.124,.064,ivory)
        cap = box('Apricot marine sponson nose', (x,-.682,.045),(.18,.147,.112),ochre,.043)
        cap.rotation_euler.z = side*.07
        if detail:
            for y in (-.192,.091,.368):
                disc('Satin fasteners at the sponson access seam',(x+side*.093,y,.114),.017,.018,alloy)
            box('Long recessed non-slip sponson tread',(x+.043*side,.059,.122),(.061,.307,.014),rubber,.007)
            for y in (.013,.076,.139):
                box('Sealed warm indicator pixel',(x-.075*side,y,.126),(.033,.038,.013),aqua,.006)
            slab('Copper separation around the righting rail',x,.088,-.083,.206,.964,.018,.094,alloy)
    for index,(x,y,z) in enumerate(PIVOTS):
        side = -1 if x < 0 else 1
        rim('Rounded porcelain saltwater fan shroud',(x,y,z),.278,.232,.120,ivory,detail)
        rim('Jade ceramic inlet cap',(x,y,z+.062),.274,.233,.026,ocean if index>1 else ochre,detail)
        rim('Dark demountable lower edge',(x,y,z-.069),.276,.246,.029,marine,detail)
        disc('Shielded rotor hub',(x,y,z-.035),.071,.098,marine)
        if detail:
            for angle in (pi/4,pi*.9,pi*1.58):
                brace('Satin curved fan stator',(x,y,z-.051),(x+.226*cos(angle),y+.226*sin(angle),z-.045),.030,.032,alloy)
            slab('Inlet wingtip position lens',x+side*.265,y-.022,z+.011,.052,.077,.038,.019,aqua if side>0 else amber)
        else:
            disc('Distant four-fan silhouette',(x,y,z+.013),.217,.016,marine)
    kit.profile('Recessed wide polarizing visor',kit.rounded_outline(.325,.117,.056,.073),-.778,.125,marine,.027)
    for x in (-.092,.092):
        disc('Gold anodized front camera iris',(x,-.831,.076),.048,.041,alloy,(pi/2,0,0))
        disc('Dark hydrology stereo lens',(x,-.857,.076),.032,.020,optics,(pi/2,0,0))
    # A visible hydro-optical sensor hangs between the skids and points down.
    slab('Vibration-isolated front sensor beam',0,-.465,-.087,.317,.194,.093,.057,ochre)
    for x in (-.078,.078):
        disc('Lower hyperspectral lens flange',(x,-.449,-.131),.062,.031,alloy)
        disc('Recessed downward water-reading optic',(x,-.451,-.152),.043,.021,optics)
    if detail:
        slab('Flush ceramic aircraft identity panel',0,-.733,.174,.298,.096,.051,.035,ivory)
        letters('K 04',0,-.786,.170,.047,marine)
        for x in (-.106,.106):
            for y in (.058,.104,.150,.196):
                slit = box('Watertight airflow louver',(x,y,.317),(.092,.011,.012),marine,.004)
                slit.rotation_euler.z = .18 if x>0 else -.18
        for x in (-.116,.116):
            disc('Flush hatch release screw',(x,-.206,.314),.018,.012,alloy)
        box('Raised tail receiver under curved fairing',(0,.628,.28),(.10,.213,.055),aqua,.021)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Kingfisher shoreline aircraft',49,24
    rgb = kit.material
    ivory = rgb('Shell white marine ceramic composite','EAE9DE',.31,.12)
    ocean = rgb('Kingfisher blue glazed enamel','407E89',.27,.28)
    marine = rgb('Deep cold marine elastomer','293F47',.59,.12)
    rubber = rgb('Soft wet grip elastomer','556C69',.82)
    ochre = rgb('Apricot warning enamel','DE9A64',.37,.15)
    alloy = rgb('Satin champagne titanium hardware','D1B797',.37,.61)
    optics = rgb('Deep polarized teal glass','426E75',.18,.41)
    aqua = rgb('Diffuse blue-green position optic','A4E2D9',.29,.13,1.12)
    amber = rgb('Warm white position optic','FAE0B4',.29,.13,1.08)
    aircraft.graphite, aircraft.alloy = marine, alloy
    body = scout.place_collection('survey-kingfisher',lambda: kingfisher(True))
    distant = scout.place_collection('survey-kingfisher-overview',lambda: kingfisher(False))
    distant.hide_viewport = distant.hide_render = True
    impeller = scout.place_collection('Kingfisher common impeller',aircraft.impeller)
    scene.collection.children.unlink(impeller)
    for index, point in enumerate(PIVOTS):
        rotor = bpy.data.objects.new(f'Kingfisher rotor {index+1}',None)
        body.objects.link(rotor)
        rotor.location,rotor.scale = point,(FAN_SCALE,)*3
        rotor.instance_type,rotor.instance_collection = 'COLLECTION',impeller
        for frame in range(1,50,2):
            rotor.rotation_euler.z = (1 if index in (0,3) else -1)*2*pi*(frame-1)/12
            rotor.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        rotor.animation_data.action.name = f'Kingfisher fan {index+1} rotation'
    scout.studio()
    focus = Vector((0,.015,.086))
    scene.camera.location = (2.9,-4.0,3.06)
    scene.camera.data.ortho_scale = 2.55
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[body.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_distance = 3.6
        view.region_3d.view_rotation = (focus-scene.camera.location).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-kingfisher.blend'),compress=True)
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args:
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
    if args:
        scene.render.resolution_x,scene.render.resolution_y = 360,248
        scene.render.image_settings.file_format = 'WEBP'
        scene.render.image_settings.quality = 91
        scene.render.filepath = str(SOURCE.parents[1]/'public/luma-thumbnails/survey-kingfisher.webp')
        bpy.ops.render.render(write_still=True)
    scout.publish(body,True,PIVOTS)
    scout.publish(distant,False)
