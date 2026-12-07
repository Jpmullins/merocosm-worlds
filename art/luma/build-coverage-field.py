"""Author the Survey Range's 24 ceramic reflectance tiles and their reading indicators."""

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
spec = spec_from_file_location('luma_coverage_modeling', SOURCE / 'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
slab, tube, letters = base.slab, base.tube, base.letters
design = loads((SOURCE.parents[1] / 'src/shared/luma-coverage-field.json').read_text())
columns, rows, spacing = (design[key] for key in ('columns', 'rows', 'spacing'))
last_frame = 193
pivot_z = .736


def box(name, center, size, material, edge, segments=1):
    obj = base.box(name,center,size,material,edge)
    if edge:
        obj.modifiers['Soft edge'].segments = segments
    return obj


def disc(name, center, radius, depth, material, turn=(0,0,0), segments=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=segments, radius=radius, depth=depth,
                                        location=center, rotation=turn)
    obj = kit.add(name, bpy.context.object, material, min(depth * .22, .012))
    obj.modifiers['Soft edge'].segments = 1
    return obj


def index_at(slot):
    row, column = divmod(slot, columns)
    return ((column - (columns - 1) / 2) * spacing, (row - (rows - 1) / 2) * spacing)


def leaf(x, y):
    slab('Ceramic instrument leaf with sealed edges', x, y, pivot_z, 1.46, 1.16, .082, .135, dark)
    slab('Slip-cast porcelain calibration face', x, y, pivot_z + .052, 1.391, 1.093, .038, .115, cream)
    slab('Sea-glass recorded face', x, y, pivot_z - .052, 1.391, 1.093, .038, .115, teal)
    disc('Continuous captive stainless axle', (x, y, pivot_z), .046, 1.70, bronze, (0, pi / 2, 0))
    for i in range(4):
        for j in range(4):
            box('Sintered calibration color chip', (x - .345 + i * .23, y - .345 + j * .23, pivot_z + .075),
                (.222, .222, .012), (warm_white, carbon)[(i + j) % 2], .003)
    for side in (-1, 1):
        box('Fine apricot registration bar', (x + side * .548, y, pivot_z + .073), (.097, .552, .016),
            apricot, .014)
        for end in (-1, 1):
            disc('Aperture reference point', (x + side * .545, y + end * .391, pivot_z + .076),
                .038, .013, dark)
    check = [(x + u, y - v, pivot_z - .075) for u, v in ((-.302,-.015),(-.090,-.222),(.326,.225))]
    tube('Opal inlaid reading check', check, .046, mint)
    for side in (-1, 1):
        box('Recorded face registration bar', (x + side * .519, y, pivot_z - .075), (.045, .482, .015), mint, .014)


def equipment(x, y, slot):
    slab('Limestone foot beneath the calibration cradle', x, y, .157, 1.99, 1.72, .11, .245, stone)
    slab('Terracotta shadow reveal along the service rim', x, y, .227, 1.91, 1.56, .071, .207, apricot)
    for side in (-1, 1):
        support = x + side * .833
        outline = [(-.640,.277),(.637,.277),(.618,.406),(.350,.526),(.205,.759),
                   (.109,.828),(-.117,.828),(-.235,.733),(-.370,.526),(-.615,.411)]
        kit.extrusion('Tapered porcelain yoke outside the swept leaf', outline, .186, cream,
                      lambda depth, height, delta: (support + delta,y + depth,height), .034)
        disc('Satin bronze bearing collar', (support + .108 * side, y, pivot_z), .121, .044, bronze, (0, pi/2, 0))
        disc('Turquoise captive bearing cap', (support + .137 * side, y, pivot_z), .073, .023, teal, (0, pi/2, 0))
        for corner in (-1, 1):
            disc('Four flush anchor screws', (x + .845 * side, y + .587 * corner, .395), .025, .020, dark)
    box('Ash access handle below the calibration card', (x, y-.594, .286), (.660, .131, .084), ash, .024)
    panel = box('Porcelain tile number plate', (x, y-.781, .277), (.420, .154, .119), teal, .023)
    panel.rotation_euler.x = pi / 7
    letters(f'{slot+1:02d}',x,y-.869,.288,.106,warm_white)


def plant(x, y, height, rng):
    petal = rng.choice((green, green, sage))
    for branch in range(5):
        angle = rng.random() * tau
        lean = .09 + rng.random() * .14
        size = height * (.48 + rng.random() * .63)
        dx, dy = lean * cos(angle), lean * sin(angle)
        stem = [(x,y,.370),(x+dx*.25,y+dy*.25,.373+size*.45),(x+dx,y+dy,.38+size)]
        across = .013 + rng.random() * .013
        points = [(u + sign * across * (1 - index*.38) * sin(angle),
                   v - sign * across * (1 - index*.38) * cos(angle), h)
                  for index, (u, v, h) in enumerate(stem) for sign in (-1,1)]
        kit.mesh('Tapered carex blade',points,[(0,1,3,2),(2,3,5,4)],petal)
        if branch == 1:
            buds = rng.choice((sage, peach, warm_white))
            disc('Small flower head in the rain edge', stem[-1], .021, .018, buds, segments=7)


def field():
    slab('Honed mineral edge under the calibration court', 0,0,.061,17.66,11.29,.122,.465,stone)
    slab('Recessed permeable graphite joints below the working surface', 0,0,.119,17.51,11.14,.057,.420,dark)
    slab('Frosted celadon mineral surface of the calibration court', 0,0,.154,16.00,10.98,.072,.38,jade)
    for x in (-8.30, 8.30):
        slab('Porcelain coping around planted drainage strip',x,0,.246,.83,10.43,.232,.323,cream)
        slab('Dark rain-garden gravel',x,0,.365,.639,10.22,.044,.234,gravel)
        rng = Random(811 + int(x))
        for index in range(37):
            plant(x + rng.uniform(-.185,.185), -4.89 + index * .269,
                  .12 + rng.random() * .23, rng)
        for y in (-3.99, 0, 3.99):
            for rib in range(4):
                box('Slotted bronze rain-channel cross drain', (x,y+(rib-1.5)*.039,.391),
                    (.681,.020,.018),bronze,.004)

    for y in (-5.485, 5.485):
        slab('Pale ash approach and inspection strip',0,y,.200,16.19,.297,.092,.142,ash)
        for slot in range(36):
            x = (slot - 17.5) * .437
            box('Routed seam in the inspection strip', (x,y,.250), (.015,.255,.018), dark,.004)
            if slot in (0, 35):
                disc('Countersunk brass cap at the walkway corner', (x,y,.264), .038,.017,bronze)

    for row in range(rows-1):
        y = (row - (rows - 2)/2)*spacing
        box('Recessed power and data trough between tile rows', (0,y,.199), (15.69,.153,.052),dark,.016)
        for index in range(36):
            x = (index-17.5)*.423
            box('Flush striped satin grille across the trough',(x,y,.228),(.387,.141,.033),bronze,.005)

    for side in (-1,1):
        y = side * 5.17
        slab('Porcelain grip rail for the approach strip',0,y,.274,4.40,.242,.147,.116,cream)
        slab('Inset indigo title plaque',0,y,.471,2.49,.111,.306,.052,dark)
        if side < 0:
            letters('LUMA  /  COVERAGE FIELD',0,y-.072,.482,.122,warm_white)
        for x in (-1.571,1.571):
            box('Dual amber inlay marking the edge of the sensor court',(x,y,.374),(.263,.099,.056),apricot,.022)
    for x in (-7.74,7.74):
        for y in (-4.96,4.96):
            for d in (-.16,.16):
                disc('Warm-white flush corner guide',(x,y+d,.211),.075,.051,mint)

    for slot in range(columns * rows):
        x, y = index_at(slot)
        equipment(x, y, slot)
        origin = (x,y,pivot_z)
        node = model.component(f'CoverageTile{slot+1:02d}', origin, lambda: leaf(x,y))
        row, column = divmod(slot,columns)
        delay = round(24 * (row * design['rowDelay'] + column * design['columnDelay']))
        model.keys(node, 'rotation_euler', [(1,(0,0,0)), (18+delay,(0,0,0)), (31+delay,(pi,0,0)),
                   (116+delay,(pi,0,0)),(128+delay,(tau,0,0)),(last_frame,(tau,0,0))])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material = kit.material
    warm_white = material('Warm optical ceramic', 'FFF5E5', .48,.02)
    cream = material('Porcelain cradles', 'E7DBC5', .42,.03)
    stone = material('Sandstone composite plinth','C7B89D',.74,.03)
    jade = material('Frosted sage mineral court','AABCAD',.75,.04)
    teal = material('Deep celadon enamel','206F66',.39,.09)
    carbon = material('Dark optical ceramic','222C36',.45,.02)
    dark = material('Graphite instrument paint','324647',.54,.09)
    bronze = material('Pale satin bronze','BEA985',.38,.58)
    apricot = material('Apricot color registration enamel','D59270',.47,.10)
    ash = material('Oiled ash inspection planks','CC9C6A',.51,.05)
    gravel = material('Loamy rain-garden gravel','5C5441',.86,.01)
    green = material('Bright carex','728A59',.69,.02)
    sage = material('Silver blade tips','ADC08B',.68,.01)
    peach = material('Pale coral blossoms','ECBEA1',.52,.01)
    mint = material('Pale mint optical inlay','DFF8D6',.37,.02,.19)
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA Survey Coverage Field',24,last_frame
    assemblies = [model.assembly('survey-coverage-field',field,(0,0,0))]
    base.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    center = Vector((0,0,.2))
    camera = scene.camera
    camera.location = (18,-24,23)
    camera.rotation_euler = (center-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale = 21.1
    for lamp in (light for light in scene.objects if light.type == 'LIGHT'):
        lamp.location *= 2.35
        lamp.data.energy *= 4.0
        lamp.data.size *= 1.85
        lamp.rotation_euler = (center-lamp.location).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 1620, 1170
    scene.cycles.samples = 26
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                view = area.spaces.active
                view.shading.color_type = 'MATERIAL'
                view.region_3d.view_location = center
                view.region_3d.view_distance = 22
                view.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'coverage-field.blend'), compress=True)
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    if args:
        output = Path(args[0]).resolve()
        output.mkdir(parents=True,exist_ok=True)
        base.surface_materials.dress(bpy.data.materials, packed=True)
        scene.frame_set(51)
        scene.render.filepath = str(output/'LUMA Survey Coverage Field.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(output/'LUMA Survey Coverage Field.blend'),compress=True)
        bpy.ops.render.render(write_still=True)
