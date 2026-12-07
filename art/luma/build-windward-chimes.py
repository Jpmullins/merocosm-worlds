"""Build the Windward listening sculpture and its contact-timed chime motions."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('windward_chime_modeling', SOURCE / 'build-architecture-kit.py')
arcade = module_from_spec(spec)
spec.loader.exec_module(arcade)
kit, studio = arcade.kit, arcade.model
box, disc, slab, letters = arcade.box, arcade.disc, arcade.slab, arcade.letters
tube = studio.equipment.tube
RECIPE = loads((SOURCE.parents[1] / 'src/shared/luma-windward-chimes.json').read_text())
HIT_Z = RECIPE['strikerHeight']
TOP = 2.657
PIPE_RADIUS = .328


def ring(name, x, y, z, radius, gauge, material):
    tube(name, [(x + radius * cos(tau * i / 48), y + radius * sin(tau * i / 48), z)
                for i in range(49)], gauge, material)


def frame():
    slab('Rounded aggregate listening dais', 0, 0, .048, 2.34, 1.73, .096, .409, stone)
    slab('Glazed lower bevel and shadow line', 0, .048, .108, 2.182, 1.47, .048, .374, jade)
    slab('Low-profile limestone surface', 0, .02, .136, 2.117, 1.428, .036, .363, stone)
    # The split uprights carry the bronze suspension ring in a rounded ash arch.
    profile = [(.663, .14), (.972, .14), (.956, .352), (.888, .642), (.859, 1.134),
               (.896, 1.838), (.819, 2.230), (.673, 2.505), (.492, 2.702), (.260, 2.805),
               (.135, 2.825), (.135, 2.625), (.276, 2.585), (.449, 2.459), (.563, 2.275),
               (.639, 2.085), (.659, 1.740), (.641, 1.215), (.601, .712), (.603, .347)]
    for side in (-1, 1):
        kit.extrusion('Laminated ash rising arch', profile, .172, wood,
                      lambda x, z, v: (side * x, .100 + v - .086, z), .051)
        kit.extrusion('Shaped porcelain foot around the ash post',
                      [(.556, .157), (.991, .157), (.998, .311), (.909, .483), (.777, .539), (.617, .498), (.550, .301)],
                      .29, pearl, lambda x, z, v: (side * x, .099 + v - .145, z), .068)
        tube('Continuous enamel fillet with an inset brass seam',
             [(side * x, -.011, z) for x, z in ((.754, .54), (.738, .97), (.766, 1.36), (.794, 1.796), (.757, 2.10),
              (.681, 2.313), (.553, 2.502), (.371, 2.669), (.220, 2.70))], .017, jade)
        for z in (.192, .303):
            disc('Countersunk post fastener', (side * .789, -.074, z), .038, .020, bronze, (pi / 2, 0, 0))
        # Metal braces carry the shallower front edge of the suspension ring.
        tube('Hand-bent bronze suspension brace',
             [(side * .762, .101, 2.371), (side * .578, -.015, 2.522), (side * .360, -.192, 2.713)],
             .030, bronze)
    slab('Enamel crown linking both curved uprights', 0, .101, 2.73, .63, .26, .174, .114, jade)
    ring('Brushed phosphor-bronze suspension hoop', 0, 0, TOP + .047, PIPE_RADIUS, .025, bronze)
    for angle in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
        tube('High-tension hooped crown tie', [(0, .106, 2.799), (.303 * cos(angle), .303 * sin(angle), 2.706)], .009, bronze)
    box('Small ceramic listening plaque', (0, -.438, .204), (.84, .059, .153), jade, .033)
    letters('LISTEN TO THE WIND', 0, -.470, .204, .052, pearl)
    disc('Engraved decorative limestone tally', (.750, -.433, .164), .084, .013, bronze)
    for j in range(3):
        box('Incised wave on the listening dais', (.75, -.465 + j * .023, .174), (.102 - abs(j-1) * .029, .004, .006), jade)


def bell_shell(x, y, top, bottom, radius, material):
    sections = [(bottom, radius + .009), (bottom + .027, radius + .009), (bottom + .047, radius),
                (top - .040, radius), (top - .008, radius - .004), (top, radius - .013),
                (top, radius - .022), (top - .033, radius - .010), (bottom + .034, radius - .010),
                (bottom, radius - .004)]
    segments = 40
    verts = [(x + r * cos(tau * i / segments), y + r * sin(tau * i / segments), z)
             for z, r in sections for i in range(segments)]
    faces = [(j * segments + i, j * segments + (i + 1) % segments,
              ((j + 1) % len(sections)) * segments + (i + 1) % segments, ((j + 1) % len(sections)) * segments + i)
             for j in range(len(sections)) for i in range(segments)]
    shell = kit.mesh('Hollow harmonic bronze pipe', verts, faces, material)
    for face in shell.data.polygons:
        face.use_smooth = True


def pipe(index, angle):
    x, y = PIPE_RADIUS * cos(angle), PIPE_RADIUS * sin(angle)
    top = (2.372, 2.361, 2.380, 2.335)[index]
    length = (.894, .690, .800, .664)[index]
    finish = (bronze, pale, copper, pale)[index]
    top_ring = TOP + .047
    disc('Bearing sleeve at the chime anchor', (x, y, top_ring), .044, .046, jade)

    def hardware():
        for dx in (-.027, .027):
            tube('Braided steel chime lanyard', [(x, y, TOP), (x + dx, y, top + .023),
                 (x + dx, y, top - .051)], .005, dark)
        bell_shell(x, y, top, top - length, .058, finish)
        for z in (top - .062, top - length + .073):
            ring('Thin lathed identifying band on the bronze pipe', x, y, z, .058, .006, jade)
        for dx in (-.037, .037):
            disc('Eyelet pin in a tubular chime', (x + dx, y - .035, top - .045), .012, .014, dark, (pi / 2, 0, 0))

    return studio.component(f'ChimePipe{index + 1}', (x, y, TOP), hardware)


def pendulum():
    tube('Striker line from the copper crown', [(0, .0, TOP), (0, 0, HIT_Z), (0, 0, 1.257)], .0085, dark)
    disc('Recessed elastomer striking rim', (0, 0, HIT_Z), .145, .042, dark)
    disc('Chamfered glazed ceramic strike weight', (0, 0, HIT_Z + .018), .132, .044, jade)
    disc('Polished bronze pendant pin', (0, 0, HIT_Z + .040), .048, .060, bronze)
    # A folded pear-shaped sail below the striker catches the moving air.
    outline = [(0, 1.284), (-.09, 1.23), (-.142, 1.116), (-.133, .998), (-.091, .915), (0, .875),
               (.091, .915), (.133, .998), (.142, 1.116), (.09, 1.23)]
    kit.profile('Folded bronze wind sail with a rounded lower tip', outline, 0, .023, copper, .008)
    tube('Raised seam down the wind sail', [(0, -.017, 1.245), (0, -.022, 1.106), (0, -.018, .936)], .009, bronze)
    disc('Wind sail grommet', (0, -.008, 1.228), .026, .020, jade, (pi / 2, 0, 0))


def sway(part, frames):
    for frame, x, y in sorted(frames):
        part.rotation_euler = (x, y, 0)
        part.keyframe_insert(data_path='rotation_euler', frame=frame)
    animation = part.animation_data
    curves = animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves
    for curve in curves:
        for key in curve.keyframe_points:
            key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'
    bpy.context.scene.frame_set(1)


def sculpture():
    frame()
    angles = [i * pi / 2 for i in range(4)]
    bells = [pipe(i, angle) for i, angle in enumerate(angles)]
    striker = studio.component('ChimeStriker', (0, 0, TOP), pendulum)
    end = RECIPE['lastFrame']
    stroke = [(1, 0, 0), (end, 0, 0)]
    bell_keys = [[(1, 0, 0), (end, 0, 0)] for _ in bells]
    for item in RECIPE['strikes']:
        hit, note = item['frame'], item['note']
        angle = angles[note]
        x, y = sin(angle), -cos(angle)
        stroke.extend((hit + dt, x * gain, y * gain) for dt, gain in
                      ((-13, -.043), (-4, .091), (0, .148), (5, .092), (12, -.030), (19, 0)))
        bell_keys[note].extend((hit + dt, x * gain, y * gain) for dt, gain in
                               ((-1, 0), (4, .042), (7, -.022), (11, .016), (16, -.008), (24, 0)))
    sway(striker, stroke)
    for bell, keys in zip(bells, bell_keys):
        sway(bell, keys)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    stone = rgb('Fine mineral aggregate', 'D3C8B4', .76, .03)
    wood = rgb('Ash service joinery', 'AF8763', .57, .03)
    pearl = rgb('Warm porcelain composite', 'F0E7D9', .34, .10)
    jade = rgb('Sea-glass jade satin enamel', '557F79', .34, .19)
    bronze = rgb('Brushed natural phosphor bronze', 'BE9B64', .38, .55)
    copper = rgb('Pale terracotta bronze', 'B78370', .36, .58)
    pale = rgb('Warm brushed champagne bell alloy', 'C6AC88', .32, .56)
    dark = rgb('Charcoal braided stainless steel', '364946', .52, .49)
    scene = bpy.context.scene
    scene.name = 'LUMA Windward listening chimes'
    scene.frame_end, scene.render.fps = RECIPE['lastFrame'], RECIPE['fps']
    assembly = studio.assembly('windward-chimes', sculpture, (0, 0, 0))
    arcade.surface_materials.lay_out_uvs([assembly])
    studio.studio()
    camera = scene.camera
    focus = Vector((0, -.015, 1.36))
    camera.location = (3.3, -7.0, 3.37)
    camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.ortho_scale = 3.66
    scene.render.resolution_x, scene.render.resolution_y = 1340, 1300
    scene.cycles.samples = 40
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
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'windward-chimes.blend'), compress=True)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if args:
        output = Path(args[0]).resolve()
        output.mkdir(parents=True, exist_ok=True)
        arcade.surface_materials.dress(bpy.data.materials, packed=True)
        scene.frame_set(34)
        scene.render.filepath = str(output / 'Windward Listening Chimes.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(output / 'Windward Listening Chimes.blend'), compress=True)
        bpy.ops.render.render(write_still=True)
