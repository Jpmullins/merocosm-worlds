"""Author the LUMA airframe inspection workshop and its portable operating cycle."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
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
anchor, attach, component, keys, tube = equipment.anchor, equipment.attach, equipment.component, equipment.keys, equipment.tube


def materials():
    rgb = kit.material
    return [rgb(name, color, roughness, metal, emission) for name, color, roughness, metal, emission in [
        ('Warmed ceramic workshop shell', 'EFEADF', .35, .08, 0),
        ('Airframe workshop sea glass', '86B9A9', .40, .13, 0),
        ('Marine cast polymer fixtures', '344A4D', .53, .13, 0),
        ('Green-black control glass', '17393F', .30, .15, 0),
        ('Glazed apricot service markings', 'E2A078', .38, .11, 0),
        ('Champagne anodized hardware', 'C7B69C', .35, .62, 0),
        ('Glacier inspection glass', '91CFDE', .22, .34, .35),
        ('Illuminated scan guides', 'ADF4DC', .38, .10, 1.1),
        ('Soft task lighting', 'FFE2BA', .38, .10, 1.0),
    ]]


def import_asset(name):
    active = bpy.context.collection
    previous = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(kit.LIBRARY / (name + '.glb')))
    loaded = [obj for obj in bpy.data.objects if obj not in previous]
    for obj in loaded:
        if active not in obj.users_collection:
            for source in list(obj.users_collection):
                source.objects.unlink(obj)
            active.objects.link(obj)
    return [obj for obj in loaded if not obj.parent]


def ring(name, x, y, z, outer, inner, depth, material, front=False):
    sides = 32
    vertices = []
    for r,h in [(outer,-depth/2),(outer,depth/2),(inner,depth/2),(inner,-depth/2)]:
        for i in range(sides):
            angle = 2*pi*i/sides
            a,b = r*cos(angle),r*sin(angle)
            vertices.append((x+a,y-h,z+b) if front else (x+a,y+b,z+h))
    faces = [(layer*sides+i,layer*sides+(i+1)%sides,((layer+1)%4)*sides+(i+1)%sides,((layer+1)%4)*sides+i)
             for layer in range(4) for i in range(sides)]
    return kit.mesh(name,vertices,faces,material,.007)


def specimen():
    # The aircraft really is the campus survey model, with the four existing impellers seated in the ducts.
    holder = anchor('Powered-down survey aircraft', (0,0,0))
    attach(holder, import_asset('survey-drone'))
    rotors = import_asset('survey-impeller')
    for slot, (x,y,z) in enumerate([(-.65,-.49,.088),(.65,-.49,.088),(-.60,.49,.097),(.60,.49,.097)]):
        for part in rotors:
            if slot:
                clone = part.copy()
                bpy.context.collection.objects.link(clone)
            else:
                clone = part
            clone.parent = holder
            clone.location = (x,y,z)
            clone.rotation_euler.z = slot*.27
    holder.location = (0,.44,1.548)
    holder.scale = (.82,.82,.82)


def inspection_bench():
    slab('Rounded isolation footing',0,.236,.067,2.76,1.91,.133,.25,graphite)
    slab('Chamfered porcelain base',0,.236,.154,2.67,1.81,.091,.24,ivory)
    for x in (-.97,.97):
        profile = [(-.49,.21),(.71,.21),(.85,.45),(.68,.75),(.57,1.19),(-.40,1.23),(-.47,1.04),(-.25,.59)]
        kit.extrusion('Swept composite lift saddle',profile,.36,ivory,lambda y,z,d:(x+d,y,z),.065)
        box('Recessed access plate',(x,.269,.59),(.373,.56,.348),mint,.079)
        for y in (.13,.26,.39):
            box('Satin intake opening',(x+(.19 if x>0 else -.19),y,.61),(.018,.047,.145),graphite,.008)
    slab('Dark lower inverter enclosure',0,.39,.718,1.48,1.14,.83,.22,graphite)
    slab('Wide first-surface worktop',0,.22,1.214,2.72,1.82,.155,.17,ivory)
    slab('Recessed charcoal inspection tray',0,.44,1.294,1.98,1.32,.029,.134,graphite)
    for x in (-.82,.82):
        box('Recessed isolation strips',(x,.45,1.317),(.036,1.13,.024),apricot,.008)
    slab('Enamel operator panel',0,-.455,1.319,2.31,.428,.060,.136,mint)
    slab('Touchscreen and instrument rail',.28,-.463,1.354,1.25,.304,.032,.104,screen)
    slab('Run inspection touch control',-.265,-.558,1.372,.265,.123,.021,.047,graphite)
    box('Touch control index light',(-.265,-.573,1.385),(.124,.019,.006),light,.002)
    for i in range(6):
        box('Cathode rail diagnostic readout',(.025+i*.145,-.466,1.373),(.079,.044,.009),light if i<4 else mint,.006)
    disc('Anodized calibration dial',(-.96,-.435,1.368),.091,.061,metal)
    disc('Ribbed thumb cap',(-.96,-.435,1.402),.074,.018,graphite)
    box('Service nameplate',(0,-.705,1.211),(1.19,.026,.102),mint,.019)
    letters('AIRFRAME  SERVICE',0,-.722,1.210,.056,screen)
    anchor('LumaWorkStance',(0,-1.229,0))
    anchor('LumaWorkTouch',(-.265,-.558,1.394))

    # The portal stays clear of the controls while the gantry traverses its overhead ways.
    for x in (-1.143,1.143):
        profile = [(-.01,1.25),(.78,1.25),(.85,1.43),(.75,2.32),(.57,2.58),
                   (.26,2.631),(.27,2.46),(.46,2.33),(.51,1.44),(.02,1.43)]
        kit.extrusion('Radiused portal side casting',profile,.198,ivory,lambda y,z,d:(x+d,y,z),.037)
        box('Sea-glass pillar vent',(x,.697,1.731),(.211,.096,.346),mint,.030)
        for z in (1.616,1.732,1.848):
            box('Charcoal inset rib',(x,.748,z),(.147,.02,.026),graphite,.006)
        tube('Return loop for vacuum and lighting',[(x,.539,1.478),(x,.626,2.071),(x,.567,2.402),(x*.75,.525,2.481)],.036,metal)
    slab('Enclosed overhead gantry housing',0,.355,2.599,2.42,.61,.144,.098,ivory)
    slab('Apricot edge to locate moving equipment',0,.18,2.58,2.25,.21,.072,.068,apricot)
    for y in (.297,.457):
        box('Hard anodized cross-slide guide',(0,y,2.503),(2.25,.041,.044),metal,.009)
    box('Task lighting strip',(0,.566,2.523),(1.99,.078,.035),sun,.009)

    def carriage():
        slab('Rounded precision carriage',.80,.373,2.459,.38,.372,.154,.091,mint)
        for y in (.248,.499):
            box('Black linear carriage wiper',(.80,y,2.485),(.397,.06,.073),graphite,.014)
        box('Glacier lens status window',(.80,.177,2.46),(.172,.037,.054),glass,.014)
    bridge = component('GantryTraverse',(.80,.373,2.459),carriage)

    def scanner():
        disc('Recessed optical slide barrel',(.80,.373,2.348),.115,.219,metal)
        disc('Moulded scan head',(.80,.373,2.25),.183,.134,ivory)
        ring('Mint scanner collar',.80,.373,2.184,.18,.119,.042,mint)
        disc('Inspection objective',(.80,.373,2.167),.102,.042,glass)
        for x in (.697,.903):
            disc('Sealed illumination point',(x,.372,2.161),.025,.016,light)
    probe = component('OpticalProbe',(.80,.373,2.348),scanner)
    attach(bridge,[probe])

    def lift_table():
        slab('Removable airframe cradle',0,.44,1.339,1.84,1.15,.079,.125,mint)
        for x in (-.199,.199):
            slab('Soft anti-slip airframe rail',x,.44,1.387,.139,1.02,.048,.052,graphite)
        for x in (-.615,.615):
            for y in (.208,.65):
                disc('Inspection cradle locating pin',(x,y,1.389),.031,.087,metal)
        specimen()
    raised = component('CradleLift',(0,.44,1.339),lift_table)
    keys(raised,'location',[(1,(0,.44,1.339)),(10,(0,.44,1.339)),(24,(0,.44,1.436)),
                            (93,(0,.44,1.436)),(109,(0,.44,1.339)),(121,(0,.44,1.339))])
    keys(bridge,'location',[(1,(.80,.373,2.459)),(16,(.80,.373,2.459)),(31,(.53,.373,2.459)),
                             (71,(-.78,.373,2.459)),(82,(-.78,.373,2.459)),(105,(.80,.373,2.459)),(121,(.80,.373,2.459))])
    keys(probe,'location',[(1,(0,0,-.111)),(22,(0,0,-.111)),(34,(0,0,-.161)),
                            (72,(0,0,-.161)),(85,(0,0,-.111)),(121,(0,0,-.111))])
    return bridge, probe, raised


def power_module(x,y,z,tint):
    slab('Removable rounded power module',x,y,z+.173,.378,.387,.346,.075,tint)
    box('Elastomer pack impact cap',(x,y,z+.031),(.392,.397,.082),graphite,.024)
    box('Pack grasp loop surround',(x,y-.197,z+.232),(.184,.043,.105),ivory,.024)
    box('Finger recess into the lid',(x,y-.223,z+.232),(.115,.016,.06),graphite,.014)
    for k in range(3):
        box('Pack charge-state inset',(x-.055+k*.054,y-.204,z+.106),(.032,.02,.038),light if k<2 else mint,.008)


def component_wall():
    slab('Stamped equipment cabinet plinth',0,0,.095,2.84,1.015,.19,.13,graphite)
    slab('Pearlescent machine cabinet',0,.152,1.287,2.77,.686,2.295,.108,ivory)
    for x in (-1.276,1.276):
        box('Softly chamfered cabinet front pillar',(x,-.250,1.29),(.212,.505,2.30),mint,.075)
    box('Dark back of the charging recess',(.387,-.255,1.432),(1.534,.117,1.386),graphite,.040)
    for row in range(2):
        z=.966+row*.617
        slab('Tilted shelf with locking spine',.387,-.298,z-.018,1.61,.572,.083,.083,mint)
        for i in range(3):
            power_module(-.089+i*.477,-.355,z, ivory if (i+row)%2 else apricot)
    slab('Closed drawer pedestal',-.685,-.224,.750,.636,.577,1.038,.086,mint)
    for i in range(3):
        z=.433+i*.266
        box('Flush technician drawer',(-.685,-.540,z),(.560,.106,.216),ivory,.035)
        box('Recessed pull',(-.685,-.602,z+.021),(.185,.032,.058),graphite,.017)
    for i,z in enumerate((1.473,1.870)):
        ring('Spare air duct cassette',-.718,-.398,z,.183,.133,.071,mint if i else apricot,front=True)
        disc('Spare hub centering fixture',(-.718,-.446,z),.061,.055,metal,(pi/2,0,0))
    slab('Rounded charging cabinet lintel',0,-.021,2.452,2.82,.894,.142,.132,ivory)
    box('Apricot battery service header',(0,-.459,2.423),(2.56,.053,.10),apricot,.024)
    letters('POWER  MODULES',.395,-.493,2.423,.062,screen)
    box('Sheltered work light',(.368,-.442,2.234),(1.479,.079,.051),sun,.015)


def service_trolley():
    for x in (-.56,.56):
        for y in (-.319,.319):
            disc('Overmoulded swivel caster',(x,y,.111),.111,.079,graphite,(pi/2,0,0))
            disc('Inset caster hub',(x,y-.043,.111),.051,.022,metal,(pi/2,0,0))
    slab('Apricot bumper tray',0,0,.267,1.66,.875,.144,.16,apricot)
    slab('Moulded trolley main sidewall',0,.01,.594,1.551,.786,.615,.144,mint)
    for i in range(2):
        z=.446+i*.208
        box('Routed tool drawer',(0,-.399,z),(1.28,.101,.162),ivory,.041)
        box('Dark drawer latch',(0,-.456,z+.026),(.219,.044,.054),graphite,.018)
    slab('Rounded slip-resistant worksurface',0,0,.938,1.60,.868,.095,.157,ivory)
    slab('Moulded seat for spare ducts',-.245,0,.997,.905,.659,.04,.11,graphite)
    for x in (-.47,-.044):
        ring('Spare flight duct shroud',x,0,1.055,.174,.130,.095,ivory)
        ring('Spare sea-glass impact lip',x,0,1.108,.173,.139,.018,mint)
    power_module(.434,.091,.987,apricot)
    tube('Oversize cast handle',[(.724,-.285,.949),(.833,-.255,1.045),(.859,.23,1.045),(.731,.281,.949)],.028,metal)


def kit_collection(name, build, location):
    scene = bpy.context.scene
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[name]
    moving = build() or ()
    assembly = anchor(collection.name + ' assembly',(0,0,0))
    attach(assembly,[obj for obj in collection.objects if obj != assembly and not obj.parent])
    assembly.location = location
    return collection, assembly, moving


def export_model(collection, assembly, moving):
    assembly.location = (0,0,0)
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    markers = {obj.name: (obj.matrix_world.translation.x,obj.matrix_world.translation.z,-obj.matrix_world.translation.y)
               for obj in collection.objects if obj.name.startswith('LumaWork')}
    # Each kinematic group is one mesh with shared materials in the runtime.
    batches = {root: [] for root in (assembly,*moving)}
    for obj in list(collection.objects):
        if obj.type not in ('MESH','CURVE','FONT'):
            continue
        root = obj.parent
        while root not in batches:
            root = root.parent
        batches[root].append(obj)
    for root, objects in batches.items():
        attach(root,objects)
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        bpy.context.object.name = root.name + ' geometry'
        bpy.ops.object.material_slot_remove_unused()
    bpy.ops.object.select_all(action='DESELECT')
    for obj in collection.objects:
        obj.select_set(True)
    path = kit.LIBRARY / (collection.name + '.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_apply=True,
                              export_animations=bool(moving),export_animation_mode='SCENE')
    if moving:
        equipment.annotate(path, markers)


def studio():
    scene = bpy.context.scene
    stage = bpy.data.collections.new('Render studio')
    scene.collection.children.link(stage)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[stage.name]
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1500, 1050
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Diffuse bright workshop daylight')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.66,.78,.82,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .57
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.012))
    bpy.context.object.data.materials.append(kit.material('Muted aquamarine studio sweep','B3C5C1',.83))
    focus = Vector((.05,.15,1.22))
    for location, power, size, color in [
        ((-4.4,-5.2,7.8),1150,5.8,(1,.90,.78)),
        ((3.7,1.6,5.9),880,4.8,(.72,.88,1)),
        ((4.3,-4.1,3.5),390,4.1,(.86,1,.94)),
    ]:
        bpy.ops.object.light_add(type='AREA',location=location)
        fixture = bpy.context.object
        fixture.data.energy, fixture.data.size, fixture.data.color = power, size, color
        fixture.rotation_euler = (focus-fixture.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(5.1,-9.3,5.45))
    camera = bpy.context.object
    camera.data.type, camera.data.ortho_scale = 'ORTHO', 7.45
    camera.rotation_euler = (focus-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera = camera
    stage.hide_viewport = True


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ivory,mint,graphite,screen,apricot,metal,glass,light,sun = materials()
    scene = bpy.context.scene
    scene.name = 'LUMA airframe workshop'
    scene.frame_start, scene.frame_end, scene.render.fps = 1, 121, 24
    models = [
        kit_collection('drone-inspection-bench',inspection_bench,(-1.19,-.15,0)),
        kit_collection('drone-component-wall',component_wall,(1.53,1.52,0)),
        kit_collection('drone-service-trolley',service_trolley,(1.69,-1.25,0)),
    ]
    studio()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[models[0][0].name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen_area in bpy.data.screens for area in screen_area.areas if area.type == 'VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location = (.05,.15,1.24)
        view.region_3d.view_distance = 11
        view.region_3d.view_rotation = Vector((-5.05,9.45,-4.23)).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'drone-workshop.blend'))
    if '--' in sys.argv and (arguments := sys.argv[sys.argv.index('--')+1:]):
        scene.frame_set(53)
        scene.render.filepath = arguments[0]
        bpy.ops.render.render(write_still=True)
    for model in models:
        export_model(*model)
