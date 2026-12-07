"""Author a self-leveling seedling wheel and a moving potting bench."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_propagation_modeling', SOURCE/'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, disc, tube, letters = base.box, base.slab, base.disc, base.tube, base.letters
bead = model.equipment.bead
HUB = Vector((0,.12,1.339))
RADIUS = .894
SLIDE = Vector((.35,-.416,1.045))
LENS = Vector((.35,.253,1.84))


def ring(name, center, rx, rz, radius, material):
    x,y,z=center
    tube(name,[(x+rx*cos(i*tau/72),y,z+rz*sin(i*tau/72)) for i in range(73)],radius,material)


def leaf(name, start, end, width, finish, ridge):
    a,b=Vector(start),Vector(end)
    cross=(b-a).cross(Vector((0,0,1))).normalized()
    verts=[]
    for row in range(7):
        t=row/6
        center=a.lerp(b,t)
        center.z+=.040*sin(pi*t)
        breadth=width*(sin(pi*t)*.97+.03)**.65
        for u in (-1,-.52,0,.52,1):
            verts.append(center+cross*breadth*u+Vector((0,0,.045*sin(pi*t)*abs(u)**1.7)))
    faces=[(r*5+i,(r+1)*5+i,(r+1)*5+i+1,r*5+i+1) for r in range(6) for i in range(4)]
    blade=kit.mesh(name,verts,faces,foliage)
    pigment=blade.data.color_attributes.new(name='Seedling pigmentation',type='BYTE_COLOR',domain='CORNER')
    for face in blade.data.polygons:
        face.use_smooth=True
        for corner in face.loop_indices:
            pigment.data[corner].color=(ridge if face.index%4==1 else finish).diffuse_color


def rosette(x,y,z,kind,seed,scale=1):
    rng=Random(seed)
    colors=((jade,young,moss),(lettuce,lime,young),(bronze_leaf,moss,young))[kind%3]
    for i in range(7):
        t=i*2.39996+seed*.51
        width=scale*rng.uniform(.022,.044)
        length=scale*rng.uniform(.081,.145)
        stem=scale*rng.uniform(.033,.081)
        a=(x+length*.21*cos(t),y+length*.21*sin(t),z+stem)
        b=(x+length*cos(t),y+length*sin(t),z+stem+scale*rng.uniform(.015,.082))
        tube('Fine forked stem of the seedling',[(x,y,z),a],.0028*scale,moss)
        leaf('Crisp tapered seedling leaf',a,b,width,colors[(i+kind)%3],colors[1])
    if kind%3==2:
        tube('Slim violet bud stem',[(x,y,z),(x+.009,y-.019,z+.151*scale),(x+.023,y-.026,z+.224*scale)],.003,moss)
        for index in range(5):
            angle=index*tau/5
            leaf('Pale violet nursery blossom',(x+.023,y-.026,z+.220*scale),
                 (x+.023+.028*cos(angle)*scale,y-.026+.028*sin(angle)*scale,z+.238*scale),
                 .011*scale,violet,petal_glint)
        bead('Cream anther crown',(x+.023,y-.027,z+.238*scale),(.008,.008,.006),opal)


def plug(x,y,z,kind,seed,radius=.068):
    disc('Tapered fiber growing cup',(x,y,z+.030),radius*.82,.064,fiber)
    disc('Rounded reusable ceramic cup collar',(x,y,z+.062),radius,.021,porcelain)
    disc('Damp dark potting medium',(x,y,z+.074),radius*.80,.013,peat)
    rosette(x,y,z+.086,kind,seed)


def canopy():
    slab('Honed limestone pad below the propagator',0,.042,.060,3.17,1.23,.120,.275,stone)
    slab('Recessed elastomer support beneath the porcelain casts',0,.026,.145,2.96,1.05,.064,.235,graphite)
    for side in (-1,1):
        profile=[(1.02,.151),(1.48,.154),(1.53,.271),(1.522,.445),(1.49,.618),(1.472,.949),
                 (1.449,1.325),(1.468,1.699),(1.531,2.042),(1.469,2.565),(1.241,2.763),(.981,2.790),
                 (.952,2.653),(1.199,2.482),(1.266,1.901),(1.255,1.346),(1.259,.914),(1.211,.587),(1.008,.287)]
        kit.extrusion('Sculpted porcelain crescent leg with a rising haunch',profile,.495,porcelain,
                      lambda u,z,v:(side*u,-.020+v,z),.074)
        tube('Laminated ash rail tracing the side of the growth chamber',
             [(side*x,-.281,z) for x,z in ((1.398,.224),(1.417,.390),(1.410,.629),(1.380,1.036),
                 (1.376,1.61),(1.430,1.97),(1.374,2.401),(1.146,2.678))],.032,ash)
        slab('Bell-shaped ceramic plinth under the outer stanchion',side*1.225,-.077,.240,.543,.946,.173,.158,celadon)
        disc('Bronze foot adjustment visible through the stone', (side*1.255,-.444,.133),.033,.036,bronze)
        for i in range(5):
            box('Fine inset vents near the upper heat sink',(side*(1.43-i*.008),-.280,1.89-i*.096),(.064,.013,.015),graphite,.005)
    slab('Warm porcelain lintel with an inset light strip',0,-.016,2.789,2.84,1.013,.238,.27,porcelain)
    slab('Curved celadon canopy cap',0,.02,2.916,2.57,.915,.100,.234,celadon)
    slab('Routed ash joinery beside the propagation badge',0,-.524,2.799,1.64,.056,.151,.023,ash)
    letters('PROPAGATION',0,-.557,2.799,.082,porcelain)
    for side in (-1,1):
        tube('Recessed warm light following the underside of the arch',[(side*x,-.438,z) for x,z in
             ((.23,2.657),(.58,2.652),(.88,2.616),(1.080,2.511),(1.206,2.300))],.019,opal)
    kit.profile('Peacock green service shell behind the wheel',kit.rounded_outline(2.57,2.585,.311,1.438),.393,.227,graphite,.024)
    kit.profile('Recessed celadon backing to catch the grow light',kit.rounded_outline(2.382,2.441,.254,1.449),.249,.083,celadon,.026)
    for x in (-.782,-.680,-.578,.578,.680,.782):
        box('Drained slot in the back panel',(x,.202,1.61),(.019,.030,.570),spruce,.008)
    ring('Stationary opal guide beyond the ceramic wheel',(0,.18,HUB.z),1.006,1.014,.014,honey)
    ring('Stationary bronze outer scale',(0,.211,HUB.z),1.047,1.050,.021,bronze)
    for tick in range(24):
        a=tick*tau/24
        pin=box('Recessed bronze index on the propagation dial',(1.045*cos(a),.180,HUB.z+1.045*sin(a)),
                (.057 if tick%4==3 else .026,.026,.018),porcelain,.004)
        pin.rotation_euler.y=-a
    humidifier()


def humidifier():
    slab('Glazed catch pan at the bottom of the propagation bay',0,-.169,.191,1.35,.738,.086,.197,celadon)
    slab('Recessed drained surface in the catch pan',0,-.166,.233,1.131,.593,.018,.167,spruce)
    for i in range(12):
        x=(i-5.5)*.076
        box('Porcelain drain channels below the tray',(x,-.179,.248),(.030,.427,.013),porcelain,.004)
    for side in (-1,1):
        tube('Formed copper capillary feeding the atomizer tips',[(side*.93,.176,.349),(side*.73,.123,.384),
             (side*.58,.090,.478),(side*.54,-.083,.796),(side*.47,-.447,.897),(side*.38,-.478,.897)],.017,bronze)
        head=disc('Shallow celadon mist nozzle',(side*.38,-.478,.891),.045,.054,celadon)
        head.rotation_euler.y=side*.34
        disc('Opal washer inside the nozzle',(side*.376,-.479,.86),.026,.025,honey)
    slab('Ceramic readout below the tray feed',0,-.536,.212,.526,.052,.103,.023,graphite)
    letters('MIST STATION',0,-.567,.213,.046,porcelain)
    for side in (-1,1):
        disc('Rounded green stage lamp',(side*.303,-.526,.212),.031,.025,opal,(pi/2,0,0))


def rotor():
    ring('Brushed bronze outer rotor around the seedlings',(0,HUB.y,HUB.z),RADIUS,RADIUS,.040,bronze)
    ring('Celadon inner drive race',(0,HUB.y+.01,HUB.z),RADIUS-.063,RADIUS-.063,.021,celadon)
    for i in range(6):
        a=-pi/2+i*tau/6
        def point(radius,offset=0):
            return (radius*cos(a+offset),HUB.y-.008,HUB.z+radius*sin(a+offset))
        tube('Satin porcelain tapered radial link',[point(.18),point(.38,.13),point(.67,.094),point(RADIUS)],.043,porcelain)
        tube('Machined champagne rail inside the radial link',[point(.256),point(.42,.092),point(.69,.055)],.013,bronze)
        disc('Dark annular bearing receiving the tray pivot',point(RADIUS),.064,.052,graphite,(pi/2,0,0))
    disc('Fine bronze retaining boss at the rotating hub',(0,HUB.y-.038,HUB.z),.206,.154,bronze,(pi/2,0,0))
    disc('Rounded celadon hub cap',(0,HUB.y-.125,HUB.z),.155,.058,celadon,(pi/2,0,0))
    disc('Porcelain cap at the center of the wheel index',(0,HUB.y-.162,HUB.z),.083,.039,porcelain,(pi/2,0,0))


def tray(at,index):
    x,y,z=at
    y=-.211
    tube('Self-leveling bronze rails joining the carriage to its axle',[
        (x,HUB.y+.02,z),(x,HUB.y-.101,z),(x-.02,y+.143,z-.024),
        (x-.145,y+.133,z-.110),(x-.253,y+.109,z-.119)],.016,bronze)
    tube('Paired bronze rail on the opposite side of the carriage',[
        (x,HUB.y+.02,z),(x,HUB.y-.101,z),(x+.02,y+.143,z-.024),
        (x+.145,y+.133,z-.110),(x+.253,y+.109,z-.119)],.016,bronze)
    slab('Formed ceramic grow tray lip',x,y,z-.104,.598,.389,.112,.098,celadon)
    slab('Porcelain drain surface above capillary channels',x,y,z-.048,.548,.349,.047,.082,porcelain)
    slab('Inset dark potting mat',x,y,z-.024,.476,.293,.022,.080,peat)
    for column in (-1,0,1):
        cx=x+column*.163
        plug(cx,y+.021*(column%2),z-.012,(index+column)%3,index*27+column+19)
    for dx in (-.22,.22):
        tube('Folded brass handle at the front of a seedling tray',[(x+dx,y-.177,z-.071),
             (x+dx,y-.215,z-.061),(x+dx*.72,y-.212,z-.061),(x+dx*.72,y-.177,z-.072)],.011,bronze)


def mist():
    rng=Random(352)
    vertices,faces=[],[]
    for side in (-1,1):
        for i in range(28):
            t=rng.uniform(.07,.95)
            x=side*(.372-.167*t)+rng.uniform(-.09,.09)*t
            y=-.468+.24*t+rng.uniform(-.08,.08)*t
            z=.859-.282*t
            first=len(vertices)
            height=.009+rng.uniform(0,.006)
            vertices.extend([(x+.004,y,z),(x,y+.004,z),(x-.004,y,z),(x,y-.004,z),
                             (x,y,z+height),(x,y,z-height)])
            for j in range(4):
                faces.extend(((first+j,first+(j+1)%4,first+4),(first+(j+1)%4,first+j,first+5)))
    kit.mesh('Backlit atomized droplets',vertices,faces,mint)


def wheel():
    canopy()
    drive=model.component('SeedlingWheel',HUB,rotor)
    trays=[]
    for i in range(6):
        a=-pi/2+i*tau/6
        at=HUB+Vector((RADIUS*cos(a),0,RADIUS*sin(a)))
        trays.append(model.component(f'SeedlingTray{i+1:02d}',at,lambda at=at,i=i: tray(at,i)))
    model.attach(drive,trays)
    spray=model.component('SeedlingMist',(0,-.465,.859),mist)
    index=[(1,(0,0,0))]
    pulses=[]
    for stop in range(6):
        begin=1+stop*60
        angle=stop*pi/3
        index.extend(((begin+28,(0,angle,0)),(begin+60,(0,angle+pi/3,0))))
        for frame,size in ((0,.001),(3,.001),(8,1),(20,1),(26,.001),(31,.001)):
            pulses.append((begin+frame,(size,size,size)))
    pulses.append((361,(.001,.001,.001)))
    model.keys(drive,'rotation_euler',index)
    for holder in trays:
        model.keys(holder,'rotation_euler',[(frame,(0,-angles[1],0)) for frame,angles in index])
    model.keys(spray,'scale',pulses)


def bench():
    slab('Honed pale stone isolation stand',0,.015,.065,2.85,1.365,.130,.239,stone)
    slab('Lower walnut-toned ash shelf',0,.075,.319,2.522,1.008,.142,.177,ash)
    for x, finish in ((-.502,celadon),(.612,graphite)):
        slab('Chamfered body of a potting-supply bin',x,.094,.491,.724,.603,.202,.101,finish)
        slab('Fitted ash bin lid with rounded corner radii',x,.090,.615,.769,.628,.059,.121,ash)
        box('Cast grip recessed into the bin front',(x,-.222,.506),(.286,.042,.081),spruce,.020)
        box('Pale porcelain label on the supply bin',(x,-.242,.438),(.205,.020,.044),porcelain,.007)
        for dx in (-.264,.264):
            tube('Cased ridges along the ash bin lid',[(x+dx,-.162,.644),(x+dx,.083,.647),(x+dx,.341,.643)],.009,bronze)
    slab('Warm porcelain continuous worktop',0,0,1.026,2.832,1.373,.142,.235,porcelain)
    slab('Celadon support molding at the bottom of the bench',0,.024,.959,2.71,1.203,.102,.192,celadon)
    for side in (-1,1):
        x=side*1.109
        tube('Swept ceramic trestle beneath the root inspection bench',[
            (x,-.39,.149),(x,-.33,.294),(x,-.22,.573),(x,-.20,.822),(x,-.305,.956)],.087,porcelain)
        tube('Rear tapered wooden leg under the shallow tray',[
            (x,.425,.145),(x,.374,.367),(x,.267,.626),(x,.246,.944)],.064,ash)
        disc('Champagne fastener at the front of the worktop',(x,-.597,1.106),.023,.021,bronze)
    slab('Bronze insert lining the shallow gray work mat',.31,-.008,1.105,1.304,1.024,.038,.156,bronze)
    slab('Drained green ceramic work mat',.31,-.014,1.124,1.257,.960,.033,.133,graphite)
    for x in (.144,.555):
        box('Guide channel for the seedling inspection sled',(x,-.026,1.141),(.039,.833,.032),bronze,.010)
    for i in range(6):
        x=-1.105+.131*(i%3)
        y=-.133+.196*(i//3)
        plug(x,y,1.116,i%3,i*7+23,.053)
    slab('Ash pad beneath the plant logbook',-.847,-.421,1.108,.617,.349,.053,.038,ash)
    for side in (-1,1):
        box('Pale leaf of the open propagation log',(-.845+side*.126,-.426,1.147),(.241,.255,.025),paper,.009).rotation_euler.y=side*.055
        for i in range(7):
            box('Fine graphite plant entries in the logbook',(-.845+side*.126,-.525+i*.032,1.166),
                (.143-.022*(i%3),.004,.002),spruce,.001)
    tube('Carved bronze pen on the open log',[(-1.049,-.489,1.169),(-1.113,-.373,1.166)],.008,bronze)
    tube('Curved ash arm carrying the root inspection light',[(.966,.434,1.113),(.965,.404,1.388),
         (.947,.395,1.732),(.880,.370,1.939),(.721,.334,2.043),(.427,.273,2.039),(.348,.254,1.922)],.055,ash)
    tube('Recessed extension track inside the lens arm',[(.961,.389,1.331),(.935,.351,1.646),
         (.866,.318,1.905),(.691,.281,2.002),(.425,.218,2.002)],.019,bronze)
    inset=box('Oblique celadon readout beneath the lens mast',(.940,.140,1.347),(.476,.271,.360),celadon,.067)
    inset.rotation_euler.x=-.47
    face=box('Shallow sprout chart on the readout',(.940,.002,1.403),(.385,.034,.255),spruce,.026)
    face.rotation_euler.x=-.47
    for i in range(7):
        height=.019+.015*i+.016*sin(i*2)
        bar=box('Small green leaf-height traces',(.814+.043*i,-.021-height*.23,1.367+height/2),(.019,.011,height),young,.005)
        bar.rotation_euler.x=-.47
    letters('LEAF PROFILE',.935,-.057,1.475,.039,opal)

    def sled():
        slab('Rounded porcelain sample sled',SLIDE.x,SLIDE.y,1.162,.465,.341,.055,.071,porcelain)
        for side in (-1,1):
            box('Captive bronze foot under the sled',(SLIDE.x+side*.194,SLIDE.y,1.152),(.056,.215,.043),bronze,.012)
        tube('Folded handle on the sample sled',[(.198,-.545,1.193),(.214,-.609,1.185),(.485,-.608,1.185),
             (.508,-.545,1.193)],.014,bronze)
    carriage=model.component('SeedlingInspectionSled',SLIDE,sled)

    def turntable():
        disc('Satin champagne turntable on the sled',(SLIDE.x,SLIDE.y,1.207),.137,.061,bronze)
        disc('Indexed celadon collar on the turntable',(SLIDE.x,SLIDE.y,1.244),.116,.026,celadon)
        plug(SLIDE.x,SLIDE.y,1.255,2,55,.082)
    platter=model.component('SeedlingInspectionTurntable',SLIDE+Vector((0,0,.174)),turntable)
    model.attach(carriage,[platter])

    def lens():
        x,y,z=LENS
        disc('Tapered bronze optical shaft',LENS+Vector((0,0,.067)),.065,.175,bronze)
        slab('Sculpted warm enamel investigation hood',x,y,z,.391,.333,.185,.143,celadon)
        disc('Opal annulus of the seedling inspection lens',(x,y,z-.092),.133,.044,opal)
        disc('Clear dark jade optic within the annulus',(x,y,z-.118),.106,.022,glass)
        for a in (pi*.25,pi*.75,pi*1.25,pi*1.75):
            disc('Captive alloy screw in the optical hood',(x+.146*cos(a),y+.135*sin(a),z-.075),.012,.016,bronze)
    reader=model.component('SeedlingLensHead',LENS,lens)
    sample=SLIDE+Vector((0,.670,0))
    model.keys(carriage,'location',[(1,SLIDE),(29,SLIDE),(68,sample),(173,sample),(210,SLIDE),(241,SLIDE)])
    model.keys(platter,'rotation_euler',[(1,(0,0,0)),(94,(0,0,0)),(139,(0,0,tau)),(241,(0,0,tau))])
    model.keys(reader,'location',[(1,LENS),(68,LENS),(92,LENS-Vector((0,0,.123))),
               (149,LENS-Vector((0,0,.123))),(172,LENS),(241,LENS)])


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    stone=rgb('Honed pale limestone composite','CBBD9F',.75,.04)
    porcelain=rgb('Warm porcelain composite','F3EAD4',.34,.11)
    celadon=rgb('Kiln-glazed celadon enamel','78A895',.31,.23)
    ash=rgb('Ash service joinery in warm honey','B18255',.63,.05)
    bronze=rgb('Brushed champagne bronze','BEA075',.32,.56)
    graphite=rgb('Peacock-green glass ceramic','244640',.39,.16)
    spruce=rgb('Oxidized green-black instrument liner','203A36',.52,.09)
    honey=rgb('Warm opal grow lamp','FFE2A6',.29,.09,.72)
    opal=rgb('Soft pearl grow-light inlay','E4F6C5',.30,.05,.61)
    mint=rgb('Diffused green mist droplets','ADDCCD',.29,.02,.25)
    mint.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.45
    mint.surface_render_method='DITHERED'
    fiber=rgb('Fired amber fiber growing cup','AF7751',.76,.02)
    peat=rgb('Fine moist potting soil','594E37',.92,.01)
    paper=rgb('Warm handmade specimen log paper','EDDFBB',.88,.02)
    jade=rgb('Glossy forest-green newborn leaves','608344',.47,.04)
    young=rgb('Fresh green translucent leaf ridge','98AB5D',.49,.04)
    moss=rgb('Deep olive stems and leaves','567044',.54,.03)
    lettuce=rgb('Tender green-and-gold leaves','769144',.43,.05)
    lime=rgb('Light translucent edges on new growth','BAC773',.52,.05)
    bronze_leaf=rgb('Bronze burgundy seedling leaves','91665B',.48,.06)
    violet=rgb('Pale mauve nursery flower','BAA3CE',.51,.03)
    petal_glint=rgb('Light lilac flower ridge','D2C6D9',.54,.02)
    foliage=rgb('Nursery leaf and flower pigments','FFFFFF',.48,.04)
    pigments=foliage.node_tree.nodes.new('ShaderNodeVertexColor')
    pigments.layer_name='Seedling pigmentation'
    foliage.node_tree.links.new(pigments.outputs['Color'],foliage.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    glass=rgb('Polished dark green lens','468C76',.21,.31)
    scene=bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps='LUMA Propagation Lab',361,24
    chamber=model.assembly('seedling-propagator',wheel,(-1.91,.23,0))
    workstation=model.assembly('seedling-inspection-bench',bench,(1.62,-.29,0))
    base.surface_materials.lay_out_uvs([chamber,workstation])
    model.studio()
    focus=Vector((-.08,0,1.27))
    scene.camera.location=(5.63,-10.0,4.82)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=7.79
    scene.render.resolution_x,scene.render.resolution_y=1600,1090
    scene.cycles.samples=40
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'propagation-lab.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials,packed=True)
        scene.frame_set(71)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
