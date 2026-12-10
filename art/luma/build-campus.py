"""Author the LUMA research, production and review campus in Blender."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_modeling', SOURCE / 'build-kit.py')
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
box, disc, profile = kit.box, kit.disc, kit.profile


def slab(name, x, y, z, w, d, height, radius, mat):
    outline = kit.rounded_outline(w, d, radius, 0)
    return kit.extrusion(name, outline, height, mat, lambda u, v, t: (x + u, y + v, z + t), .035)


def pipe(name, sequence, radius, mat):
    return kit.cable(name, sequence, radius, mat)


def letters(string, x, y, z, size, mat):
    data = bpy.data.curves.new(string, 'FONT')
    data.body = string
    data.size = size
    data.align_x = 'CENTER'
    data.align_y = 'CENTER'
    data.extrude = .002
    data.resolution_u = 3
    obj = bpy.data.objects.new('Wayfinding ' + string, data)
    bpy.context.collection.objects.link(obj)
    obj.location = (x, y, z)
    obj.rotation_euler.x = pi / 2
    data.materials.append(mat)
    return obj


def glazing(name, x, y, z, width, depth, height, count, detail):
    slab(name, x, y, z, width, depth, height, min(.36, depth / 4), glass)
    if not detail:
        return
    for j in range(count):
        dx = (j / (count - 1) - .5) * (width - .67)
        for side in (-1, 1):
            box('Anodized window mullion', (x + dx, y + side * (depth / 2 + .012), z),
                (.035, .039, height), alloy, .007)
    for side in (-1, 1):
        for j in range(4):
            dy = (j / 3 - .5) * (depth - .65)
            box('Side glazing mullion', (x + side * (width / 2 + .012), y + dy, z),
                (.035, .035, height), alloy, .007)


def entry(title, x, y, accent, detail, width=2.15):
    box('Deep entrance recess', (x, y + .02, .79), (width, .27, 1.48), frame, .083)
    box('Flush glazed sliding doors', (x, y - .125, .79), (width * .80, .055, 1.25), glass, .022)
    box('Ceramic entry canopy', (x, y - .21, 1.57), (width + .48, .68, .16), accent, .065)
    box('Threshold', (x, y - .32, .13), (width + .16, .81, .12), ivory, .045)
    if detail:
        box('Door split seam', (x, y - .16, .79), (.019, .018, 1.23), frame, .005)
        for offset in (-.09, .09):
            box('Door pull', (x + offset, y - .17, .81), (.021, .024, .22), alloy, .007)
        letters(title, x, y - .56, 1.59, .145, ink)
        for dx in (-width * .42, width * .42):
            box('Entry downlight', (x + dx, y - .39, 1.49), (.24, .17, .012), lamp, .004)


def roof_garden(x, y, z, w, d, detail):
    slab('Roof garden raised bed', x, y, z + .07, w, d, .14, .24, sage)
    slab('Roof planting surface', x, y, z + .153, w - .11, d - .10, .062, .20, foliage)
    if detail:
        for j in range(9):
            px = x + (j / 8 - .5) * (w - .26)
            for side in (-1, 1):
                obj = box('Roof groundcover tuft', (px, y + side * d * .22, z + .19 + .025 * sin(j)),
                          (.22, .20, .15 + .05 * cos(j)), foliage_highlight if j % 3 else foliage, .055)
                obj.rotation_euler.z = .31 * j


def research_hall(detail):
    slab('Research terrace', 0, 0, .13, 8.6, 6.1, .26, .65, sage)
    slab('Laboratory ground shell', 0, .26, .8, 7.7, 4.9, 1.21, .54, ivory)
    glazing('Continuous research observation glass', 0, .31, 1.59, 7.72, 4.96, .91, 13, detail)
    slab('Terrace overhang', 0, .24, 2.12, 8, 5.22, .22, .58, ivory)
    glazing('Setback upper gallery', .94, .52, 2.83, 5.55, 3.91, 1.31, 10, detail)
    slab('Upper roof shell', .94, .52, 3.56, 5.91, 4.25, .22, .40, ivory)
    roof_garden(.94, .60, 3.66, 4.81, 3.19, detail)
    roof_garden(-2.62, .45, 2.23, 1.76, 3.40, detail)
    entry('FIELD LAB', -.72, -2.23, sage, detail)
    if detail:
        for x in (-3.31, 3.31):
            box('Ceramic rain fin', (x, -2.26, 1.67), (.11, .43, 1.15), ivory, .034)
        for j in range(7):
            x = -1.19 + j * .69
            pipe('Roof shade bow', [(x, -.56, 3.80), (x, -.38, 4.08), (x, .54, 4.35),
                 (x, 1.45, 4.08), (x, 1.63, 3.80)], .037, alloy)
        box('Walkway edge light', (0, -2.83, .26), (5.91, .018, .022), lamp, .007)


def studio_hall(detail):
    slab('Terraced production plinth', 0, 0, .13, 8.77, 5.92, .26, .66, frame)
    slab('Production shell', 0, .14, 1.53, 7.56, 4.42, 2.62, .64, ivory)
    glazing('Wraparound production glazing', 0, .12, 1.83, 7.67, 4.50, 1.58, 13, detail)
    slab('Floating production crown', 0, .13, 2.92, 8.48, 5.26, .45, .78, sage)
    slab('Crown ceramic lip', 0, .13, 3.18, 8.10, 4.98, .15, .73, ivory)
    slab('Elevated skylight', 0, .25, 3.39, 4.58, 2.05, .37, .58, glass)
    entry('GAME STUDIO', .20, -2.16, peach, detail, 2.45)
    if detail:
        for side in (-1, 1):
            for j in range(5):
                x = side * (2.26 + j * .29)
                fin = [(-.082, .83), (.082, .83), (.095, 2.55), (.026, 2.65), (-.07, 2.45)]
                blade = profile('Louver blade', fin, -2.24, .35, alloy, .036)
                blade.location.x = x
        for x in (-1.76, -1.18, 1.32, 1.90):
            box('Skylight collar', (x, .25, 3.53), (.045, 2.04, .032), alloy, .009)
        box('Apricot inset panel', (-2.56, -2.48, 2.92), (1.40, .055, .19), peach, .024)
        box('Apricot inset panel', (2.56, -2.48, 2.92), (1.40, .055, .19), peach, .024)
        box('Canopy perimeter light', (0, -2.48, 2.80), (6.1, .025, .025), lamp, .007)


def commons_hall(detail):
    slab('Commons island', 0, 0, .12, 8.25, 6.21, .24, 1.04, frame)
    slab('Commons main volume', 0, .25, 1.07, 7.4, 5.34, 1.64, 1.11, ivory)
    glazing('Commons ribbon window', 0, .27, 1.59, 7.48, 5.44, .74, 12, detail)
    slab('Commons swept perimeter canopy', 0, .18, 2.11, 8.06, 5.82, .32, 1.27, ivory)
    disc('Atrium glazed drum', (0, .24, 2.62), 1.63, .89, glass)
    disc('Atrium ceramic roof', (0, .24, 3.10), 1.84, .19, sage)
    disc('Atrium skylight bezel', (0, .24, 3.21), 1.23, .080, ivory)
    disc('Atrium skylight glazing', (0, .24, 3.26), 1.12, .049, glass)
    entry('COMMONS', 0, -2.42, sage, detail, 2.48)
    if detail:
        for j in range(20):
            a = tau * j / 20
            box('Atrium vertical glazing strut', (1.63 * cos(a), .24 + 1.63 * sin(a), 2.62),
                (.046, .046, .87), alloy, .011)
        for side in (-1, 1):
            roof_garden(side * 2.62, .35, 2.26, 1.47, 3.48, detail)
            box('Entry direction marker', (side * 2.29, -2.53, 1.02), (.82, .053, .21), peach, .026)


def instrument_bench():
    slab('Recessed bench plinth', 0, 0, .08, 2.59, .97, .16, .19, frame)
    slab('Ceramic instrument cabinet', 0, 0, .54, 2.70, .97, .83, .22, ivory)
    slab('Sealed lab surface', 0, 0, 1.00, 2.85, 1.08, .15, .24, sage)
    for x in (-.91, -.31, .31, .91):
        box('Specimen drawer gasket', (x, -.492, .57), (.51, .021, .57), frame, .007)
        box('Drawn alloy drawer face', (x, -.512, .57), (.475, .029, .526), ivory, .012)
        box('Recessed drawer pull', (x, -.535, .68), (.20, .027, .040), alloy, .012)
        box('Sample indexing slit', (x, -.533, .43), (.108, .012, .024), sage, .004)
    disc('Optical bed plinth', (-.65, .06, 1.11), .32, .068, frame)
    disc('Specimen carousel', (-.65, .06, 1.163), .27, .061, alloy)
    for j in range(6):
        a = j * tau / 6
        x, y = -.65 + .177 * cos(a), .06 + .177 * sin(a)
        disc('Captive sample vial', (x, y, 1.233), .039, .122, sample if j % 2 else glass)
        disc('Sample cap', (x, y, 1.303), .043, .031, ivory)
    for dx in (-1.04, -.24):
        pipe('Optical gantry leg', [(dx, .28, 1.06), (dx, .27, 1.42), (dx, .08, 1.54)], .035, alloy)
    box('Optical gantry bridge', (-.64, .08, 1.54), (.91, .15, .117), ivory, .053)
    disc('Scanning head', (-.65, .08, 1.45), .098, .115, glass)
    disc('Scanner underside', (-.65, .08, 1.389), .057, .014, lamp)
    box('Instrument display enclosure', (.72, .25, 1.34), (.80, .134, .40), ivory, .057)
    box('Instrument display glass', (.72, .171, 1.34), (.696, .022, .308), glass, .007)
    letters('SAMPLE ARRAY', .72, .157, 1.408, .055, ink)
    for j in range(9):
        h = .03 + .070 * (1 + sin(j * .67)) / 2
        box('Spectral histogram segment', (.47 + j * .062, .155, 1.275 + h / 2), (.029, .005, h), lamp, .001)
    for j in range(4):
        disc('Touch selector', (.40 + j * .19, -.25, 1.087), .046, .023, peach if j == 0 else ivory)


def review_table():
    disc('Council table floor foot', (0, 0, .075), .85, .15, frame)
    disc('Ceramic central support', (0, 0, .53), .64, .82, ivory)
    disc('Graphite reveal below worktop', (0, 0, .93), 1.77, .10, frame)
    disc('Seamless round ceramic deck', (0, 0, 1.01), 1.84, .14, ivory)
    disc('Inlaid shared evidence surface', (0, 0, 1.087), 1.30, .022, glass)
    # Tool-free top plate splits and review stations align along the radial axes.
    for j in range(8):
        a = tau * j / 8
        port = box('Flush reviewer touch panel', (1.53 * cos(a), 1.53 * sin(a), 1.094), (.228, .335, .020), sage, .008)
        port.rotation_euler.z = a
        disc('Reviewer indicator', (1.39 * cos(a), 1.39 * sin(a), 1.11), .027, .012, lamp)
        slot = box('Seat index inlay', (1.72 * cos(a), 1.72 * sin(a), 1.085), (.098, .052, .009), peach, .003)
        slot.rotation_euler.z = a
    disc('Evidence lens bezel', (0, 0, 1.13), .48, .086, alloy)
    disc('Evidence lens inner rim', (0, 0, 1.18), .41, .028, sage)
    disc('Evidence lens center', (0, 0, 1.198), .36, .016, sample)
    for j in range(32):
        a = tau * j / 32
        marker = box('Evidence readout tick', (.67 * cos(a), .67 * sin(a), 1.104), (.030, .053, .008), lamp, .002)
        marker.rotation_euler.z = a


def waypoint():
    slab('Wayfinding foot', 0, 0, .067, .58, .36, .134, .078, frame)
    profile('Wayfinding cast ceramic spine', [(-.19, .14), (.19, .14), (.28, 1.22),
            (.20, 1.52), (-.21, 1.52), (-.29, 1.20)], 0, .28, ivory, .062)
    profile('Banded wayfinding face', kit.rounded_outline(.40, .78, .12, 1.06), -.15, .029, glass, .010)
    letters('LUMA', 0, -.169, 1.23, .092, ink)
    letters('CAMPUS', 0, -.169, 1.09, .064, ink)
    pipe('Directional chevron', [(-.083, -.172, .85), (0, -.172, .933), (.083, -.172, .85)], .011, lamp)
    box('Sign lower inset', (0, -.147, .389), (.264, .022, .10), peach, .008)


def seating():
    for x in (-.78, .78):
        slab('Bench shoe', x, 0, .06, .30, .68, .12, .10, frame)
        box('Curved pedestal', (x, .015, .26), (.24, .49, .43), alloy, .097)
    slab('Seat frame', 0, 0, .487, 2.28, .79, .16, .28, ivory)
    slab('Sage seat pad', 0, -.03, .572, 2.17, .68, .12, .25, fabric)
    profile('Supported back shell', kit.rounded_outline(2.19, .46, .17, .817), .295, .16, ivory, .044)
    profile('Inset back cushion', kit.rounded_outline(2.05, .32, .14, .817), .206, .082, fabric, .033)
    for x in (-.52, .52):
        pipe('Seat cover seam', [(x, -.285, .608), (x, -.024, .636), (x, .221, .603)], .005, sage)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Satin warm porcelain', 'EEEDE2', .31, .06)
    sage = rgb('Sea-glass enamel', '8DB6A5', .32, .10)
    glass = rgb('Tinted architectural glazing', '30595E', .26, .38)
    frame = rgb('Dark gasket and island trim', '284344', .58)
    alloy = rgb('Satin anodized aluminum', 'B7C0B7', .37, .62)
    peach = rgb('Apricot entrance accent', 'E8AB84', .47)
    lamp = rgb('Warm light channel', 'D6F5D7', .40, emission=.9)
    ink = rgb('Legible wayfinding', 'F7F3DC', .55, emission=.4)
    foliage = rgb('Roof garden foliage', '4E7860', .78)
    foliage_highlight = rgb('Fresh roof foliage', '79A177', .74)
    sample = rgb('Apricot inspection insert', 'E1B086', .28, .10)
    fabric = rgb('Sage woven upholstery', '688F85', .82)
    tau = 2 * pi
    buildings = {'research-hall': research_hall, 'studio-hall': studio_hall, 'commons-hall': commons_hall}
    models = {**{name: (lambda fn=fn: fn(True)) for name, fn in buildings.items()},
              **{name + '-overview': (lambda fn=fn: fn(False)) for name, fn in buildings.items()},
              'instrument-bench': instrument_bench, 'review-table': review_table,
              'campus-waypoint': waypoint, 'waiting-bench': seating}

    with TemporaryDirectory(prefix='merocosm-luma-campus-') as temporary:
        kit.OUTPUT = Path(temporary)
        finished = kit.OUTPUT / 'finished'
        finished.mkdir()
        for name, build in models.items():
            before = set(bpy.context.scene.objects)
            build()
            objects = [obj for obj in bpy.context.scene.objects if obj not in before]
            bpy.ops.object.select_all(action='DESELECT')
            for obj in objects:
                obj.select_set(True)
                bpy.context.view_layer.objects.active = obj
            bpy.ops.object.convert(target='MESH')
            kit.export(name, bpy.context.selected_objects)
            collection = bpy.data.collections.new(name)
            bpy.context.scene.collection.children.link(collection)
            for obj in list(bpy.context.selected_objects):
                for parent in list(obj.users_collection):
                    parent.objects.unlink(obj)
                collection.objects.link(obj)
            collection.hide_viewport = True
            run(['npx', '--yes', '@gltf-transform/cli@4.2.1', 'optimize', str(kit.OUTPUT / f'{name}.glb'),
                 str(finished / f'{name}.glb'), '--instance', 'false', '--compress', 'false',
                 '--simplify', 'false', '--texture-compress', 'false'], check=True)

        bpy.data.collections['research-hall'].hide_viewport = False
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'campus.blend'))
        for source in finished.glob('*.glb'):
            (kit.LIBRARY / source.name).write_bytes(source.read_bytes())
