"""Build the original LUMA room kit with Blender's Python runtime."""

from math import cos, pi, sin
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import bpy


SOURCE = Path(__file__).resolve().parent
LIBRARY = SOURCE.parent.parent / 'public' / 'luma-assets'


def export(name, objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=str(OUTPUT / f'{name}.glb'), use_selection=True,
        export_apply=True, export_animations=False, export_current_frame=True,
    )


def publish_optimized_models(directory):
    cli = ['npx', '--yes', '@gltf-transform/cli@4.2.1', 'optimize']
    # The map composes its own instances from float position buffers.
    common = ['--compress', 'false', '--texture-compress', 'false', '--instance', 'false']
    parts = directory / 'workstation-parts.glb'
    run([*cli, str(directory / 'workstation.glb'), str(parts), *common,
         '--join', 'false', '--simplify-ratio', '0.065', '--simplify-error', '0.004',
         '--simplify-lock-border', 'true'], check=True)
    finished = directory / 'finished'
    finished.mkdir()
    for stem in ['workstation', 'task-chair', 'service-cart', 'planter', 'panoramic-wall', 'floor-deck']:
        source = parts if stem == 'workstation' else directory / f'{stem}.glb'
        run([*cli, str(source), str(finished / f'{stem}.glb'), *common, '--simplify', 'false'], check=True)
    LIBRARY.mkdir(parents=True, exist_ok=True)
    for path in finished.glob('*.glb'):
        (LIBRARY / path.name).write_bytes(path.read_bytes())


def workstation():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE / 'workstation.blend'))
    bpy.context.scene.frame_set(1)
    root = bpy.data.objects['LUMA • habitat workstation']
    hidden = bpy.data.objects['Animated optical companion']
    parts = [obj for obj in root.children_recursive if obj != hidden and obj not in hidden.children_recursive]
    bpy.ops.object.select_all(action='DESELECT')
    for obj in parts:
        if obj.type in {'FONT', 'CURVE'}:
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
    if bpy.context.selected_objects:
        bpy.ops.object.convert(target='MESH')
    parts = [obj for obj in root.children_recursive if obj != hidden and obj not in hidden.children_recursive]
    bpy.context.view_layer.update()
    # Bake the docked pose and keep the original .blend as the animated master.
    for obj in parts:
        if obj.animation_data:
            transform = obj.matrix_basis.copy()
            obj.animation_data_clear()
            obj.matrix_basis = transform
    for obj in parts:
        if obj.type == 'MESH' and obj.modifiers.get('Manufactured soft edge'):
            obj.modifiers['Manufactured soft edge'].segments = 2
    export('workstation', [root, *parts])


