"""Model a lens calibration carousel, sample archive, and garden service terminal."""

from array import array
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_parts', SOURCE / 'build-campus-tram.py')
parts = module_from_spec(spec)
spec.loader.exec_module(parts)

kit = parts.kit
box, disc, slab, letters = parts.box, parts.disc, parts.slab, parts.letters
tube = parts.equipment.tube


def hoop(name, radius, z, material, start=0, finish=2*pi):
    points = [(radius*cos(a), radius*sin(a), z)
              for a in [start + (finish-start)*i/40 for i in range(41)]]
    tube(name, points, .019, material)


def calibration_head():
    disc('Anodized bearing plate',(0,.12,1.241),.47,.057,bronze)
    disc('Rotating ceramic carrier',(0,.12,1.292),.447,.064,porcelain)
    disc('Raised central index',(0,.12,1.337),.155,.059,green)
    disc('Inset optically coated hub',(0,.12,1.378),.089,.048,blue)
    for i, glass in enumerate((blue, rose, moss, blue, rose, moss)):
        angle = pi*(i/3 + .5)
        x, y = .310*cos(angle), .12 + .310*sin(angle)
        disc('Soft-touch lens retention foot',(x,y,1.35),.110,.039,ink)
        disc('Machined lens ferrule',(x,y,1.387),.101,.045,bronze)
        disc('Optically coated convex lens',(x,y,1.417),.087,.024,glass)
        parts.equipment.bead('Polished central lens surface',(x,y,1.426),(.069,.069,.028),glass)
        for side in (-1,1):
            disc('Flush lens mount fastener',(x+side*.076,y,1.415),.008,.006,ivory)
    disc('Index reference tick',(.134,.12,1.368),.021,.008,lit)


def carousel():
    slab('Recessed rubber isolation plinth',0,0,.047,1.35,1.13,.094,.294,ink)
    slab('Soft cast porcelain floor shoe',0,0,.141,1.43,1.17,.136,.294,porcelain)
    profile = [(-.44,.18),(.39,.18),(.44,.28),(.339,.48),(.288,.726),
               (.385,.989),(.589,1.080),(.594,1.168),(-.594,1.168),(-.556,.953),(-.340,.753),(-.329,.462)]
    kit.profile('Sculpted porcelain instrument plinth',profile,.074,.695,porcelain,.072)
    kit.profile('Recessed contoured enamel service panel',[(-.21,.31),(.215,.31),(.18,.443),(.165,.723),
                (.238,.898),(-.256,.898),(-.167,.753),(-.178,.480)],-.28,.046,green,.026)
    for x in (-.08,0,.08):
        box('Recessed vertical return air grille',(x,-.311,.481),(.019,.019,.186),ink,.007)
    slab('Seam under rotating deck',0,0,1.135,1.48,1.23,.069,.33,ink)
    slab('Floating sea-glass calibration worktop',0,0,1.19,1.51,1.26,.093,.36,green)
    box('Front nameplate liner',(-.215,-.614,1.200),(.65,.048,.093),ink,.016)
    letters('LENS CALIBRATION',-.215,-.641,1.198,.041,ivory)
    disc('Glowing cycle button',(.474,-.437,1.248),.067,.033,bronze)
    disc('Inset start lamp',(.474,-.437,1.267),.042,.013,lit)
    for side in (-1,1):
        x = side*.454
        tube('Rounded optical guard upright',[(x,.01,1.235),(x,-.006,1.475),
              (side*.408,.015,1.635),(side*.345,.063,1.713)],.030,green)
        disc('Guard bolt',(x,-.01,1.251),.043,.041,bronze)
    hoop('Open-sided safety rail',.407,1.705,porcelain,.04,pi-.04)
    box('Diffused optical inspection bar',(0,.318,1.688),(.48,.053,.025),lit,.011)
    head = parts.component('Lens indexing turntable',(0,.12,1.242),calibration_head)
    turn = 2*pi/6
    angles = [(1,0),(9,0),(18,turn),(33,turn),(42,2*turn),(57,2*turn),(66,3*turn),
              (81,3*turn),(90,4*turn),(105,4*turn),(114,5*turn),(129,5*turn),(137,6*turn),(145,6*turn)]
    parts.keys(head,'rotation_euler',[(frame,(0,0,angle)) for frame, angle in angles])


