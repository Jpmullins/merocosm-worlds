"""Build the original LUMA outdoor kit and its editable Blender library."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
from subprocess import run
from tempfile import TemporaryDirectory
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
source = Path(__file__).resolve().parent
spec = spec_from_file_location('luma_kit', source / 'build-kit.py')
kit = module_from_spec(spec)
spec.loader.exec_module(kit)

bpy.ops.wm.read_factory_settings(use_empty=True)
porcelain = kit.material('Warm architectural porcelain', 'EFEBDE', .40)
sage = kit.material('Glazed sage', '91B9A9', .36, .11)
ink = kit.material('Dark sea-glass structural trim', '23484B', .43, .19)
champagne = kit.material('Brushed warm bronze', 'AF8B65', .41, .48)
wood = kit.material('Oiled ash seat and tabletop', 'B78359', .61)
beacon = kit.material('Diffuse warm path light', 'FFE4AE', .28, emission=1.1)
mulch = kit.material('Moist loam', '514A36', .92)
water = kit.material('Rainwater', '426F69', .18, .18)
silt = kit.material('Porous hydrology bed', '8D947C', .79)
bark = [kit.material('Serviceberry bark ' + str(i), color, .91) for i, color in enumerate(['725744', '8B6E55', '9D8067'])]
green = [kit.material('Serviceberry foliage ' + str(i), color, .78) for i, color in enumerate(['315D47', '467850', '5F8E56', '7A9E5A', '8BA866'])]
gold = [kit.material('Apricot foliage ' + str(i), color, .78) for i, color in enumerate(['59633A', '7B8847', '9EA155', 'C3A557', 'D8B465'])]
petals = [kit.material('Orchard blossom ' + str(i), color, .70) for i, color in enumerate(['C8826B', 'EAAA8A', 'FFD5AC'])]
reeds = [kit.material('Rain garden reed ' + str(i), color, .80) for i, color in enumerate(['486758', '628770', '8CA883'])]
lavender = kit.material('Lavender spires', '9881A6', .80)
daisies = kit.material('Pale meadow petals', 'F4D7AA', .81)


class Surface:
    """Batch small related shapes by finish for the in-engine instance pool."""

    def __init__(self):
        self.vertices = []
        self.faces = []

    def add(self, vertices, faces):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(index + offset for index in face) for face in faces)

    def finish(self, name, material, smooth=True):
        if self.faces:
            obj = kit.mesh(name, self.vertices, self.faces, material)
            if not smooth:
                for polygon in obj.data.polygons:
                    polygon.use_smooth = False
            return obj


def slab(name, x, y, z, width, depth, thickness, rounding, mat):
    outline = kit.rounded_outline(width, depth, rounding, 0)
    return kit.extrusion(name, outline, thickness, mat, lambda a, b, c: (x+a, y+b, z+c), min(.045, thickness*.24))


def tube(points, radii, sides=8, twist=.25):
    path = [Vector(p) for p in points]
    vertices = []
    for i, (point, radius) in enumerate(zip(path, radii)):
        tangent = (path[min(i+1, len(path)-1)] - path[max(0, i-1)]).normalized()
        side = tangent.cross(Vector((0, 1, .12))).normalized()
        up = tangent.cross(side).normalized()
        for j in range(sides):
            angle = tau*j/sides + i*twist
            vertices.append(point + radius*(side*cos(angle) + up*sin(angle)))
    faces = [tuple(reversed(range(sides)))]
    for i in range(len(path)-1):
        for j in range(sides):
            j1 = (j+1) % sides
            faces.append((i*sides+j, i*sides+j1, (i+1)*sides+j1, (i+1)*sides+j))
    faces.append(tuple(range((len(path)-1)*sides, len(path)*sides)))
    return vertices, faces


def leaf(surface, base, direction, width, bend):
    forward = Vector(direction)
    cross = forward.cross(Vector((.024, 0, 1))).normalized() * width
    up = cross.cross(forward).normalized()
    vertices = [base, base+forward*.37+cross, base+forward*.72+cross*.63, base+forward+up*bend,
                base+forward*.74-cross*.60, base+forward*.32-cross, base+forward*.51+up*width*.22]
    faces = [(6, a, (a+1) % 6) for a in range(6)]
    surface.add(vertices, faces)


def tree(is_apricot):
    rng = Random(917 if is_apricot else 433)
    palette = gold if is_apricot else green
    canopy = [Surface() for _ in palette]
    blossom = [Surface() for _ in petals]
    branches = [Surface() for _ in bark]
    height, radius = (3.65, 2.1) if is_apricot else (4.6, 1.84)
    stem = [(0, 0, 0), (-.105, .025, .49), (-.14, -.065, 1.07),
            (.03, -.07, 1.71), (.17, .17, 2.40), (.04, .22, height-.43)]
    vertices, faces = tube(stem, [.207, .125, .105, .09, .059, .009], 11, .13)
    trunk = kit.mesh('Flared, leaning central leader', vertices, faces, bark[1])
    trunk.data.materials.append(bark[0])
    trunk.data.materials.append(bark[2])
    for face in trunk.data.polygons:
        if face.index % 11 in (1, 8, 9):
            face.material_index = 1 if face.index % 11 == 9 else 2
    for i in range(10):
        a = i * 2.399963 + rng.uniform(-.27, .27)
        base_z = 1.06 + i * (.176 if is_apricot else .275)
        tip_z = min(height, base_z + rng.uniform(.95, 1.47))
        reach = radius * rng.uniform(.55, .97) * (1 - .038*i)
        ray, side = Vector((cos(a), sin(a), 0)), Vector((-sin(a), cos(a), 0))
        root = Vector((.012, .075, base_z))
        elbow = root + ray*reach*.42 + Vector((0, 0, .26))
        shoulder = root + ray*reach*.8 + side*.1 + Vector((0, 0, (tip_z-base_z)*.67))
        tip = Vector((reach*cos(a), reach*sin(a), tip_z))
        branches[i % 3].add(*tube([root, elbow, shoulder, tip], [.07, .048, .028, .006], 7))
        for j in range(4):
            start = elbow.lerp(shoulder, j*.29)
            tuft = tip + side*(j-1.45)*rng.uniform(.22, .43) - ray*rng.uniform(-.12, .55)
            tuft.z += rng.uniform(-.49, .48)
            kink = start.lerp(tuft, .54) + Vector((0, 0, .12))
            branches[j % 3].add(*tube([start, kink, tuft], [.026, .016, .004], 5))
            for k in range(31):
                angle = rng.uniform(0, tau)
                span = rng.uniform(.13, .59)
                origin = tuft + Vector((cos(angle)*span, sin(angle)*span, rng.uniform(-.40, .33)))
                angle += rng.uniform(-.64, .64)
                length = rng.uniform(.20, .43)
                direction = (cos(angle)*length, sin(angle)*length, rng.uniform(-.10, .13))
                tint = rng.choices(range(len(palette)), weights=(7, 15, 17, 12, 6) if i > 4 else (14, 17, 14, 9, 3))[0]
                leaf(canopy[tint], origin, direction, length*rng.uniform(.20, .34), rng.uniform(-.025, .075))
                if is_apricot and k % 9 == 0:
                    for petal in range(5):
                        turn = petal*tau/5
                        leaf(blossom[(j+i) % 3], origin + Vector((0, 0, .024)), (.093*cos(turn), .093*sin(turn), .018), .038, .015)
    for i, surface in enumerate(branches):
        surface.finish('Swept branches and forked twigs', bark[i])
    for i, surface in enumerate(canopy):
        surface.finish('Folded orchard leaves', palette[i], False)
    for i, surface in enumerate(blossom):
        surface.finish('Apricot petal clusters', petals[i], False)


def rain_garden():
    slab('Recycled ceramic rain garden body', 0, 0, .23, 5.1, 2.05, .46, .73, porcelain)
    slab('Recessed drain surround', 0, 0, .455, 4.86, 1.83, .097, .69, ink)
    slab('Soil and ochre gravel edge', 0, 0, .497, 4.62, 1.63, .076, .57, silt)
    slab('Reflecting shallow water', -.40, 0, .536, 3.63, 1.23, .028, .46, water)
    for x in (-2.02, 1.67):
        slab('Loam island for sedges', x, .04, .57, .86, 1.10, .10, .38, mulch)
    for x, y, height in [(-2.02, .03, .79), (-1.23, -.53, .57), (.96, .49, .81), (1.69, .025, 1.1), (1.99, -.26, .65)]:
        rng = Random(x)
        sprays = [Surface() for _ in reeds]
        for i in range(23):
            turn = i*2.399963
            base = Vector((x + rng.uniform(-.12, .12), y + rng.uniform(-.12,.12), .60))
            length = rng.uniform(.25, .77)*height
            leaf(sprays[i%3], base, (cos(turn)*length*.65, sin(turn)*length*.65, length), rng.uniform(.017,.044), -.026)
        for i, surface in enumerate(sprays):
            surface.finish('Folded sedge blades', reeds[i], False)
    for i in range(6):
        x = -1.33 + i*.45
        y = .08*sin(i*1.42)
        slab('Hand-laid stepping stone', x, y, .565, .30, .40, .065, .10, porcelain)
    for i in range(7):
        kit.box('Perforated overflow register', (2.02 + .044*i, -.43, .575), (.023,.18,.018), champagne, .003)


def pavilion():
    slab('Porous meeting terrace', 0, 0, .085, 6.2, 4.65, .17, .70, porcelain)
    slab('Terrazzo inset', 0, 0, .17, 5.8, 4.24, .045, .62, silt)
    # Two forked frames carry a gently crowned wing and exposed timber soffit.
    for side in (-1, 1):
        for edge in (-1, 1):
            points = [(side*2.20, edge*1.47, .21), (side*2.20, edge*1.47, 1.20),
                      (side*2.08, edge*1.45, 2.28), (side*1.83, edge*1.40, 2.79)]
            kit.mesh('Tapering pavilion column', *tube(points, [.137,.119,.091,.057], 12), sage)
            kit.disc('Bronze column shoe', (side*2.2, edge*1.47, .264), .175, .161, champagne)
    for i in range(13):
        x = -2.46 + i*.41
        lift = .36*(1-(x/2.65)**2)
        points = [(x, -1.86, 2.74+lift), (x, -1.35, 2.76+lift),
                  (x, 0, 2.86+lift), (x, 1.35, 2.76+lift), (x, 1.86, 2.74+lift)]
        kit.mesh('Laminated timber roof rib', *tube(points, [.048,.064,.075,.064,.048], 6), wood)
    for side in (-1, 1):
        panels = Surface()
        for i in range(12):
            x = -2.59 + i*.43
            points = [(along, side*y, 2.93+.36*(1-(along/2.65)**2)-.095*y*y/3.1)
                      for along in (x, x+.396) for y in (.11, .85, 1.51, 1.87)]
            panels.add(points, [(0,4,5,1), (1,5,6,2), (2,6,7,3)])
        kit_face = panels.finish('Porcelain daylight wing' if side < 0 else 'Sea-glass daylight wing', porcelain if side < 0 else sage)
        thick = kit_face.modifiers.new('Roof panel thickness', 'SOLIDIFY')
        thick.thickness = .051
    for y in (-1.22, 1.22):
        for x in (-1.25, 1.25):
            kit.box('Inset seat pedestal', (x, y, .39), (.25, .36, .43), ink, .08)
        slab('Curved ash seat', 0, y, .65, 3.5, .62, .16, .23, wood)
        for j in (-1, 0, 1):
            kit.box('Seat plank groove', (j*.79, y, .733), (.02, .49, .016), champagne, .004)
    slab('Communal table top', 0, 0, .90, 2.96, 1.02, .115, .45, porcelain)
    slab('Communal table leg', 0, 0, .51, 2.25, .29, .68, .13, sage)
    for x in (-2.27, 2.27):
        kit.box('Warm soffit light', (x, 0, 2.72), (.09, 1.58, .032), beacon, .014)


def path_light():
    kit.disc('Cast ceramic foot', (0, 0, .065), .213, .13, porcelain)
    kit.disc('Tapered sage path-light housing', (0, 0, .37), .145, .60, sage)
    kit.disc('Bronze heat-sink collar', (0, 0, .63), .153, .09, champagne)
    kit.disc('Amber 360° diffuser', (0, 0, .713), .140, .105, beacon)
    kit.disc('Rain-shed light cap', (0, 0, .79), .177, .065, ink)


def meadow_strip():
    slab('Low, rounded meadow stone', 0, 0, .082, 3.40, 1.33, .164, .55, silt)
    slab('Fine peat and moss', 0, 0, .153, 3.25, 1.19, .060, .52, mulch)
    blades = [Surface() for _ in reeds]
    flower_stems, florets, spikes = Surface(), Surface(), Surface()
    rng = Random(1485)
    for i in range(112):
        x = rng.uniform(-1.52, 1.52)
        y = rng.uniform(-.49, .49) * (1 - .55*(abs(x)/1.53)**3)
        height = rng.uniform(.115, .36)
        turn = rng.uniform(0, tau)
        base = Vector((x, y, .178))
        leaf(blades[i%3], base, (cos(turn)*height*.72, sin(turn)*height*.72, height), .035, -.047)
        if i % 5:
            continue
        tip = base + Vector((.03*cos(turn), .06*sin(turn), height + .24))
        flower_stems.add(*tube([base, base.lerp(tip,.6), tip], [.010, .007, .005], 4))
        for j in range(5):
            a = j*tau/5 + turn
            if i % 2:
                leaf(florets, tip, (.061*cos(a), .061*sin(a), .010), .020, -.006)
            else:
                leaf(spikes, tip - Vector((0, 0, j*.032)), (.029*cos(a), .029*sin(a), .036), .024, .006)
    for index, surface in enumerate(blades):
        surface.finish('Curved meadow foliage', reeds[index], False)
    flower_stems.finish('Tapered perennial stalks', reeds[0])
    florets.finish('Golden perennial clusters', daisies, False)
    spikes.finish('Lavender seed spikes', lavender, False)


models = {'serviceberry-tree': lambda: tree(False), 'apricot-tree': lambda: tree(True),
          'rain-garden': rain_garden, 'garden-pavilion': pavilion, 'path-light': path_light,
          'meadow-strip': meadow_strip}
with TemporaryDirectory(prefix='merocosm-luma-landscape-') as temporary:
    kit.OUTPUT = Path(temporary)
    for index, (name, build) in enumerate(models.items()):
        before = set(bpy.context.scene.objects)
        build()
        objects = [obj for obj in bpy.context.scene.objects if obj not in before]
        kit.export(name, objects)
        collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
        for obj in objects:
            for parent in list(obj.users_collection):
                parent.objects.unlink(obj)
            collection.objects.link(obj)
            obj.location.x += index*8
        run(['npx', '--yes', '@gltf-transform/cli@4.2.1', 'optimize', str(kit.OUTPUT / f'{name}.glb'),
             str(kit.LIBRARY / f'{name}.glb'), '--compress', 'false', '--instance', 'false',
             '--texture-compress', 'false', '--simplify', 'false', '--palette', 'false'], check=True)

bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_location = (20, 0, 0)
            view.region_3d.view_distance = 46
            view.region_3d.view_rotation = Vector((6, -14, 10)).to_track_quat('Z', 'Y')
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_overlays = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(source / 'landscape.blend'), compress=True)
