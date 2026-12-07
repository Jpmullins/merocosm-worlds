"""Build the Windward test bench around the Blender Scout airframe."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_tunnel_modeling', SOURCE / 'build-propagation-lab.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit, studio = model.kit, model.model
box, slab, disc, tube, letters = model.box, model.slab, model.disc, model.tube, model.letters
anchor, component = studio.anchor, studio.component
COLLECTION = 'scout-wind-tunnel'
LAST = 337
CENTER_Z = 1.45


def point(x, angle, radius):
    return (x, cos(angle) * radius, CENTER_Z + sin(angle) * radius)


def barrel(name, start, end, radius, thickness, material, angle=(0, tau), steps=64):
    """Closed solid with an axial bore and an optional opening along its arc."""
    ring = angle == (0, tau)
    sections = steps if ring else steps + 1
    vertices = []
    for j in range(sections):
        a = angle[0] + (angle[1] - angle[0]) * j / steps
        vertices.extend(point(x, a, r) for x, r in
                        ((start, radius), (end, radius), (end, radius - thickness), (start, radius - thickness)))
    faces = [(4 * j + k, 4 * next_section + k, 4 * next_section + (k + 1) % 4, 4 * j + (k + 1) % 4)
             for j, next_section in ((i, (i + 1) % sections) for i in range(steps)) for k in range(4)]
    if not ring:
        faces.extend([(0, 1, 2, 3), tuple(reversed(range(steps * 4, steps * 4 + 4)))])
    obj = kit.mesh(name, vertices, faces, material)
    for face in obj.data.polygons:
        face.use_smooth = face.index < steps * 4 and face.index % 4 in (0, 2)
    return obj


def console():
    slab('Isolated stone test slab', 0, 0, .051, 3.10, 1.48, .102, .21, stone)
    slab('Rubber expansion seam below the equipment', 0, 0, .115, 2.93, 1.30, .058, .19, dark)
    slab('Fired porcelain cabinet', 0, .012, .433, 2.94, 1.27, .62, .235, pearl)
    slab('Travel stops and load bench', 0, .022, .744, 2.95, 1.24, .131, .182, jade)
    box('Continuous ash drawer surround', (-.35, -.614, .44), (1.94, .114, .435), ash, .061)
    for i, x in enumerate((-.99, -.34, .31)):
        box('Recessed cabinet panel', (x, -.67, .451), (.60, .045, .338), (pearl, pearl, jade)[i], .042)
        box('Recessed cabinet latch flange', (x, -.700, .522), (.24, .034, .061), dark, .023)
        box('Brass cabinet pull', (x, -.726, .522), (.177, .028, .026), bronze, .011)
    box('Enamel tunnel nameplate with bevel', (-.56, -.609, .735), (1.46, .064, .137), dark, .036)
    letters('SCOUT WIND TUNNEL', -.56, -.644, .735, .067, pearl)
    box('Airflow instrument enclosure', (.986, -.561, .595), (.714, .248, .489), jade, .083)
    for i in range(5):
        box('Raised heat sink rib', (1.116 + i * .035, -.566, .848), (.013, .140, .019), dark, .006)
    for i, finish in enumerate((mint, amber, pearl)):
        disc('Inset instrument button', (1.217, -.700, .714 - .103 * i), .024, .026, finish, (pi / 2, 0, 0))
    for side in (-1, 1):
        for y in (-.470, .470):
            disc('Stamped adjustment foot', (side * 1.23, y, .124), .072, .065, bronze)
        for i in range(6):
            box('Porcelain side ventilation slot', (side * 1.482, -.263 + i * .086, .48), (.018, .056, .017), dark, .005)


def airflow_gauge():
    x, y, z = .936, -.696, .604
    disc('Anodized airflow gauge bezel', (x, y, z), .163, .038, bronze, (pi / 2, 0, 0))
    disc('Deep blue airflow dial face', (x, y - .018, z), .144, .025, dark, (pi / 2, 0, 0))
    for index in range(15):
        angle = (index - 7) * pi / 17
        tick = box('Laser-etched airflow gauge tick',
                   (x + .114 * sin(angle), y - .034, z + .114 * cos(angle)),
                   (.012 if index % 7 == 0 else .006, .005, .024 if index % 7 == 0 else .014), pearl)
        tick.rotation_euler.y = angle
    letters('FLOW', x, y - .033, z - .061, .037, pearl)
    return component('TunnelAirflowNeedle', (x, y - .042, z), lambda: (
        box('Apricot ceramic indicator needle', (x, y - .042, z + .038), (.012, .013, .103), amber, .005),
        disc('Airflow gauge needle pin', (x, y - .045, z), .023, .019, bronze, (pi / 2, 0, 0)),
    ))


def duct():
    # Matching end collars carry a fixed glass back and a concentric lifting visor.
    barrel('Fixed acoustic rear liner', -.88, .89, .629, .045, jade, (-.12, .54))
    barrel('Fixed curved blue safety glass', -.891, .897, .615, .010, glass, (.45, pi / 2))
    barrel('Fixed rear gasket', -.91, .91, .619, .026, dark, (.447, .474), 8)
    for side in (-1, 1):
        x = side * .964
        barrel('Rounded bright chamber frame', x - .071, x + .071, .653, .089, pearl)
        barrel('Rubber seal tucked behind the chamber frame', x - .083, x + .083, .577, .022, dark)
        barrel('Incised champagne rim', x + side * .109 - .019, x + side * .109 + .019, .641, .035, bronze)
        box('Molded saddle under the annular frame', (x, 0, .987), (.290, .833, .455), pearl, .090)
        box('Celadon shoulder on the lower collar', (x, -.376, .980), (.257, .142, .219), jade, .050)
        for a in (.55, 1.40, 2.25, 3.00, 4.27, 5.15):
            disc('Recessed collar fastener', point(x + side * .134, a, .617), .022, .018, bronze, (0, pi / 2, 0))
    barrel('Bell-mouth intake lip', -1.429, -1.034, .476, .075, jade)
    barrel('Pale intake rim inset', -1.447, -1.397, .485, .065, pearl)
    for j in range(-4, 5):
        for i in range(-4, 5):
            y, dz = .079 * (i + (j % 2) * .5), .071 * j
            if y * y + dz * dz < .374 ** 2:
                tube('Folded aluminum honeycomb cell',
                     [(-1.373, y + .042 * cos(k * tau / 6 + pi / 6),
                       CENTER_Z + dz + .042 * sin(k * tau / 6 + pi / 6)) for k in range(7)], .0042, bronze)
    barrel('Exhaust fan cowling', 1.075, 1.452, .507, .089, pearl)
    barrel('Recessed exhaust bell', 1.148, 1.442, .425, .031, dark)
    barrel('Chamfered warm alloy exhaust rim', 1.450, 1.478, .490, .032, bronze)
    for a in (0, tau / 3, tau * 2 / 3):
        tube('Swept stationary motor support', [point(1.315, a + .28, .101), point(1.318, a + .22, .240),
             point(1.398, a, .404)], .018, dark)
    for r in (.185, .278, .368):
        tube('Radius wire on the exhaust guard', [point(1.459, k * tau / 56, r) for k in range(57)], .007, bronze)
    for a in (pi / 6, 5 * pi / 6, 3 * pi / 2):
        tube('Radial wire on the exhaust guard', [point(1.459, a, .087), point(1.459, a, .404)], .011, bronze)


def visor():
    angle = (1.48, pi + .075)
    barrel('Lift-up curved viewing screen', -.836, .836, .650, .011, glass, angle)
    for x in (-.883, .836):
        barrel('Rolled gleaming visor edge', x, x + .047, .666, .037, bronze, angle, 42)
    for a in (1.49, pi + .045):
        tube('Edge protector joining the visor hoops', [point(-.867, a, .657), point(.867, a, .657)], .019, jade)
    tube('Recessed insulated visor grip', [(-.181, -.664, 1.421), (-.146, -.693, 1.388),
         (.146, -.693, 1.388), (.181, -.664, 1.421)], .020, pearl)
    for x in (-.884, .884):
        for a in (1.58, 2.60):
            disc('Lift hinge pin on the visor quadrant', point(x, a, .65), .029, .031, dark, (0, pi / 2, 0))


def exhaust_rotor():
    disc('Swept fan nose cone', (1.331, 0, CENTER_Z), .108, .174, bronze, (0, pi / 2, 0))
    for index in range(8):
        a = index * tau / 8
        blade = [point(x, a + offset, r) for x, r, offset in
                 ((1.264, .082, -.18), (1.282, .267, -.19), (1.330, .391, .00),
                  (1.358, .401, .30), (1.344, .223, .47), (1.280, .088, .27))]
        panel = kit.mesh('Curved axial fan blade', blade, [tuple(range(len(blade)))], jade)
        solid = panel.modifiers.new('Formed blade gauge', 'SOLIDIFY')
        solid.thickness = .013
    disc('Pale rotor cap inset', (1.424, 0, CENTER_Z), .058, .032, pearl, (0, pi / 2, 0))


def copy_geometry(source, parent):
    copy = source.copy()
    bpy.context.collection.objects.link(copy)
    copy.animation_data_clear()
    copy.parent = parent
    copy.matrix_parent_inverse.identity()
    copy.matrix_basis = source.matrix_basis


def instrumented_scout():
    disc('Fixed vibration-isolated cradle collar', (0, 0, .892), .226, .189, bronze)
    disc('Turntable ring', (0, 0, 1.008), .192, .044, jade)
    cradle = component('TunnelScoutCradle', (0, 0, 1.325), lambda: (
        disc('Tapered load cell carrier', (0, 0, 1.126), .074, .196, bronze),
        disc('Rubber load cell cover', (0, 0, 1.220), .099, .048, dark),
        box('Low airframe support bridge', (0, 0, 1.241), (.57, .118, .043), bronze, .019),
        *(box('Captive rubber cradle jaw', (side * .225, 0, 1.247), (.102, .281, .048), dark, .023)
          for side in (-1, 1)),
    ))
    with bpy.data.libraries.load(str(SOURCE / 'survey-scout.blend'), link=False) as (_, imported):
        imported.collections = ['survey-scout']
    body, = imported.collections
    airframe = anchor('Scout airframe mount', (0, 0, 0))
    airframe.parent = cradle
    airframe.location.z = .083
    airframe.scale = (.794,) * 3
    fans = []
    for obj in sorted(body.objects, key=lambda obj: obj.name):
        if obj.instance_collection:
            fan = anchor(f'TunnelScoutRotor{len(fans) + 1}', (0, 0, 0))
            fan.parent, fan.location, fan.scale = airframe, obj.location, obj.scale
            for part in obj.instance_collection.objects:
                copy_geometry(part, fan)
            fans.append(fan)
        elif obj.type in {'MESH', 'CURVE', 'FONT'}:
            copy_geometry(obj, airframe)
    return cradle, fans


def telltale(index):
    x, y, z = .638, -.274 + index * .274, 1.69 + .051 * index
    tube('Fine airflow probe stand', [(x, y, .953), (x, y, z), (x + .029, y, z)], .008, bronze)
    disc('Visible round telltale ferrule', (x + .024, y, z), .024, .023, bronze, (0, pi / 2, 0))

    def ribbon():
        vertices = [(x + .028 + i * .055, y + side * (.027 - .003 * i), z + .016 * sin(i * 1.8))
                    for i in range(7) for side in (-1, 1)]
        panel = kit.mesh('Glazed fabric airflow ribbon', vertices, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(6)],
                         (amber, mint, amber)[index])
        solid = panel.modifiers.new('Thin woven tape', 'SOLIDIFY')
        solid.thickness = .004

    return component(f'TunnelTelltale{index + 1}', (x + .024, y, z), ribbon)


def motion(obj, axis, values, linear=False):
    for frame, value in values:
        obj.rotation_euler[axis] = value
        obj.keyframe_insert(data_path='rotation_euler', index=axis, frame=frame)
    bag = obj.animation_data.action.layers[0].strips[0].channelbag(obj.animation_data.action_slot)
    curve = next(curve for curve in bag.fcurves if curve.array_index == axis)
    for key in curve.keyframe_points:
        key.interpolation = 'LINEAR' if linear else 'BEZIER'
        key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'
    bpy.context.scene.frame_set(1)


def bench():
    console()
    needle = airflow_gauge()
    duct()
    lid = component('TunnelVisor', (0, 0, CENTER_Z), visor)
    rotor = component('TunnelAxialFan', (1.331, 0, CENTER_Z), exhaust_rotor)
    cradle, fans = instrumented_scout()
    ribbons = [telltale(i) for i in range(3)]
    tube('Back lighting inside the measurement chamber', [(-.884, .443, 1.755), (.884, .443, 1.755)], .016, mint)
    motion(lid, 0, [(1, 0), (17, 0), (45, -.895), (77, -.895), (109, 0), (LAST, 0)])
    motion(cradle, 2, [(1, 0), (140, 0), (174, .205), (227, -.185), (269, 0), (LAST, 0)])
    motion(cradle, 0, [(1, 0), (146, 0), (186, -.070), (232, .105), (269, 0), (LAST, 0)])
    spin = [(1, 0), (112, 0), (130, .6), (148, 3.1), (262, 25.7), (281, 28.5), (302, 29), (LAST, 29)]
    for i, fan in enumerate(fans):
        motion(fan, 2, [(frame, turn * tau * (1 if i == 0 else -1)) for frame, turn in spin], linear=True)
    motion(rotor, 0, [(frame, turn * tau * 2) for frame, turn in spin], linear=True)
    motion(needle, 1, [(1, -1.21), (113, -1.21), (145, .63), (190, 1.06), (242, .83),
                      (274, .67), (306, -1.21), (LAST, -1.21)])
    for index, ribbon in enumerate(ribbons):
        drift = [(frame, .085 + .087 * sin(frame * .30 + index)) for frame in range(149, 272, 5)]
        motion(ribbon, 1, [(1, 1.18), (113, 1.18), *drift, (304, 1.18), (LAST, 1.18)])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite', 'F3EADB', .37, .09)
    jade = rgb('Sea-glass jade satin enamel', '77A39A', .35, .14)
    ash = rgb('Ash service joinery', 'BC996C', .60, .04)
    stone = rgb('Fine mineral aggregate', 'CFC6B4', .74, .05)
    dark = rgb('Deep peacock ceramic instrument liner', '31504F', .46, .14)
    bronze = rgb('Brushed champagne frame hardware', 'BCAB8F', .35, .52)
    mint = rgb('Diffused laboratory indicator mint', 'BCF1D9', .30, .07, .72)
    amber = rgb('Honey-apricot gauge and test ribbon', 'E4A875', .39, .13)
    glass = rgb('Ice-blue polycarbonate safety glazing', 'ABD2D1', .13, .10)
    glass.diffuse_color = (*glass.diffuse_color[:3], .22)
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .22
    glass.surface_render_method = 'DITHERED'
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Scout Wind Tunnel', LAST, 24
    assembly = studio.assembly(COLLECTION, bench, (0, 0, 0))
    model.base.surface_materials.lay_out_uvs([assembly])
    studio.studio()
    camera = scene.camera
    focus = Vector((.018, -.005, 1.045))
    camera.location = (3.531, -7.8, 3.32)
    camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.ortho_scale = 3.79
    scene.render.resolution_x, scene.render.resolution_y = 1560, 1130
    scene.cycles.samples = 44
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.shading.color_type = 'MATERIAL'
                view.region_3d.view_location = focus
                view.region_3d.view_distance = 4.3
                view.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / f'{COLLECTION}.blend'), compress=True)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if args:
        output = Path(args[0])
        output.mkdir(parents=True, exist_ok=True)
        model.base.surface_materials.dress(bpy.data.materials, packed=True)
        for frame, name in ((66, 'Scout Wind Tunnel'), (204, 'Scout Airflow Test')):
            scene.frame_set(frame)
            scene.render.filepath = str(output / (name + '.png'))
            bpy.ops.render.render(write_still=True)
