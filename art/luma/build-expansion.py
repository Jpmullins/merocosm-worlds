"""Model the LUMA growing house, supply depot, and hilltop observatory."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_campus_modeling', SOURCE / 'build-campus.py')
campus = module_from_spec(spec)
spec.loader.exec_module(campus)
kit = campus.kit
box, disc = kit.box, kit.disc
slab, pipe, letters = campus.slab, campus.pipe, campus.letters


def beam(name, start, end, width, depth, mat):
    axis = Vector(end) - Vector(start)
    obj = box(name, Vector(start) + axis / 2, (width, depth, axis.length), mat, .018)
    obj.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    return obj


def ellipsoid(name, position, size, mat, tilt=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=position)
    obj = kit.add(name, bpy.context.object, mat)
    obj.scale = size
    obj.rotation_euler.y = tilt
    return obj


def arch_at(angle, y, inset=0):
    return ((3.89 - inset) * cos(angle), y, 2.03 + (1.54 - inset) * sin(angle))


def greenhouse(detail):
    slab('Cultivation court foundation', 0, 0, .085, 9, 6.48, .17, .42, white)
    slab('Greenhouse raised curb', 0, .06, .27, 8.12, 5.83, .24, .32, celadon)
    slab('Washable growing house deck', 0, .03, .396, 7.78, 5.5, .075, .2, interior)
    if detail:
        for i in range(21):
            y = -2.35 + i * .23
            box('Central aisle traction slot', (0, y, .437), (.98, .016, .009), shade, .004)
    bays = [-2.71, -1.62, -.53, .56, 1.65, 2.74]
    for y in (bays if detail else bays[::2] + bays[-1:]):
        pipe('Porcelain barrel vault rib', [arch_at(pi * i / 24, y) for i in range(25)], .087, white)
        for side in (-1, 1):
            box('Glazing frame upright', (side * 3.89, y, 1.18), (.12, .14, 1.72), white, .032)
            if detail:
                box('Cast foot with fixing plate', (side * 3.89, y, .47), (.25, .27, .16), celadon, .025)
    for i in range(9):
        a = pi * i / 8
        pipe('Continuous roof purlin', [arch_at(a, y, .027) for y in [-2.76, 2.79]], .042, silver)
    roof_finish = glazing if detail else cloud_glass
    for i in range(8):
        angles = [pi * (i + j / 4) / 8 for j in range(5)]
        points = [arch_at(a, y, .04) for y in [bays[0], bays[-1]] for a in angles]
        kit.mesh('Curved greenhouse roof light', points, [(j, j + 1, j + 6, j + 5) for j in range(4)], roof_finish)
    for side in (-1, 1):
        box('Continuous side glazing', (3.854 * side, .01, 1.19), (.023, 5.51, 1.67), roof_finish, .003)
        box('Side sill drainage rail', (3.891 * side, .01, .71), (.12, 5.56, .13), celadon, .035)
    for y in (bays[0], bays[-1]):
        angles = [pi * i / 24 for i in range(25)]
        kit.mesh('Glazed clerestory end panel', [arch_at(a, y, .058) for a in angles], [tuple(range(len(angles)))], roof_finish)
        for side in (-1, 1):
            box('Glazed gable side lite', (side * 2.56, y, 1.21), (2.56, .042, 1.62), roof_finish, .006)
            box('Gable frame rail', (side * 2.56, y, 2.025), (2.64, .10, .095), white, .017)
    campus.entry('GROWING HOUSE', 0, -2.88, celadon, detail, 2.24)
    if not detail:
        return
    for side in (-1, 1):
        for i in range(3):
            x, y = side * (2.01 + .43 * (i % 2)), -1.68 + 1.54 * i
            slab('Growing trough frame', x, y, .78, 1.62, 1.22, .17, .19, peach)
            slab('Coconut grow medium', x, y, .889, 1.43, 1.05, .064, .14, soil)
            for dx in (-.48, 0, .48):
                for dy in (-.30, .29):
                    z = 1.13 + .05 * sin(6 * (x + dx + y))
                    ellipsoid('Basil crown', (x + dx, y + dy, z), (.22, .18, .34), leaf if dy < 0 else young)
                    for a in (-1, 1):
                        ellipsoid('Tender broad leaf', (x + dx + a * .13, y + dy + .03, z + .03),
                                  (.10, .068, .28), young if a == side else leaf, a * .76)
            for dx in (-.64, .64):
                box('Grow tray support', (x + dx, y, .609), (.084, 1.08, .39), silver, .017)
            box('Irrigation overflow pipe', (x, y + .48, .732), (1.43, .058, .068), shade, .009)
    for y in (-1.72, 0, 1.72):
        beam('Warm-spectrum grow light', (-2.65, y, 2.13), (2.65, y, 2.13), .09, .09, warm)
    for x in (-3.25, 3.25):
        box('Exterior climate readout inset', (x, -2.765, .83), (.58, .07, .24), shade, .026)
        box('Climate readout live strip', (x, -2.806, .85), (.42, .012, .057), mint, .005)


def depot(detail):
    slab('Freight transfer apron', 0, 0, .088, 9, 6.46, .176, .42, interior)
    slab('Ceramic depot body', -.12, .62, 1.411, 8.76, 4.86, 2.53, .41, white)
    slab('Upper skylight plenum', .46, .64, 2.77, 7.36, 3.65, .40, .25, shade)
    slab('Floating wide cargo awning', -.09, -.14, 3.12, 8.82, 5.68, .24, .36, white)
    slab('Canopy enamel hem', -.09, -.14, 2.993, 8.59, 5.47, .078, .32, apricot)
    slab('Raised loading hall roof field', -.15, .69, 3.31, 8.14, 3.68, .15, .27, celadon)
    slab('Recessed roof daylight strip frame', -.79, .58, 3.43, 5.40, 1.48, .16, .25, shade)
    slab('Roof daylight strip glazing', -.79, .58, 3.517, 5.185, 1.29, .081, .21, blue_glass)
    for x in (-2.12, -.79, .54):
        box('Raised daylight strip divider', (x, .58, 3.565), (.055, 1.35, .060), silver, .012)
    for y in (-.91, 2.08):
        box('Ribbed roof grip seam', (-.79, y, 3.397), (5.84, .034, .018), silver, .005)
    box('Upper plant casing', (2.72, 1.15, 3.43), (2.1, 1.16, .38), celadon, .15)
    if detail:
        for i in range(9):
            box('Canopy plant intake slot', (2.09 + i * .155, .563, 3.46), (.056, .023, .135), shade, .009)
    for i, x in enumerate((-3.06, -1.30, .46)):
        box('Recessed parcel bay portal', (x, -1.802, 1.29), (1.58, .27, 2.14), shade, .08)
        box('Apricot sectional shutter backing', (x, -1.961, 1.36), (1.36, .055, 1.79), peach, .052)
        for n in range(14 if detail else 4):
            z = .546 + n * (1.688 / (14 if detail else 4))
            box('Insulated cargo shutter slat', (x, -1.999, z), (1.309, .046, .087 if detail else .34), apricot, .014)
        box('Dock bumper in recycled rubber', (x, -2.09, .41), (1.47, .24, .15), shade, .025)
        for dx in (-.71, .71):
            box('Protected shutter guide', (x + dx, -2.025, 1.35), (.103, .058, 1.93), silver, .019)
        if detail:
            letters(f'{i + 1:02d}', x, -2.042, 2.07, .22, shade)
            box('Parcel bay ready lamp', (x + .49, -2.04, 2.22), (.23, .043, .052), mint, .01)
            box('Apron guide marking', (x, -2.775, .181), (1.26, .63, .012), apricot, .005)
            for dx in (-.50, .50):
                box('Recessed apron traction grip', (x + dx, -2.745, .191), (.046, .46, .006), shade, .001)
    campus.entry('SUPPLY DEPOT', 2.73, -2.20, apricot, detail, 2.16)
    box('Entry fascia surround', (2.73, -1.83, 2.28), (2.54, .20, .61), celadon, .074)
    box('Dispatch office ribbon glass', (2.73, -1.951, 2.29), (2.25, .057, .374), blue_glass, .024)
    for x in (-4.17, 4.08):
        beam('Tapered canopy outer frame', (x, -2.75, .24), (x, -2.52, 2.995), .155, .18, white)
        disc('Anchored bumper collar', (x, -2.743, .44), .133, .41, celadon)
    if detail:
        for y in (-1.13, -.35, .43, 1.21, 1.99, 2.77):
            box('Service side split shadow reveal', (-4.51, y, 1.56), (.043, .028, 1.87), shade, .009)
            box('Folded side rain-screen joint', (4.269, y, 1.56), (.044, .032, 1.87), celadon, .009)
        for x in (-3.51, -2.2, -.89, .42, 1.73, 3.04):
            box('Covered transfer area task light', (x, -2.44, 2.942), (.77, .126, .05), warm, .016)
        letters('LOGISTICS   /   02', -1.01, -2.872, 3.15, .146, shade)


def drum_point(radius, a, z):
    return (radius * sin(a), -radius * cos(a) + .18, z)


def arc(name, radius, start, end, height, thickness, mat):
    pipe(name, [drum_point(radius, start + (end - start) * i / 36, height) for i in range(37)], thickness, mat)


def observatory(detail):
    slab('Accessible platform', 0, 0, .087, 9, 6.52, .174, .56, interior)
    for name, radius, height, thickness, mat in [
        ('Annular plinth', 3.08, .30, .23, celadon),
        ('Cylinder of optical lab', 2.94, 1.08, 1.54, white),
        ('Deep clerestory reveal', 2.968, 1.855, .48, blue_glass),
        ('Ceramic window header', 3.058, 2.115, .16, white),
        ('Azimuth rotation rail', 2.842, 2.232, .18, shade),
    ]:
        disc(name, (0, .18, height), radius, thickness, mat)
    campus.entry('SKY OBSERVATORY', 0, -2.735, blue, detail, 2.20)
    for i in range(0, 24, 1 if detail else 4):
        a = (i + .5) * pi / 12
        beam('Clerestory radial mullion', drum_point(2.988, a, 1.626), drum_point(2.988, a, 2.100),
             .068, .067, silver)
        if detail and i % 2 == 0:
            arc('Architectural fin between glazing bays', 2.971, a - .06, a + .06, .77, .035, celadon)
    arc('Low-glare clerestory ribbon', 3.069, -pi, pi, 2.113, .020, cold)
    # Leave a radial aperture through both sides of the dome so the optical instrument reads at a distance.
    shell_steps = 20 if detail else 11
    rise_steps = 10 if detail else 6
    for start, end in [(.259, pi - .259), (pi + .259, 2 * pi - .259)]:
        vertices = []
        for v in range(rise_steps + 1):
            latitude = (pi / 2 - .059) * v / rise_steps
            vertices.extend(drum_point(2.80 * cos(latitude), start + (end - start) * i / shell_steps,
                                       2.29 + 1.66 * sin(latitude)) for i in range(shell_steps + 1))
        stride = shell_steps + 1
        faces = [(row * stride + j, (row + 1) * stride + j, (row + 1) * stride + j + 1, row * stride + j + 1)
                 for row in range(rise_steps) for j in range(shell_steps)]
        shell = kit.mesh('Curved ceramic shutter shell', vertices, faces, white)
        solid = shell.modifiers.new('Molded ceramic wall thickness', 'SOLIDIFY')
        solid.thickness = .07
        for i in range(5 if detail else 3):
            a = start + (end - start) * (i / (4 if detail else 2))
            points = [drum_point(2.81 * cos(.058 + 1.449 * j / 24), a, 2.288 + 1.673 * sin(.058 + 1.449 * j / 24)) for j in range(25)]
            pipe('Dome shutter edge rail' if i in (0, 4 if detail else 2) else 'Dome ceramic panel seam',
                 points, .069 if i in (0, 4 if detail else 2) else .023, blue)
    disc('Telescope azimuth base', (0, .18, 2.43), .58, .34, shade)
    ellipsoid('Telescope elevation housing', (0, .21, 2.84), (.44, .47, .54), blue)
    tail, tip = Vector((0, .76, 2.69)), Vector((0, -1.88, 3.67))
    axis = (tip - tail).normalized()
    rotation = axis.to_track_quat('Z', 'Y').to_euler()
    disc('Reflector main telescope body', (tip + tail) / 2, .34, (tip - tail).length, white, rotation)
    disc('Blue protective objective collar', tip - axis * .065, .429, .198, blue, rotation)
    disc('Black flare baffle for objective', tip + axis * .039, .351, .072, shade, rotation)
    disc('Optical lens', tip + axis * .083, .289, .028, lens, rotation)
    if detail:
        for i in range(5):
            disc('Annular focus grip', tail + axis * (.28 + .083 * i), .369, .037, shade, rotation)
        for x in (-1.73, -1.28, 1.28, 1.73):
            box('Stair-free entry guide light', (x, -3.03, .205), (.22, .045, .035), cold, .007)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    white = rgb('Porcelain composite shell', 'ECEBDB', .31, .05)
    celadon = rgb('Celadon anodized hardware', '8AB1A1', .32, .21)
    interior = rgb('Pale quartz aggregate', 'BFC5B5', .86)
    shade = rgb('Soft charcoal rubber and floor grilles', '3D5455', .54, .12)
    silver = rgb('Satin warm aluminum', 'BAC6BE', .37, .42)
    peach = rgb('Apricot shutter backing', 'E6AC85', .40, .07)
    apricot = rgb('Satin apricot cargo enamel', 'DE986A', .30, .13)
    blue = rgb('Glacier blue enamel', '85ABCA', .32, .13)
    blue_glass = rgb('Petrol coated windows', '376771', .21, .47)
    cloud_glass = rgb('Blue-green gable sky reflection', 'A5C9C0', .27, .24)
    glazing = rgb('Lightly tinted greenhouse glazing', 'B4DBCB', .23, .07)
    glazing.surface_render_method = 'BLENDED'
    glazing.use_backface_culling = False
    glazing.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .22
    soil = rgb('Growing medium and moss', '4C5C39', .95)
    leaf = rgb('Mature basil leaves', '53834E', .62)
    young = rgb('Tender basil leaves', '8CAF57', .58)
    lens = rgb('Iridescent objective glass', '4FBDAD', .18, .6, .48)
    cold = rgb('Ice-blue architectural lamp', 'BAEAF2', .38, emission=1.2)
    mint = rgb('Mint status and safety lamp', 'A8F1D1', .39, emission=1.5)
    warm = rgb('Warm indirect area light', 'FFE6B8', .43, emission=1.4)
    campus.ivory = white
    campus.frame, campus.glass, campus.alloy = shade, blue_glass, silver
    campus.ink, campus.lamp = white, warm

    models = {'greenhouse': greenhouse, 'supply-depot': depot, 'observatory': observatory}
    with TemporaryDirectory(prefix='merocosm-luma-expansion-') as temporary:
        kit.OUTPUT = Path(temporary)
        finished = kit.OUTPUT / 'finished'
        finished.mkdir()
        for detail in (True, False):
            for asset, build in models.items():
                name = asset if detail else asset + '-overview'
                collection = bpy.data.collections.new(name)
                bpy.context.scene.collection.children.link(collection)
                view_layer = bpy.context.view_layer
                view_layer.active_layer_collection = view_layer.layer_collection.children[name]
                build(detail)
                objects = list(collection.objects)
                for obj in objects:
                    if obj.type == 'CURVE':
                        obj.data.resolution_u = 4 if detail else 1
                        obj.data.bevel_resolution = 1 if detail else 0
                    if not detail:
                        for modifier in obj.modifiers:
                            if modifier.type == 'BEVEL':
                                modifier.segments = 1
                kit.export(name, objects)
                collection.hide_viewport = True
                collection.hide_render = True
                run(['npx', '--yes', '@gltf-transform/cli@4.2.1', 'optimize',
                     str(kit.OUTPUT / f'{name}.glb'), str(finished / f'{name}.glb'), '--instance', 'false',
                     '--compress', 'false', '--simplify', 'false', '--texture-compress', 'false'], check=True)

        for i, asset in enumerate(models):
            collection = bpy.data.collections[asset]
            collection.hide_viewport = False
            collection.hide_render = False
            if i:
                group = bpy.data.objects.new(collection.name, None)
                collection.objects.link(group)
                for obj in list(collection.objects):
                    if obj != group:
                        obj.parent = group
                group.location.x = i * 10.5
        view_layer.active_layer_collection = view_layer.layer_collection.children['greenhouse']
        bpy.context.preferences.filepaths.save_version = 0
        bpy.data.scenes[0].name = 'LUMA campus expansion'
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'campus-expansion.blend'))
        for source in finished.glob('*.glb'):
            (kit.LIBRARY / source.name).write_bytes(source.read_bytes())
