"""Build the glazed Sky Garden lift, its counterweight and the supported planted terrace."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_sky_garden_modeling', SOURCE / 'build-architecture-kit.py')
arcade = module_from_spec(spec)
spec.loader.exec_module(arcade)
kit, model = arcade.kit, arcade.model
box, disc, slab, letters = arcade.box, arcade.disc, arcade.slab, arcade.letters
tube, bead = model.equipment.tube, model.equipment.bead
DESIGN = loads((SOURCE.parents[1] / 'src/shared/luma-sky-garden.json').read_text())
RISE, DECK, PORT = (DESIGN[key] for key in ('rise', 'deckY', 'portZ'))
LAST = 529


def trim(name, points, radius, mat):
    tube(name, points, radius, mat)
    for x, y, z in (points[0], points[-1]):
        bead(name + ' rounded end', (x, y, z), (radius, radius, radius), mat)


def door(name, side, y, level, height, mat):
    x = side * .432

    def leaf():
        for border in (-.376, .376):
            box(name + ' vertical glazed door frame', (x + border, y, level+.875), (.077, .105, 1.740), matte, .022)
        for z in (.051, 1.701):
            box(name + ' horizontal glazed door frame', (x, y, level+z), (.835, .105, .104), matte, .025)
        box(name + ' clear polycarbonate pane', (x, y, level+.875), (.690, .023, 1.560), glass, .021)
        box(name + ' ceramic toe plate', (x, y-.080, level+.158), (.730, .058, .245), mat, .035)
        box(name + ' fine centered meeting edge', (side*.023, y-.040, level+.863), (.026, .065, 1.61), bronze, .007)
        box(name + ' embossed brass caution strip', (x, y-.087, level+.785), (.607, .022, .056), copper, .012)
        for offset in (-.335, .335):
            disc(name + ' recessed hinge screw', (x + offset, y-.098, level+.222), .023, .019, bronze, (pi/2,0,0))
        box(name + ' glazed lintel seal', (x, y, level+height+.012), (.833, .095, .045), rubber, .012)

    return model.component(name, (x, y, level), leaf)


def landing(name, y, level, direction):
    slab(name + ' reinforced porcelain landing', 0, y, level-.092, 2.67, 1.57, .134, .11, pearl)
    slab(name + ' wear-resistant ash boarding surface', 0, y, level-.024, 2.48, 1.566, .048, .071, wood)
    for side in (-1, 1):
        x = side * 1.25
        for offset in (-.611, .613):
            box(name + ' rounded guard stanchion', (x, y + offset, level+.493), (.064, .079, .956), matte, .012)
        box(name + ' pale glass guard', (x, y, level+.471), (.027, 1.314, .743), glass, .016)
        trim(name + ' brass handrail', [(x, y-.713, level +1.025), (x, y+.713, level+1.025)], .029, bronze)
    edge = y - direction * .668
    box(name + ' tactile bronze threshold', (0, edge, level+.006), (1.91, .14, .028), bronze, .018)
    for i in range(17):
        disc(name + ' rounded threshold stud', ((i-8)*.099, edge, level+.022), .015, .009, copper)


def lift():
    slab('Limestone isolation plinth', 0, 0, .061, 3.65, 3.52, .122, .331, stone)
    slab('Recessed well lintel', 0, 0, .139, 3.31, 3.19, .067, .256, celadon)
    for side in (-1, 1):
        for y in (-1.291, 1.291):
            x = side * 1.460
            for i, (low, high) in enumerate(((.202, 3.24), (3.27, 6.51), (6.54, 9.61))):
                box('Flush-tooled porcelain lift shaft column', (x, y, (low+high)/2), (.247, .242, high-low),
                    pearl if i != 1 else pale, .061)
                box('Teal enamel inset along the shaft column', (x, y-.129, (low+high)/2), (.084, .024, high-low-.19), celadon, .013)
                disc('Bronze inspection cover at each structural joint', (x, y-.145, low+.122), .040, .020, bronze, (pi/2,0,0))
            slab('Bolted porcelain foot casting', x, y, .218, .462, .417, .253, .12, pearl)
            for offset in (-.138, .138):
                disc('Removable foundation fastener', (x+offset, y-.112, .350), .024, .015, bronze)
        for side_y in (-1, 1):
            for low, high in ((.42, 2.34), (2.40, 4.53), (4.60, 6.76), (6.85, 9.27)):
                x = side*1.435
                box('Inset transparent shaft glazing', (x, side_y*.622, (low+high)/2), (.021, 1.208, high-low), glass, .018)
                box('Champagne mullion beneath the panel', (x, side_y*.622, low), (.073, 1.208, .044), bronze, .010)
        x = side * 1.127
        box('Continuous stainless guide channel', (x, -.142, 4.79), (.105, .164, 9.22), bronze, .013)
        box('Charcoal running surface of the guide channel', (x-side*.054, -.142, 4.79), (.012, .099, 9.05), matte, .004)
        for z in (.834, 2.42, 4.0, 5.58, 7.16, 8.75):
            box('Guide channel stand-off', (side*1.216, -.142, z), (.322, .197, .125), celadon, .021)
        for z in (2.55, 4.83, 7.11, 9.31):
            box('Softly beveled lateral shaft crossmember', (side*1.394, 0, z), (.153, 2.697, .114), pearl, .028)

    for y, level in ((-1.292, 0), (1.292, RISE)):
        for side in (-1, 1):
            box('Porcelain door jamb with a flush reveal', (side*1.070, y, level+1.176), (.251, .199, 1.984), pearl, .052)
        box('Coved enamel lintel above the boarding door', (0, y, level+2.224), (2.28, .269, .290), celadon, .064)
        box('Low-glare lamp beneath the lintel', (0, y+(.143 if y > 0 else -.143), level+2.172), (1.51, .043, .038), opal, .013)
        if y < 0:
            letters('GARDEN LIFT', 0, y-.147, level+2.260, .119, pearl)
        else:
            text = letters('SKY GARDEN', 0, y+.148, level+2.260, .112, pearl)
            text.rotation_euler.z = pi
    for y, low, high in ((-1.283, 2.38, 9.48), (1.283, .38, 7.19)):
        for z in range(4):
            bottom = low + z*(high-low)/4
            top = low + (z+1)*(high-low)/4 - .055
            box('Full-height fixed shaft panel on the sealed face', (0, y, (top+bottom)/2), (2.58, .028, top-bottom), glass, .022)
            box('Fine bronze shaft transom', (0, y, top+.025), (2.70, .085, .068), bronze, .016)
    landing('Ground approach', -1.666, DECK, -1)
    landing('Upper approach', 1.666, RISE + DECK, 1)
    slab('Satin jade roof assembly', 0, 0, 9.670, 3.54, 3.25, .20, .287, celadon)
    slab('Round shoulder of the machinery cover', 0, 0, 9.796, 3.26, 3.04, .107, .225, pearl)
    slab('Porcelain service port on the roof', -.628, .16, 9.871, 1.40, 1.27, .08, .176, pale)
    for i in range(10):
        box('Tiny inset roof ventilation slot', (-1.09+i*.105, .155, 9.924), (.045, .72, .014), matte, .009)
    for index in range(3):
        box('Raised ground call panel indicator', (1.222, -1.399, .96 + index*.103), (.061, .024, .061),
            opal if index == 0 else celadon, .012)

    def carriage():
        slab('Car cabin isolation skirt', 0, 0, DECK-.084, 2.01, 1.89, .105, .213, matte)
        slab('Car cabin warm ash floor', 0, 0, DECK-.0225, 1.93, 1.84, .045, .183, wood)
        for side in (-1, 1):
            x = side*.969
            box('Cab glazed side return', (x, 0, DECK+1.026), (.048, 1.78, 1.69), glass, .063)
            trim('Ash padded cabin grab rail', [(x-side*.067,-.736,DECK+.917), (x-side*.067,.736,DECK+.917)], .029, wood)
            for y in (-.755,.755):
                box('Molded porcelain corner of the cabin', (x,y,DECK+1.045), (.109,.117,2.038), pearl, .029)
            for y in (-.29,.29):
                box('Car isolation shoe behind the glass', (side*1.06,y,DECK+.108), (.168,.234,.112), copper, .028)
        slab('Curved car roof shell', 0, 0, DECK+2.126, 2.14, 1.97, .173, .205, pearl)
        slab('Domed celadon car roof cap', 0, 0, DECK+2.246, 1.83, 1.77, .09, .228, celadon)
        box('Diffuse warm-white cabin ceiling', (0, 0, DECK+2.035), (1.02, .35, .04), opal, .031)
        box('Interior floor selection panel', (.922, -.557, DECK+1.244), (.068, .193, .375), matte, .043)
        for z, finish in ((1.14, pearl), (1.26, opal), (1.38, celestial)):
            disc('Raised cabin control', (.879, -.537, DECK+z), .036, .017, finish, (0,pi/2,0))

    def weight():
        box('Satin counterweight carriage and wear guides', (-1.080, -.286, RISE+1.205), (.224, .544, .868), matte, .052)
        for i in range(7):
            box('Individual copper counterweight plate', (-1.077, -.294, RISE+.890+i*.098), (.282, .569, .074), copper, .013)
        box('Jade counterweight guide cap', (-1.086, -.290, RISE+1.612), (.283, .441, .083), celadon, .022)

    cabin = model.component('SkyLiftCabin', (0, 0, 0), carriage)
    counterweight = model.component('SkyLiftCounterweight', (0, 0, 0), weight)
    ground, garden, front, back = [], [], [], []
    for label, pair, y, level, parent in (
        ('Ground', ground, -1.252, DECK, None), ('Garden', garden, 1.252, RISE+DECK, None),
        ('Front', front, -.908, DECK, cabin), ('Back', back, .908, DECK, cabin),
    ):
        for side, suffix in ((-1, 'Left'), (1, 'Right')):
            leaf = door('SkyLift'+label+suffix, side, y, level, 1.746, pearl if parent else celadon)
            if parent:
                model.attach(parent, [leaf])
            pair.append(leaf)
    motion(cabin, 'location', [(f, (0, 0, z)) for f,z in
          ((1,0),(82,0),(217,RISE),(327,RISE),(462,0),(LAST,0))])
    motion(counterweight, 'location', [(f, (0, 0, -z)) for f,z in
          ((1,0),(82,0),(217,RISE),(327,RISE),(462,0),(LAST,0))])
    for pair, phases in (
        (ground, ((1,0),(28,1),(61,1),(81,0),(462,0),(483,1),(510,1),(LAST,0))),
        (front, ((1,0),(28,1),(61,1),(81,0),(462,0),(483,1),(510,1),(LAST,0))),
        (garden, ((1,0),(217,0),(239,1),(302,1),(326,0),(LAST,0))),
        (back, ((1,0),(217,0),(239,1),(302,1),(326,0),(LAST,0))),
    ):
        for leaf, side in zip(pair, (-1,1)):
            rest = leaf.location.copy()
            motion(leaf, 'location', [(f, rest+Vector((side*opened*DESIGN['doorTravel'],0,0))) for f,opened in phases])


def motion(obj, channel, samples):
    for frame, value in samples:
        setattr(obj, channel, value)
        obj.keyframe_insert(data_path=channel, frame=frame)
    animation = obj.animation_data
    curves = animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves
    for curve in curves:
        for key in curve.keyframe_points:
            key.handle_left_type = key.handle_right_type = 'AUTO_CLAMPED'
    bpy.context.scene.frame_set(1)


def planter(x, y, index):
    slab('Drained celadon planter box', x, y, RISE+.459, 1.04, 1.16, .454, .191, celadon)
    slab('Weathered porcelain planter rim', x, y, RISE+.689, 1.125, 1.238, .076, .196, pearl)
    slab('Dark mineral planting substrate', x, y, RISE+.727, .913, 1.021, .039, .179, earth)
    rng = Random(2440 + index)
    for j in range(29):
        angle = j * 2.39996
        distance = .11 + .19 * (j % 6) / 6
        cx, cy = x + distance*cos(angle), y + distance*sin(angle)
        height = rng.uniform(.18, .74)
        length = rng.uniform(.110, .325)
        broad = j % 3 == index % 3
        z = RISE + .74
        tube('Fine spring leaf stem', [(cx, cy, z), (cx + length*.17*cos(angle), cy+length*.17*sin(angle), z+height*.56),
             (cx + length*.64*cos(angle), cy+length*.64*sin(angle), z+height)], .0048, foliage)
        vertices = []
        for k in range(7):
            t = k/6
            bend = length*(.38+t*.75)
            width = ((.062 if broad else .024)+.010*(j%3))*max(.07, sin(pi*t)**.74)
            for u in (-1,0,1):
                vertices.append((cx+bend*cos(angle)+u*width*sin(angle), cy+bend*sin(angle)-u*width*cos(angle),
                                  z+height*(.87+t*.27)+.060*sin(pi*t)-.023*abs(u)*sin(pi*t)))
        leaf = kit.mesh('Ridged terrace sedge leaf', vertices, [(3*k+i,3*(k+1)+i,3*(k+1)+i+1,3*k+i+1)
                for k in range(6) for i in (0,1)], foliage_light if j%3 else foliage)
        for face in leaf.data.polygons:
            face.use_smooth = True
        leaf.modifiers.new('Narrow stiff leaf gauge', 'SOLIDIFY').thickness = .0017
        if not j%7:
            for petal in range(5):
                a = petal*tau/5
                bead('Low pale spring flower in the terrace bed',
                     (cx+length*.64*cos(angle)+.026*cos(a), cy+length*.64*sin(angle)+.026*sin(a), z+height),
                     (.026,.021,.014), flower if index % 2 else violet, (0,0,a))


def terrace():
    for sx, sy in ((-1,-1),(-1,1),(1,-1),(1,1)):
        x, y = sx*2.55, sy*2.68
        slab('Stoned-planted footing of the terrace trestle', x, y, .081, 1.06, 1.01, .162, .23, stone)
        slab('Shaped porcelain footing collar', x, y, .210, .728, .713, .157, .167, pearl)
        box('Continuous timber core of the sky terrace column', (x,y,3.585), (.358,.390,6.86), wood, .052)
        for offset in (-.213, .213):
            trim('Rising glazed enamel fin in the terrace trestle', [(x+offset,y,.380), (x+offset,y,4.90),
                 (x+offset*1.49,y,6.222),(x+offset*1.65,y,6.963)], .060, celadon)
        trim('Bent champagne strut beneath the upper deck', [(x,y,4.315),(x-sx*.055,y-sy*.15,5.63),
             (x-sx*.771,y-sy*.61,6.703),(x-sx*.982,y-sy*.803,7.001)], .084, bronze)
    for y in (-2.68, 2.68):
        box('Glazed transverse garden bridge beam', (0,y,6.892), (6.83,.366,.251), celadon, .057)
    slab('Deep porcelain deck fascia', 0, 0, RISE+.069, 7.40, 7.994, .258, .62, pearl)
    slab('Smooth walkway across the sky deck', 0, 0, RISE+.194, 7.37, 8, .076, .577, stone)
    for i in range(27):
        y = (i-13)*.279
        box('Removable ash tread down the terrace spine', (0,y,RISE+.2205), (2.33,.261,.029), wood, .014)
    for side in (-1,1):
        for y in (-3.35,-2.20,-1.08,.03,1.18,2.30,3.42):
            box('Rounded bronze glass stanchion on the terrace edge', (side*3.525,y,RISE+.734), (.082,.096,1.01), bronze, .019)
            if y < 3.4:
                box('Clear sky terrace windscreen', (side*3.525,y+.566,RISE+.743), (.030,1.072,.810), glass, .022)
        trim('Continuous warm wood terrace rail', [(side*3.525,-3.49,RISE+1.272),(side*3.525,3.56,RISE+1.272)], .041, wood)
        trim('Flared front wing rail beside the boarding gap', [(side*3.51,-3.50,RISE+1.27),(side*2.86,-3.78,RISE+1.27),
             (side*1.47,-3.78,RISE+1.27)], .039, wood)
        for x in (side*1.53, side*2.76):
            box('Glazed raised parapet on the approach wing', (x,-3.70,RISE+.712), (1.16,.042,.871), glass, .023)
        for y in (-2.75,-.96,.89,2.67):
            planter(side*2.51,y, int((side+1)*42 + (y+3)*12))
    box('Far deck porcelain seat wall', (0,3.61,RISE+.656), (5.81,.478,.823), pearl, .108)
    slab('Wide honey ash cap on the seat wall', 0, 3.59, RISE+1.069, 5.85, .55, .095, .143, wood)
    box('Recessed deck garden wayfinding tile', (0,3.35,RISE+.526), (1.31,.053,.202), celadon, .044)
    letters('SKY GARDEN',0,3.314,RISE+.527,.096,pearl)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite','F1E8D7',.35,.12)
    pale = rgb('Pale cream gallery porcelain','DCDDD0',.46,.08)
    celadon = rgb('Sea-glass jade satin enamel','70978D',.34,.24)
    wood = rgb('Ash service joinery','B58E61',.61,.04)
    stone = rgb('Fine mineral aggregate','CDC4AC',.73,.04)
    bronze = rgb('Champagne satin guide hardware','C7AF88',.35,.61)
    copper = rgb('Soft apricot anodized hardware','CD8865',.40,.30)
    matte = rgb('Dark petrol lift hardware','304B4C',.51,.19)
    rubber = rgb('Smoked blue rubber travel seals','384849',.60,.04)
    celestial = rgb('Soft mint floor indicator','BEEDD6',.33,.04,.37)
    opal = rgb('Warm pearl diffused lens','FFF1CB',.37,.05,.49)
    glass = rgb('Pale blue transparent lift glazing','B9D9D3',.15,.09)
    glass.diffuse_color = (*glass.diffuse_color[:3], .18)
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .18
    glass.surface_render_method = 'DITHERED'
    earth = rgb('Draining garden gravel','716B4F',.91)
    foliage = rgb('Soft live green terrace sedge','5D805F',.70,.01)
    foliage_light = rgb('Fresh pale tips on the sedge','9AB986',.65,.02)
    flower = rgb('Faded apricot garden blooms','EBBC94',.53,.04)
    violet = rgb('Pale violet garden blooms','B998BE',.55,.02)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Sky Garden', LAST, 24
    assemblies = [model.assembly('sky-garden-lift', lift, (0,0,0)),
                  model.assembly('sky-garden-terrace', terrace, (0,PORT+DESIGN['terracePortZ'],0))]
    arcade.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((.78,3.80,4.93))
    camera = scene.camera
    camera.location = (18.0,-16.2,16.9)
    camera.rotation_euler = (focus - camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale = 18.2
    for lamp in (obj for obj in scene.objects if obj.type == 'LIGHT'):
        lamp.location *= 1.7
        lamp.location.y += 3
        lamp.rotation_euler = (focus-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.data.size *= 1.65
        lamp.data.energy *= 2.8
    scene.render.resolution_x, scene.render.resolution_y = 1620, 1220
    scene.cycles.samples = 42
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.shading.color_type = 'MATERIAL'
                view.region_3d.view_location = focus
                view.region_3d.view_distance = 17.8
                view.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'sky-garden.blend'), compress=True)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if args:
        output = Path(args[0]).resolve()
        output.mkdir(parents=True, exist_ok=True)
        arcade.surface_materials.dress(bpy.data.materials, packed=True)
        scene.frame_set(185)
        scene.render.filepath = str(output / 'LUMA Sky Garden.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(output / 'LUMA Sky Garden.blend'), compress=True)
        bpy.ops.render.render(write_still=True)
