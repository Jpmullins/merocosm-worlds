"""Author the Windward air-filter chamber, roll-chart reader, and sample prep island."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec=spec_from_file_location('luma_windward_air_lab_modeling',SOURCE/'build-lantern-court.py')
base=module_from_spec(spec)
spec.loader.exec_module(base)
model,kit=base.model,base.kit
box,disc,slab,tube,letters=base.box,base.disc,base.slab,base.tube,base.letters
HINGE=(.971,-.574,1.503)
CARRIER=(.507,-.882,1.024)
PROBE=(.507,-.093,1.797)
PAPER=(0,-.177,1.343)
RADIUS=.246
READ=.47


def inset(name,x,y,z,w,h,r,face=None):
    outline=[(p+x,q) for p,q in kit.rounded_outline(w,h,r,z)]
    return kit.profile(name,outline,y,.049,face or indigo,.017)


def cassette(x,y,z):
    disc('Reinforced bronze ring around the filter cassette',(x,y,z+.030),.157,.057,bronze)
    disc('Satin indigo gasket under the filter',(x,y,z+.060),.128,.022,indigo)
    disc('Fine pale particle collection membrane',(x,y,z+.077),.113,.019,paper)
    for radius in (.026,.048,.076,.104):
        tube('Fine concentric membrane reinforcement',[(x+radius*cos(tau*i/32),y+radius*sin(tau*i/32),z+.088)
             for i in range(33)],.0027,opal)
    for index in range(12):
        angle=index*tau/12
        disc('Small machined opening in the filter rim',(x+.137*cos(angle),y+.137*sin(angle),z+.063),
             .009,.011,indigo)
    box('Rust-orange key on the filter cassette',(x+.151,y,z+.036),(.061,.065,.047),copper,.013)


def carrier():
    x,y,z=CARRIER
    slab('Color-coded air sample carriage',x,y,z-.017,.608,.481,.069,.094,enamel)
    slab('Dark graphite cradle recess',x,y,z+.024,.403,.317,.021,.095,indigo)
    cassette(x,y+.014,z+.036)
    tube('Folded loading grip at the front of the carriage',[(x-.283,y-.152,z+.014),
          (x-.264,y-.284,z+.036),(x-.163,y-.323,z+.049),(x+.163,y-.323,z+.049),
          (x+.264,y-.284,z+.036),(x+.283,y-.152,z+.014)],.021,pearl)
    for side in (-1,1):
        box('Captive bronze guide shoe on the moving tray',(x+side*.283,y+.103,z-.045),(.060,.123,.055),bronze,.013)


def door():
    x,y,z=HINGE
    outline=[(.071,1.265),(.069,1.717),(.117,1.857),(.209,1.900),(.785,1.900),(.890,1.834),
             (.927,1.750),(.930,1.265),(.845,1.201),(.158,1.201),(.093,1.227)]
    tube('Large round bronze gasket at the chamber hatch',[(u,y-.041,v) for u,v in (*outline,outline[0])],.033,bronze)
    tube('Pearl trim molded around the filter chamber window',[(u,y-.062,v) for u,v in (*outline,outline[0])],.023,pearl)
    pane=kit.mesh('Thin pale glazed window revealing the moving filter',
                  [(u,y-.045,v) for u,v in outline],[tuple(reversed(range(len(outline))))],glass)
    pane.data.polygons[0].use_smooth=False
    inset('Small dark lab latch',.126,y-.075,1.390,.113,.222,.049)
    box('Soft coral latch lever',(.128,y-.108,1.398),(.079,.055,.154),copper,.026).rotation_euler.x=-.18
    for h in (1.303,1.716):
        tube('Hinge bridge between the panel and the chamber',[(.896,y-.027,h),(x,y,h)],.033,enamel)


def probe():
    x,y,z=PROBE
    disc('Upper bronze bellows guide',(x,y,z+.015),.091,.160,bronze)
    disc('Thick pale ceramic optical head',(x,y,z-.093),.168,.136,pearl)
    disc('Celadon induction ring on the moving head',(x,y,z-.158),.153,.044,enamel)
    disc('Black recessed aperture beneath the head',(x,y,z-.192),.105,.042,indigo)
    disc('Opal optical annulus at the bottom',(x,y,z-.219),.091,.019,mint)
    for k in range(8):
        a=k*tau/8
        disc('Bronze calibration cap screw',(x+.140*cos(a),y+.140*sin(a),z-.022),.010,.032,bronze)


def chamber():
    slab('Honed limestone isolation plinth',0,0,.080,2.544,1.263,.160,.245,stone)
    slab('Inset dark elastomer cabinet shoe',0,.016,.188,2.391,1.029,.107,.228,indigo)
    slab('Continuous celadon cabinet behind the filter cradle',0,.188,.691,2.382,.808,.995,.186,enamel)
    for z in (.466,.742):
        for x in (-.682,.114):
            inset('Recessed notebook drawer in the air sampler',x,-.232,z,.703,.194,.062,pearl)
            tube('Slim brass pull above the ventilated drawer',[(x-.223,-.275,z-.008),(x-.176,-.312,z+.014),
                 (x+.171,-.312,z+.014),(x+.224,-.275,z-.008)],.012,bronze)
    for x in (-1.04,1.04):
        # Organic tapered ceramic castings surround a contrasting graphite service panel.
        outline=[(-.439,.247),(.411,.246),(.569,.423),(.566,1.58),(.453,1.879),(.228,2.080),
                 (-.105,2.131),(-.377,2.094),(-.459,1.893),(-.399,1.165),(-.508,.691)]
        kit.extrusion('Tapered porcelain cast pylon for the filter lab',outline,.272,pearl,
                      lambda y,z,d:(x+d,y,z),.054)
        tube('Narrow bronze seam through the curve of the outer casting',[(x,-.463,.311),
            (x,-.471,.640),(x,-.405,1.194),(x,-.425,1.856),(x,-.378,2.013),(x,-.20,2.073)],.015,bronze)
    slab('Stepped porcelain roof around the chamber gauge',0,.023,2.073,2.310,1.142,.211,.169,pearl)
    slab('Narrow indigo exhaust grille on the roof',.528,.224,2.183,.879,.227,.028,.055,indigo)
    for i in range(8):
        x=.191+i*.093
        fin=box('Angled celadon fin in the exhaust grille',(x,.224,2.206),(.033,.168,.035),enamel,.010)
        fin.rotation_euler.y=.30
    slab('Warm light lip under the reading chamber hood',.487,-.493,1.981,1.038,.191,.046,.063,opal)
    slab('Spill and dust tray below the scanning chamber',.487,-.112,1.177,1.017,.874,.046,.097,indigo)
    slab('Recessed frosted panel behind the scanning head',.487,.504,1.584,1.046,.059,.776,.085,mint)
    for x in (.144,.870):
        tube('Guide bar supporting the descending reader',[(x,.003,1.868),(x,-.116,1.924),(x,-.286,1.930)],.025,bronze)
        tube('Sample carrier guide through the open chamber face',[(x,-.773,1.210),(x,-.375,1.217),(x,.342,1.217)],.017,pearl)
    for z in (1.303,1.716):
        disc('Structural bearing at the glazed hatch hinge',(HINGE[0],HINGE[1],z),.041,.142,bronze)
    glass_side=[(.978,-.547,1.184),(.978,.460,1.185),(.978,.460,1.919),(.978,-.548,1.919)]
    kit.mesh('Transparent right chamber wall',glass_side,[(0,1,2,3)],glass)

    slab('Molded rounded air-sample display housing',-.526,.071,1.614,.901,.472,.739,.155,enamel)
    inset('Recessed indigo air-sample readout',-.526,-.171,1.689,.788,.459,.077)
    letters('FILTER  SCAN',-.526,-.207,1.820,.089,opal)
    tube('Fine bar-chart baseline across the lacquer face',[(-.833,-.207,1.594),(-.221,-.207,1.594)],.004,pearl)
    for i in range(14):
        x=-.817+i*.042
        depth=max(.013,.024+.108*sin(i*.243)**2+.037*cos(i*1.806))
        box('Pearlescent particulate sample bar',(x,-.208,1.593+depth*.5),(.021,.012,depth),mint if i<10 else copper,.004)
    tube('Small inlet tube between the blue monitor and chamber',[(-.665,.311,1.527),(-.604,.382,1.411),
         (-.34,.387,1.315),(-.047,.405,1.318)],.025,bronze)
    for i in range(5):
        disc('Soft-touch test selector below the small readout',(-.826+i*.149,-.364,1.151),
             .044,.029,pearl if i in (0,2) else copper if i==4 else enamel)
    for x in (-1.185,1.185):
        for y in (-.315,.362):
            disc('Metal ring locking the air-sampler shell',(x,y,.353),.025,.021,bronze,(0,pi/2,0))

    load=model.component('WindwardFilterCarrier',CARRIER,carrier)
    hatch=model.component('WindwardFilterHatch',HINGE,door)
    optical=model.component('WindwardFilterHead',PROBE,probe)
    travels=((1,0,0),(43,0,0),(65,0,.229),(98,.744,.229),(196,.744,.229),
             (225,0,.229),(250,0,0),(289,0,0))
    model.keys(load,'location',[(f,(CARRIER[0],CARRIER[1]+y,CARRIER[2]+z)) for f,y,z in travels])
    angles=((1,0),(17,0),(42,1.58),(99,1.58),(122,0),(175,0),(196,1.58),(250,1.58),(273,0),(289,0))
    model.keys(hatch,'rotation_euler',[(f,(0,0,a)) for f,a in angles])
    model.keys(optical,'location',[(f,(PROBE[0],PROBE[1],PROBE[2]+z)) for f,z in
               ((1,0),(122,0),(148,-.157),(163,-.157),(177,0),(289,0))])


def chart_point(x,angle,height=0):
    r=RADIUS+height
    return (x,PAPER[1]-r*cos(angle),PAPER[2]+r*sin(angle))


def weather_profile(angle):
    return .294*sin(angle*2-.43)+.109*sin(3*angle+.28)+.039*cos(7*angle)


def chart_roll():
    x,y,z=PAPER
    disc('Rolled pale chart paper on the main spindle',PAPER,RADIUS,1.869,paper,(0,pi/2,0))
    for sign in (-1,1):
        disc('Turned end cap at each chart edge',(sign*.960,y,z),RADIUS+.028,.077,bronze,(0,pi/2,0))
        disc('Tapered silver bearing inside the roll',(sign*1.005,y,z),.118,.040,indigo,(0,pi/2,0))
        disc('Tiny locking pin at the end of the spindle',(sign*1.033,y,z),.053,.052,pearl,(0,pi/2,0))
    for band in range(15):
        x=(band-7)*.112
        tube('Equal pressure divisions printed along the chart',[chart_point(x,tau*i/64,.0050) for i in range(65)],
             .0023 if band%4 else .0042,printed)
    for j in range(32):
        a=j*tau/32
        tube('Fine time division on the coated chart',[chart_point(x,a,.0055) for x in (-.852,.850)],.003,printed)
    for phase,length,mat in ((0,1,chart_teal),(.224,.64,copper)):
        tube('Continuous measured wind profile on the chart',
             [chart_point(length*weather_profile(tau*j/128+phase),tau*j/128,.010) for j in range(129)],
             .0072 if phase==0 else .0058,mat)
    tube('Apricot seam where the chart attaches to the spindle',[chart_point(x,2.43,.0065)
         for x in (-.914,-.48,0,.48,.914)],.0085,coral)


def cursor():
    x=weather_profile(READ)
    _,y,z=chart_point(x,READ,.017)
    box('Molded chart cursor on the transverse carriage',(x,y-.123,z+.244),(.248,.181,.145),pearl,.057)
    tube('Protective elbow on the moving chart cursor',[(x,y-.156,z+.239),(x,y-.186,z+.147),
         (x,y-.108,z+.073),(x,y-.04,z+.048),(x,y-.016,z+.016)],.030,enamel)
    tip=(x,y-.014,z+.020)
    disc('Small amber pinpoint of the optical trace',tip,.038,.044,copper,(pi/3,0,0))
    inset('Dark slit sidelight on the reading carriage',x,y-.223,z+.248,.137,.052,.017,indigo)
    box('Opal cursor status line',(x,y-.247,z+.246),(.080,.014,.017),opal,.007)


def recorder():
    for s in (-1,1):
        x=s*1.054
        slab('Rounded limestone shoe below the recorder',x,.055,.076,.663,1.141,.152,.151,stone)
        outline=[(-.461,.142),(.451,.142),(.567,.261),(.464,.795),(.312,1.179),(.205,1.276),
                 (-.085,1.268),(-.206,1.080),(-.271,.800),(-.467,.528)]
        kit.extrusion('Cutaway ash drum recorder pedestal',outline,.256,ash,lambda y,z,d:(x+d,y,z),.046)
        tube('Rounded bronze foot rail on the tapered leg',[(x+s*.140,-.434,.293),(x+s*.141,-.310,.541),
             (x+s*.142,-.192,.977),(x+s*.140,-.089,1.209)],.020,bronze)
    slab('Porcelain recorder bench with a scalloped edge',0,.040,1.125,2.998,1.387,.138,.210,pearl)
    slab('Dark moulded chart dust shield well',0,-.115,1.216,2.346,1.079,.093,.213,indigo)
    for side in (-1,1):
        x=side*1.127
        tube('Continuous enamel rail supporting the chart axis',[(x,.36,1.211),(x,.371,1.711),
             (x,.236,1.884),(x,-.229,1.933),(x,-.524,1.772),(x,-.547,1.406)],.056,enamel)
        disc('Bronze collar holding the recorder spindle',(x,PAPER[1],PAPER[2]),.114,.121,bronze,(0,pi/2,0))
    for y in (-.483,-.358):
        tube('Milled bronze transverse guide for the reader',[(-1.09,y,1.745),(0,y,1.748),(1.09,y,1.745)],.021,bronze)
    tube('Warm opal light tracing the back of the drum',[(-1.03,.278,1.795),(0,.291,1.845),(1.03,.278,1.795)],.022,opal)
    for i in range(6):
        x=-1.04+i*.416
        z=1.827+.045*(1-abs(x)/1.04)
        box('Fine registration block along the light rail',(x,.290,z),(.068,.057,.046),pearl,.014)
    letters('WINDWARD  /  PROFILE RECORDER',0,-.680,1.106,.069,indigo)
    for x in (-1.118,1.118):
        for i in range(3):
            disc('Low sealed pressure-selector control',(x,-.355+i*.179,1.206),.050,.022,
                 (enamel,opal,copper)[i])
    drum=model.component('WindwardChartDrum',PAPER,chart_roll)
    read=model.component('WindwardChartCursor',(0,0,0),cursor)
    turns,slides=[],[]
    x0=weather_profile(READ)
    for frame in range(1,241):
        t=max(0,min(1,(frame-13)/213))
        t=(t-.30*sin(tau*t)/tau)*tau
        turns.append((frame,(t,0,0)))
        slides.append((frame,(weather_profile(t+READ)-x0,0,0)))
    model.keys(drum,'rotation_euler',turns)
    model.keys(read,'location',slides)


def prep_island():
    slab('Warm limestone shoe below the preparation island',0,.021,.075,2.834,1.274,.150,.219,stone)
    slab('Brushed kickplate in the island toe recess',0,.0,.189,2.696,1.132,.097,.210,bronze)
    outline=[(-.476,.174),(.473,.174),(.574,.302),(.588,.659),(.523,.904),(.420,.991),
             (-.506,.981),(-.591,.707),(-.571,.310)]
    for x in (-1.055,1.055):
        kit.extrusion('Curved porcelain prep island end casting',outline,.313,pearl,lambda y,z,d:(x+d,y,z),.062)
    slab('Sealed muted teal preparation island shell',0,.127,.630,2.291,.913,.866,.132,enamel)
    for x in (-.60,.60):
        for i,z in enumerate((.456,.731)):
            inset('Ventilated porcelain drawer on the field-facing island side',x,-.356,z,1.087,.201,.061,pearl)
            tube('Rolled bronze drawer pull',[ (x-.251,-.397,z),(x-.201,-.420,z+.015),
                (x+.201,-.420,z+.015),(x+.251,-.397,z)],.019,bronze)
            box('Apricot drawer key',(x+.337,-.392,z+.035),(.120,.025,.035),
                copper if i==0 else opal,.008)
    slab('Rounded ash work slab at standing height',0,0,1.063,2.900,1.372,.171,.214,ash)
    slab('Easy-clean pale celadon work mat',-.285,.019,1.157,1.763,.914,.023,.138,enamel)
    for i in range(4):
        x=-.820+.352*i
        for y in (-.236,.278):
            disc('Circular marked placement in the clean mat',(x,y,1.172),.117,.014,indigo)
            if i in (0,2) or i==1 and y>0:
                cassette(x,y,1.180)
    slab('Warm notebook on the dry end of the island',.913,.203,1.174,.516,.391,.054,.039,opal)
    for i in range(7):
        x=.751+i*.055
        tube('Pencilled note across the open notebook',[(x,-.003,1.207),(x+.004,.121,1.213),
             (x-.005,.268,1.208)],.0027,printed)
    slab('Dry sample case with a padded lip',1.006,-.187,1.233,.347,.334,.168,.076,enamel)
    box('Recessed apricot clasp on the sample case',(1.007,-.353,1.251),(.121,.028,.069),copper,.013)
    letters('CASSETTE PREPARATION',0,-.704,1.059,.061,indigo)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=kit.material
    pearl=mat('Warm porcelain composite','EEE9DE',.39,.10)
    stone=mat('Limestone composite in warm gray','B5AA98',.77,.05)
    ash=mat('Ash service joinery','AC8566',.57,.03)
    bronze=mat('Satin Windward brass trim','BDA17C',.43,.50)
    enamel=mat('Sea-glass jade satin enamel','80A4A8',.37,.14)
    copper=mat('Copper-colored airflow control','DB926A',.38,.15)
    coral=mat('Pale coral witness mark','D2A28A',.49,.05)
    opal=mat('Warm translucent lab light','FFE8C1',.37,.03,.62)
    mint=mat('Pale lime optical sheet','C5DDBC',.40,.07,.30)
    indigo=mat('Deep blue graphite instrument face','344E56',.55,.06)
    paper=mat('Ivory laboratory chart paper and filter','EEE1C7',.76,.03)
    printed=mat('Muted blue registration ink','9DA6A0',.70,.02)
    chart_teal=mat('Viridian printed wind profile','426D70',.65,.05)
    glass=mat('Pale blue air-sampler chamber glass','B1CFD6',.23,.07)
    glass.diffuse_color=(*glass.diffuse_color[:3],.19)
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.19
    glass.surface_render_method='DITHERED'
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Windward Air Lab',24,289
    assemblies=[
        model.assembly('windward-filter-chamber',chamber,(-2.33,-.95,0)),
        model.assembly('windward-profile-recorder',recorder,(2.01,.72,0)),
        model.assembly('windward-cassette-island',prep_island,(1.20,-1.82,0)),
    ]
    base.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    aim=Vector((-.03,-.17,1.04))
    scene.camera.location=(8.21,-14.10,9.11)
    scene.camera.rotation_euler=(aim-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=9.55
    scene.render.resolution_x,scene.render.resolution_y=1550,1090
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'windward-air-lab.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials)
        scene.frame_set(146)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            for collection,_,_ in assemblies[1:]:
                collection.hide_render=True
            aim=Vector((-2.27,-1.23,1.36))
            scene.camera.location=(1.67,-10.11,4.15)
            scene.camera.rotation_euler=(aim-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=3.95
            scene.frame_set(77)
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
        if len(args)>2:
            assemblies[0][0].hide_render=True
            assemblies[1][0].hide_render=False
            aim=Vector((1.97,.57,1.228))
            scene.camera.location=(5.54,-9.01,4.32)
            scene.camera.rotation_euler=(aim-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=4.03
            scene.frame_set(89)
            scene.render.filepath=args[2]
            bpy.ops.render.render(write_still=True)
