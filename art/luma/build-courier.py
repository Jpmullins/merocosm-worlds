"""Build the LUMA courier mesh, flight loop, and editable source in Blender."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
source = Path(__file__).resolve().parent
spec = spec_from_file_location('luma_kit', source / 'build-kit.py')
kit = module_from_spec(spec)
spec.loader.exec_module(kit)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 49

ivory = kit.material('Warm satin porcelain', 'F8EEE2', .29)
mint = kit.material('Sea-glass enamel', '65BEAB', .31, .14)
teal = kit.material('Shadow teal elastomer', '274F53', .48)
graphite = kit.material('Black optical glass', '102A35', .18, .28)
aluminum = kit.material('Milled champagne alloy', 'BDA992', .31, .58)
apricot = kit.material('Apricot composite', 'ED956D', .34)
cream = kit.material('Warm backlit lettering', 'FFD5A0', .32, emission=.5)
lit = kit.material('Aqua optical phosphor', '6DF8E6', .27, emission=1.7)
seafoam = kit.material('Seafoam inset enamel', 'C4E6DA', .39)


def pivot(name, center=(0, 0, 0), parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location = center
    obj.empty_display_size = .13
    return obj


def attach(obj, parent):
    obj.parent = parent
    return obj


def hull(name, stations, mat, parent, sides=40):
    # Cross sections vary along the flight axis, with shallow continuous haunches.
    vertices = [(width * cos(turn * 2 * pi / sides), y, z + height * sin(turn * 2 * pi / sides))
                for y, z, width, height in stations for turn in range(sides)]
    faces = [tuple(range(sides))]
    for i in range(len(stations) - 1):
        for j in range(sides):
            k = (j + 1) % sides
            faces.append((i * sides + j, (i + 1) * sides + j, (i + 1) * sides + k, i * sides + k))
    faces.append(tuple(reversed(range((len(stations) - 1) * sides, len(stations) * sides))))
    result = attach(kit.mesh(name, vertices, faces, mat), parent)
    modifier = result.modifiers.new('Continuously curved fairing', 'SUBSURF')
    modifier.levels = 1
    return result


def ring(name, center, outer, inner, thick, mat, parent):
    cx, cy, cz = center
    sides = 36
    vertices = [(cx + radius * cos(i * 2 * pi / sides),
                 cy + radius * sin(i * 2 * pi / sides), cz + dz)
                for radius, dz in [(outer, -thick / 2), (outer, thick / 2),
                                   (inner, thick / 2), (inner, -thick / 2)]
                for i in range(sides)]
    faces = [(k * sides + i, k * sides + (i + 1) % sides,
              (k + 1) % 4 * sides + (i + 1) % sides, (k + 1) % 4 * sides + i)
             for k in range(4) for i in range(sides)]
    return attach(kit.mesh(name, vertices, faces, mat, .018), parent)


def plate(name, text, center, size, mat):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = text
    data.size = size
    data.space_character = 1.25
    data.extrude = .001
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = center
    obj.rotation_euler.x = pi / 2
    return attach(obj, body)


root = pivot('LUMA • courier C04')
body = pivot('Stabilized airframe', parent=root)
hull('Porcelain fairing', [
    (-.94, .22, .18, .10), (-.87, .22, .44, .22), (-.68, .24, .64, .34),
    (-.36, .26, .75, .41), (.07, .25, .79, .41), (.47, .24, .68, .35),
    (.81, .25, .49, .25), (1.01, .25, .30, .16), (1.08, .25, .17, .095),
], ivory, body)
hull('Overlapping mint lower cowl', [
    (-.91, .04, .20, .08), (-.80, .025, .46, .16), (-.57, .00, .63, .22),
    (-.14, -.015, .68, .23), (.33, -.015, .65, .20), (.69, .035, .50, .14),
    (.94, .09, .25, .085), (1.02, .13, .115, .04),
], mint, body)
hull('Seafoam access hatch', [
    (-.53, .594, .16, .036), (-.47, .621, .27, .049), (-.30, .645, .388, .058),
    (-.02, .650, .407, .056), (.23, .633, .37, .054), (.46, .596, .265, .046),
    (.56, .565, .145, .026),
], seafoam, body)
for i in range(4):
    louver = attach(kit.box('Raised avionics vent', ((i-1.5)*.097, .101, .688),
                             (.041, .23, .020), teal, .009), body)
    louver.rotation_euler.x = -.054
attach(kit.box('Hatch warning stripe', (0, -.267, .701), (.237, .042, .013), apricot, .006), body)
attach(kit.profile('Sculpted black visor', kit.rounded_outline(1.105, .445, .21, .30), -.873, .255, graphite, .072), body)
attach(kit.profile('Recessed floating display', kit.rounded_outline(.958, .299, .144, .315), -1.007, .019, teal, .018), body)

eyes = pivot('Optics gimbal', (0, -1.021, .335), body)
for side in (-1, 1):
    x = side * .218
    attach(kit.profile('Sea-glass lens collar', [(u+x,v) for u, v in kit.rounded_outline(.225, .158, .070, 0)],
                       -.010, .025, mint, .013), eyes)
    attach(kit.profile('Luminous softbox eye', [(u+x,v) for u, v in kit.rounded_outline(.154, .106, .049, 0)],
                       -.026, .027, lit, .015), eyes)
attach(kit.box('Range sensor', (0, -.008, -.059), (.091, .023, .026), graphite, .008), eyes)
attach(kit.box('Pulsed lower signal', (0, -.018, -.065), (.030, .02, .015), cream, .006), eyes)

attach(kit.profile('Thermal bay in warm alloy', kit.rounded_outline(.65, .205, .087, .216), .929, .10, aluminum, .04), body)
for x in (-.22, -.11, 0, .11, .22):
    attach(kit.box('Rear cooling louver', (x, .979, .211), (.040, .045, .104), teal, .014), body)
attach(kit.box('Package isolator', (0, .06, -.207), (.68, .81, .148), graphite, .071), body)
attach(kit.box('Apricot dispatch cartridge', (0, .03, -.37), (1.00, 1.05, .36), apricot, .163), body)
attach(kit.box('Cartridge lid seam', (0, .018, -.342), (1.003, .851, .028), aluminum, .012), body)
attach(kit.box('Cartridge status window', (0, -.481, -.38), (.493, .046, .112), teal, .05), body)
for i in range(4):
    attach(kit.box('Dispatch indicator', ((i-1.5)*.075, -.507, -.379), (.045, .022, .021), cream, .010), body)
plate('Cargo identification', 'C 0 4', (-.17, -.987, .453), .064, cream)

gimbals = []
rotors = []
for side in (-1, 1):
    attach(kit.box('Milled radial spar', (side*.77, .13, .10), (.65, .38, .195), aluminum, .073), body)
    attach(kit.disc('Spar hinge pin', (side*.753, .14, .211), .104, .032, teal), body)
    gimbal = pivot('Port duct gimbal' if side < 0 else 'Starboard duct gimbal', (side*1.03, .20, .091), body)
    gimbals.append(gimbal)
    ring('Ceramic thrust duct', (0, 0, 0), .422, .342, .302, ivory, gimbal)
    ring('Enamel intake lip', (0, 0, .155), .402, .349, .044, mint, gimbal)
    ring('Luminous nozzle aperture', (0, 0, -.151), .384, .356, .039, lit, gimbal)
    ring('Gasket and service seam', (0, 0, -.090), .424, .411, .020, mint, gimbal)
    attach(kit.disc('Stator hub', (0, 0, .029), .087, .24, aluminum), gimbal)
    rotor = pivot('Port impeller' if side < 0 else 'Starboard impeller', (0, 0, .05), gimbal)
    rotors.append(rotor)
    for j in range(5):
        theta = j*2*pi/5
        blade = attach(kit.box('Swept impeller blade', (.213*cos(theta), .213*sin(theta), .016),
                                (.25, .08, .032), teal, .015), rotor)
        blade.rotation_euler = (0, -.27, theta + .34)
    attach(kit.box('Amber position lamp', (side*.342, -.218, .048), (.118, .123, .052), cream, .025), gimbal)
    for j in (-1, 1):
        attach(kit.box('Transport skid', (side*.373, j*.375 + .03, -.52), (.12, .22, .092), teal, .038), body)
        attach(kit.box('Cartridge lid latch', (side*.491, j*.215, -.349), (.052, .115, .104), teal, .023), body)
        attach(kit.disc('Latch fastener', (side*.520, j*.215, -.349), .026, .014, aluminum, (0, pi/2, 0)), body)

mast = pivot('Folding signal antenna', (.34, .48, .475), body)
attach(kit.disc('Recessed aerial hinge', (.34, .48, .48), .11, .07, aluminum), body)
stem = attach(kit.box('Flat antenna stem', (0, .035, .114), (.047, .046, .294), teal, .019), mast)
stem.rotation_euler.x = -.27
attach(kit.box('Amber aerial tip', (0, .071, .256), (.070, .056, .056), cream, .023), mast)

for frame in (1, 13, 25, 37, 49):
    turn = 2*pi*(frame-1)/48
    body.location.z = .048 * sin(turn)
    body.rotation_euler.y = .035 * sin(turn)
    body.keyframe_insert(data_path='location', frame=frame)
    body.keyframe_insert(data_path='rotation_euler', frame=frame)
    eyes.location.x = .035 * sin(turn + .4)
    eyes.keyframe_insert(data_path='location', frame=frame)
    mast.rotation_euler.x = .22 + .12 * cos(turn)
    mast.keyframe_insert(data_path='rotation_euler', frame=frame)
    for index, gimbal in enumerate(gimbals):
        gimbal.rotation_euler.x = .13 * sin(turn + index*pi)
        gimbal.keyframe_insert(data_path='rotation_euler', frame=frame)
for index, rotor in enumerate(rotors):
    sign = -1 if index == 0 else 1
    for frame in range(1, 50, 2):
        rotor.rotation_euler.z = sign * 6*pi*(frame-1)/48
        rotor.keyframe_insert(data_path='rotation_euler', frame=frame)

# The editable file includes a studio for inspecting the finish and animation.
# Only the airframe hierarchy is exported to the engine.
studio = bpy.data.collections.new('Look development')
scene.collection.children.link(studio)


def studio_object(name, data, location, target):
    obj = bpy.data.objects.new(name, data)
    studio.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
    return obj


def softbox(name, center, power, size, color):
    light = bpy.data.lights.new(name, 'AREA')
    light.energy, light.size, light.color = power, size, color
    studio_object(name, light, center, (0, 0, -.05))


scene.world = bpy.data.worlds.new('Winter daylight')
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs['Color'].default_value = (.56, .67, .71, 1)
background.inputs['Strength'].default_value = .42
softbox('Warm window', (-3.8, -4.5, 5.8), 850, 5, (1, .89, .73))
softbox('Cool bounce', (4.5, -1.2, 3.1), 440, 4, (.74, .92, 1))
softbox('Edge light', (.6, 3.5, 4), 650, 3.5, (.91, 1, .93))
camera = bpy.data.cameras.new('Courier product camera')
camera.type, camera.ortho_scale = 'ORTHO', 4.25
scene.camera = studio_object('Courier product camera', camera, (3.4, -6.3, 2.8), (0, 0, -.055))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -1.04))
sweep = bpy.context.object
sweep.name = 'Seamless studio floor'
sweep.data.materials.append(kit.material('Oat paper studio sweep', 'CDCBC0', .87))
for collection in list(sweep.users_collection):
    collection.objects.unlink(sweep)
studio.objects.link(sweep)
studio.hide_viewport = True

scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = root
root.select_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_location = (0, 0, .08)
            view.region_3d.view_rotation = Vector((4, -7, 3.1)).to_track_quat('Z', 'Y')
            view.region_3d.view_distance = 5
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_overlays = False
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.resolution_x = 1120
scene.render.resolution_y = 760
scene.render.resolution_percentage = 100
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(source / 'courier.blend'), compress=True)
for obj in root.children_recursive:
    obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=str(kit.LIBRARY / 'courier.glb'), use_selection=True,
    export_apply=True, export_animation_mode='SCENE', export_frame_range=True,
)
if '--' in sys.argv:
    scene.render.filepath = sys.argv[sys.argv.index('--') + 1]
    bpy.ops.render.render(write_still=True)