def material(name, color, roughness=.38, metallic=0, emission=0):
    rgb = [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    linear = [((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in rgb]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*linear, 1)
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*linear, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Emission Color'].default_value = (*linear, 1)
    shader.inputs['Emission Strength'].default_value = emission
    return mat


def add(name, shape, mat, edge=0):
    shape.name = name
    shape.data.materials.append(mat)
    for polygon in shape.data.polygons:
        polygon.use_smooth = True
    if edge:
        bevel = shape.modifiers.new('Soft edge', 'BEVEL')
        bevel.width = edge
        bevel.segments = 3
        normals = shape.modifiers.new('Weighted normals', 'WEIGHTED_NORMAL')
        normals.keep_sharp = True
    return shape


def box(name, center, size, mat, edge=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return add(name, obj, mat, min(edge, min(size) * .44))


def disc(name, center, radius, depth, mat, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth, location=center, rotation=turn)
    return add(name, bpy.context.object, mat, min(depth * .22, .012))


def mesh(name, vertices, faces, mat, edge=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    shape = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(shape)
    return add(name, shape, mat, edge)


def extrusion(name, outline, depth, mat, project, edge=.02):
    count = len(outline)
    points = [project(u, v, d) for d in (-depth / 2, depth / 2) for u, v in outline]
    faces = [tuple(reversed(range(count))), tuple(range(count, count * 2))]
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, j + count, i + count))
    obj = mesh(name, points, faces, mat, edge)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj


def profile(name, outline, y, depth, mat, edge=.02):
    return extrusion(name, outline, depth, mat, lambda x, z, d: (x, y + d, z), edge)


def rounded_outline(width, height, radius, z):
    points = []
    for x, y, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for step in range(7):
            angle = (start + step * 15) * pi / 180
            points.append((x * (width / 2 - radius) + radius * cos(angle),
                           z + y * (height / 2 - radius) + radius * sin(angle)))
    return points


def cable(name, points, radius, mat):
    data = bpy.data.curves.new(name, 'CURVE')
    data.dimensions = '3D'
    data.resolution_u = 8
    data.bevel_depth = radius
    data.bevel_resolution = 2
    spline = data.splines.new('BEZIER')
    spline.bezier_points.add(len(points) - 1)
    for point, coord in zip(spline.bezier_points, points):
        point.co = coord
        point.handle_left_type = point.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def chair():
    base = [(0, .05), (.30, .05), (.39, .11), (.30, .16), (.18, .15), (0, .12)]
    for i in range(5):
        a = i * 2 * pi / 5
        extrusion('Swept caster arm', base, .11, ivory,
                  lambda r, z, d: (r * cos(a) - d * sin(a), r * sin(a) + d * cos(a), z), .025)
        disc('Caster shroud', (.34 * cos(a), .34 * sin(a), .061), .06, .10, graphite)
    disc('Column boot', (0, 0, .19), .10, .15, graphite)
    disc('Height adjustment', (0, 0, .33), .047, .24, alloy)
    box('Seat ceramic shell', (0, -.01, .48), (.69, .66, .14), ivory, .064)
    box('Woven sage seat', (0, -.023, .555), (.64, .61, .105), fabric, .046)
    cable('Seat piping', [(-.28, -.29, .553), (0, -.32, .55), (.28, -.29, .553)], .007, ivory)
    shell = [(-.29, .68), (-.35, .87), (-.35, 1.16), (-.27, 1.29),
             (.27, 1.29), (.35, 1.16), (.35, .87), (.29, .68), (0, .62)]
    profile('Sculpted back shell', shell, .265, .11, ivory, .045)
    cushion = [(x * .87, .94 + (z - .94) * .83) for x, z in shell]
    profile('Woven lumbar insert', cushion, .198, .088, fabric, .039)
    for z in (.78, .86, .94):
        cable('Lumbar stitching', [(-.21, .152, z + .012), (0, .145, z), (.21, .152, z + .012)], .0028, sage)
    box('Spine support', (0, .305, .64), (.12, .09, .31), alloy, .042)
    for side in (-1, 1):
        cable('Swept arm brace', [(side * .27, .10, .48), (side * .37, .09, .58), (side * .37, .04, .704)], .034, ivory)
        box('Armrest touch surface', (side * .37, -.04, .72), (.13, .31, .067), graphite, .026)


def service_cart():
    box('Apricot endo frame', (0, 0, .50), (1.12, .61, .88), peach, .12)
    box('Overhanging ceramic worktop', (0, 0, .97), (1.22, .68, .12), ivory, .055)
    box('Recessed instrument bay', (0, -.31, .57), (.99, .021, .68), graphite, .009)
    for z in (.34, .56, .78):
        box('Swappable service drawer', (0, -.327, z), (.925, .038, .185), ivory, .017)
        box('Soft-close drawer pull', (0, -.356, z), (.29, .035, .046), sage, .014)
        disc('Drawer status bead', (.38, -.352, z), .012, .008, indicator, (pi / 2, 0, 0))
    for x in (-.44, .44):
        for y in (-.22, .22):
            disc('Quiet wheel', (x, y, .067), .064, .043, graphite, (0, pi / 2, 0))
    cable('Pull handle', [(-.54, .21, .92), (-.69, .19, 1.03), (-.69, -.18, 1.03), (-.54, -.20, .92)], .024, alloy)
    for x in (.37, .42, .47):
        box('Top alignment groove', (x, .09, 1.032), (.010, .23, .004), graphite, .001)


def planter():
    box('Ceramic planter trough', (0, 0, .24), (1.58, .70, .48), ivory, .135)
    box('Inset substrate', (0, 0, .465), (1.41, .54, .045), soil, .020)
    box('Planter water gauge', (0, -.352, .25), (.23, .011, .043), graphite, .004)
    for i in range(4):
        box('Water level segment', (-.082 + i * .052, -.362, .25), (.035, .004, .016), indicator, .002)
    for i in range(14):
        a = i * 2.399
        x = -.64 + (i % 7) * .21
        y = -.11 if i < 7 else .11
        length = .24 + (i % 3) * .065
        z = .63 + .24 * (1 + sin(i * 1.7))
        tip = (x + .045 * cos(a), y + .045 * sin(a), z)
        cable('Plant stem', [(x, y, .48), (x, y, .55), tip], .006, foliage)
        points, faces = [], []
        for step in range(11):
            t = step / 10
            width = .065 * sin(t * pi) ** .78 + .0004
            for side in (-1, 0, 1):
                u = t * length
                v = side * width
                points.append((tip[0] + u * cos(a) - v * sin(a), tip[1] + u * sin(a) + v * cos(a),
                               z + .06 * sin(t * pi) - .07 * t * t - abs(side) * width * .22))
        for step in range(10):
            for j in range(2):
                n = step * 3 + j
                faces.append((n, n + 3, n + 4, n + 1))
        blade = mesh('Sculpted leaf blade', points, faces, foliage if i % 3 else sage)
        blade.modifiers.new('Leaf thickness', 'SOLIDIFY').thickness = .001


def panoramic_wall():
    frame = rounded_outline(8.65, 2.85, .48, 1.55)
    profile('Rounded architectural bulkhead', frame, 0, .47, ivory, .075)
    profile('Dark window reveal', rounded_outline(7.78, 2.11, .42, 1.64), -.247, .078, graphite, .034)
    profile('Recessed blue daylight glazing', rounded_outline(7.54, 1.91, .37, 1.64), -.29, .028, daylight, .010)
    # Layered silhouettes give the glazing the depth of an exterior view.
    for i in range(14):
        x = -3.35 + i * .50
        height = .14 + (1 + sin(i * 1.28)) * .15
        box('Distant terrace silhouette', (x, -.308, .80 + height / 2), (.28 + .10 * cos(i), .016, height), horizon, .007)
    for x in (-2.48, 0, 2.48):
        box('Glazing mullion', (x, -.327, 1.63), (.065, .08, 1.89), ivory, .023)
    box('Ventilated sill', (0, -.30, .52), (7.78, .27, .126), sage, .054)
    for x in (-3.58, 3.58):
        for i in range(6):
            box('Sill air return', (x + (i - 2.5) * .09, -.439, .52), (.052, .012, .022), graphite, .005)
    cable('Indirect upper light', [(-3.42, -.292, 2.67), (-2.63, -.30, 2.76),
          (0, -.30, 2.76), (2.63, -.30, 2.76), (3.42, -.292, 2.67)], .012, indicator)


def floor_deck():
    box('Softly beveled deck', (0, 0, .075), (10, 10, .15), graphite, .067)
    box('Inset continuous substrate', (0, 0, .145), (9.91, 9.91, .035), sage, .014)
    for row in range(5):
        for col in range(5):
            box('Lift-out linoleum panel', ((col - 2) * 1.93, (row - 2) * 1.93, .173),
                (1.909, 1.909, .039), deck_even if (col + row) % 2 else deck_odd, .012)
    for x in (-4.87, 4.87):
        for y in (-3.7, 0, 3.7):
            box('Aisle marker inset', (x, y, .164), (.035, .42, .011), indicator, .004)


if __name__ == '__main__':
    exports = TemporaryDirectory(prefix='merocosm-luma-')
    OUTPUT = Path(exports.name)
    workstation()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ivory = material('Porcelain', 'EEEDE2', .30, .06)
    sage = material('Sea glass enamel', '8DB6A5', .32, .10)
    graphite = material('Graphite elastomer', '283F3E', .54)
    alloy = material('Champagne aluminium', 'B7BDAE', .31, .72)
    peach = material('Apricot silicone', 'E8AB84', .50)
    indicator = material('Mint indicator', 'A0E6CE', .40, emission=1.25)
    fabric = material('Woven sage', '688F85', .88)
    foliage = material('Leaf green', '527C58', .58)
    soil = material('Planter substrate', '505A4B', .90)
    daylight = material('Blue daylight', 'BADDDC', .46, emission=.28)
    horizon = material('Distant terraces', '83AEA9', .8)
    deck_even = material('Quiet gray linoleum', 'BAC9BF', .78)
    deck_odd = material('Pale gray linoleum', 'C4D1C6', .78)

    for name, build in [('task-chair', chair), ('service-cart', service_cart), ('planter', planter),
                        ('panoramic-wall', panoramic_wall), ('floor-deck', floor_deck)]:
        before = set(bpy.context.scene.objects)
        build()
        objects = [obj for obj in bpy.context.scene.objects if obj not in before]
        bpy.ops.object.select_all(action='DESELECT')
        for obj in objects:
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
        bpy.ops.object.convert(target='MESH')
        export(name, bpy.context.selected_objects)
        # Keep the source parts individually editable in a named collection.
        collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
        for obj in list(bpy.context.selected_objects):
            for parent in list(obj.users_collection):
                parent.objects.unlink(obj)
            collection.objects.link(obj)
        collection.hide_viewport = True
    bpy.data.collections['task-chair'].hide_viewport = False
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'habitat-props.blend'))
    publish_optimized_models(OUTPUT)
    exports.cleanup()
