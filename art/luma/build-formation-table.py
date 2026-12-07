"""Make a ceramic projection table and its 24-aircraft Blender rehearsal."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_formation_modeling', SOURCE / 'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, disc, tube, letters = base.box, base.slab, base.disc, base.tube, base.letters
SURFACE = 1.111
CENTER = (-.212, .025, SURFACE + .013)
EXTENT = (1.343, .797)
LAST_FRAME = 217


def trace(name, points, z, radius, material):
    tube(name, [(x, y, z) for x, y in points], radius, material)


def cabinet():
    slab('Honed limestone sill with swept corners', 0, .046, .073, 3.37, 1.66, .146, .28, limestone)
    slab('Recessed bronze shadow joint above the sill', 0, .046, .152, 3.16, 1.48, .042, .25, bronze)
    for side in (-1, 1):
        profile = [(.72,.17), (1.49,.17), (1.53,.28), (1.47,.43), (1.25,.57), (1.14,.71),
                   (1.09,.841), (1.42,1.01), (.41,1.01), (.45,.807), (.62,.669), (.73,.524), (.69,.31)]
        kit.extrusion('Tapered cast ceramic saddle', profile, 1.14, porcelain,
                      lambda x,z,y: (side*x, .10+y, z), .072)
        tube('Curved bronze reinforcement inside the saddle', [(side*x,-.459,z) for x,z in
             ((.79,.22),(.84,.41),(.78,.59),(.63,.76),(.59,.88))], .019, bronze)
        tube('Continuous opal task light under the console', [(side*x,-.498,z) for x,z in
             ((.39,.909),(.62,.907),(.91,.878),(1.21,.832),(1.49,.833))], .017, opal)
    slab('Ash joinery suspended between the saddles', 0, .21, .55, 1.33, .72, .57, .18, ash)
    for x in (-.52,-.47,-.42,-.37,.37,.42,.47,.52):
        box('Vent routed through the ash insert', (x,-.159,.54), (.014,.026,.232), gasket, .005)
    slab('Air gap and flexible gasket under the console', 0, 0, .911, 3.56, 2.12, .117, .29, gasket)
    slab('One-piece celadon console with a rolled lip', 0, 0, .986, 3.70, 2.31, .177, .32, celadon)
    slab('Ceramic cap with a continuous satin bevel', 0, 0, 1.052, 3.64, 2.25, .073, .31, porcelain)
    for x in (-1.47,1.47):
        tube('Champagne edge rail with return bend', [(x,-1.006,.947),(x*1.11,-.837,.937),
             (x*1.17,-.49,.939),(x*1.17,.426,.940),(x*1.10,.797,.937),(x,.999,.949)], .018, bronze)
    slab('Dark inset in the rolled front for wayfinding', -.16, -1.129, .989, 1.41, .062, .106, .03, gasket)
    letters('FORMATION TABLE', -.16, -1.165, .992, .073, porcelain)
    for x in (-1.14, 1.16):
        disc('Countersunk screw beside the console legend', (x,-1.123,.979), .020, .016, bronze, (pi/2,0,0))


def projection_glass():
    cx,cy,_ = CENTER
    slab('Bronze bezel around the emission plate', cx, cy, SURFACE-.021, 2.844, 1.852, .031, .145, bronze)
    slab('Deep jade ceramic point-cloud field', cx, cy, SURFACE-.013, 2.784, 1.798, .026, .125, glass)
    for i in range(-8,9):
        x = cx + i*.155
        trace('Fine north-south alignment hairline', [(x,-.79),(x,.84)], SURFACE+.002, .0025, grid)
    for i in range(-5,6):
        y = cy + i*.154
        trace('Fine east-west alignment hairline', [(cx-1.282,y),(cx+1.282,y)], SURFACE+.002, .0025, grid)
    trace('Cross at the center of the survey field', [(cx-.043,cy),(cx+.043,cy)], SURFACE+.004, .0048, inlay)
    trace('Cross at the center of the survey field', [(cx,cy-.043),(cx,cy+.043)], SURFACE+.004, .0048, inlay)
    for i in range(17):
        x = cx + (i-8)*.155
        for side in (-1,1):
            y = cy+side*.833
            trace('Inset graduated scale along the field edge', [(x,y),(x,y-side*(.038 if i%4==0 else .017))],
                  SURFACE+.004, .0041, inlay)
    for side in (-1,1):
        for y in (-.738,.783):
            x = cx+side*1.305
            trace('Brass corner register', [(x-side*.056,y),(x,y),(x,y-.044*(1 if y>0 else -1))],
                  SURFACE+.005, .0057, bronze)
    model.anchor('FormationTableCenter', CENTER)
    model.anchor('FormationTableCorner', (cx+EXTENT[0], cy+EXTENT[1], CENTER[2]))


def legend():
    slab('Satin face for the height-scale legend', 1.464, .08, 1.072, .387, 1.793, .070, .115, celadon)
    slab('Recessed engraved glass below the light guides', 1.465, .059, 1.109, .297, 1.566, .012, .083, glass)

    def top_text(label, y, size):
        text = letters(label, 1.464, y, 1.117, size, porcelain)
        text.rotation_euler.x = 0

    top_text('ALTITUDE', .652, .052)
    top_text('EXAGGERATED', .582, .035)
    for y, finish in zip((.375,.123,-.129,-.381), fleet_colors):
        trace('Ceramic fleet color bar', [(1.385,y),(1.543,y)], 1.126, .014, finish)
        for i in range(3):
            disc('Recessed optical guide at the edge of a color strip',
                 (1.409+i*.055,y-.063,1.118), .008, .010, inlay)
        trace('Seam separating crew color guides', [(1.349,y-.119),(1.571,y-.119)], 1.116, .003, grid)
    top_text('1 LIGHT PER AIRCRAFT', -.641, .023)
    for side in (-1,1):
        x = side*1.575
        tube('Shaped rear grab rail mounted beneath the rim', [(x,.912,1.034),(x,.997,1.158),
             (x*.97,1.025,1.245),(x*.83,1.027,1.251),(x*.79,.952,1.171)], .024, bronze)


def micro_disc(name, center, radius, length, material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=radius, depth=length, location=center)
    kit.add(name, bpy.context.object, material)


def aircraft(origin, finish):
    x,y,z = origin
    outline = [(0,-.025),(.009,-.015),(.024,-.008),(.024,.006),(.016,.011),(.008,.010),
               (.005,.018),(-.005,.018),(-.008,.010),(-.016,.011),(-.024,.006),(-.024,-.008),(-.009,-.015)]
    shell = kit.extrusion('Sculpted fan-wing projection glyph', outline, .008, finish,
                          lambda u,v,h: (x+u,y+v,z+h), .002)
    shell.modifiers['Soft edge'].segments = 1
    micro_disc('Recessed dark cockpit in the projection glyph', (x,y-.008,z+.0046), .0062, .0022, gasket)
    for side in (-1,1):
        micro_disc('Recess for the tiny rotor halo', (x+side*.0155,y-.001,z+.0046), .0046, .0022, gasket)


def rehearsal():
    cabinet()
    projection_glass()
    legend()
    cx,cy,z = CENTER
    index = 0
    for group,(side,direction) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
        origin = Vector((cx+side*.98, cy+direction*.570, z))
        for row in range(2):
            for column in range(3):
                rest = origin + Vector(((column-1)*.085, (row-.5)*.087, 0))
                delay = 7*row + 2*group
                height = .193 + .047*group + .068*row
                turn = -side * direction * .59
                name = f'FormationAircraft{index+1:02d}'
                joint = model.component(name, rest, lambda: aircraft(rest, pearl_light if index==0 else fleet_colors[group]))
                path = [
                    (1,rest), (16+delay,rest), (52+delay,rest+Vector((0,0,height))),
                    (86+delay,rest+Vector((-side*.48,-direction*.21,height+.129))),
                    (122+delay,rest+Vector((-side*.24,-direction*.39,height+.038))),
                    (154+delay,rest+Vector((0,0,height))), (196+delay,rest), (LAST_FRAME,rest)]
                model.keys(joint, 'location', path)
                model.keys(joint, 'rotation_euler', [
                    (1,(0,0,0)), (51+delay,(0,0,0)), (85+delay,(.12,side*.16,turn)),
                    (124+delay,(-.051,-side*.08,turn*.53)), (155+delay,(0,0,0)), (LAST_FRAME,(0,0,0))])
                foot = Vector((rest.x,rest.y,SURFACE+.005))
                guide = model.component(f'FormationGuide{index+1:02d}', foot,
                    lambda: micro_disc('Vertical optical height guide', foot+Vector((0,0,.5)), .0016, 1, glow))
                model.keys(guide, 'location', [(frame, (point.x,point.y,foot.z)) for frame,point in path])
                model.keys(guide, 'scale', [(frame, (1,1,max(.001,point.z-foot.z-.005))) for frame,point in path])
                index += 1


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    limestone = rgb('Warm limestone composite','BAAA92',.74,.04)
    bronze = rgb('Brushed champagne alloy','BC9C70',.31,.55)
    porcelain = rgb('Warm porcelain composite','EFE6D1',.31,.13)
    celadon = rgb('Fired celadon enamel','70A49A',.30,.25)
    ash = rgb('Laminated pale ash joinery','B2825C',.61,.07)
    gasket = rgb('Midnight marine insert','172F38',.52,.12)
    glass = rgb('Deep blue-green glass ceramic','1B4342',.24,.26)
    grid = rgb('Etched jade alignment grid','41776D',.65,.12)
    inlay = rgb('Diffuse silver inlay','8CB6A6',.48,.28)
    opal = rgb('Warm under-console lighting','FFEBBF',.31,.07,.7)
    glow = rgb('Faint silver projection guide','8EBCB3',.65,.05,.12)
    pearl_light = rgb('White formation light','FFFFFF',.29,.08,.32)
    fleet_colors = [rgb(name+' aircraft light',color,.32,.09,.25) for name,color in
                    (('Apricot','F9AE82'),('Glacier','8AD7F3'),('Celadon','87E1B2'),('Iris','C9A7F6'))]
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Formation rehearsal table', LAST_FRAME, 24
    assembly = model.assembly('formation-rehearsal-table', rehearsal, (0,0,0))
    base.surface_materials.lay_out_uvs([assembly])
    model.studio()
    focus = Vector((0,.018,.72))
    scene.camera.location = (3.54,-5.88,4.01)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 4.91
    scene.render.resolution_x, scene.render.resolution_y = 1500, 1080
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'formation-table.blend'), compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials)
        scene.frame_set(93)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
