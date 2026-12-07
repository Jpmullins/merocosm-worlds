"""Build the twin-duct LUMA Scout, its distance model and editable rotor demonstration."""

from importlib.util import module_from_spec, spec_from_file_location
from json import dumps, loads
from math import pi
from pathlib import Path
from struct import pack, unpack_from
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_aircraft_modeling', SOURCE / 'build-survey-drone.py')
aircraft = module_from_spec(spec)
spec.loader.exec_module(aircraft)
kit = aircraft.kit
box, disc, letters, slab = aircraft.box, aircraft.disc, aircraft.letters, aircraft.campus.slab
cowling, rim, brace = aircraft.cowling, aircraft.rim, aircraft.brace
PIVOTS = ((-.514,.056,.071),(.514,.056,.071))


def scout(detail):
    cowling('Pearl alloy survey capsule', [
        (-.636,.082,.058,.057),(-.592,.107,.198,.119),(-.407,.134,.257,.150),
        (-.167,.141,.271,.155),(.213,.126,.236,.126),(.490,.100,.171,.090),(.571,.084,.053,.044),
    ], ivory, detail)
    cowling('Recessed impact shell', [
        (-.566,.007,.066,.023),(-.426,-.029,.205,.069),(-.207,-.039,.254,.080),
        (.173,-.030,.222,.076),(.396,-.008,.159,.047),(.474,.014,.057,.026),
    ], charcoal, detail)
    cowling('Amber top-mounted data cassette', [
        (-.269,.255,.091,.025),(-.191,.279,.143,.052),(-.039,.291,.166,.058),
        (.155,.251,.145,.046),(.283,.201,.072,.024),
    ], apricot, detail)
    kit.profile('Rounded smoked sensor fascia', kit.rounded_outline(.315,.163,.067,.078), -.590,.116,charcoal,.025)
    for offset, radius in [(-.077,.051),(.068,.061)]:
        disc('Recessed anodized sensor ferrule',(offset,-.650,.077),radius,.035,metal,(pi/2,0,0))
        if detail:
            disc('Blue-green survey camera coating',(offset,-.671,.077),radius*.77,.018,lens,(pi/2,0,0))
    for x,y,z in PIVOTS:
        side = -1 if x < 0 else 1
        brace('Rear swept flex mount',(side*.177,.314,.039),(x,.190,.063),.121,.085,ivory)
        brace('Twin duct front support',(side*.169,-.218,.056),(x,-.062,.048),.118,.086,ivory)
        rim('Enclosed two-rotor safety shroud',(x,y,z),.244,.187,.113,ivory,detail)
        rim('Apricot rotor inlet edge',(x,y,z+.063),.237,.190,.028,apricot,detail)
        rim('Graphite lower guard collar',(x,y,z-.057),.241,.207,.029,charcoal,detail)
        disc('Anodized brushless rotor hub',(x,y,z-.024),.057,.117,charcoal)
        if detail:
            for direction in (-1,1):
                brace('Variable-gap fan stator',(x,y,z-.039),(x+direction*.139,y+direction*.091,z-.039),.028,.029,metal)
            box('Side navigation light',(x+side*.209,y+.067,z+.006),(.044,.074,.044),lens if side>0 else warm,.016)
        else:
            disc('Distant closed rotor',(x,y,z+.009),.173,.023,charcoal)
    for x in (-.222,.222):
        box('Rounded common charging skid',(x,.010,-.149),(.084,.538,.086),charcoal,.028)
        box('Porcelain landing strut',(x,.038,-.091),(.075,.062,.105),ivory,.017)
    if detail:
        box('Porcelain sensor nameplate',(0,-.629,.181),(.282,.052,.064),ivory,.019)
        letters('SCOUT',0,-.658,.182,.039,charcoal)
        for i in range(4):
            box('Apricot cassette ventilation slot',((i-1.5)*.049,.017,.346),(.015,.091,.012),charcoal,.005)
        for x in (-.144,.144):
            for y in (.226,.268):
                disc('Captive hex service fastener',(x,y,.202),.019,.021,metal)
        box('Rear optics service catch',(0,.413,.154),(.137,.09,.054),apricot,.019)
        disc('Terrain-ranging underside recess',(0,.350,-.060),.087,.059,charcoal)
        disc('Downward survey camera',(0,.350,-.093),.058,.018,lens)


def place_collection(name, build):
    scene = bpy.context.scene
    group = bpy.data.collections.new(name)
    scene.collection.children.link(group)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    build()
    return group


