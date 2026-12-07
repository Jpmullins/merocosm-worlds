"""Sculpt a garden finch and a glazed bath with a shared perch and flight loop."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_finch_modeling', SOURCE / 'build-architecture-kit.py')
arcade = module_from_spec(spec)
spec.loader.exec_module(arcade)
kit, model = arcade.kit, arcade.model
box, disc, slab, letters = arcade.box, arcade.disc, arcade.slab, arcade.letters
bead, tube = model.equipment.bead, model.equipment.tube
WATER = .783
RIM = .865
LAST = 289


def lathe(name, profile, material, *, squash=.87, flutes=0, lining=None):
    segments = 72
    verts = []
    for z, radius in profile:
        for i in range(segments):
            angle = i * tau / segments
            r = radius * (1 + flutes * cos(6 * angle + .2))
            verts.append((r * cos(angle), squash * r * sin(angle), z))
    faces = [(j * segments + i, j * segments + (i + 1) % segments,
              ((j + 1) % len(profile)) * segments + (i + 1) % segments,
              ((j + 1) % len(profile)) * segments + i)
             for j in range(len(profile)) for i in range(segments)]
    obj = kit.mesh(name, verts, faces, material)
    if lining:
        obj.data.materials.append(lining)
    for face in obj.data.polygons:
        face.use_smooth = True
        if lining and 6 <= face.index // segments <= 11:
            face.material_index = 1
    return obj


def bath():
    slab('Scalloped limestone splash apron', 0, 0, .040, 1.98, 1.66, .08, .38, stone)
    lathe('Porcelain footing above the limestone', [(.080, .12), (.080, .485), (.101, .495), (.134, .456),
          (.187, .341), (.193, .115)], ivory)
    lathe('Recessed bronze seam at the foot of the stem', [(.132, .104), (.132, .391), (.157, .381),
          (.170, .349), (.17, .105)], rim_bronze)
    lathe('Fluted celadon pedestal', [(.17, .090), (.17, .342), (.217, .31), (.292, .245),
          (.421, .210), (.521, .248), (.611, .367), (.640, .393), (.65, .094)], celadon, flutes=.075)
    lathe('Hand-finished glazed porcelain basin', [(.568, .01), (.576, .34), (.604, .51), (.662, .681),
          (.721, .795), (.781, .882), (.821, .915), (.852, .895), (.863, .854), (.852, .813),
          (.827, .776), (.781, .721), (.738, .606), (.720, .345), (.713, .009)], ivory,
          flutes=.020, lining=tile)
    lathe('Thin brushed inlay just under the coping', [(.800, .888), (.811, .908), (.818, .914), (.822, .897)],
          rim_bronze, flutes=.020)
    # The colored floor gives the thin clear surface a visible depth.
    lathe('Shallow clear water', [(WATER - .009, .012), (WATER - .009, .73), (WATER, .731), (WATER, .013)],
          water, flutes=.016)
    for i in range(7):
        angle = i * tau / 7 + .2
        x, y = .223 * cos(angle), .201 * sin(angle)
        disc('Small bronze drain aperture in the pool', (x, y, .735), .018, .007, bronze_dark)
    for side in (-1, 1):
        angle = (1 if side == 1 else 3) * pi / 2
        tube('Flush glazed grip at the basin edge', [(x, .786 * sin(angle), .842 + .008 * cos(x * 10))
             for x in (-.146, -.090, 0, .090, .146)], .013, jade)
    plaque = box('Low inset ceramic bath plaque', (0, -.676, .117), (.546, .110, .112), celadon, .035)
    plaque.rotation_euler.x = radians(-11)
    letters('GARDEN FINCH', 0, -.735, .114, .054, ivory)
    for side in (-1, 1):
        pocket = disc('Inset pocket of damp planting soil', (side*.632, .371, .084), .167, .012, soil)
        pocket.scale.y = 1.205
        for idx in range(11):
            angle = idx * 2.4
            r = .034 + .0095 * idx
            bead('Small pale gravel in the sedge pocket',
                 (side*.632 + r*cos(angle), .371 + 1.15*r*sin(angle), .094), (.013, .010, .005),
                 stone if idx % 3 else celadon)
        for n in range(3):
            x, y = side * (.551 + .069 * n), .266 + .125 * n
            # Broad folded sedge leaves detail the shallow planting cutout in the base.
            leaf('Curved sedge blade set into the stone', (x, y, .090), (x + side * (.035 + .017 * n), y + .092, .220 + .024 * n),
                 .026, leaf_green if n % 2 else leaf_gold, .016)
            tube('Fine stem on the planting ledge', [(x, y, .081), (x + side * .009, y + .047, .145),
                 (x + side * .028, y + .065, .198)], .0034, leaf_green)


def leaf(name, start, tip, width, material, arch=.015, edge=None):
    a, b = Vector(start), Vector(tip)
    axis = (b-a).normalized()
    cross = Vector((0, 0, 1)).cross(axis)
    if cross.length < .1:
        cross = Vector((1, 0, 0))
    cross.normalize()
    verts = []
    stations = 7
    for j in range(stations):
        t = j / (stations - 1)
        center = a.lerp(b, t) + Vector((0, 0, arch * sin(pi*t)))
        span = width * max(.07, sin(pi * (t * .97 + .015))) ** .70
        for u in (-1, -.46, 0, .52, 1):
            verts.append(center + cross * u * span - Vector((0, 0, .24 * span * abs(u)**1.4)))
    faces = [(j*5+i, (j+1)*5+i, (j+1)*5+i+1, j*5+i+1)
             for j in range(stations-1) for i in range(4)]
    feather = kit.mesh(name, verts, faces, material)
    if edge:
        feather.data.materials.append(edge)
    for face in feather.data.polygons:
        face.use_smooth = True
        if edge and (face.index % 4 in (0, 3) or face.index // 4 == stations - 2):
            face.material_index = 1
    feather.modifiers.new('Thin shaped feather vanes', 'SOLIDIFY').thickness = .002


def torso_skin():
    recipe = [(-.155, .178, .037, .026), (-.132, .159, .063, .046), (-.084, .142, .075, .063),
              (-.020, .140, .083, .070), (.045, .145, .075, .058), (.104, .147, .064, .043),
              (.151, .153, .042, .031), (.184, .159, .022, .018), (.195, .161, .008, .009)]
    sites = 36
    verts = [(cos(tau * i / sites) * x, y, z + sin(tau * i / sites) * h)
             for y, z, x, h in recipe for i in range(sites)]
    faces = [(j*sites+i, (j+1)*sites+i, (j+1)*sites+(i+1)%sites, j*sites+(i+1)%sites)
             for j in range(len(recipe)-1) for i in range(sites)]
    faces.extend([tuple(reversed(range(sites))), tuple(range((len(recipe)-1)*sites, len(recipe)*sites))])
    body = kit.mesh('Sculpted compact finch torso', verts, faces, torso_finish)
    colors = body.data.color_attributes.new(name='Finch body plumage', type='FLOAT_COLOR', domain='POINT')
    cream = Vector(parchment.diffuse_color)
    tawny = Vector(flank.diffuse_color)
    headward = Vector(ochre.diffuse_color)
    green = Vector(sage_back.diffuse_color)
    for index, datum in enumerate(colors.data):
        row, rib = divmod(index, sites)
        chest = min(1, max(0, (sin(tau * rib / sites) + .52) / .70))
        crest = headward.lerp(green, min(1, row / 4))
        datum.color = cream.lerp(tawny, min(1, chest * 1.55)).lerp(crest, chest**2)
    for face in body.data.polygons:
        face.use_smooth = True
    bead('Short feathered collar at the base of the head', (0, -.123, .182), (.045, .059, .043), parchment, (-.22, 0, 0))
    # Layered flank streaks remain visible as the wings move away from the body.
    for side in (-1, 1):
        for i in range(7):
            x, y = side * (.060 + .006 * sin(i)), -.066 + i * .019
            leaf('Long soft ochre flank covert', (x, y, .119), (x + side*.006, y+.066, .097), .014,
                 parchment if i % 3 else ochre, .006, flank)


def bird_head():
    bead('Copper crown, forehead and rear nape', (0, -.146, .228), (.059, .070, .066), crown, (-.19, 0, 0))
    bead('Bright ivory throat feathers', (0, -.174, .189), (.039, .044, .032), parchment, (-.2, 0, 0))
    for side in (-1, 1):
        bead('Ivory cheek with a darker front edge', (side * .036, -.156, .205), (.022, .034, .028), parchment, (.12, 0, 0))
        bead('Black-brown contour around the glossy eye', (side*.048, -.177, .245), (.009, .015, .014), feather_dark)
        bead('Small domed chestnut iris', (side*.054, -.180, .245), (.006, .011, .011), iris)
        bead('Centrally polished black pupil', (side*.058, -.182, .245), (.004, .007, .007), black_eye)
        bead('Small cream eye glint', (side*.061, -.186, .249), (.0023, .0026, .0026), pearl)
        for i in range(3):
            leaf('Fine crown furrow', (side * (.019 + i*.008), -.169 + i*.010, .279 - i*.005),
                 (side * (.029 + i*.006), -.114 + i*.013, .278 - i*.006), .0085, crown_high, .002)
    vertices = [(-.022, -.205, .223), (.022, -.205, .223), (0, -.208, .245), (0, -.256, .218),
                (-.019, -.208, .221), (.019, -.208, .221), (0, -.198, .205), (0, -.254, .217)]
    kit.mesh('Short conical two-piece seed beak', vertices,
             [(0, 3, 2), (2, 3, 1), (1, 3, 0), (0, 2, 1),
              (4, 6, 7), (6, 5, 7), (4, 7, 5), (4, 5, 6)], beak)


def wing(side):
    bead('Rounded dark shoulder under the flight feathers', (side*.065, .015, .188), (.024, .066, .038), flank)
    for i in range(9):
        x = side * (.078 + .005 * i)
        y = -.036 + .013 * i
        leaf('Individually shaped primary', (x, y, .187 - .003*i),
             (side * (.104 + .015 * i), .212 - .007 * i, .134 - .002*i),
             .026 - .0012*i, feather_dark, .015, sage_back)
    for j in range(3):
        for i in range(6):
            x = side * (.075 + .012 * i + .008 * j)
            y = -.065 + .029 * j + .010 * i
            z = .210 - .007 * i - .009 * j
            leaf('Ochre-edged overlapping wing covert', (x, y, z), (x + side*.034, y+.083, z-.021),
                 .021 - j*.003, (sage_back, ochre, flank)[j], .009, parchment if j == 1 else flank)


def tail():
    for j in range(6):
        u = j - 2.5
        leaf('Forked charcoal tail feather', (.015*u, .117, .168), (.026*u, .319-.009*abs(u), .122 + .004*abs(u)),
             .017, feather_dark, .011, flank)
    for j in range(4):
        u = j - 1.5
        leaf('Copper tail covert', (.018*u, .114, .185), (.024*u, .239, .152), .014, sage_back, .007, crown_high)


def foot(side):
    x = side*.034
    tube('Fine ankle with a flexed hock', [(x, .024, .099), (x, .057, .062), (x, .016, .019)], .0056, feet)
    for toe in (-1, 0, 1):
        start = Vector((x, .018, .016))
        tip = Vector((x + toe * .025, -.033 + .012 * abs(toe), .007))
        tube('Three articulated forward toes', [start, start.lerp(tip, .55), tip], .0030, feet)
        tube('Dark curved seed-picking claw', [tip, tip + Vector((0, -.009, .002)), tip + Vector((0, -.013, -.006))], .0018, bronze_dark)
    tube('Rear gripping toe', [(x, .016, .016), (x + .009 * side, .044, .008), (x + .011 * side, .057, .005)], .0026, feet)


def keyed(obj, field, values):
    for frame, value in values:
        setattr(obj, field, value)
        obj.keyframe_insert(data_path=field, frame=int(frame))
    curves = obj.animation_data.action.layers[0].strips[0].channelbag(obj.animation_data.action_slot).fcurves
    for curve in curves:
        for key in curve.keyframe_points:
            key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'
    bpy.context.scene.frame_set(1)


def wakes():
    for index, first in enumerate((108, 132)):
        pivot = (0, .183, WATER + .008 + index * .001)
        ring = model.component(f'FinchWake{index+1}', pivot, lambda: tube(
            'Thin reflected edge of an expanding splash ripple',
            [(pivot[0] + .21*cos(tau*k/50), pivot[1] + .18*sin(tau*k/50), pivot[2]) for k in range(51)], .003, ripple))
        keyed(ring, 'scale', [(1, (.001,)*3), (first, (.001,)*3), (first+4, (.39, .39, .9)),
             (first+13, (.90, .90, .64)), (first+25, (1.67, 1.67, .055)), (first+29, (.001,)*3), (LAST, (.001,)*3)])
    x, y = .02, .19

    def spray():
        for angle, r, z, size in ((.3, .11, .079, .009), (1.15, .14, .113, .008), (2.01, .18, .093, .011),
                                  (2.5, .15, .054, .006), (3.6, .12, .14, .009), (4.2, .20, .084, .007),
                                  (5.57, .16, .061, .006)):
            bead('Small pale jade water droplet', (x + cos(angle) * r, y + sin(angle) * r, WATER + z),
                 (size, size, size*1.36), ripple)

    drops = model.component('FinchDroplets', (x, y, WATER + .002), spray)
    still = (.001,)*3
    keyed(drops, 'scale', [(1, still), (108, still), (111, (.53,.53,.63)), (115, (1.23,1.23,.95)),
          (123, (1.50,1.50,.16)), (126, still), (132, still), (135, (.63,.63,.63)),
          (139, (1.26,1.26,.88)), (147, (1.58,1.58,.11)), (151, still), (LAST, still)])


def finch():
    model.anchor('FinchBathOrigin', (0, 0, 0))
    track = model.anchor('FinchFlightTrack', (0, 0, 0))
    body = model.component('FinchBody', (0, 0, .135), torso_skin)
    head = model.component('FinchHead', (0, -.107, .181), bird_head)
    tail_fan = model.component('FinchTail', (0, .104, .155), tail)
    wings = [model.component(name, (side*.061, -.036, .182), lambda side=side: wing(side))
             for side, name in ((-1, 'FinchLeftWing'), (1, 'FinchRightWing'))]
    legs = [model.component(name, (side*.034, .025, .109), lambda side=side: foot(side))
            for side, name in ((-1, 'FinchLeftFoot'), (1, 'FinchRightFoot'))]
    model.attach(body, [head, tail_fan, *wings, *legs])
    model.attach(track, [body])
    notch = (0, .704, RIM)
    stages = [
        (1, notch, -18), (36, notch, -18), (47, (.009, .700, RIM-.006), -8),
        (55, (.062, .533, 1.052), -11), (64, (.058, .349, .935), -2),
        (73, (.013, .270, WATER-.025), 6), (105, (.023, .244, WATER-.024), 8),
        (145, (.002, .233, WATER-.016), 5), (156, (-.019, .235, WATER-.027), -11),
        (172, (-.155, .203, 1.251), -90), (185, (-.436, .316, 1.533), -124),
        (202, (-.410, .732, 1.568), -180), (218, (-.132, 1.007, 1.306), -256),
        (231, (.120, .864, 1.121), -310), (246, notch, -378), (LAST, notch, -378),
    ]
    keyed(track, 'location', [(frame, point) for frame, point, _ in stages])
    keyed(track, 'rotation_euler', [(frame, (0, 0, radians(yaw))) for frame, _, yaw in stages])
    keyed(body, 'rotation_euler', [(1,(0,0,0)),(43,(.19,0,0)),(54,(-.16,0,.03)),(73,(.10,0,0)),
          (91,(.16,0,0)),(108,(.22,-.12,-.06)),(116,(.04,.14,.09)),(128,(.21,.03,0)),
          (136,(.135,-.17,.04)),(145,(.087,.13,-.02)),(155,(.17,0,0)),(175,(-.11,.24,0)),
          (201,(-.04,.20,0)),(225,(.14,.17,0)),(247,(.17,0,0)),(256,(0,0,0)),(LAST,(0,0,0))])
    keyed(head, 'rotation_euler', [(1,(0,0,0)),(19,(.035,.04,.28)),(34,(.035,-.02,-.32)),(53,(.06,0,.04)),
          (76,(.147,0,-.21)),(94,(.54,0,.11)),(106,(.71,.02,0)),(114,(.12,-.13,.14)),
          (128,(.48,.05,-.05)),(137,(.31,-.19,.13)),(149,(.07,.09,-.18)),(165,(-.10,0,0)),
          (204,(.029,0,.09)),(239,(.10,.018,.09)),(260,(.04,0,.21)),(LAST,(0,0,0))])
    keyed(tail_fan, 'rotation_euler', [(1,(0,0,0)),(32,(.21,.13,0)),(50,(-.06,0,0)),(75,(.19,0,0)),
          (105,(.37,0,-.11)),(115,(.11,.08,.21)),(133,(.24,-.12,-.14)),(151,(.15,0,.06)),
          (173,(-.22,.19,0)),(212,(.12,.11,0)),(248,(.24,0,0)),(LAST,(0,0,0))])
    for side, moving_wing, leg in zip((-1, 1), wings, legs):
        wing_poses = [(1,(0,0,0)),(47,(0,0,0)),(53,(.03,side*.52,-side*.61)),(60,(0,-side*.19,-side*.45)),(71,(0,0,0))]
        for first in (108, 132):
            wing_poses.extend((first+f, (0, side * flap, -side * spread)) for f, flap, spread in
                             ((-6,.03,.08), (0,-.28,.39), (4,.38,.66), (7,-.36,.58), (11,.22,.37), (17,0,.05)))
        wing_poses.extend([(155,(0,0,0)),(161,(.09,side*.73,-side*.97))])
        for frame in range(165, 235, 4):
            up = (frame - 165) % 8 != 0
            wing_poses.append((frame,(.04, side*(.78 if up else -.51),-side*(.97 if up else 1.15))))
        wing_poses.extend([(237,(0,side*.34,-side*.59)),(247,(0,0,0)),(LAST,(0,0,0))])
        keyed(moving_wing, 'rotation_euler', wing_poses)
        keyed(leg, 'rotation_euler', [(1,(0,0,0)),(46,(0,0,0)),(55,(-.51,0,0)),(70,(0,0,0)),
              (154,(0,0,0)),(165,(-.61,0,0)),(210,(-.65,0,0)),(240,(.032,0,0)),(247,(0,0,0)),(LAST,(0,0,0))])
    wakes()


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm porcelain composite', 'F2EAD5', .33, .12)
    stone = rgb('Fine mineral aggregate', 'BFB39F', .72, .06)
    celadon = rgb('Sea-glass jade satin enamel', '83A49D', .32, .18)
    tile = rgb('Green and blue mineral pool glaze', '55978F', .27, .22)
    jade = rgb('Anodized deep jade drain', '28645C', .46, .15)
    rim_bronze = rgb('Burnished brass below the coping', 'BEA478', .35, .57)
    bronze_dark = rgb('Dark oxidized tool bronze', '654638', .59, .22)
    pearl = rgb('Pale ivory eye glint', 'FFF1D6', .2, .02, .15)
    leaf_green = rgb('Cerulean sedge leaf', '568267', .69)
    leaf_gold = rgb('Pale spring foliage', '91A760', .72)
    soil = rgb('Damp neutral brown planting soil', '71694C', .87, .04)
    parchment = rgb('Parchment cream breast feathers', 'EAD5AE', .61, .02)
    ochre = rgb('Warm amber throat feathers', 'CD9758', .53, .04)
    sage_back = rgb('Slate and green-grey saddle feathers', '64726B', .56, .08)
    flank = rgb('Warm smoky wing edge', '86765E', .65, .04)
    torso_finish = rgb('Shaded breast and saddle plumage', 'FFFFFF', .59, .04)
    pigments = torso_finish.node_tree.nodes.new('ShaderNodeVertexColor')
    pigments.layer_name = 'Finch body plumage'
    torso_finish.node_tree.links.new(pigments.outputs['Color'], torso_finish.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    crown = rgb('Copper finch crest', 'A8563D', .48, .08)
    crown_high = rgb('Warm russet feather shafts', 'BF744C', .55, .06)
    feather_dark = rgb('Deep plum-black flight feathers', '383C3F', .54, .07)
    iris = rgb('Polished chestnut iris', '875C36', .23, .17)
    black_eye = rgb('Glossy black pupil', '202126', .16, .15)
    beak = rgb('Coral seed beak', 'C08557', .37, .11)
    feet = rgb('Muted plum-brown feet', '795958', .59, .06)
    water = rgb('Thin clear glaze over shallow water', '9ED4C7', .18, .11)
    ripple = rgb('Pale green water droplets and ripple light', 'CAF4E7', .19, .10, .24)
    for clear, alpha in ((water, .27),(ripple,.57)):
        clear.diffuse_color = (*clear.diffuse_color[:3], alpha)
        clear.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = alpha
        clear.surface_render_method = 'DITHERED'
    scene = bpy.context.scene
    scene.name = 'LUMA Garden Finch'
    scene.frame_end, scene.render.fps = LAST, 24
    assemblies = [model.assembly('finch-birdbath', bath, (0, 0, 0)), model.assembly('garden-finch', finch, (0, 0, 0))]
    arcade.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    camera = scene.camera
    focus = Vector((0, .005, .63))
    camera.location = (3.14, -5.72, 3.21)
    camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.ortho_scale = 2.55
    scene.render.resolution_x, scene.render.resolution_y = 1480, 1180
    scene.cycles.samples = 46
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.shading.color_type = 'MATERIAL'
                view.region_3d.view_location = focus
                view.region_3d.view_distance = 2.9
                view.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'garden-finch.blend'), compress=True)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if args:
        output = Path(args[0]).resolve()
        output.mkdir(parents=True, exist_ok=True)
        arcade.surface_materials.dress(bpy.data.materials, packed=True)
        scene.frame_set(24)
        scene.render.filepath = str(output / 'Garden Finch Birdbath.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(output / 'Garden Finch and Birdbath.blend'), compress=True)
        bpy.ops.render.render(write_still=True)
        camera.location = (-2.75, 4.6, 2.45)
        focus = Vector((-.43, .49, 1.46))
        camera.rotation_euler = (focus - camera.location).to_track_quat('-Z', 'Y').to_euler()
        camera.data.ortho_scale = 1.15
        scene.frame_set(191)
        scene.render.filepath = str(output / 'Garden Finch Taking Flight.png')
        bpy.ops.render.render(write_still=True)
