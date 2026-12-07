"""Author the editable apricot packing stations, mechanisms, and moving harvest tray."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, exp, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_orchard_packing_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube, bead = model.equipment.tube, model.equipment.bead
DESIGN = loads((ROOT/'src/shared/luma-orchard-packing.json').read_text())
RAIL = DESIGN['railHeight']


def stage_keys(obj, channel, values):
    for time,value in values:
        setattr(obj,channel,value)
        frame = 1 + time * 24
        obj.keyframe_insert(data_path=channel,frame=frame)
    bpy.context.scene.frame_set(1)


def plate(title, y, z, width=.64):
    box('Recessed graphite information label',(0,y,z),(width,.046,.123),graphite,.021)
    letters(title,0,y-.025,z-.009,.068,ivory)
    for x in (-width*.43,width*.43):
        fastener = disc('Recessed face fastener',(x,y-.028,z),.012,.008,bronze)
        fastener.rotation_euler.x = pi/2


def foundation(width, finish):
    slab('Honed limestone service apron',0,0,.055,width,DESIGN['length'],.110,.137,stone)
    slab('Resilient inset maintenance mat',0,0,.111,width-.08,DESIGN['length']-.08,.043,.120,graphite)
    for x in (-width*.41,width*.41):
        for y in (-1.22,1.22):
            disc('Stainless floor anchor',(x,y,.142),.031,.017,bronze)
    for side in (-1,1):
        for y in (-.96,.88):
            slab('Pale ceramic load-bearing leg',side*.58,y,.273,.245,.315,.305,.103,ivory)
        tube('Side apron edge with flush welds',[(side*(width/2-.079),y,.147) for y in (-1.043,-.81,.81,1.043)],.018,finish)


def roller_bed(start, end, h, supports=True):
    center = (start+end)/2
    length = end-start
    if supports:
        slab('Shaped porcelain subframe below rollers',0,-center,h-.180,1.186,length-.020,.142,.078,ivory)
        box('Dark roller return pocket',(0,-center,h-.080),(1.032,length-.009,.086),graphite,.028)
    for side in (-1,1):
        box('Rounded celadon roller-retention rail',(side*.548,-center,h-.005),(.128,length,.143),jade,.028)
        box('Amber elastomer tray guide on the rail',(side*.482,-center,h+.067),(.042,length-.015,.054),bronze,.014)
    count = round(length/.126)
    for i in range(count):
        local = start+(i+.5)*length/count
        roll=disc('Independent brushed steel transport roller',(0,-local,h-.037),.037,.977,bronze)
        roll.rotation_euler.y=pi/2
        for sign in (-1,1):
            anchor=disc('Dark urethane bearing at a roller end',(sign*.481,-local,h-.037),.042,.051,graphite)
            anchor.rotation_euler.y=pi/2


def guide_foot(name, x, y, side, high, material):
    outline=[(.038,.139),(.240,.153),(.248,.294),(.174,.392),(.092,high-.119),
             (.012,high),(-.115,high-.005),(-.166,high-.13),(-.178,.24),(-.083,.156)]
    return kit.extrusion(name,outline,.198,material,lambda u,z,d:(x+side*u,y+d,z),.053)


def intake():
    foundation(1.82,apricot)
    low,high = .28,RAIL
    lift_z=-.89
    for s in (-1,1):
        guide_foot('Curved intake guide frame',s*.628,.844,s,1.28,ivory)
        tube('Exposed dry-running vertical guide',[(s*.649,.832,.238),(s*.649,.832,1.18)],.032,bronze)
        for loc in (.31,1.108):
            slab('Glazed cradle guide block',s*.630,.805,loc,.239,.293,.145,.071,jade)
        tube('Apricot hand strip adjacent to the lift path',[(s*.810,.910,.619),(s*.832,.952,.923),(s*.790,.862,1.098)],.029,apricot)
    slab('Cross brace across the tall intake supports',0,.841,1.269,1.485,.264,.171,.092,ivory)
    plate('TRAY IN',.716,1.276,.547)
    roller_bed(-.343,1.4,high)
    for s in (-1,1):
        slab('Guide cylinder housing near the fixed roller bed',s*.592,-.492,.501,.277,.252,.432,.081,jade)
        box('Inset motor access cover',(s*.746,-.492,.497),(.055,.172,.263),apricot,.022)
    def deck():
        roller_bed(-1.394,-.346,low,False)
        slab('Formed porcelain saddle on the intake elevator',0,-lift_z,low-.117,1.009,1.014,.125,.062,ivory)
        for s in (-1,1):
            box('Brass sliding shoes on the tray cradle',(s*.615,-lift_z,low-.075),(.161,.177,.130),bronze,.026)
    lifted=model.component('OrchardIntakeLift',(0,0,0),deck)
    stage_keys(lifted,'location',[(0,(0,0,0)),(.32,(0,0,0)),(1.96,(0,0,high-low)),(5.34,(0,0,high-low)),(6.7,(0,0,0)),(9,(0,0,0))])
    def thread():
        for side in (-1,1):
            disc('Hardened vertical lead screw',(side*.716,.936,.678),.052,.891,iron)
            spiral=[(side*.716+.062*cos(i*tau/9),.936+.062*sin(i*tau/9),.283+.0044*i) for i in range(182)]
            tube('Raised threads on the lift screw',spiral,.011,bronze)
    # An end-view drive wheel turns at the same time as the lift guides.
    thread()
    def wheel():
        disk=disc('Visible intake gearbox handwheel',(0,.741,1.411),.115,.06,apricot)
        disk.rotation_euler.x=pi/2
        tube('Stainless handwheel grip',[(.073*cos(a),.703,1.411+.079*sin(a)) for a in (i*tau/28 for i in range(29))],.014,bronze)
        disc('Rounded knob on the screw wheel',(.039,.699,1.411),.021,.043,bronze).rotation_euler.x=pi/2
    drive=model.component('OrchardIntakeLeadScrew',(0,.741,1.411),wheel)
    stage_keys(drive,'rotation_euler',[(0,(0,0,0)),(.32,(0,0,0)),(1.96,(0,-tau,0)),(5.34,(0,-tau,0)),(6.7,(0,0,0)),(9,(0,0,0))])


def canopy_strip(name,start,end,radius,z,material):
    # Roll-formed canopy flanges and a faceted curved glazing panel over the roller track.
    vertices=[(radius*cos(a),-along,z+radius*.62*sin(a)) for along in (start,end)
              for a in (pi*i/24 for i in range(25))]
    shell=kit.mesh(name,vertices,[(i,i+25,i+26,i+1) for i in range(24)],material)
    for face in shell.data.polygons:
        face.use_smooth=True
    thickness=shell.modifiers.new('Thin retained panel','SOLIDIFY')
    thickness.thickness=.031 if material != glass else .009


def washer():
    foundation(1.793,jade)
    roller_bed(-1.4,1.4,RAIL)
    for s in (-1,1):
        slab('Rinse-water capture basin along the roller deck',s*.643,0,.635,.248,2.321,.278,.079,jade)
        for y in (-.912,.892):
            box('Cast rinse enclosure foot',(s*.674,y,.990),(.220,.363,.508),ivory,.065)
            tube('Polished drain return from the enclosure',
                 [(s*.784,y,1.181),(s*.824,y,.758),(s*.749,y-.149,.621),(s*.724,y-.393,.620)],.036,bronze)
    for a,b in ((-1.08,-.974),(-.49,-.451),(.454,.493),(.974,1.079)):
        canopy_strip('Cream enamel ribs around the tunnel',a,b,.729,1.194,ivory)
        canopy_strip('Rib gasket in the glazing',a+.007,b-.007,.696,1.212,jade)
    for a,b in ((-.974,-.491),(-.451,.454),(.493,.974)):
        canopy_strip('Tinted wash tunnel glazing',a,b,.689,1.198,glass)
    box('Apricot access panel at the washer crown',(0,-.870,1.626),(.589,.211,.076),apricot,.031)
    plate('RINSE',-1.116,1.449,.443)
    for s in (-1,1):
        for i in range(8):
            box('Stainless slotted debris catch',(s*.649,.374+i*.063,.787),(.107,.021,.019),bronze,.008)

    def head():
        tube('Polished stainless oscillating spray manifold',[(-.489,0,1.371),(.489,0,1.371)],.036,bronze)
        for i in range(9):
            x=-.420+i*.105
            disc('Sea-glass wash nozzle',(x,0,1.334),.031,.076,jade)
    sprayer=model.component('OrchardRinseManifold',(0,0,1.371),head)
    stage_keys(sprayer,'rotation_euler',[(0,(0,0,0)),(.94,(0,0,0)),(1.30,(-.20,0,0)),(1.69,(.23,0,0)),(2.14,(-.18,0,0)),(2.69,(0,0,0)),(3.75,(0,0,0))])
    def jets():
        for i in range(17):
            x=-.423+(i//2)*.106 + (i%2)*.026
            direction=-1 if i%2 else 1
            tube('Clear rinsing stream',[(x,direction*.026,1.309),(x+.009,direction*.071,1.141),(x+.026,direction*.129,1.006)],.0053,water)
            bead('Airborne wash droplet',(x+.025,direction*.143,.988),(.014,.014,.038),water)
    flow=model.component('OrchardRinseDrops',(0,0,1.30),jets)
    stage_keys(flow,'scale',[(0,(.008,)*3),(.90,(.008,)*3),(1.07,(1,)*3),(1.38,(.8,)*3),(1.82,(1,)*3),(2.15,(.85,)*3),(2.25,(.008,)*3),(3.75,(.008,)*3)])


def grader():
    foundation(1.84,apricot)
    roller_bed(-1.4,1.4,RAIL)
    for s in (-1,1):
        guide_foot('Swept porcelain optical gantry leg',s*.649,.119,s,1.603,ivory)
        for y in (-.51,.48):
            tube('Damped stabilizing handle',
                 [(s*.666,y,.910),(s*.765,y,.984),(s*.780,y,.713),(s*.669,y,.657)],.025,apricot)
        slab('Weatherproof side electronics housing',s*.649,.123,.569,.366,.755,.431,.113,jade)
        for q in range(6):
            box('Flat-blade service grille on the grade housing',(s*.837,-.048+q*.071,.580),(.044,.037,.198),bronze,.010)
    slab('Jade cross-beam with brass instrument runners',0,.117,1.648,1.481,.435,.231,.141,jade)
    for y in (-.028,.255):
        tube('Exposed precision linear bearing bar',[(-.612,y,1.551),(.612,y,1.551)],.047,bronze)
    plate('OPTICAL GRADE',-.123,1.650,.795)

    def carriage():
        slab('Dovetail slide along the upper grading arch',0,.115,1.519,.378,.427,.192,.095,ivory)
        slab('Shaded optics cradle',0,.115,1.384,.335,.321,.181,.090,graphite)
        loop=[(.144*cos(a),.118+.110*sin(a),1.393) for a in (i*tau/36 for i in range(37))]
        tube('Bronze flexure around the optical head',loop,.019,bronze)
    arm=model.component('OrchardGradeCarriage',(0,.115,1.522),carriage)
    stage_keys(arm,'location',[(0,(-.372,.115,1.522)),(.83,(-.372,.115,1.522)),
               (1.58,(.384,.115,1.522)),(2.15,(.025,.115,1.522)),(2.91,(-.372,.115,1.522)),(3.42,(-.372,.115,1.522))])
    def lens():
        for x in (-.094,.096):
            disc('Machined optical lens barrel',(x,.114,1.295),.071,.135,bronze)
            disc('Thick sapphire lens behind the ring',(x,.114,1.221),.052,.027,sapphire)
        slab('Thin contrast panel between paired lenses',0,.112,1.255,.071,.171,.034,.027,mint)
    optics=model.component('OrchardGradeOptics',(0,.115,1.391),lens)
    model.attach(arm,[optics])
    stage_keys(optics,'rotation_euler',[(0,(0,0,0)),(.94,(.11,.23,0)),(1.43,(-.06,-.26,0)),(2.2,(.10,.15,0)),(3.05,(0,0,0)),(3.42,(0,0,0))])


def collection():
    foundation(1.846,apricot)
    roller_bed(-1.4,-.029,RAIL)
    z=.49
    for s in (-1,1):
        slab('Deep porcelain collection-well side',s*.681,-.53,.446,.314,1.482,.630,.112,ivory)
        slab('Apricot datum line around the collection well',s*.692,-.53,.752,.346,1.485,.127,.081,apricot)
        for y in (-.063,-1.081):
            tube('Visible vertical well guide',[(s*.545,y,.179),(s*.545,y,.708)],.028,bronze)
        tube('Guards around the drop well outer edge',
             [(s*.735,.004,.800),(s*.738,-.041,1.030),(s*.738,-1.118,1.030),(s*.730,-1.225,.800)],.035,jade)
    slab('Porcelain end of the enclosed return bay',0,-1.142,.465,1.415,.278,.654,.117,jade)
    plate('COLLECT',-1.315,.701,.647)
    for y in (-.411,-.746):
        slab('Open toe cabinet cleanout door below conveyor',0,y,.207,1.184,.291,.147,.047,graphite)
    def deck():
        roller_bed(-.028,1.018,RAIL,False)
        slab('Porcelain scissor deck under the collection rollers',0,-z,RAIL-.121,1.010,1.039,.101,.064,ivory)
        for s in (-1,1):
            slab('Lift carriage in each well guide',s*.572,-z,RAIL-.100,.169,.360,.115,.047,bronze)
    platform=model.component('OrchardCollectionLift',(0,0,0),deck)
    stage_keys(platform,'location',[(0,(0,0,0)),(1.90,(0,0,0)),(3.6,(0,0,.175-RAIL)),
                (4.75,(0,0,.175-RAIL)),(5.85,(0,0,0)),(6,(0,0,0))])
    def screen():
        box('Recessed iris grille below the well guard',(0,-1.059,.929),(1.245,.103,.193),graphite,.043)
        for i in range(10):
            box('Bright alloy slat shielding the well',(i*.110-.495,-1.13,.927),(.035,.058,.151),bronze,.010)
    guard=model.component('OrchardCollectionGate',(0,-1.058,.997),screen)
    stage_keys(guard,'rotation_euler',[(0,(0,0,0)),(1.23,(0,0,0)),(1.88,(-.27,0,0)),(2.52,(.90,0,0)),
                (4.52,(.90,0,0)),(5.4,(0,0,0)),(6,(0,0,0))])


def fruit(x,y,z,seed):
    # The suture is recessed into each lobe. The sunny cheek gets a separate glaze.
    radius=.083+.016*(.5+.5*sin(seed*1.4))
    vertices=[(x,y,z-radius*.884)]
    rings,sectors=12,24
    for i in range(1,rings):
        angle=pi*i/rings
        h=-cos(angle)
        for j in range(sectors):
            v=j*tau/sectors
            r=radius*sin(angle)*(1+.055*cos(v*2)-.118*exp(-12*(1-cos(v-.39)))*sin(angle)**2)
            vertices.append((x+r*cos(v),y+r*sin(v),z+h*radius*.884-.014*abs(h)**6*(.5+.5*cos(v-.39))))
    vertices.append((x,y,z+radius*.79))
    faces=[]
    for j in range(sectors):
        k=(j+1)%sectors
        faces.append((0,1+k,1+j))
        for i in range(rings-2):
            a=1+i*sectors
            faces.append((a+j,a+k,a+sectors+k,a+sectors+j))
        offset=1+(rings-2)*sectors
        faces.append((offset+j,offset+k,len(vertices)-1))
    obj=kit.mesh('Hand-sculpted apricot with longitudinal suture',vertices,faces,fruit_gold[int(seed)%len(fruit_gold)])
    obj.data.materials.append(fruit_blush)
    obj.data.materials.append(fruit_transition)
    for p in obj.data.polygons:
        coords=sum((obj.data.vertices[k].co for k in p.vertices),Vector((0,0,0)))/len(p.vertices)
        tone=((coords.x-x)*cos(seed*2)+(coords.y-y)*sin(seed*2)+(.35+.2*sin(seed))*(coords.z-z))/radius
        p.material_index=1 if tone>.72 else 2 if tone>.49 else 0
        p.use_smooth=True
    disc('Small recessed russet stem',(x,y,z+radius*.79),.012,.023,stem)


def tray():
    slab('Ash fruit tray base',0,0,.036,.896,.678,.072,.088,wood)
    slab('Antislip molded tray bumper',0,0,.078,.925,.704,.041,.097,jade)
    slab('Perforated fruit cradle under the apricots',0,0,.103,.785,.564,.039,.062,canvas)
    for s in (-1,1):
        for y in (-.285,.285):
            slab('Rounded tray corner with impact protection',s*.405,y,.149,.104,.122,.205,.041,jade)
        for y in (-.167,.167):
            box('Squared slot below the side carrying handle',(s*.422,y,.199),(.064,.106,.111),wood,.024)
        tube('Powder-coated cast carrying handle',[(s*.454,-.224,.174),(s*.478,-.159,.226),(s*.478,.159,.226),(s*.454,.224,.174)],.024,bronze)
        for y in (-.295,.295):
            disc('Countersunk brass crate pin',(s*.412,y,.259),.013,.014,bronze)
    for y in (-.340,.340):
        box('Ash top rail with open carry slots',(0,y,.229),(.820,.071,.058),wood,.025)
        for index in range(8):
            box('Individual vented tray slat',((index-3.5)*.103,y,.147),(.052,.074,.119),wood,.016)
    for row,y in enumerate((-.192,0,.192)):
        for col,x in enumerate((-.284,-.095,.091,.279)):
            seed=row*4+col+.74
            fruit(x+.018*sin(seed*8),y+.018*cos(seed*4),.171+.020*sin(seed*.96),seed)
    fruit(.018,-.096,.255,18.3)
    fruit(-.18,.070,.260,22.7)


def materials():
    rgb=kit.material
    global ivory,jade,apricot,bronze,graphite,stone,iron,glass,water,mint,sapphire,wood,canvas,fruit_gold,fruit_blush,fruit_transition,stem
    ivory=rgb('Warm porcelain composite','F0EADD',.33,.15)
    jade=rgb('Milled celadon ceramic','87B4A3',.34,.18)
    apricot=rgb('Glazed apricot safety enamel','DC997E',.32,.13)
    bronze=rgb('Brushed orchard champagne alloy','C5AB7F',.32,.69)
    graphite=rgb('Orchard recessed graphite','334647',.57,.11)
    stone=rgb('Limestone composite in warm gray','C8BCAA',.70,.03)
    iron=rgb('Satin stainless leadscrew','91A4A3',.37,.71)
    glass=rgb('Translucent orchard wash enclosure','BAE4D9',.20,.07)
    water=rgb('Bright rinse streams','97DFD5',.19,.18,.22)
    for finish,alpha in ((glass,.27),(water,.66)):
        finish.surface_render_method='BLENDED'
        finish.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=alpha
    mint=rgb('Mint inspection panel','BCECD2',.24,.21)
    sapphire=rgb('Sapphire optical filter','366B70',.22,.38)
    wood=rgb('Ash service joinery','B98C5E',.56,.03)
    canvas=rgb('Unbleached padded tray lining','DEC3A0',.83,.02)
    fruit_gold=[rgb('Apricot flesh '+name,color,.44,.02) for name,color in
                [('sun','F1A45E'),('cream','F6BD80'),('honey','E89756'),('orchard','EDAA70')]]
    fruit_blush=rgb('Warm reddish cheek of an apricot','D97F55',.43,.02)
    fruit_transition=rgb('Apricot ripening gradient','E99359',.46,.02)
    stem=rgb('Russet fruit stem','967049',.73,.02)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Orchard Packing Works',24,217
    pieces=[('intake',intake,(-3.09,.02,0)),('washer',washer,(-.98,.02,0)),
            ('grader',grader,(1.13,.02,0)),('collection',collection,(3.24,.02,0)),
            ('tray',tray,(0,-2.19,0))]
    assemblies=[model.assembly('orchard-packing-'+name,callback,position) for name,callback,position in pieces]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((.07,-.245,.65))
    scene.camera.location=(5.5,-10.5,7.7)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=9.92
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'orchard-packing.blend'),compress=True)
