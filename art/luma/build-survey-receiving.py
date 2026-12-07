"""Build the survey receiving scanner, its cassette and the keyed inspection cycle."""

from array import array
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_receiving_parts', SOURCE/'build-skylark-turnaround.py')
parts = module_from_spec(spec)
spec.loader.exec_module(parts)
model, kit = parts.model, parts.kit
box, disc, slab, tube, letters = parts.box, parts.disc, parts.slab, parts.tube, parts.letters


def stencil(text, x, y, z, size=.035, color=None):
    letters(text, x, y, z, size, color or pale)


def scanner_readout():
    image = bpy.data.images.new('Survey cassette inspection artwork', width=384, height=192, alpha=False)
    pixels = array('f')
    for y in range(192):
        for x in range(384):
            color = (.026,.066,.074,1)
            if (x%22 == 0 and 16 < y < 175) or (y%22 == 0 and 15 < x < 367):
                color = (.041,.104,.112,1)
            if 22 <= x < 234 and 29 < y < 158:
                wave = .55*sin(x*.067)+.24*cos(x*.12)+.21*sin(x*.016+x*x*.000006)
                if abs(y-(95+37*wave)) < 2:
                    color = (.34,.84,.68,1)
                elif 47 < y < 53 and x%14 < 10:
                    color = (.096,.33,.302,1)
            if 258 < x < 354:
                if any(abs(y-line) < 2 and x < end for line,end in ((38,323),(55,351),(129,327),(151,347))):
                    color = (.28,.55,.575,1)
                if 71 < y < 110 and x%19 < 11 and y < 97+11*cos(x*.23):
                    color = (.92,.60,.365,1) if x < 306 else (.31,.71,.60,1)
            if y in (8,182) and 11 < x < 372 or x in (11,372) and 8 < y < 182:
                color = (.27,.47,.47,1)
            pixels.extend(color)
    image.pixels.foreach_set(pixels)
    image.update()
    image.pack()
    material = kit.material('Polarized glass diagnostic display', '10333B', .29, .05)
    nodes = material.node_tree.nodes
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = image
    uv = nodes.new('ShaderNodeUVMap')
    uv.uv_map = 'Artwork'
    material.node_tree.links.new(uv.outputs['UV'],texture.inputs['Vector'])
    shader = nodes.get('Principled BSDF')
    material.node_tree.links.new(texture.outputs['Color'],shader.inputs['Base Color'])
    material.node_tree.links.new(texture.outputs['Color'],shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value = .66
    return material


def display(x, y, z, w, h, material):
    mesh = bpy.data.meshes.new('Optically laminated screen glass')
    mesh.from_pydata([(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)],[],[(0,1,2,3)])
    mesh.update()
    uv = mesh.uv_layers.new(name='Artwork')
    for loop, coordinate in zip(uv.data, ((0,0),(1,0),(1,1),(0,1))):
        loop.uv = coordinate
    obj = bpy.data.objects.new('Laminated scan result display',mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)


def cassette(x=0, y=0, base=0):
    slab('Gasketed porcelain cassette shell',x,y,base+.062,.716,.467,.124,.106,pearl)
    slab('Continuous molded protection bumper',x,y,base+.075,.727,.478,.039,.108,ink)
    slab('Sea-glass cassette lid',x,y,base+.123,.698,.454,.065,.104,celadon)
    slab('Asymmetric apricot indexing band',x+.238,y,base+.154,.101,.410,.016,.034,peach)
    slab('Etched enamel sample identity',x-.053,y-.103,base+.157,.296,.108,.013,.035,pale)
    existing = set(bpy.context.collection.objects)
    letters('SURVEY / 01',x-.053,y-.106,base+.164,.038,ink)
    label, = set(bpy.context.collection.objects)-existing
    label.rotation_euler.x = 0
    for side in (-1,1):
        for offset in (-.065,.0,.065):
            box('Cast impact rib on the cassette end',(x+side*.342,y+offset,base+.037),(.030,.023,.052),celadon,.009)
        disc('Flush service fastener on the lid',(x+side*.290,y+.130,base+.158),.025,.012,bronze)
        box('Spring latch recess on the cassette',(x+side*.225,y-.230,base+.085),(.108,.042,.074),ink,.019)
        box('Inset champagne latch',(x+side*.225,y-.252,base+.086),(.060,.019,.048),bronze,.012)
    tube('Soft-touch carrying bail',[(x-.114,y-.224,base+.072),(x-.090,y-.277,base+.048),
         (x+.090,y-.277,base+.048),(x+.114,y-.224,base+.072)],.019,rubber)
    for i in range(4):
        box('Contact pad in the cassette connector',(x-.112+.076*i,y+.237,base+.056),(.038,.009,.043),bronze,.007)


def side_cheek(side):
    # Hollow molded portal surround, thick at the crown and narrow around the viewing aperture.
    outline = [(-.756,.534),(-.764,1.675),(-.701,1.889),(-.552,2.080),(-.277,2.162),(.398,2.162),
               (.645,2.084),(.813,1.825),(.835,.529),(.558,.529),(.522,1.765),(.408,1.897),
               (.184,1.930),(-.230,1.934),(-.440,1.871),(-.524,1.733),(-.548,.548)]
    kit.extrusion('Molded porcelain side frame',outline,.222,pearl,lambda y,z,t:(side*.945+t,y,z),.063)
    skirt = [(-.48,.575),(-.52,1.247),(-.445,1.402),(-.236,1.472),(.497,1.431),(.636,1.207),(.636,.569)]
    kit.extrusion('Sea-glass lower sight shield',skirt,.041,teal,lambda y,z,t:(side*.925+t,y,z),.046)
    for z in (.668,.775,.882,.989,1.096):
        box('Channel in the molded side panel',(side*.952,.312,z),(.026,.363,.038),ink,.012)
    tube('Satin piping on the outside of the ceramic frame',
         [(side*1.067,-.612,.732),(side*1.067,-.614,1.658),(side*1.067,-.514,1.843),
          (side*1.067,-.274,2.034),(side*1.067,.358,2.042),(side*1.067,.628,1.901)],.021,bronze)
    for y in (-.435,.394):
        disc('Recessed side panel fastener',(side*.970,y,.737),.027,.022,bronze,(0,pi/2,0))
    for y in (-.489,.547):
        box('Bridge bearing socket',(side*.715,y,1.738),(.218,.166,.169),ink,.040)


def receiving_scanner():
    slab('Rounded terrazzo service shoe',0,.061,.073,2.564,1.928,.146,.241,stone)
    slab('Vibration-isolation seam',0,.066,.184,2.329,1.713,.094,.196,rubber)
    slab('Sculpted porcelain equipment base',0,.045,.381,2.356,1.751,.357,.207,pearl)
    slab('Inset celadon scuff rail',0,-.035,.550,2.303,1.790,.069,.202,celadon)
    slab('Work chamber bronze support frame',0,.045,.592,1.789,1.478,.059,.159,bronze)
    slab('Recessed graphite tray bed',0,.049,.632,1.756,1.455,.043,.148,ink)
    slab('High ceramic crown',0,.046,2.071,2.134,1.590,.194,.169,pearl)
    slab('Rolled celadon visor edge',0,-.733,1.995,1.994,.148,.095,.070,celadon)
    slab('Apricot fitted upper access panel',0,.306,2.170,1.281,.618,.047,.144,peach)
    for x in (-.451,.451):
        slab('Shallow longitudinal top seam',x,.276,2.198,.018,.358,.012,.008,bronze)
        for y in (-.059,.494):
            disc('Recessed captive crown screw',(x,y,2.195),.024,.015,bronze)
    for i in range(6):
        slab('Debossed heat vent in the fitted cover',-.226+i*.090,.400,2.197,.050,.111,.011,.018,ink)
    for side in (-1,1):
        side_cheek(side)
        box('Side of the perforated rear optical panel',(side*.681,.679,1.285),(.111,.153,1.093),pearl,.042)
        tube('Polished gantry guide',[(side*.711,-.529,1.744),(side*.711,.597,1.744)],.035,bronze)
        tube('Inner opal strip at the chamber ceiling',[(side*.579,-.462,1.884),(side*.579,.533,1.884)],.031,opal)
        for y in (-.352,-.182,-.012,.158,.328):
            box('Inset conveyor rail bolt',(side*.515,y,.660),(.045,.034,.017),bronze,.008)
    slab('Reflecting inner chamber back',0,.699,1.255,1.210,.077,.988,.131,dark_teal)
    for i in range(9):
        box('Raised antireflection louver',(-.506+i*.126,.642,1.240),(.041,.054,.776),teal,.013)

    # Front fascia recesses, individual soft keys and packed artwork.
    slab('Bumper surrounding cassette intake',0,-.831,.642,1.517,.103,.077,.045,rubber)
    box('Dark recess behind the front serial plate',(-.625,-.832,.395),(.699,.043,.172),ink,.029)
    stencil('CASSETTE SCAN',-.625,-.858,.418,.058)
    stencil('FIELD RECEIVING',-.625,-.858,.350,.034)
    box('Raised beveled display housing',(.51,-.785,1.986),(.700,.061,.274),ink,.054)
    display(.51,-.817,1.987,.605,.194,screen)
    for i, (label, lamp) in enumerate((('LOAD',peach),('SCAN',blue),('CLEAR',mint))):
        x = -.797+.248*i
        box('Gasket around the '+label+' key',(x,-.789,1.971),(.190,.044,.096),ink,.024)
        box('Rubberized '+label+' key',(x,-.815,1.972),(.169,.025,.080),teal,.020)
        box(label+' status window',(x,-.832,1.993),(.094,.010,.015),lamp,.006)
        stencil(label,x,-.834,1.955,.022)
    for i in range(8):
        box('Elongated self-draining base grille',(.269+.086*i,-.831,.311),(.041,.024,.101),ink,.013)
    for x in (-.624,.624):
        disc('Captive screw beside the intake',(x,-.889,.642),.022,.018,bronze,(pi/2,0,0))
    stencil('LUMA',.869,-.834,.443,.053,ink)

    def sled():
        slab('Telescoping cassette pallet',0,-.426,.704,1.125,.638,.083,.095,bronze)
        slab('Ribbed sea-glass shock isolation mat',0,-.426,.754,1.040,.545,.038,.080,celadon)
        slab('Chamfered apricot pull lip',0,-.761,.703,1.134,.083,.112,.035,peach)
        for side in (-1,1):
            slab('Adjustable cassette alignment fence',side*.431,-.439,.791,.082,.444,.074,.039,ink)
        for row in range(11):
            box('Fine embossed pallet rib',((-5+row)*.081,-.434,.779),(.019,.396,.011),teal,.004)
        cassette(0,-.431,.785)

    def bridge():
        slab('Continuous molded scanning crossbeam',0,.451,1.747,1.575,.209,.165,.085,celadon)
        for side in (-1,1):
            slab('Guide bearing attached to the scanning bridge',side*.679,.451,1.724,.213,.231,.192,.057,ink)
        slab('Champagne trim across the bridge face',0,.319,1.757,1.210,.040,.052,.020,bronze)

    def optics():
        slab('Drop head porcelain casing',0,.445,1.541,.746,.377,.260,.127,pearl)
        slab('Graphite lip around the optical shoes',0,.449,1.390,.700,.325,.061,.113,ink)
        for x in (-.179,.179):
            disc('Machined aperture ferrule',(x,.443,1.352),.113,.056,bronze)
            disc('Optically coated inspection lens',(x,.443,1.314),.088,.032,blue)
            box('Arc of soft blue illumination',(x,.315,1.337),(.136,.032,.026),mint,.011)
        box('Diffusing line emitter between apertures',(0,.434,1.322),(.039,.197,.021),opal,.012)

    tray = model.component('ReceivingCassetteTray',(0,-.426,.704),sled)
    gantry = model.component('ReceivingScanBridge',(0,.451,1.747),bridge)
    head = model.component('ReceivingOpticalHead',(0,.445,1.541),optics)
    model.attach(gantry,[head])
    model.keys(tray,'location',[(1,(0,-.681,.704)),(18,(0,-.681,.704)),(52,(0,.099,.704)),
              (152,(0,.099,.704)),(185,(0,-.681,.704)),(205,(0,-.681,.704))])
    model.keys(gantry,'location',[(1,(0,.451,1.747)),(68,(0,.451,1.747)),(112,(0,-.402,1.747)),
              (130,(0,-.402,1.747)),(156,(0,.451,1.747)),(205,(0,.451,1.747))])
    model.keys(head,'location',[(1,(0,-.006,-.206)),(53,(0,-.006,-.206)),(68,(0,-.006,-.341)),
              (119,(0,-.006,-.341)),(134,(0,-.006,-.206)),(205,(0,-.006,-.206))])
    for joint in (tray,gantry,head):
        joint.animation_data.action.name = 'Cassette inspection'


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = kit.material
    pearl = mat('Warm porcelain composite','F0E7D9',.34,.06)
    pale = mat('Warm white ceramic enamel','F9F5DE',.39,.05)
    stone = mat('Limestone composite in warm gray','AFB2A6',.77,.04)
    celadon = mat('LUMA colorway enamel','86B6A5',.36,.18)
    teal = mat('Enameled deep sea glass','528580',.36,.17)
    dark_teal = mat('Ceramic chamber reflector','31575A',.42,.25)
    ink = mat('Nonreflective graphite gasket','233A42',.62,.07)
    rubber = mat('Soft charcoal elastomer','3C5050',.71,.04)
    peach = mat('Soft apricot anodized alloy','DE9A70',.39,.34)
    bronze = mat('Machined satin champagne metal','BA9E7E',.38,.61)
    opal = mat('Warm opal optical liner','FFF0C8',.32,.04,.57)
    mint = mat('Mint witness lights','9EEBC8',.34,.05,.81)
    blue = mat('Blue optical coat','74BAD5',.22,.32,.37)
    screen = scanner_readout()
    scene = bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end = 'LUMA Survey Receiving',24,205
    assemblies = [model.assembly('survey-return-scanner',receiving_scanner,(0,0,0)),
                  model.assembly('survey-optical-cassette',cassette,(1.75,-.61,.005))]
    parts.source.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((.18,-.039,1.02))
    scene.camera.location = (4.05,-6.22,3.22)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 4.48
    scene.render.resolution_x,scene.render.resolution_y = 1520,1100
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-receiving.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        parts.source.surface_materials.dress(bpy.data.materials)
        scene.frame_set(36)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            focus = Vector((-.010,-.191,1.239))
            scene.camera.location = (2.77,-5.88,2.77)
            scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale = 2.63
            scene.frame_set(101)
            scene.render.filepath = args[1]
            bpy.ops.render.render(write_still=True)
