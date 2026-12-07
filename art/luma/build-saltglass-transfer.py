"""Author the Saltglass twin-rail winch, marine receiving rack and sample cassette."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec=spec_from_file_location('luma_saltglass_hoist_modeling',SOURCE/'build-campus-tram.py')
model=module_from_spec(spec)
spec.loader.exec_module(model)
kit=model.kit
box,disc,slab,letters=model.box,model.disc,model.slab,model.letters
tube=model.equipment.tube
design=loads((ROOT/'src/shared/luma-harbor-transfer.json').read_text())
height=design['railHeight']
rest_hook=design['parkedHook']
rest_z=design['parkedZ']
rest_length=height-rest_hook


def scaled_keys(node, channel, points):
    model.keys(node,channel,[(round(24*t)+1,value) for t,value in points])


def bolt(x,y,z,ax=None,radius=.027):
    item=disc('Recessed brass deck fixing',(x,y,z),radius,.018,bronze)
    if ax is not None:
        item.rotation_euler[ax]=pi/2
    disc('Dark center in the fastener',(x,y,z+.011),radius*.44,.008,graphite)


def gantry():
    # The asymmetric cast spine keeps the entire moving cassette lane open.
    slab('Symmetric mineral base plate',0,0,.071,1.782,.624,.142,.159,stone)
    slab('Deck bedding joint in resilient charcoal',0,0,.133,1.522,.533,.047,.159,graphite)
    for x in (-.672,.651):
        for y in (-.190,.190):
            bolt(x,y,.170,radius=.039)
    outline=[(.444,.159),(.742,.159),(.689,.440),(.659,1.124),(.693,1.879),(.755,2.330),
             (.640,2.621),(.474,2.711),(.128,2.744),(-.280,2.697),(-.362,2.575),
             (-.266,2.452),(.105,2.394),(.263,2.260),(.359,1.882),(.394,1.183),(.358,.520)]
    kit.extrusion('Soft cast porcelain C-frame of the quay hoist',outline,.347,ivory,
                  lambda x,z,t:(x,t,z),.082)
    tube('Glazed structural accent running through the cast frame',
         [(.550,-.182,.260),(.522,-.197,.763),(.522,-.199,1.514),(.547,-.193,1.997),
          (.565,-.185,2.351),(.432,-.181,2.535),(.073,-.185,2.598),(-.205,-.179,2.588)],
         .044,celadon)
    for x in (-.44,.44):
        slab('Continuous marine-enamel upper rail shroud',x,0,2.615,.311,4.67,.172,.128,celadon)
        tube('Brushed twin carriage guide inside the shroud',
             [(x,y,2.504) for y in (-2.254,-1.32,1.32,2.254)],.028,bronze)
        for y in (-1.865,-.968,0,.968,1.865):
            bolt(x+.086,y,2.709,radius=.018)
        for y in (-2.245,2.245):
            box('Apricot elastomer trolley stop',(x,y,2.527),(.284,.134,.145),apricot,.031)
    for y in (-2.139,0,2.139):
        box('Brass bridge tie between the two rail shrouds',(0,y,2.675),(1.140,.145,.091),bronze,.032)
    slab('Weather-sealed emergency switch console',.625,-.195,1.199,.270,.133,.487,.053,celadon)
    for z in (1.089,1.209,1.323):
        lens=disc('Tactile sealed instrument button',(.620,-.269,z),.033,.021,opal if z>1.25 else apricot)
        lens.rotation_euler.x=pi/2
    tube('Bronze handhold under the service controls',
         [(.770,-.112,.847),(.831,-.135,.816),(.831,-.135,.592),(.741,-.110,.553)],.024,bronze)
    box('Glazed nameplate on the harbor-facing pillar',(.547,-.218,1.784),(.286,.048,.151),graphite,.015)
    letters('SAMPLE',.548,-.243,1.771,.053,ivory)

    def carriage():
        slab('Dovetailed enamel winch trolley',0,-rest_z,2.506,.956,.415,.190,.103,ivory)
        slab('Dark split line around the trolley',0,-rest_z,2.448,.823,.342,.105,.086,graphite)
        for x in (-.436,.436):
            for dy in (-.121,.121):
                gear=disc('Visible trolley bearing',(x,-rest_z+dy,2.514),.065,.085,bronze)
                gear.rotation_euler.y=pi/2
                hub=disc('Recessed celadon axle end',(x*1.105,-rest_z+dy,2.514),.035,.031,celadon)
                hub.rotation_euler.y=pi/2
        for x in (-.145,.145):
            disc('Counterbore for the salt-resistant torsion cable',(x,-rest_z,height),.077,.080,bronze)
        box('Illuminated opal winch position window',(0,-rest_z-.205,2.514),(.254,.025,.055),opal,.011)
    trolley=model.component('SaltglassWinchCarriage',(0,-rest_z,height),carriage)

    def cords():
        for x in (-.145,.145):
            tube('Paired braided winch cable',[(x,-rest_z,height),(x,-rest_z,rest_hook)],.014,bronze)
            for dy in (-.006,.007):
                spiral=[(x+.012*cos(i*tau/9),-rest_z+dy+.008*sin(i*tau/9),height-i*rest_length/93)
                        for i in range(94)]
                tube('Visible winding of the cable jacket',spiral,.0035,graphite)
    cable=model.component('SaltglassTwinCables',(0,-rest_z,height),cords)
    model.attach(trolley,[cable])

    def grab():
        slab('Radiused porcelain winch spreader head',0,-rest_z,rest_hook+.025,.489,.195,.126,.075,ivory)
        box('Apricot line at the release catch',(0,-rest_z-.094,rest_hook+.021),(.367,.034,.039),apricot,.011)
        for side in (-1,1):
            x=side*.137
            tube('Curved marine latch finger',[(x,-rest_z,rest_hook+.040),
                 (x,-rest_z-.041,rest_hook-.026),(x,-rest_z-.026,rest_hook-.075),(x,-rest_z+.016,rest_hook-.077)],.023,bronze)
            disc('Rubber buffer by the cassette coupling',(x,-rest_z+.027,rest_hook-.038),.041,.056,graphite)
    hook=model.component('SaltglassCassetteCoupler',(0,-rest_z,rest_hook),grab)
    model.attach(trolley,[hook])

    t=design['seconds']
    pickup=design['demoPickupY']+design['gripHeight']
    high=design['liftHeight']+design['gripHeight']
    put=design['rackDeck']+design['gripHeight']
    scaled_keys(trolley,'location',[(0,(0,-rest_z,height)),(t['reach'],(0,-design['demoPickupZ'],height)),
        (t['raised'],(0,-design['demoPickupZ'],height)),(t['across'],(0,-rest_z,height)),(5,(0,-rest_z,height))])
    scaled_keys(hook,'location',[(f,(0,0,h-height)) for f,h in
        ((0,rest_hook),(t['reach'],rest_hook),(t['couple'],pickup),(t['raised'],high),
         (t['across'],high),(t['released'],put),(t['parked'],rest_hook),(5,rest_hook))])
    scaled_keys(cable,'scale',[(f,(1,1,(height-h)/rest_length)) for f,h in
        ((0,rest_hook),(t['reach'],rest_hook),(t['couple'],pickup),(t['raised'],high),
         (t['across'],high),(t['released'],put),(t['parked'],rest_hook),(5,rest_hook))])


def rack():
    slab('Water-resistant mineral foot',0,0,.056,1.17,.880,.112,.176,stone)
    slab('Celadon tray rack cast base',0,0,.153,1.010,.712,.119,.138,celadon)
    for x in (-.425,.425):
        outline=[(-.253,.158),(.238,.158),(.263,.278),(.212,.412),(.143,.505),
                 (-.176,.514),(-.248,.413),(-.278,.294)]
        kit.extrusion('Porcelain shoulder on the cassette cradle',outline,.162,ivory,lambda y,h,t:(x+t,y,h),.039)
        for y in (-.260,.258):
            bolt(x,y,.224)
        tube('Brass toe guard following the rack shoulder',[(x,-.223,.360),(x,-.212,.443),
             (x,-.141,.491),(x,.175,.492),(x,.250,.402)],.020,bronze)
    slab('Dark elastomer socket under the received cassette',0,0,.414,.797,.558,.132,.096,graphite)
    for x in (-.293,.293):
        box('Marine ash replaceable contact runner',(x,0,.472),(.105,.493,.016),ash,.007)
        for dy in (-.162,0,.162):
            box('Apricot alignment grip in the runner',(x,dy,.484),(.089,.039,.024),apricot,.009)
    box('Recessed front hatch for sample custody tags',(0,-.317,.271),(.623,.066,.195),celadon,.021)
    letters('CASSETTE',0,-.352,.267,.066,ivory)
    for x in (-.251,.256):
        light=disc('Sealed warm status window on the rack',(x,-.358,.277),.024,.014,opal)
        light.rotation_euler.x=pi/2


def cassette():
    slab('Soft-cornered marine storage cassette bottom',0,0,.059,.662,.439,.118,.105,celadon)
    slab('Wraparound apricot gasket and bump strip',0,0,.144,.695,.452,.059,.103,apricot)
    slab('Shaped porcelain cassette lid',0,0,.219,.666,.436,.116,.105,ivory)
    for s in (-1,1):
        for y in (-.115,.115):
            box('Brass locking cheek around the gasket',(s*.328,y,.156),(.053,.089,.101),bronze,.019)
        for i in range(6):
            y=(i-2.5)*.043
            box('Molded rib above a recessed side handle',(s*.336,y,.219),(.028,.020,.074),celadon,.007)
    slab('Glazed label insert on the sample lid',0,-.039,.281,.415,.246,.011,.083,celadon)
    for s in (-1,1):
        x=s*.137
        tube('Twin recessed positive-capture grab rings',
             [(x,y,.347+.017*cos(3.8*y)) for y in (-.063,-.029,.026,.063)],.017,bronze)
        for y in (-.064,.063):
            disc('Flush grab-ring threaded boss',(x,y,.299),.031,.057,bronze)
    label=letters('TIDE SAMPLE',0,-.116,.290,.039,ivory)
    label.rotation_euler=(0,0,0)


def materials():
    rgb=kit.material
    global ivory,celadon,stone,bronze,graphite,apricot,opal,ash
    ivory=rgb('Warm porcelain composite','F0EBDD',.31,.13)
    celadon=rgb('Milled celadon ceramic','7BAFA6',.34,.14)
    stone=rgb('Limestone composite in warm gray','CAC0AD',.68,.04)
    bronze=rgb('Brushed salt-resistant champagne bronze','CABB93',.32,.59)
    graphite=rgb('Deep graphite glide rails','324548',.59,.09)
    apricot=rgb('Apricot enamel positive-release marking','DE987D',.39,.13)
    opal=rgb('Pale jade opal status lens','BCEDD9',.26,.15,.35)
    ash=rgb('Ash service joinery','AD8962',.59,.05)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Saltglass Sample Transfer',24,121
    pieces=[('saltglass-sample-gantry',gantry,(-1.05,0,0)),('saltglass-cassette-rack',rack,(1.35,-.90,0)),
            ('saltglass-sample-cassette',cassette,(1.82,1.21,0))]
    assemblies=[model.assembly(name,callback,location) for name,callback,location in pieces]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((0,0,.98))
    scene.camera.location=(6.3,-10.1,7.05)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=7.35
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-transfer.blend'),compress=True)
