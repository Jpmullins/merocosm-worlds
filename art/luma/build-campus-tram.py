"""Author the LUMA campus tram, covered platform and repeatable track module."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_equipment_modeling', SOURCE / 'build-specialty-rooms.py')
equipment = module_from_spec(spec)
spec.loader.exec_module(equipment)
kit = equipment.kit
box, disc, slab, letters = equipment.box, equipment.disc, equipment.slab, equipment.letters
anchor, attach, component, keys = equipment.anchor, equipment.attach, equipment.component, equipment.keys


def tram():
    slab('Fireclay underbody fairing',0,0,.295,1.58,5.75,.169,.168,deep)
    slab('Trimmed lower sill',0,0,.382,1.76,5.79,.122,.218,ceramic)
    slab('Resilient cabin aisle floor',0,0,.452,1.56,4.76,.061,.105,sage)
    for side in (-1,1):
        for end in (-1,1):
            y = end * 1.72
            rounded = [
                (y-.915,.47),(y+.915,.47),(y+.915,1.84),(y+.85,1.97),
                (y-.85,1.97),(y-.915,1.84)
            ]
            kit.extrusion('Moulded side body shell',rounded,.134,ceramic,lambda u,z,d:(side*.791+d,u,z),.051)
            slab('Side sill apricot reveal',side*.847,y,.661,.088,1.67,.129,.042,apricot)
            box('Insulated glazing surround',(side*.87,y,1.421),(.072,1.56,.759),deep,.026)
            box('Two-tone cabin glazing',(side*.908,y,1.438),(.034,1.452,.657),glass,.014)
            box('Longitudinal glazing reflection strip',(side*.931,y,1.624),(.012,1.257,.047),tint,.005)
            box('Glazed mullion',(side*.935,y,1.434),(.018,.072,.631),deep,.008)
            box('Low padded passenger bench support',(side*.48,y,.681),(.352,1.38,.339),sage,.071)
            box('Moulded passenger seat',(side*.47,y,.856),(.424,1.36,.103),ceramic,.04)
            box('Padded bench back',(side*.664,y,1.075),(.105,1.40,.408),sage,.043)
            disc('Stainless doorway post',(side*.684,end*.896,1.182),.034,1.39,metal)
        box('Satin boarding threshold',(side*.813,0,.414),(.202,1.60,.038),metal,.014)
        for y in (-.55,-.29,0,.29,.55):
            box('Inlaid step traction marker',(side*.901,y,.438),(.031,.125,.011),apricot,.002)
        box('Roof-side destination ribbon',(side*.863,0,1.913),(.072,1.77,.177),deep,.028)
        box('Mint destination lamps',(side*.905,-.62,1.913),(.019,.271,.052),light,.008)
        for y in (-.32,.00,.32,.62):
            box('Light-guide pixel', (side*.903,y,1.913),(.022,.153,.048),light,.008)

    # Separate curved end caps keep the cabin open behind the actual sliding leaves.
    for end in (-1,1):
        face = [(0,.41),(-.72,.43),(-.87,.63),(-.87,1.74),(-.73,1.995),
                (-.58,2.128),(.58,2.128),(.73,1.995),(.87,1.74),(.87,.63),(.72,.43)]
        kit.profile('Rounded directional end casting',face,end*2.702,.494,ceramic,.092)
        shield = kit.rounded_outline(1.28,.72,.178,1.465)
        kit.profile('Curved dark front-glazing inset',shield,end*2.934,.115,deep,.046)
        kit.profile('Smoked pearl windscreen',kit.rounded_outline(1.155,.631,.145,1.473),end*2.997,.031,glass,.013)
        box('Glazed roof demister highlight',(0,end*3.014,1.661),(1.01,.014,.075),tint,.006)
        slab('Low end bumper',0,end*2.877,.458,1.366,.344,.132,.095,deep)
        for x in (-.563,.563):
            box('Rounded headlight surround',(x,end*2.969,.779),(.226,.111,.164),sage,.047)
            box('Diffused warm running light',(x,end*3.026,.781),(.152,.025,.099),light,.025)
            box('Apricot reversing lamp',(x*.745,end*2.995,.614),(.146,.062,.049),apricot,.018)
        box('Inset enamel fleet marker',(0,end*2.959,.825),(.552,.072,.127),sage,.035)
        if end < 0:
            letters('LUMA 01',0,-3.004,.834,.079,deep)
        for x in (-.47,.47):
            box('End impact buffer',(x,end*2.976,.464),(.168,.113,.083),slate,.021)
    slab('Broad curved roof skin',0,0,2.036,1.81,5.60,.289,.294,ceramic)
    slab('Soft sea-glass roof equipment surround',0,.081,2.195,1.565,4.79,.115,.227,sage)
    for y in (-1.41,0,1.41):
        slab('Rear-vent equipment tray',0,y,2.261,1.253,1.026,.076,.090,deep)
        for x in (-.42,-.21,0,.21,.42):
            box('Flush photovoltaic inlay',(x,y,2.302),(.174,.899,.023),solar,.009)
        box('Machined cross brace under the inlay',(0,y+.432,2.317),(1.14,.033,.017),metal,.004)
    box('Cabin ceiling light',(0,0,1.907),(.239,4.26,.031),light,.012)
    wheels, doors = [], []
    for s, side in [('Left',-1),('Right',1)]:
        for e,end in [('Front',-1),('Rear',1)]:
            x,y = side*.54,end*1.799
            wheel = component('Wheel'+s+e,(x,y,.270),lambda x=x,y=y: wheelset(x,y))
            wheels.append(wheel)
            x,y = side*.886,end*.404
            door = component('Door'+s+e,(x,y,1.06),lambda x=x,y=y,side=side: door_leaf(x,y,side))
            doors.append((door,side,end))
    return wheels, doors


def wheelset(x,y):
    axis = (0,pi/2,0)
    disc('Rail wheel satin tread',(x,y,.270),.169,.093,deep,axis)
    face = x + (.045 if x > 0 else -.045)
    disc('Wheel web',(face,y,.270),.129,.031,metal,axis)
    disc('Recess at the spin axle',(face+(.022 if x > 0 else -.022),y,.270),.054,.028,slate,axis)


def door_leaf(x,y,side):
    box('Chamfered porcelain leaf',(x,y,1.102),(.079,.791,1.374),ceramic,.032)
    box('Cut-in window seal',(x+side*.047,y,1.357),(.035,.647,.629),deep,.014)
    box('Insulated panel glazing',(x+side*.068,y,1.368),(.027,.570,.529),glass,.012)
    box('Laminated glass highlight',(x+side*.085,y,1.493),(.015,.542,.043),tint,.006)
    box('Warm door foot panel',(x+side*.046,y,.660),(.029,.679,.164),apricot,.011)
    box('Door request switch recess',(x+side*.086,y-.113,1.020),(.018,.160,.117),sage,.008)
    box('Luminous request switch',(x+side*.096,y-.112,1.022),(.018,.078,.060),light,.008)


def station():
    slab('Cast limestone platform foundation',0,0,.105,3.24,7.76,.210,.255,stone)
    slab('Modular dry-fit walking deck',0,0,.261,3.24,7.73,.112,.254,ceramic)
    for y in range(-3,4):
        box('Walk surface movement joint',(-.021,y,.318),(3.08,.017,.008),slate,.002)
    slab('Track side glazed tactile strip',1.429,0,.323,.229,7.38,.030,.081,apricot)
    for i in range(35):
        for x in (1.390,1.462):
            disc('Rounded tactile marker',(x,(i-17)*.202,.342),.027,.019,cream)
    for y in (-3.37,3.37):
        slab('Platform end access step',-.452,y,.153,2.19,.457,.183,.132,sage)
    for y in (-2.50,2.50):
        profile = [(-1.42,.309),(-.995,.309),(-.999,1.79),(-.853,2.38),(-.508,2.61),
                   (.754,2.653),(.726,2.851),(-.701,2.846),(-1.144,2.659),(-1.398,2.213)]
        kit.extrusion('Swept shelter support',profile,.213,ceramic,lambda x,z,d:(x,y+d,z),.038)
        box('Sage pillar glazing inset',(-1.245,y-.079,1.431),(.244,.088,1.452),sage,.034)
        disc('Countersunk column base pin',(-1.280,y+.11,.348),.041,.049,metal)
    slab('Low swept canopy fascia',-.296,0,2.774,2.66,6.12,.244,.366,ceramic)
    slab('Solar canopy upper housing',-.305,0,2.902,2.397,5.80,.113,.286,sage)
    for y in (-1.79,0,1.79):
        slab('Photovoltaic canopy well',-.260,y,2.963,1.91,1.73,.042,.135,deep)
        for x in (-.88,-.46,-.04,.38):
            box('Inlaid photovoltaic glass tile',(x,y,2.990),(.337,1.462,.023),solar,.010)
            for dy in (-.46,0,.46):
                box('Lithographed cell division',(x,y+dy,3.003),(.311,.017,.004),tint,.002)
        box('Canopy light under passenger walkway',(-.301,y,2.635),(.206,1.23,.049),light,.013)
    for y in (-1.41,1.41):
        slab('Radiused bench pedestal',-.918,y,.554,.401,1.954,.467,.105,sage)
        slab('Porcelain bench seat',-.814,y,.804,.555,2.032,.128,.110,ceramic)
        box('Moulded jade backrest',(-1.109,y,1.054),(.143,1.977,.421),sage,.055)
        box('Thin cushion pad',(-.789,y,.880),(.367,1.836,.074),mint,.029)
    slab('Satin transit information pedestal',-.95,0,.837,.345,.505,1.047,.087,ceramic)
    box('Deep timetable glass',(-.773,0,1.257),(.046,.421,.345),deep,.016)
    for i in range(4):
        box('Timetable light segment',(-.746,.099,1.162+i*.064),(.016,.145,.022),light,.005)
    for end in (-1,1):
        y = end*2.68
        box('Apricot transit sign edge',(-.189,y,2.441),(1.38,.116,.261),apricot,.036)
        box('Recessed platform sign',(-.182,y-.061,2.447),(1.252,.046,.171),deep,.022)
        letters('CAMPUS LINE',-.183,y-.087,2.442,.087,cream)


def rail():
    slab('Isolated rail deck',0,0,.029,2.16,4,.058,.065,slate)
    slab('Cast-in center rail field',0,0,.066,1.72,4,.025,.051,stone)
    for x in (-.54,.54):
        box('Recessed elastomer track bed',(x,0,.078),(.275,4,.026),deep,.010)
        box('Continuous alloy rail',(x,0,.087),(.064,4,.028),metal,.008)
        for y in (-1.47,-.60,.28,1.135,1.68):
            box('Low-profile perforated rail fastener',(x, y,.086),(.172,.145,.031),slate,.014)
    for x in (-.986,.986):
        box('Curb enamel alignment line',(x,0,.063),(.075,4,.039),sage,.009)


def assembly(name, build, position):
    scene = bpy.context.scene
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    parts = build()
    root = anchor(name + ' assembly',(0,0,0))
    attach(root,[obj for obj in collection.objects if obj != root and not obj.parent])
    root.location = position
    return collection, root, parts


def publish(collection, root, moving=(), animations=False, animation_mode='SCENE'):
    root.location = (0,0,0)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    batches = {key: [] for key in (root,*moving)}
    for obj in list(collection.objects):
        if obj.type not in ('MESH','CURVE','FONT'):
            continue
        node = obj.parent
        while node not in batches:
            node = node.parent
        batches[node].append(obj)
    for node, objects in batches.items():
        if not objects:
            continue
        attach(node,objects)
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        bpy.context.object.name = node.name + ' geometry'
        bpy.ops.object.material_slot_remove_unused()
    bpy.ops.object.select_all(action='DESELECT')
    for obj in collection.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(kit.LIBRARY / (collection.name + '.glb')), use_selection=True,
                              export_apply=True, export_animations=animations, export_current_frame=True,
                              export_animation_mode=animation_mode if animations else 'ACTIONS', export_anim_scene_split_object=False)


def studio(track=None):
    scene = bpy.context.scene
    staging = bpy.data.collections.new('Daylit transit product studio')
    scene.collection.children.link(staging)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[staging.name]
    if track is not None:
        for offset in (-4,4):
            for source in track.children:
                obj = source.copy()
                staging.objects.link(obj)
                obj.parent = None
                obj.location = source.matrix_world.translation + Vector((0,offset,0))
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1500, 1080
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Overcast LUMA daylight')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.64,.77,.83,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .63
    bpy.ops.mesh.primitive_plane_add(size=300,location=(0,0,-.012))
    bpy.context.object.data.materials.append(kit.material('Glacial sage studio sweep','ABC1B9',.83))
    focus = Vector((.80,0,1.12))
    for location, energy, size, color in [
        ((-7.1,-7.8,10.4),2750,7.3,(1,.89,.76)),
        ((6.8,5.6,8.9),2400,6.7,(.74,.87,1)),
        ((6.4,-5.3,4.4),1200,5.7,(.83,1,.95)),
    ]:
        bpy.ops.object.light_add(type='AREA',location=location)
        lamp = bpy.context.object
        lamp.data.energy, lamp.data.size, lamp.data.color = energy,size,color
        lamp.rotation_euler = (focus-lamp.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(-5.2,-9.6,6.4))
    scene.camera = bpy.context.object
    scene.camera.data.type, scene.camera.data.ortho_scale = 'ORTHO',11.4
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    staging.hide_viewport = True


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ceramic = rgb('Warmed glazed porcelain shell','F2ECE1',.35,.08)
    sage = rgb('LUMA enamel jade trim','86B6A7',.34,.13)
    deep = rgb('Marine elastomer rub rail and panel seals','344D50',.53,.13)
    glass = rgb('Smoked green-blue transit glazing','3B6871',.23,.41)
    tint = rgb('Softly frosted rain shield highlights','6B9797',.31,.24)
    apricot = rgb('Glazed terracotta platform safety trim','DEA179',.42,.11)
    cream = rgb('Porcelain station lettering','F4DEC5',.4)
    light = rgb('Diffuse warm lamp and route pixels','F6EBC6',.42,emission=1.2)
    metal = rgb('Champagne anodized structural metal','CAB9A0',.32,.60)
    slate = rgb('Dark slate track ballast finish','697D79',.65,.1)
    solar = rgb('Rich blue-green solar glass','456268',.29,.35)
    stone = rgb('Pale mineral platform plinth','C0BCA6',.73,.025)
    mint = rgb('Cool sage seating textile','A6C7B7',.65,.01)
    scene = bpy.context.scene
    scene.name = 'LUMA campus tram and station'
    scene.frame_end, scene.render.fps = 151,24
    platform, platform_root, _ = assembly('tram-station',station,(0,0,0))
    bed, bed_root, _ = assembly('tram-track',rail,(2.5,0,.002))
    vehicle, vehicle_root, (wheels, doors) = assembly('campus-tram',tram,(2.5,0,.002))
    for door, side, end in doors:
        start = door.location.copy()
        open_position = start + Vector((side*.066,end*.693,0))
        poses = [(1,start),(23,start),(46,open_position),(86,open_position),(109,start),(121,start)]
        keys(door,'location',poses)
    departure = ((1,0),(109,0),(151,2.65))
    keys(vehicle_root,'location',[(frame,(2.5,-distance,.002)) for frame,distance in departure])
    for wheel in wheels:
        keys(wheel,'rotation_euler',[(frame,(distance/.169,0,0)) for frame,distance in departure])
    bpy.context.view_layer.update()
    studio(bed_root)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[vehicle.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location = (.9,0,1.1)
        view.region_3d.view_distance = 13
        view.region_3d.view_rotation = Vector((6.1,9.6,-5.28)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'campus-tram.blend'))
    if '--' in sys.argv and (arguments := sys.argv[sys.argv.index('--')+1:]):
        scene.frame_set(62)
        scene.render.filepath = arguments[0]
        bpy.ops.render.render(write_still=True)
    publish(platform,platform_root)
    publish(bed,bed_root)
    vehicle_root.animation_data_clear()
    publish(vehicle,vehicle_root,[*wheels,*(door for door,_,_ in doors)])
