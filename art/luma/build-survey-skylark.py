"""Build the LUMA Skylark canopy survey aircraft, sensor gimbal, and fleet exports."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_scout_modeling', SOURCE / 'build-survey-scout.py')
scout = module_from_spec(spec)
spec.loader.exec_module(scout)
kit, aircraft = scout.kit, scout.aircraft
box, disc, letters = scout.box, scout.disc, scout.letters
cowling, brace, slab = scout.cowling, scout.brace, scout.slab
PIVOTS = ((-.632,.043,.109),(.632,.043,.109))
OPTICS = (0,-.440,-.040)
FAN_SCALE = 1.06


def shell_ring(name, at, profile, side, material, detail):
    """Circular inner duct blended to an asymmetric, leaf-shaped outer shell."""
    x,y,z = at
    steps = 56 if detail else 16
    vertices = []
    for radius, height, flare in profile:
        for index in range(steps):
            angle = index * 2*pi/steps
            outward = max(0, side*cos(angle))
            sweep = max(0, sin(angle))
            r = radius + flare*(.39 + .61*outward**2)*(.47 + .53*sweep)
            vertices.append((x+r*cos(angle), y+(r+flare*.22)*sin(angle), z+height+flare*sweep*.18))
    faces = [(row*steps+i, row*steps+(i+1)%steps,
              ((row+1)%len(profile))*steps+(i+1)%steps, ((row+1)%len(profile))*steps+i)
             for row in range(len(profile)) for i in range(steps)]
    shell = kit.mesh(name, vertices, faces, material)
    for face in shell.data.polygons:
        face.use_smooth = detail


def mount_to_shell(obj, heading=0):
    bpy.context.view_layer.update()
    obj.hide_set(True)
    bpy.context.view_layer.update()
    ray = Vector((obj.location.x,obj.location.y,1))
    hit, point, normal, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), ray, Vector((0,0,-1)))
    if not hit:
        raise ValueError(f'Cannot seat {obj.name} on the instrument hood')
    obj.location = point
    obj.rotation_euler = (normal.to_track_quat('Z','Y') @ Quaternion((0,0,1),heading)).to_euler()
    obj.hide_set(False)


def airframe(detail):
    cowling('Broad pearl ceramic shell with tapered tail', [
        (-.723,.097,.048,.045),(-.642,.116,.203,.106),(-.468,.151,.322,.126),
        (-.174,.176,.355,.150),(.113,.176,.303,.151),(.371,.148,.212,.101),
        (.533,.153,.116,.063),(.629,.178,.045,.028),
    ], ceramic, detail)
    cowling('Lavender instrument hood', [
        (-.369,.253,.058,.031),(-.293,.286,.144,.050),(-.104,.311,.207,.051),
        (.126,.305,.191,.039),(.324,.245,.133,.046),(.466,.204,.068,.022),
    ], formation, detail)
    cowling('Recessed graphite harness cover', [
        (-.411,.016,.087,.029),(-.269,-.017,.193,.061),(.047,-.026,.211,.063),
        (.260,.007,.154,.055),(.458,.059,.082,.026),
    ], rubber, detail)

    for x,y,z in PIVOTS:
        side = 1 if x > 0 else -1
        brace('Curved leading ceramic root', (side*.241,-.318,.078),(x,-.110,.066),.196,.116,ceramic)
        brace('Trailing flexure with dust lip', (side*.160,.379,.112),(x,.186,.053),.164,.106,lilac)
        shell_ring('Leaf-shaped lift pod, glazed exterior', (x,y,z), [
            (.246,-.059,0),(.246,.050,0),(.253,.092,.006),(.275,.105,.046),
            (.309,.084,.131),(.336,.031,.150),(.330,-.037,.148),(.310,-.074,.108),
            (.279,-.088,.033),(.255,-.078,0),
        ], side, ceramic, detail)
        shell_ring('Apricot inset edge on the rounded lift inlet', (x,y,z), [
            (.254,.088,.008),(.259,.103,.019),(.275,.109,.046),(.296,.101,.094),
            (.302,.089,.101),(.270,.086,.036),
        ], side, coral, detail)
        shell_ring('Glazed crew collar around the lift inlet',(x,y,z),[
            (.291,.103,.093),(.296,.112,.100),(.319,.098,.129),(.326,.079,.142),
            (.313,.082,.123),(.290,.095,.091),
        ],side,formation,detail)
        shell_ring('Graphite inner liner below the pale lip', (x,y,z), [
            (.244,-.048,0),(.244,.050,0),(.247,.057,0),(.251,.050,0),(.251,-.048,0),
        ], side, rubber, detail)
        disc('Satin central drive cap', (x,y,z-.039), .074,.091, alloy)
        if detail:
            for angle in (.17,2.24,4.39):
                brace('Curved stator below the lift fan', (x+.062*cos(angle),y+.062*sin(angle),z-.047),
                      (x+.24*cos(angle+.15),y+.24*sin(angle+.15),z-.049), .026,.023,rubber)
            for offset in (-.073,.073):
                disc('Captive lift pod fastener', (x+side*.328,y+offset,z+.072), .017,.010, alloy)
            slab('Diffuse recessed wingtip light',x+side*.416,y+.104,z+.018,.058,.135,.054,.024,tint)
            slab('Outer wingtip bumper',x+side*.404,y+.245,z-.028,.097,.197,.067,.043,lilac)
        else:
            disc('Closed distance fan face', (x,y,z+.023), .227,.016, rubber)

    for side in (-1,1):
        x = side*.236
        slab('Curved elastomer field runner',x,.046,-.148,.103,.664,.076,.047,rubber)
        brace('Raked landing fork', (x,-.224,-.137),(side*.285,-.161,.001),.075,.062,ceramic)
        brace('Raked aft landing fork', (x,.284,-.138),(side*.232,.231,.003),.072,.060,ceramic)
        disc('Flush gimbal fork hinge', (side*.208,-.438,-.039), .042,.060,alloy,(0,pi/2,0))
        brace('Gimbal bridge forged into the front shell', (side*.236,-.435,-.040),
              (side*.279,-.347,.086),.087,.077,ceramic)
    slab('Slim rear tail plane',0,.496,.166,.49,.237,.052,.088,lilac)
    slab('Curved rear witness light',0,.599,.176,.268,.065,.031,.028,tint)
    if detail:
        kit.profile('Recessed ceramic insignia panel',kit.rounded_outline(.304,.067,.028,.182),-.659,.109,ceramic,.011)
        letters('SKYLARK',0,-.721,.182,.042,rubber)
        letters('CANOPY  /  06',0,-.572,.254,.033,rubber)
        for side in (-1,1):
            for i in range(4):
                slot = box('Flush shadow lip at an instrument cooling slot',
                           (side*.139,.050 + i*.037,.40),(.076,.015,.016),rubber,.006)
                mount_to_shell(slot,side*.16)
            for y in (.050,.225):
                catch = disc('Dorsal tool-less quarter-turn catch',(side*.077,y,.4),.017,.012,alloy)
                mount_to_shell(catch)


def optics(detail):
    slab('Pearl removable optical cartridge',0,0,-.003,.391,.247,.172,.076,ceramic)
    slab('Lavender gimbal barrel',0,.007,.060,.363,.227,.075,.071,lilac)
    kit.profile('Recessed soft optical gasket',kit.rounded_outline(.313,.097,.041,-.010),-.112,.046,rubber,.017)
    for x,radius in ((-.08,.056),(.082,.044)):
        disc('Satin anodized lens collar',(x,-.125,-.015),radius+.016,.036,alloy,(pi/2,0,0))
        disc('Canopy multispectral sensor lens',(x,-.150,-.015),radius,.019,glass,(pi/2,0,0))
        if detail:
            disc('Accent within the lens glass',(x-.012,-.161,.001),radius*.43,.009,tint,(pi/2,0,0))
        disc('Recessed downward optic',(x,.025,-.079),radius,.021,glass)


def overview_model():
    airframe(False)
    before = set(bpy.context.collection.objects)
    optics(False)
    for part in set(bpy.context.collection.objects)-before:
        part.location += Vector(OPTICS)


def animate(root, axis, frames, name):
    for frame, value in frames:
        root.rotation_euler[axis] = value
        root.keyframe_insert(data_path='rotation_euler',index=axis,frame=frame)
    root.animation_data.action.name = name


def publish_aircraft():
    scene = bpy.context.scene
    body = bpy.data.collections['survey-skylark']
    distance = bpy.data.collections['survey-skylark-overview']
    sensor = body.objects['Canopy gimbal']
    payload = sensor.instance_collection
    pivots = [body.objects[f'Skylark rotor {index}'].location for index in (1,2)]
    scout.publish(body,True,pivots,{'lumaSurveyOpticsPivot': sensor.location})
    scout.publish(distance,False,triangle_ratio=.18)
    if payload.name not in scene.collection.children:
        scene.collection.children.link(payload)
    scout.publish(payload,False)


def render_preview(path=None):
    scene = bpy.context.scene
    if path:
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
    scene.render.resolution_x, scene.render.resolution_y = 360,248
    scene.render.image_settings.file_format = 'WEBP'
    scene.render.image_settings.quality = 92
    scene.render.filepath = str(SOURCE.parents[1]/'public/luma-thumbnails/survey-skylark.webp')
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args[:1] == ['--export-existing']:
        bpy.context.scene.frame_set(1)
        render_preview(args[1] if len(args)>1 else None)
        publish_aircraft()
        sys.exit(0)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Skylark canopy aircraft', 97, 24
    rgb = kit.material
    ceramic = rgb('Warm pearl aircraft ceramic', 'F1E9DD', .30,.17)
    lilac = rgb('Wisteria satin equipment enamel', '9D9EC3', .31,.22)
    formation = rgb('LUMA formation enamel','9D9EC3',.31,.22)
    coral = rgb('Soft terracotta inlet enamel','D89A82',.31,.22)
    alloy = rgb('Brushed champagne tool hardware','CFB195',.33,.62)
    rubber = rgb('Dark plum-blue instrument elastomer','343D4F',.66,.10)
    glass = rgb('Twilight photometric glass','487D80',.16,.37)
    tint = rgb('Mineral blue-green position light','B9E7D7',.28,.09,.85)
    aircraft.graphite, aircraft.alloy = rubber, alloy
    body = scout.place_collection('survey-skylark',lambda: airframe(True))
    distance = scout.place_collection('survey-skylark-overview',overview_model)
    payload = scout.place_collection('survey-skylark-optics',lambda: optics(True))
    fan = scout.place_collection('Skylark common impeller',aircraft.impeller)
    for collection in (fan,payload):
        scene.collection.children.unlink(collection)
    distance.hide_render = distance.hide_viewport = True
    for index,pivot in enumerate(PIVOTS):
        rotor = bpy.data.objects.new(f'Skylark rotor {index+1}',None)
        body.objects.link(rotor)
        rotor.location, rotor.scale = pivot, (FAN_SCALE,)*3
        rotor.instance_type, rotor.instance_collection = 'COLLECTION',fan
        direction = 1 if index == 0 else -1
        animate(rotor,2,[(frame,direction*2*pi*(frame-1)/12) for frame in range(1,98,2)],f'Lift fan {index+1}')
        channel = rotor.animation_data.action.layers[0].strips[0].channelbag(rotor.animation_data.action_slot)
        for curve in channel.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = 'LINEAR'
    sensor = bpy.data.objects.new('Canopy gimbal',None)
    body.objects.link(sensor)
    sensor.location = OPTICS
    sensor.instance_type, sensor.instance_collection = 'COLLECTION',payload
    animate(sensor,1,[(1,0),(25,.55),(49,0),(73,-.55),(97,0)],'Canopy sweep')
    scout.studio()
    scene.camera.location = (2.22,-4.89,2.08)
    focus = Vector((0,-.028,.069))
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 2.62
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.77
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[body.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_distance = 3.4
        view.region_3d.view_rotation = (focus-scene.camera.location).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-skylark.blend'),compress=True)
    render_preview(args[0] if args else None)
    publish_aircraft()
