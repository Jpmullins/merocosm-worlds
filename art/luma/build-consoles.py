"""Build the LUMA standing consoles, service cabinet, and their game-space markers."""

from importlib.util import module_from_spec, spec_from_file_location
from json import dumps, loads
from math import pi, sin
from pathlib import Path
from subprocess import run
from struct import pack, unpack_from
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
ivory = kit.material('Satin unglazed porcelain', 'F1ECE1', .38, .09)
mint = kit.material('Sea-glass enamel', '83BFAE', .33, .10)
peach = kit.material('Apricot satin polymer', 'ECAF86', .38)
ink = kit.material('Tidepool panel glass', '1B3A41', .23, .14)
gasket = kit.material('Deep marine elastomer', '274343', .64, .03)
alloy = kit.material('Champagne anodized aluminum', 'B7A289', .38, .47)
slate = kit.material('Painted port casting', '4C7975', .48, .09)
mark = kit.material('Etched phosphor', 'A4DDC7', .37, emission=.54)
light = kit.material('Opal light pipe', 'D4FAE2', .26, emission=.92)
amber = kit.material('Amber standby light', 'FFD19C', .28, emission=.5)


def deck(name, width, depth, radius, center, thickness, mat, edge=.02):
    x, y, z = center
    outline = kit.rounded_outline(width, depth, radius, 0)
    return kit.extrusion(name, outline, thickness, mat, lambda u,v,w: (x+u,y+v,z+w), edge)


def side_profile(name, x, outline, depth, mat, edge=.022):
    return kit.extrusion(name, outline, depth, mat, lambda u,v,w: (x+w,u,v), edge)


def plate(text, size, center, mat, angle=pi/2):
    bpy.ops.object.text_add(location=center, rotation=(angle,0,0))
    glyph = bpy.context.object
    glyph.name = text
    glyph.data.body, glyph.data.size, glyph.data.extrude = text, size, .0007
    glyph.data.space_character = 1.13
    glyph.data.materials.append(mat)


def point(name, location):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.empty_display_type = 'SPHERE'
    obj.empty_display_size = .047


def console(field):
    enamel = mint if field else peach
    title = 'SPECTRAL LAB' if field else 'STUDIO CONTROL'
    subtitle = 'SAMPLE CHANNELS' if field else 'BUILD MONITOR'
    deck('Rubber isolation sole', 1.92, 1.14, .25, (0,0,.056), .112, gasket, .038)
    deck('Porcelain cast plinth', 1.82, 1.03, .23, (0,.01,.126), .097, ivory, .031)
    deck('Fine anodized plinth reveal', 1.63, .91, .19, (0,.035,.185), .027, alloy, .008)
    for x in (-.62,.62):
        side_profile('Swept ceramic strut', x, [
            (-.26,.16),(.34,.16),(.39,.23),(.30,.84),(.14,1.17),(-.12,1.23),(-.27,1.16),(-.20,.95),(-.09,.70),(-.17,.34)
        ], .24, ivory, .073)
        side_profile('Satin gusset', x*.92, [(-.085,.27),(.23,.26),(.29,.32),(.237,.77),(.08,1.03),
                                               (-.11,1.02),(.026,.74),(-.035,.47)], .251, enamel, .026)
    side_profile('Telescopic crosspiece', 0, [(.05,.40),(.28,.40),(.26,.99),(-.07,1.16),(-.16,.91),(.034,.69)],
                 .69, slate, .07)
    kit.box('Rear key lock and alloy badge', (0,.283,.64), (.26,.039,.126), alloy,.023)
    for i in range(5):
        kit.box('Cooling perforation', ((i-2)*.10,.272,.84),(.046,.029,.132),gasket,.008)
    deck('Control shelf underside shadow band', 1.91, .83, .24, (0,-.075,1.135), .15, gasket, .037)
    deck('Rounded ceramic control shelf', 2.02, .90, .25, (0,-.088,1.214), .106, ivory, .038)
    deck('Floating sea-glass control surface', 1.70, .70, .20, (0,-.103,1.268), .031, enamel, .010)
    deck('Horizontal optical touch surface', 1.02, .39, .132, (.104,-.173,1.287), .022, ink, .008)
    deck('Haptic focus key', .30, .135, .051, (-.243,-.300,1.300), .014, slate, .005)
    kit.disc('Machined jog dial', (-.635,-.232,1.315), .118,.076,alloy)
    kit.disc('Soft interface knob grip', (-.635,-.232,1.360), .099,.018,gasket)
    kit.box('Dial direction index',(-.635,-.291,1.371),(.023,.051,.008),light,.004)
    for i in range(3):
        deck('Backlit programmable strip', .093, .042, .018, (.065+.124*i,-.275,1.300), .012,
             mark if i == 0 else slate, .004)
    for x in (-.74,.74):
        kit.box('Recessed ceramic edge rail', (x,-.464,1.225),(.203,.039,.036),enamel,.014)
    for i in range(8):
        kit.box('Line of status ports', ((i-3.5)*.103,-.532,1.211),(.052,.020,.016), light if i < 4 else gasket,.005)
    side_profile('Floating display support', 0, [(.127,1.25),(.331,1.25),(.408,1.51),(.295,1.60),
                                                 (.166,1.52),(.194,1.37)],1.14, ivory, .043)
    kit.profile('Ceramic display body',kit.rounded_outline(1.66,.46,.145,1.556),.193,.20,ivory,.062)
    kit.profile('Deep inset display bezel',kit.rounded_outline(1.50,.363,.124,1.555),.083,.058,gasket,.020)
    kit.profile('Graphite screen glass',kit.rounded_outline(1.415,.305,.103,1.553),.052,.022,ink,.010)
    plate(title,.068,(-.601,.037,1.590),light)
    plate(subtitle,.039,(-.602,.037,1.522),mark)
    kit.box('Chart divider',(-.20,.032,1.476),(.795,.012,.008),slate,.003)
    if field:
        points=[(-.59 + i*.046,.031,1.497+.038*sin(i*.66)*(1-.43*sin(i*.19))) for i in range(18)]
        kit.cable('Spectral trace',points,.006,mark)
    else:
        for i in range(13):
            height = .017 + .032*(.50 + .5*sin(.75*i))
            kit.box('Pipeline trace bar',(-.571+i*.058,.031,1.478+height*.5),(.026,.013,height),mark,.003)
    for i in range(5):
        kit.box('Trace status light',(.391+.047*i,.031,1.572),(.024,.011,.016),amber if i == 3 else mark,.004)
    kit.box('Small integrated accent',(.506,.03,1.512),(.19,.017,.049),slate,.010)
    for x in (-.723,.723):
        kit.disc('Captive bezel screw', (x,.038,1.558),.016,.010,alloy,(pi/2,0,0))
    point('LumaWorkStance', (0,-.91,0))
    point('LumaWorkTouch', (-.243,-.300,1.316))


