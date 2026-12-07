"""Build the animated LUMA weather station and export its named glTF pivots."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_campus_modeling', SOURCE / 'build-campus.py')
campus = module_from_spec(spec)
spec.loader.exec_module(campus)
kit = campus.kit
box, disc, slab, letters = kit.box, kit.disc, campus.slab, campus.letters


def pivot(name, height):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location.z = height
    obj.empty_display_type = 'ARROWS'
    obj.empty_display_size = .19
    return obj


def parent_at_rest(obj, root):
    bpy.context.view_layer.update()
    matrix = obj.matrix_world.copy()
    obj.parent = root
    obj.matrix_world = matrix


def cup(name, center, angle, orange, ceramic):
    # Revolution profile with a rolled rim and distinct inner and outer surfaces.
    profile = [(0, -.091), (.043, -.086), (.081, -.069), (.112, -.042),
               (.132, -.009), (.136, .011), (.130, .022), (.122, .017),
               (.108, -.016), (.083, -.040), (.049, -.056), (0, -.061)]
    center = Vector(center)
    radial = Vector((cos(angle), sin(angle), 0))
    axis = Vector((-sin(angle), cos(angle), 0))
    up = Vector((0, 0, 1))
    sides = 28
    vertices = [center + axis * depth + (radial * cos(2*pi*i/sides) + up * sin(2*pi*i/sides)) * radius
                for radius, depth in profile for i in range(sides)]
    faces = [(row*sides+i, row*sides+(i+1) % sides, (row+1)*sides+(i+1) % sides, (row+1)*sides+i)
             for row in range(len(profile)-1) for i in range(sides)]
    obj = kit.mesh(name, vertices, faces, orange)
    obj.data.materials.append(ceramic)
    for poly in obj.data.polygons:
        if poly.index >= 7 * sides:
            poly.material_index = 1
    return obj


def sensor_shields(metal, ceramic):
    disc('Temperature probe core', (.34, .15, 1.96), .077, .52, metal)
    for row in range(6):
        disc('Spaced ceramic radiation shield', (.34, .15, 1.74 + row * .082), .143 if row < 5 else .154, .039, ceramic)
    box('Probe support bridge', (.137, .15, 1.85), (.48, .093, .085), metal, .018)


def model():
    material = kit.material
    ceramic = material('Warm matte cast porcelain', 'EFEADD', .38, .08)
    green = material('Sage enamel instrument body', '8EBAAB', .32, .14)
    deep = material('Marine rubber and seals', '233F43', .54, .10)
    metal = material('Bead-blasted champagne aluminium', 'D3C3A3', .42, .56)
    orange = material('Glazed apricot directional markers', 'E5A176', .36, .09)
    dark = material('Coated dark gauge lens', '233E43', .24, .36)
    mint = material('Luminous mint readout', 'AFE8D7', .36, .08, .82)
    stone = material('Pale mineral footing', 'BFB9A6', .79, 0)

    slab('Rounded cast footing with a rollback edge',0,0,.058,1.23,1.08,.116,.20,stone)
    slab('Moulded seal between base and housing',0,.01,.148,.91,.78,.077,.20,deep)
    slab('Die-cast weatherproof housing',0,.01,.497,.83,.707,.70,.19,green)
    slab('Injection-moulded shoulder cap',0,.025,.866,.87,.74,.108,.20,ceramic)
    slab('Raised porcelain gauge surround',0,-.318,.555,.64,.151,.427,.074,ceramic)
    box('Recessed optical cover',(0,-.402,.556),(.565,.035,.335),dark,.037)
    letters('WIND',-.112,-.424,.649,.068,mint)
    for i, level in enumerate((.05, .083, .112, .065, .137)):
        box('Inset wind telemetry segments',(-.192+i*.069,-.424,.437+level*.5),(.045,.009,level),mint,.008)
    for i in range(2):
        disc('Status lens inside knurled bezel',(.12+i*.071,-.426,.651),.019,.017,orange if i else mint,(pi/2,0,0))
    box('Weather-sealed access latch',(0,-.348,.249),(.241,.043,.078),metal,.018)
    for x in (-.45,.45):
        for y in (-.34,.34):
            disc('Counterbored anchor washer',(x,y,.119),.035,.027,metal)

    disc('Instrument mast base gasket',(0,.06,.924),.155,.059,deep)
    disc('Lower tapered mast sleeve',(0,.06,1.067),.119,.265,ceramic)
    disc('Brushed aluminium central mast',(0,.06,1.84),.064,1.665,metal)
    for level, radius, depth in [(1.17,.124,.062),(1.55,.086,.051),(2.17,.096,.076),(2.46,.09,.083),(2.63,.086,.063)]:
        disc('Service collar with inspection groove',(0,.06,level),radius,depth,deep if level == 1.55 else green)
    sensor_shields(metal, ceramic)
    for z in (1.42,1.50,1.58):
        box('Inset maintenance markers',(-.063,.063,z),(.014,.048,.025),orange,.006)

    vane_height, rotor_height = 2.28, 2.78
    vane = pivot('WeatherVane', vane_height)
    vane.location.y = .06
    parent_at_rest(disc('Wind vane bearing',(0,.06,vane_height),.106,.102,ceramic), vane)
    parent_at_rest(box('Balanced anodized vane arm',(0,.19,vane_height),(.075,1.18,.072),metal,.019), vane)
    needle = [(0,-.59),(.159,-.315),(.064,-.315),(.064,-.19),(-.064,-.19),(-.064,-.315),(-.159,-.315)]
    parent_at_rest(kit.extrusion('Moulded upwind pointer', needle,.065,orange,lambda x,y,d:(x,y+.06,vane_height+d),.014), vane)
    rudder = [(.365,2.26),(.458,2.512),(.706,2.478),(.805,2.261),(.75,2.201),(.418,2.196)]
    parent_at_rest(kit.extrusion('Porcelain double-curved tailplane', rudder,.067,ceramic,lambda y,z,d:(d,y+.06,z),.019), vane)
    parent_at_rest(box('Vane contrast fin inset',(0,.70,2.37),(.073,.185,.083),orange,.018), vane)

    rotor = pivot('AnemometerRotor', rotor_height)
    rotor.location.y = .06
    parent_at_rest(disc('Cup rotor spindle crown',(0,.06,rotor_height),.124,.22,green), rotor)
    parent_at_rest(disc('Inlaid spindle identification cap',(0,.06,rotor_height+.118),.089,.027,orange), rotor)
    for i in range(3):
        angle = i * 2*pi/3
        arm = box('Three calibrated rotor spokes',(.252*cos(angle),.06+.252*sin(angle),rotor_height),
                  (.455,.065,.064),metal,.021)
        arm.rotation_euler.z = angle
        parent_at_rest(arm, rotor)
        parent_at_rest(cup('Hollow two-tone anemometer scoop', (.50*cos(angle),.06+.50*sin(angle),rotor_height), angle, orange, ceramic), rotor)
    return vane, rotor


def studio():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 1000
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Daylit pale teal studio')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.64,.77,.81,1)
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .54
    frame = bpy.data.collections.new('Product studio')
    scene.collection.children.link(frame)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[frame.name]
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.008))
    bpy.context.object.data.materials.append(kit.material('Sage photographic sweep','A3B8B0',.85))
    for location, power, size, color in [
        ((-3.4,-4.8,6.3),670,4.2,(1,.91,.77)),
        ((1.9,2.9,4.8),560,3.6,(.76,.89,1)),
        ((3.1,-3.0,3.6),240,3.7,(.84,1,.95)),
    ]:
        bpy.ops.object.light_add(type='AREA',location=location)
        area = bpy.context.object
        area.data.energy, area.data.size, area.data.color = power, size, color
        area.rotation_euler = (Vector((0,0,1.37))-area.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.camera_add(location=(4.7,-6.9,3.65))
    camera = bpy.context.object
    camera.data.type = 'ORTHO'
    camera.data.ortho_scale = 4.26
    camera.rotation_euler = (Vector((0,0,1.46))-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera = camera
    return frame


def publish(collection, vane, rotor):
    # Merge the static housing and each moving assembly independently. The
    # editable Blender master retains the separately named manufactured parts.
    for root, label in [(None, 'Station housing'), (vane, 'Balanced direction vane'), (rotor, 'Three-cup anemometer')]:
        objects = [obj for obj in collection.objects if obj.type != 'EMPTY' and obj.parent == root]
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.object.convert(target='MESH')
        bpy.ops.object.join()
        bpy.context.object.name = label
        bpy.ops.object.material_slot_remove_unused()
    bpy.ops.object.select_all(action='DESELECT')
    for obj in collection.objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(kit.LIBRARY / 'weather-station.glb'), use_selection=True,
                              export_apply=True, export_animations=True, export_animation_mode='ACTIONS')


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = 'LUMA wind station'
    scene.frame_end = 96
    collection = bpy.data.collections.new('Weather station')
    scene.collection.children.link(collection)
    model_layer = bpy.context.view_layer.layer_collection.children[collection.name]
    bpy.context.view_layer.active_layer_collection = model_layer
    vane, rotor = model()

    for obj, keyed_angles in [(vane, [(1,0),(34,.57),(66,.18),(96,0)]),
                              (rotor, [(1,0),(96,12*pi)])]:
        for frame, angle in keyed_angles:
            obj.rotation_euler.z = angle
            obj.keyframe_insert(data_path='rotation_euler',index=2,frame=frame)
        action = obj.animation_data.action
        action.name = 'Wind direction demonstration' if obj == vane else 'Anemometer rotation demonstration'
        if obj == rotor:
            curves = action.layers[0].strips[0].channelbag(obj.animation_data.action_slot).fcurves
            for curve in curves:
                for point in curve.keyframe_points:
                    point.interpolation = 'LINEAR'
    scene.frame_set(1)
    lighting = studio()
    lighting.hide_viewport = True
    bpy.context.view_layer.active_layer_collection = model_layer
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type == 'VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location = (0,0,1.45)
        view.region_3d.view_distance = 6.8
        view.region_3d.view_rotation = Vector((-4.7,6.9,-2.19)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'weather-station.blend'))
    if '--' in sys.argv and (arguments := sys.argv[sys.argv.index('--')+1:]):
        scene.render.filepath = arguments[0]
        bpy.ops.render.render(write_still=True)
    publish(collection, vane, rotor)