def publish(group, detailed, pivots=PIVOTS, markers=None, triangle_ratio=None):
    group.hide_viewport = False
    bpy.ops.object.select_all(action='DESELECT')
    objects = [obj for obj in group.objects if obj.type in ('MESH','CURVE','FONT')]
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.join()
    bpy.context.object.name = group.name
    bpy.ops.object.material_slot_remove_unused()
    if triangle_ratio is not None:
        reduction = bpy.context.object.modifiers.new('Distance mesh reduction', 'DECIMATE')
        reduction.ratio = triangle_ratio
    out = kit.LIBRARY / (group.name + '.glb')
    bpy.ops.export_scene.gltf(filepath=str(out),use_selection=True,export_apply=True,export_animations=False)
    if detailed:
        data = out.read_bytes()
        size = unpack_from('<I',data,12)[0]
        document = loads(data[20:20+size])
        extras = document['scenes'][0].setdefault('extras',{})
        extras['lumaRotorPivots'] = [(x,z,-y) for x,y,z in pivots]
        extras.update({name: (x,z,-y) for name,(x,y,z) in (markers or {}).items()})
        chunk = dumps(document,separators=(',',':')).encode()
        chunk += b' ' * (-len(chunk)%4)
        payload = data[20+size:]
        out.write_bytes(pack('<4sIIII',b'glTF',2,20+len(chunk)+len(payload),len(chunk),0x4E4F534A)+chunk+payload)


def studio():
    scene = bpy.context.scene
    stage = place_collection('Daylight product studio',lambda: None)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 960
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Overcast campus light')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.64,.75,.82,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .62
    bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.205))
    bpy.context.object.data.materials.append(kit.material('Glacier-green photographic sweep','A2BBBA',.81))
    focus = Vector((0,-.05,.063))
    for location, energy, size, color in [
        ((-2.1,-3.1,4.5),590,3.3,(1,.90,.74)),
        ((2.8,2.2,3.6),480,2.4,(.73,.86,1)),
        ((2.6,-1.9,1.8),150,2.7,(.87,1,.95)),
    ]:
        bpy.ops.object.light_add(type='AREA',location=location)
        light = bpy.context.object
        light.data.energy, light.data.size, light.data.color = energy,size,color
        light.rotation_euler = (focus-light.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(2.8,-4.8,3.45))
    scene.camera = bpy.context.object
    scene.camera.data.type, scene.camera.data.ortho_scale = 'ORTHO',2.03
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    stage.hide_viewport = True


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'LUMA Scout'
    scene.frame_end, scene.render.fps = 49, 24
    rgb = kit.material
    ivory = rgb('Warm glazed aircraft composite','F2ECE0',.31,.09)
    apricot = rgb('Glazed honey survey finish','E3AE77',.35,.11)
    charcoal = rgb('Marine elastomer shrouds','30494E',.54,.16)
    metal = rgb('Satin champagne aluminum','D0BD9F',.31,.60)
    lens = rgb('Glacial blue rangefinder lenses','9CE6E0',.23,.28,1.05)
    warm = rgb('Protected amber optic','FFE2AA',.33,.12,1.10)
    aircraft.graphite = charcoal
    aircraft.alloy = metal
    body = place_collection('survey-scout',lambda:scout(True))
    overview = place_collection('survey-scout-overview',lambda:scout(False))
    overview.hide_viewport = overview.hide_render = True
    impeller = place_collection('Standard survey impeller',aircraft.impeller)
    scene.collection.children.unlink(impeller)
    for index, pivot in enumerate(PIVOTS):
        rotor = bpy.data.objects.new('Scout rotor ' + str(index+1),None)
        body.objects.link(rotor)
        rotor.location = pivot
        rotor.scale = (.83,.83,.83)
        rotor.instance_type,rotor.instance_collection = 'COLLECTION',impeller
        for frame in range(1,50,3):
            rotor.rotation_euler.z = (1 if index == 0 else -1)*2*pi*(frame-1)/12
            rotor.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
    studio()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[body.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_distance = 3.3
        view.region_3d.view_rotation = Vector((-2.8,4.75,-3.39)).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'survey-scout.blend'))
    if '--' in sys.argv and (arguments := sys.argv[sys.argv.index('--')+1:]):
        scene.render.filepath = arguments[0]
        bpy.ops.render.render(write_still=True)
    publish(body, True)
    publish(overview, False)
