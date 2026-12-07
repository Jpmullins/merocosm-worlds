"""Model Alder's twin cableway and an accessible, articulated panorama cabin."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('alder_cableway_parts', SOURCE/'build-alder-canopy.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, disc, slab, tube, letters = base.box, base.disc, base.slab, base.tube, base.letters
form = loads((SOURCE.parents[1]/'src/shared/luma-alder-cableway.json').read_text())
SPAN = form['span']
FLOOR = form['cabinFloor']
HEAD = form['hangerHeight']


def panel(name, outline, side, across, thickness, material, edge=.025):
    return kit.extrusion(name,outline,thickness,material,lambda y,z,d:(side*(across+d),y,z),edge)


def glazing(name, outer, inner, cross, depth):
    points = [cross(u,z,layer) for layer in (-depth/2,depth/2) for loop in (outer,inner) for u,z in loop]
    n = len(outer)
    polygons = []
    for i in range(n):
        j = (i+1)%n
        polygons.extend(((i,j,j+n,i+n),(i+2*n,i+3*n,j+3*n,j+2*n),
                         (i,i+2*n,j+2*n,j),(i+n,j+n,j+3*n,i+3*n)))
    kit.mesh(name+' frame',points,polygons,deep,.017)
    kit.mesh(name+' transparent pane',[cross(u,z,depth*.26) for u,z in inner],[tuple(range(n))],glass)


def window_panels():
    # Lightly tinted glazing is thin enough to reveal the seats, interior poles and floor.
    side = [(-.990,1.380),(-.942,1.730),(-.810,1.892),(-.454,1.905),(-.454,1.140),(-.885,1.145)]
    for sign in (-1,1):
        for end in (-1,1):
            contour = [(end*y,z) for y,z in side]
            inner = [(end*.72+(y-end*.72)*.85,1.52+(z-1.52)*.86) for y,z in contour]
            glazing('Fixed side glazing reveal',contour,inner,lambda y,z,d:(sign*(.857+d),y,z),.060)
    for end in (-1,1):
        contour = [(-.730,1.125),(.730,1.125),(.727,1.620),(.633,1.777),(.509,1.894),
                   (-.509,1.894),(-.633,1.777),(-.727,1.620)]
        inner = [(x*.91,1.50+(z-1.50)*.88) for x,z in contour]
        glazing('Clipped-corner panorama windscreen',contour,inner,lambda x,z,d:(x,end*(1.045+d),z),.075)
        tube('Subtle glazing reflection at the rake',[(x,end*(1.082-abs(x)*.006),z) for x,z in inner[3:6]],.013,highlight)
        for x in (-.549,.549):
            box('Recessed amber running lamp',(x,end*1.035,.650),(.196,.073,.070),deep,.024)
            box('Warm-white light guide',(x,end*1.079,.650),(.163,.024,.036),opal,.018)


def cabin_body():
    slab('Continuous graphite elastomer bumper',0,0,.063,1.853,2.282,.118,.283,deep)
    slab('Porcelain honeycomb floor shell',0,0,.125,1.803,2.250,.139,.270,pearl)
    slab('Non-slip cabin floor',0,0,FLOOR-.022,1.653,2.062,.044,.194,rubber)
    lower = [(-1.128,.155),(-1.115,.430),(-1.082,.701),(-1.024,.962),
             (-.962,1.110),(.960,1.110),(1.021,.965),(1.098,.647),(1.125,.406),(1.129,.155)]
    for sign in (-1,1):
        # The door opening continues down to the floor between the scalloped side skirts.
        for end in (-1,1):
            outline=[(end*abs(y),z) for y,z in lower[:5]]+[(end*.459,1.110),(end*.459,.177)]
            panel('Porcelain composite outside skirt',outline,sign,.793,.110,pearl,.060)
            panel('Sea-green wraparound side applique',[(y*.985,.677+(z-.677)*.62) for y,z in outline],
                  sign,.857,.022,sage,.030)
        tube('Continuous bronze threshold lip',[(sign*.874,y,FLOOR+.049) for y in (-.420,0,.420)],.022,bronze)
        for end in (-1,1):
            tube('Molded corner upright',[(sign*.801,end*1.03,.731),(sign*.836,end*1.014,1.153),
                 (sign*.818,end*.920,1.675),(sign*.733,end*.777,1.980)],.077,pearl)
    for end in (-1,1):
        outline = [(-.818,.193),(.818,.193),(.817,.518),(.772,.823),(.693,.988),(-.690,.988),(-.773,.823),(-.816,.518)]
        kit.profile('Rounded sea-green low end shell',outline,end*1.057,.090,sage,.056)
        kit.profile('Soft white number-free service panel',[(x*.62,.51+(z-.51)*.53) for x,z in outline],end*1.113,.031,pearl,.042)
        tube('Lower bronze bumper line',[(x,end*(1.127-.047*abs(x)),.264) for x in (-.67,-.32,.32,.67)],.025,bronze)
        letters('ALDER',0,end*1.137,.540,.105,deep)
        if end > 0:
            obj = bpy.data.objects.get('Wayfinding ALDER.001')
            if obj:
                obj.rotation_euler.z = pi
    window_panels()
    slab('Gasket between the fuselage and crown',0,0,1.939,1.725,2.100,.064,.279,deep)
    slab('Pressed porcelain cabin crown',0,0,2.038,1.748,2.135,.180,.297,pearl)
    slab('Appliqued apricot maintenance access',0,.100,2.143,1.087,1.216,.041,.203,apricot)
    for x in (-.352,.352):
        for y in (-.239,.411):
            disc('Flush cover fastener',(x,y,2.169),.024,.014,bronze)
    for x in (-.37,.37):
        slab('Curved laminated ash seat plinth',x,.704,.502,.682,.463,.192,.131,wood)
        slab('Ribbed upholstered seat cushion',x,.688,.614,.628,.363,.071,.104,apricot)
        for y in (.429,-.737):
            tube('Brushed passenger handhold',[(x,y,.184),(x,y+.009,.635),(x,y+.02,1.542),(x,y+.035,1.851)],.031,bronze)
        for y in (-.580,.570):
            slab('Low-glare warm cabin reading light',x,y,1.924,.288,.124,.026,.055,opal)
    slab('Porcelain electronics cover behind the bench',0,.943,.438,1.398,.176,.509,.136,pearl)
    tube('Warm cabin grab rail under the crown',[(0,-.585,1.837),(0,0,1.891),(0,.593,1.837)],.037,wood)
    for y in (-.41,-.29,-.17,-.05,.07,.19,.31,.43):
        box('Raised slip-resistant center aisle thread',(0,y,FLOOR+.013),(.575,.028,.014),bronze,.006)


def door(side, end):
    x,y = side*.866,end*.214
    slab('Soft-touch lower door mounting channel',x,y,.558,.093,.419,.736,.106,deep)
    box('Powder-coated sliding panel lower body',(x+side*.048,y,.553),(.083,.418,.729),pearl,.049)
    box('Inset apricot door kick panel',(x+side*.096,y,.310),(.031,.344,.154),apricot,.032)
    outline = [(-.209,.892),(.209,.892),(.209,1.751),(.160,1.827),(-.160,1.827),(-.209,1.751)]
    inset = [(a*.81,1.367+(z-1.367)*.914) for a,z in outline]
    glazing('Sliding door glazing',outline,inset,lambda a,z,d:(x+side*(.062+d),y+a,z),.068)
    tube('Vertical bowed bronze grip',[(x+side*.108,y-end*.123,.826),(x+side*.144,y-end*.123,.915),
         (x+side*.144,y-end*.123,1.135),(x+side*.111,y-end*.123,1.197)],.019,bronze)
    box('Door proof indicator',(x+side*.104,y+end*.079,.791),(.019,.074,.033),mint,.012)


def cabin():
    cabin_body()
    slab('Recessed rooftop hanger collar',0,0,2.166,.607,.974,.095,.134,deep)
    for x in (-.191,.191):
        tube('Bent cast-bronze hanger arm',[(x,-.265,2.210),(x,-.189,2.449),(x,-.106,2.651),(x,-.029,2.799)],.054,bronze)
        slab('Twin sealed sliding guide shoe',x,-.013,2.798,.177,.303,.083,.069,deep)
        disc('Polished guide roller end cap',(x,-.058,2.784),.047,.085,opal,(0,pi/2,0))
        disc('Titanium hanger bearing cap',(x,-.190,2.314),.068,.029,sage,(0,pi/2,0))
    tube('Continuous safety tether over the hanger',[(0,-.26,2.21),(0,-.21,2.46),(0,-.102,2.697),(0,0,2.826)],.022,deep)
    slab('Narrow transit range tag',0,-.261,2.290,.252,.048,.092,.027,sage)
    model.anchor('CableCabinSuspension',(0,0,HEAD))
    for side,label in ((-1,'West'),(1,'East')):
        for end,tip in ((-1,'Front'),(1,'Rear')):
            position = (side*.866,end*.214,FLOOR)
            pivot = model.component('CabinDoor'+label+tip,position,lambda side=side,end=end: door(side,end))
            open_at = (position[0]+side*.071,position[1]+end*.379,position[2])
            model.keys(pivot,'location',[(1,position),(8,position),(24,open_at),(70,open_at),(90,position),(97,position)])
            pivot.animation_data.action.name = 'Boarding doors'


def deck_at(y, height, high):
    # Boarding aisles flank the moving lanes so both cars have clear doors at either terminal.
    for x,width in ((-2.546,.730),(0,.580),(2.546,.730)):
        slab('Chamfered cast platform slab',x,y,height-.070,width,3.390,.141,.085,pearl)
        slab('Ash boarding surface',x,y,height+.004,width-.047,3.322,.025,.077,wood)
        for offset in (-1.32,-1.08,-.84,-.60,-.36,-.12,.12,.36,.60,.84,1.08,1.32):
            box('Flush porcelain deck grip',(x,y+offset,height+.024),(width-.161,.015,.006),rubber,.004)
        for side in (-1,1):
            strip_x=x+side*(width/2-.048)
            slab('Apricot boarding edge strip',strip_x,y,height+.033,.070,3.002,.010,.026,apricot)
        if high:
            for j in (-.901,.901):
                slab('Raised pier footing',x,y+j,.112,width+.123,.473,.217,.103,stone)
                tube('Porcelain legs beneath the raised deck',[(x,y+j,.204),(x,y+j,height-.139)],.078,pearl)
                tube('Bronze diagonal deck bracing',[(x,y+j,.274),(x,y+j*.38,height-.139)],.032,bronze)
        else:
            slab('Moss-gray bottom shoe of the low dock',x,y,.083,width+.073,3.245,.166,.112,stone)
            for j in (-1.107,1.107):
                tube('Short low deck mounting post',[(x,y+j,.161),(x,y+j,height-.141)],.085,pearl)
    for x in (-2.886,2.886):
        for dy in (-1.657,-.878,.878,1.657):
            post = (x,y+dy,height)
            tube('Porcelain rail baluster',[post,(x,y+dy,height+.751)],.034,pearl)
        for h,r,finish in ((.79,.053,wood),(.433,.019,bronze),(.232,.015,bronze)):
            tube('Warm ash handrail and stainless infill',[(x,y-1.665,height+h),(x,y+1.665,height+h)],r,finish)
    rear = y+(1.895 if not high else -1.895)
    slab('Landing crosswalk beyond the cable ends',0,rear,height-.048,5.835,.573,.118,.135,wood)
    if not high:
        for row in range(3):
            y0 = rear+.232+row*.227
            height0 = height-(row+1)*.185
            slab('Milled anti-slip approach tread',0,y0,height0-.060,2.751,.277,.133,.071,pearl)
    for x in (-2.52,2.52):
        box('Small recessed protective platform anchor',(x,rear,height+.041),(.192,.148,.071),bronze,.020)
        landmark = rear+(-.24 if high else .24)
        bend = .057 if x>0 else -.057
        tube('Queue guide post with bolted collar',[(x,landmark,height),(x,landmark,height+.570),
             (x-bend,landmark,height+.739)],.040,bronze)
        box('Enamel dock status plate',(x,landmark,height+.721),(.228,.091,.174),sage,.031)
        box('Recessed horizontal dock status light',(x,landmark-.049,height+.730),(.140,.031,.036),mint,.011)


def terminal(y, height, high):
    deck_at(y,height,high)
    cable_height=height-FLOOR+HEAD
    # Broad terminal cap, and two open frames that flank rather than obstruct the cabins.
    for x in (-2.672,2.672):
        for offset in (-1.063,1.063):
            disc('Stone-isolated circular post footing',(x,y+offset,.161),.273,.311,stone)
            tube('Inclined porcelain structural spindle',[(x,y+offset,.276),(x*.987,y+offset*.93,height+.483),
                 (x*.951,y+offset*.85,cable_height-.496),(x*.924,y+offset*.77,cable_height+.362)],.112,pearl)
            tube('Satin exposed fixing at roof junction',[(x*.951,y+offset*.85,cable_height-.53),
                 (x*.924,y+offset*.78,cable_height+.362)],.032,bronze)
    roof = [(-1.472,.190),(-1.092,.326),(-.454,.449),(.452,.449),(1.094,.326),(1.474,.190),
            (1.477,.376),(1.111,.521),(.456,.641),(-.456,.641),(-1.111,.521),(-1.477,.376)]
    kit.extrusion('Shaped porcelain weather canopy',[(y+dy,cable_height+height0) for dy,height0 in roof],
                  5.16,pearl,lambda by,z,x:(x,by,z),.067)
    for x in (-1.58,0,1.58):
        tube('Rolled rain channel along the cable station roof',[(x,y+dy,cable_height+z+.011)
             for dy,z in roof[6:]],.016,bronze)
    for dy in (-1.313,1.313):
        tube('Formed sage gutter on the terminal cap',[(-2.487,y+dy,cable_height+.333),
             (0,y+dy,cable_height+.387),(2.487,y+dy,cable_height+.333)],.061,sage)
        slab('Opal boarding light strip',0,y+dy*.82,cable_height+.297,4.376,.089,.038,.043,opal)
    for x in form['lanes']:
        for offset in (-.906,.906):
            slab('Dark cable return housing',x,y+offset,cable_height+.255,.719,.492,.241,.109,deep)
            slab('Apricot machinery access plate',x,y+offset,cable_height+.362,.516,.331,.048,.087,apricot)
            for side in (-1,1):
                disc('Machined guide bearing',(x+side*.287,y+offset,cable_height+.116),.079,.073,bronze,(0,pi/2,0))
    front=y-1.674
    box('Silk-screened stop name plate',(0,front,cable_height+.334),(2.172,.107,.239),sage,.051)
    letters('CANOPY DECK' if high else 'ALDER TRAIL',0,front-.061,cable_height+.342,.120,pearl)
    for x in (-2.13,2.13):
        disc('Recessed platform occupancy light',(x,y-.820,height+.862),.053,.042,mint)


def cable_y(t):
    return (form['lowerDeck']+(form['upperDeck']-form['lowerDeck'])*t-FLOOR+HEAD)-form['sag']*4*t*(1-t)


def infrastructure():
    terminal(SPAN/2,form['lowerDeck'],False)
    terminal(-SPAN/2,form['upperDeck'],True)
    model.anchor('CablewayOrigin',(0,0,0))
    for x in form['lanes']:
        for belt in (-.189,.189):
            points=[(x+belt,SPAN*(.5-t),cable_y(t)) for t in (i/72 for i in range(73))]
            tube('Continuous tensioned twin guide rope',points,.036,bronze)
            for j in (0,72):
                disc('Crimped cable end ferrule',points[j],.057,.229,deep,(pi/2,0,0))
        for fraction in (.24,.49,.74):
            cable = cable_y(fraction)
            offset = SPAN*(.5-fraction)
            tube('Fine spacing tie between guide ropes',[(x-.188,offset,cable+.041),(x+.188,offset,cable+.041)],.016,deep)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = kit.material
    pearl = mat('Warm porcelain composite','EFE6D6',.39,.08)
    sage = mat('Sea-glass jade satin enamel','7EAD9C',.35,.22)
    deep = mat('Charcoal teal elastomer and gaskets','34474B',.55,.14)
    rubber = mat('Textured low slip natural rubber','626F68',.75,.04)
    wood = mat('Ash service joinery','B38B60',.64)
    stone = mat('Limestone composite in warm gray','A9AA94',.82)
    bronze = mat('Machined champagne-bronze cable hardware','AB9677',.38,.63)
    apricot = mat('Apricot ceramic','DF936A',.41,.15)
    glass = mat('Pale smoked aquamarine panorama glazing','87C5C8',.26,.24)
    glass.surface_render_method = 'BLENDED'
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .24
    highlight = mat('Soft pale optical glazing rim','C0DEDB',.31,.30)
    opal = mat('Warm opal lamp diffusers','FFF2CE',.34,.03,.66)
    mint = mat('Mint dock and door witness lights','9EECC9',.40,.07,.58)
    scene = bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end = 'LUMA Alder Canopy Cableway',24,97
    rail = model.assembly('alder-cableway',infrastructure,(0,0,0))
    vehicle = model.assembly('alder-cable-cabin',cabin,(4.15,3.73,0))
    base.base.surface_materials.lay_out_uvs([rail,vehicle])
    model.studio()
    aim = Vector((4.15,3.70,1.46))
    scene.camera.location = (9.29,-4.18,5.41)
    scene.camera.rotation_euler = (aim-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 4.63
    scene.render.resolution_x,scene.render.resolution_y = 1480,1120
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-cableway.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.base.surface_materials.dress(bpy.data.materials)
        rail[0].hide_render = True
        scene.frame_set(45)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            rail[0].hide_render = False
            y=-.84
            t=.5-y/SPAN
            vehicle[1].location = (form['lanes'][0],y,cable_y(t)-HEAD)
            scene.frame_set(1)
            aim = Vector((0,0,2.8))
            scene.camera.location = (19.32,16.66,12.13)
            scene.camera.rotation_euler = (aim-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale = 19.3
            scene.render.filepath = args[1]
            bpy.ops.render.render(write_still=True)