def flight_case(x, y, z, width, color, mark):
    slab('Rounded molded sample case lower half',x,y,z+.099,width,.475,.196,.083,color)
    slab('Continuous environmental gasket',x,y,z+.206,width+.006,.478,.031,.082,ink)
    slab('High-impact case lid',x,y,z+.249,width,.473,.062,.078,color)
    for side in (-1,1):
        s = x + side*width*.31
        box('Case latch recess',(s,y-.234,z+.194),(.092,.037,.102),ink,.018)
        box('Over-center champagne latch',(s,y-.258,z+.204),(.056,.021,.071),bronze,.008)
        for inset in (-.030,.030):
            box('Case side reinforcing rib',(x+side*(width/2-.058)+inset,y,z+.288),(.014,.308,.012),trim,.004)
    tube('Low-profile silicone pull',[(x-.083,y-.237,z+.138),(x-.066,y-.280,z+.118),
         (x+.066,y-.280,z+.118),(x+.083,y-.237,z+.138)],.013,ink)
    box('Recessed identity tag',(x,y-.238,z+.239),(.153,.016,.044),ivory,.006)
    letters(mark,x,y-.250,z+.237,.025,ink)


def shelf():
    slab('Shadow-gap kick plate',0,0,.05,1.68,.565,.1,.072,ink)
    slab('Ash lip and base apron',0,0,.158,1.81,.669,.123,.121,wood)
    outline = [(-.901,.18),(-.901,1.65),(-.840,1.85),(-.682,1.958),(.682,1.958),
               (.840,1.85),(.901,1.65),(.901,.18),(.758,.18),(.758,1.63),
               (.706,1.750),(.606,1.815),(-.606,1.815),(-.706,1.750),(-.758,1.63),(-.758,.18)]
    kit.profile('Steam-formed powder coated shelf arch',outline,0,.661,green,.041)
    kit.profile('Textured recessed backboard',[(-.757,.21),(.757,.21),(.757,1.64),(.650,1.797),
                 (-.650,1.797),(-.757,1.64)],.277,.054,ink,.025)
    for row, height in enumerate((.258,.697,1.136)):
        slab('Reinforced ash tray',0,-.004,height,1.62,.63,.08,.078,wood)
        box('Inset ribbed tray liner',(0,.004,height+.045),(1.48,.516,.019),trim,.035)
        box('Etched row marker',(-.598,-.327,height+.004),(.192,.016,.043),ivory,.005)
        letters(f'ROW {row+1}',-.598,-.339,height+.006,.023,ink)
        flight_case(-.371,.001,height+.055,.654,(green,apricot,ivory)[row],f'{row+1}A')
        flight_case(.347,.021,height+.055,.558,(ivory,green,apricot)[row],f'{row+1}B')
    box('Header stencil backing',(0,-.319,1.746),(.72,.018,.108),ink,.024)
    letters('FIELD SAMPLES',0,-.332,1.743,.064,ivory)
    box('Diffuse shelf light',(0,-.13,1.692),(.91,.075,.026),lit,.01)
    for x in (-.825,.825):
        for height in (.271,.724,1.171):
            disc('Flush fastener',(x,-.338,height),.026,.012,bronze,(pi/2,0,0))