def cabinet():
    deck('Enclosed rib foot', 1.36, .75, .144, (0,0,.080), .160, gasket)
    deck('Ceramic storage case', 1.48, .85, .175, (0,.012,.927), 1.66, ivory,.063)
    deck('Brush finished top cover', 1.51, .864, .18, (0,.012,1.773), .115, mint,.039)
    for i in range(4):
        z=.354+i*.365
        kit.profile('Dark drawer reveal', kit.rounded_outline(1.31,.307,.104,z),-.389,.071,gasket,.024)
        kit.profile('Enamel removable tray', kit.rounded_outline(1.233,.266,.083,z),-.421,.079,peach if i == 0 else ivory,.021)
        kit.box('Shallow alloy drawer pull', (.25,-.482,z+.035), (.373,.060,.080),alloy,.025)
        kit.box('Sage label plate',(-.326,-.470,z+.005),(.271,.030,.076),slate,.014)
        plate(f'S 0 {i+1}',.032,(-.415,-.487,z-.005),light)
    for i in range(4):
        kit.box('Storage side vents',(.678,.145,1.62-i*.053),(.025,.238,.019),slate,.005)


def export_markers(path, objects):
    # Optimization strips empty objects. Keep the editable empties in Blender and
    # preserve their game-space coordinates in the glTF scene extras.
    markers = {obj.name.split('.')[0]: (obj.location.x, obj.location.z, -obj.location.y)
               for obj in objects if obj.name.startswith('LumaWork')}
    if not markers:
        return
    raw = path.read_bytes()
    size = unpack_from('<I', raw, 12)[0]
    document = loads(raw[20:20+size])
    document['scenes'][document.get('scene', 0)].setdefault('extras', {})['lumaWork'] = markers
    chunk = dumps(document, separators=(',', ':')).encode()
    chunk += b' ' * (-len(chunk) % 4)
    binary = raw[20+size:]
    path.write_bytes(pack('<4sIIII', b'glTF', 2, 20+len(chunk)+len(binary), len(chunk), 0x4E4F534A) + chunk + binary)


models = {'standing-console':lambda:console(False),'spectral-console':lambda:console(True),'service-cabinet':cabinet}
with TemporaryDirectory(prefix='merocosm-luma-consoles-') as temporary:
    kit.OUTPUT = Path(temporary)
    for index, (name, build) in enumerate(models.items()):
        before = set(bpy.context.scene.objects)
        build()
        objects = [obj for obj in bpy.context.scene.objects if obj not in before]
        kit.export(name, objects)
        path = kit.LIBRARY / f'{name}.glb'
        run(['npx','--yes','@gltf-transform/cli@4.2.1','optimize', str(kit.OUTPUT / f'{name}.glb'),
             str(path),'--compress','false','--instance','false',
             '--texture-compress','false','--palette','false','--simplify','false'],check=True)
        export_markers(path, objects)
        collection = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(collection)
        for obj in objects:
            for parent in list(obj.users_collection):
                parent.objects.unlink(obj)
            collection.objects.link(obj)
            obj.location.x += (index-1)*2.7

bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_location = (0,0,.8)
            view.region_3d.view_distance = 8.23
            view.region_3d.view_rotation = Vector((2.6,-8.5,4.2)).to_track_quat('Z','Y')
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_overlays = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(source / 'consoles.blend'),compress=True)