def readout(x, y, z, width, height):
    size_x, size_y = 256, 256
    colors = {
        'bg': (.023,.066,.074,1), 'line': (.062,.17,.18,1), 'dim': (.19,.33,.33,1),
        'mint': (.33,.75,.60,1), 'gold': (.91,.64,.34,1),
    }
    pixels = array('f')
    for v in range(size_y):
        for u in range(size_x):
            tone = 'line' if u%24 == 0 or v%24 == 0 else 'bg'
            if 16 < v < 52 and 148 < u < 236 and (u+v)%11 < 5:
                tone = 'dim'
            if 30 < u < 129 and any(abs(v-n) < 2 for n in (29,39,49,195,205,215)):
                tone = 'mint' if v < 55 else 'dim'
            if 150 < u < 235 and 193 < v < 217 and (u-149)%19 < 12:
                tone = 'mint'
            if 24 <= u < 231 and abs(v - (122+21*sin(u*.039)+6*sin(u*.117))) < 2:
                tone = 'mint'
            if (u-212)**2+(v-138)**2 < 32:
                tone = 'gold'
            pixels.extend(colors[tone])
    image = bpy.data.images.new('Field Service readout artwork',width=size_x,height=size_y,alpha=False)
    image.pixels.foreach_set(pixels)
    image.update()
    image.pack()
    surface = kit.material('Polarized readout with embedded artwork','12363B',.34)
    nodes = surface.node_tree.nodes
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = image
    bsdf = nodes.get('Principled BSDF')
    surface.node_tree.links.new(texture.outputs['Color'],bsdf.inputs['Base Color'])
    surface.node_tree.links.new(texture.outputs['Color'],bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = .40
    mesh = bpy.data.meshes.new('Display artwork UVs')
    mesh.from_pydata([(x-width/2,y,z-height/2),(x+width/2,y,z-height/2),
                      (x+width/2,y,z+height/2),(x-width/2,y,z+height/2)],[],[(0,1,2,3)])
    uv = mesh.uv_layers.new()
    for loop, coord in zip(uv.data,((0,0),(1,0),(1,1),(0,1)),strict=True):
        loop.uv = coord
    obj = bpy.data.objects.new('Sealed display laminate',mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(surface)


def terminal():
    slab('Pale granite planting and access pad',0,0,.071,1.70,1.31,.142,.218,stone)
    slab('Terracotta waterproof pedestal gasket',0,.136,.174,1.14,.749,.095,.206,apricot)
    profile = [(-.54,.204),(.54,.204),(.54,.414),(.34,.640),(.295,1.04),(.495,1.220),
               (.552,1.520),(.462,1.670),(-.462,1.670),(-.550,1.520),(-.477,1.220),(-.295,1.04),
               (-.338,.64),(-.508,.413)]
    kit.profile('Weatherproof porcelain equipment casting',profile,.091,.631,porcelain,.076)
    kit.profile('Contoured pedestal access hatch',[(-.259,.415),(.256,.415),(.197,.558),(.178,.918),
                 (-.174,.918),(-.193,.534)],-.245,.041,green,.025)
    for x in (-.135,-.067,0,.067,.135):
        box('Molded drainage slot',(x,-.274,.496),(.020,.014,.058),ink,.006)
    slab('Brow underbody',0,-.013,1.617,1.16,.751,.115,.190,ink)
    slab('Curved storm visor',0,-.007,1.705,1.26,.831,.133,.210,green)
    box('Soft path-facing visor light',(0,-.353,1.619),(.83,.103,.029),lit,.012)
    box('Display enclosure',(0,-.250,1.391),(1.036,.146,.421),green,.055)
    box('Gasketed smoked screen frame',(0,-.330,1.398),(.916,.046,.355),ink,.034)
    readout(0,-.354,1.396,.818,.284)
    box('Inset enamel identification band',(0,-.248,1.117),(.82,.064,.106),bronze,.031)
    letters('FIELD SERVICE',0,-.286,1.117,.065,ink)
    for x in (-.639,.639):
        for y in (-.412,-.265,-.118,.029):
            slab('Ground pad tactile enamel inlay',x,y,.147,.166,.029,.011,.014,ivory)
        disc('Recessed foundation bolt',(x,.412,.147),.046,.017,bronze)
    for x in (-.402,-.276,-.150):
        box('Physical sealed control key',(x,-.294,1.186),(.063,.053,.039),ivory,.012)
    disc('Service-call button',(.366,-.289,1.193),.046,.029,apricot,(pi/2,0,0))
    disc('Service-call status lamp',(.366,-.308,1.193),.021,.013,lit,(pi/2,0,0))


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    porcelain = rgb('Warm porcelain castings','EFE9DB',.32,.085)
    ivory = rgb('Bone white engraved inlay','F1E4C9',.43)
    green = rgb('Glazed celadon enamel','8EB9AA',.34,.11)
    trim = rgb('Silicone overmold','587F75',.52,.03)
    ink = rgb('Midnight marine elastomer','293D43',.52,.06)
    bronze = rgb('Champagne anodized aluminum','BD9D71',.32,.55)
    wood = rgb('Matte caramel ash','BE9470',.65,.02)
    apricot = rgb('Baked apricot powder coat','DF9C73',.37,.10)
    stone = rgb('Honed warm mineral composite','CBC9B8',.74,.05)
    blue = rgb('Blue optical coating','548EA0',.20,.43)
    rose = rgb('Apricot optical coating','CF9067',.21,.35)
    moss = rgb('Green optical coating','6CA981',.19,.39)
    lit = rgb('Diffused cream indicator','FFE7A9',.36,emission=1.5)
    scene = bpy.context.scene
    scene.name = 'LUMA field service'
    scene.frame_end, scene.render.fps = 145,24
    parts.assembly('lens-carousel',carousel,(-2.03,-.26,0))
    parts.assembly('sample-case-shelf',shelf,(.04,.20,0))
    parts.assembly('field-service-terminal',terminal,(2.21,.04,0))
    parts.studio()
    scene.camera.location = (2.45,-10.8,5.45)
    scene.camera.rotation_euler = (Vector((.11,0,1.0))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 7.05
    scene.render.resolution_y = 850
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'field-service.blend'),compress=True)
