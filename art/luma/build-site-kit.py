"""Build and export the LUMA outdoor infrastructure kit from its shared catalog."""

from argparse import ArgumentParser
from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials
import walkway_kit

spec = spec_from_file_location('luma_assembly_tools', SOURCE / 'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube


def foot(width, depth):
    slab('Pale composite installation base',0,0,.077,width,depth,.154,min(depth*.22,.32),stone)
    for x in (-width*.40,width*.40):
        for y in (-depth*.31,depth*.31):
            disc('Captive foundation bolt',(x,y,.152),.035,.021,metal)


def display(x, y, z, width, height):
    box('Rounded weather gasket',(x,y,z),(width,.087,height),deep,min(width,height)*.13)
    box('Recessed coated display glass',(x,y-.046,z),(width*.88,.049,height*.81),glass,min(width,height)*.08)
    for i in range(3):
        box('Thin status backlight',(x,y-.073,z+(i-1)*height*.171),(width*(.66-i*.09),.012,height*.055),lamp if i==0 else sage,.007)


def power_bank():
    foot(2.74,1.54)
    slab('Moulded electrical cabinet sill',0,0,.214,2.51,1.26,.139,.175,deep)
    slab('Pale weather-sealed bus cabinet',0,.044,.927,2.47,1.18,1.380,.174,ivory)
    slab('Warm painted cabinet fascia',0,0,1.636,2.59,1.35,.204,.209,sage)
    slab('Swept photovoltaic roof',0,0,1.821,2.62,1.40,.126,.195,ivory)
    for x in (-.79,-.26,.27,.80):
        box('Flush photovoltaic laminate',(x,.08,1.900),(.477,.946,.040),solar,.019)
        for k in range(5):
            box('Silver PV grid line',(x,(k-2)*.168+.08,1.924),(.43,.012,.006),mist,.003)
    for x in (-.76,0,.76):
        box('Recessed battery-bay frame',(x,-.557,.764),(.622,.090,.914),deep,.075)
        box('Jade swap compartment door',(x,-.619,.762),(.548,.048,.827),sage,.058)
        for i in range(4):
            box('Inset compartment grille',(x,-.648,.542+i*.075),(.345,.025,.029),deep,.010)
        box('Protective apricot lifting catch',(x,-.663,1.017),(.246,.06,.073),apricot,.019)
    display(.78,-.606,1.386,.375,.237)
    letters('FIELD POWER',-.496,-.673,1.423,.094,deep)
    disc('Power pilot lens',(-1.11,.39,1.955),.074,.078,lamp)


def water_recovery():
    foot(3.55,2.06)
    slab('Isolation sill under recovery cell',0,.139,.257,3.20,1.51,.205,.192,deep)
    slab('Pump body',0,.142,.488,3.24,1.46,.348,.219,ivory)
    for x in (-.97,0,.97):
        disc('Vitreous recovery tank',(x,.067,1.274),.401,1.378,ivory)
        disc('Jade lower chemical isolation collar',(x,.067,.669),.425,.169,sage)
        disc('Header flange for the sealed filter',(x,.067,1.873),.425,.129,sage)
        disc('Cleanout lid',(x,.067,1.962),.334,.119,ivory)
        box('Glazed water level slot',(x,-.327,1.275),(.116,.045,.704),deep,.032)
        box('Tinted level chamber',(x,-.353,1.275),(.063,.021,.613),glass,.026)
        for tick in range(4):
            box('Graduated level indicator',(x+.082,-.338,1.072+tick*.138),(.028,.014,.017),metal,.005)
        tube('Smooth filter return pipe',[(x,.067,2.024),(x,.067,2.223),(x,.167,2.283),(x,.497,2.283)],.044,metal)
    tube('Distribution header',[(-1.22,.499,2.283),(1.27,.499,2.283),(1.49,.444,2.187),(1.49,.444,.677)],.081,sage)
    for x in (-1.05,1.05):
        disc('Bolted manifold clamp',(x,.499,2.282),.096,.104,deep,(0,pi/2,0))
    box('Warm service handle',(1.493,.225,1.430),(.298,.148,.104),apricot,.030)
    display(.97,-.684,.496,.349,.198)
    letters('WATER RECOVERY',-.485,-.616,.499,.088,deep)


def spares_locker():
    foot(2.83,1.22)
    slab('Watertight cupboard shell',0,.017,1.110,2.65,1.08,1.949,.174,ivory)
    slab('Pale terracotta drip cap',0,.005,2.072,2.77,1.16,.144,.161,apricot)
    for side in (-1,1):
        for row in (0,1):
            x,z = side*.649,.665+row*.789
            box('Rubber-sealed parts compartment',(x,-.511,z),(1.143,.116,.709),deep,.068)
            box('Folded aircraft-grade locker door',(x,-.574,z),(1.055,.053,.619),sage if row else mist,.061)
            box('Burnished door pull pocket',(x+.31,-.609,z),(.171,.035,.193),deep,.047)
            box('Inlaid handle behind the latch',(x+.31,-.631,z+.024),(.105,.039,.043),metal,.016)
            letters('0'+str(1+row*2+(side>0)),x-.31,-.608,z+.131,.069,ivory)
    letters('SPARE PARTS',0,-.588,1.968,.091,deep)


def relay_mast():
    foot(1.56,1.32)
    slab('Sealed relay controller',0,.04,.432,.998,.852,.545,.147,ivory)
    display(0,-.405,.47,.484,.287)
    disc('Routed service pedestal',(0,.038,.770),.278,.185,sage)
    disc('Tapered primary mast',(0,.042,1.542),.104,1.554,metal)
    disc('Jade mast skirt',(0,.042,1.199),.147,.651,sage)
    for z in (1.088,1.453,2.237):
        disc('Split collar with insulated cable port',(0,.042,z),.156,.087,deep)
    for side in (-1,1):
        x=side*.336
        tube('Swept relay antenna arm',[(0,.042,2.094),(x,.042,2.261),(x,-.009,2.457)],.054,metal)
        blade=box('Elastomer-backed directional antenna',(x,-.056,2.542),(.344,.126,.626),deep,.061)
        blade.rotation_euler.y=side*.22
        cover=box('White glazed antenna radome',(x,-.133,2.555),(.292,.084,.549),ivory,.059)
        cover.rotation_euler.y=side*.22
        box('Thin navigation light on an antenna face',(x,-.183,2.574),(.173,.021,.058),lamp,.014)
    disc('Upper collar',(0,.042,2.439),.144,.126,sage)
    disc('Slim omnidirectional whip',(0,.042,2.770),.047,.612,ivory)
    disc('Apricot antenna end cap',(0,.042,3.110),.052,.138,apricot)
    disc('Pilot light',(0,.042,3.196),.050,.050,lamp)


def rest_shelter():
    foot(3.49,2.34)
    for x in (-1.39,1.39):
        section=[(.356,.14),(.421,1.727),(.374,1.996),(.206,2.217),(-.697,2.285),(-.699,2.453),(.405,2.427),(.735,2.219),(.821,1.882),(.782,.14)]
        # A continuous swept frame follows the roof and returns into each rear foot.
        kit.extrusion('Radiused structural canopy profile',section,.16,ivory,lambda y,z,d:(x+d,y,z),.035)
        box('Base anchoring shoe',(x,.578,.257),(.219,.470,.231),sage,.047)
    slab('Ceramic warm-gray shade deck',0,-.066,2.435,3.38,1.83,.181,.32,ivory)
    slab('Inset blue-green roof finish',0,-.064,2.530,3.15,1.61,.032,.23,sage)
    slab('Bronze solar strip along the canopy',0,.075,2.548,2.17,1.14,.027,.094,solar)
    for i in range(5):
        box('Photovoltaic module junction',((i-2)*.353,.067,2.563),(.017,1.03,.007),mist,.003)
    for x in (-.84,.84):
        slab('Glazed apse seat pedestal',x,.331,.400,.381,.566,.477,.151,sage)
        slab('Continuous bent timber seat',x,.22,.674,1.48,.617,.121,.130,apricot)
        box('Ventilated jade seat back',(x,.559,.904),(1.42,.101,.339),sage,.052)
        for i in range(4):
            box('Dark seat back shadow gap',(x+(i-1.5)*.296,.503,.944),(.044,.018,.184),deep,.015)
    box('Warm reflected bench light',(0,-.244,2.336),(1.801,.130,.049),lamp,.014)


def status_pylon():
    foot(1.01,.66)
    slab('Curved powder-coated sign body',0,.005,1.014,.745,.431,1.768,.185,ivory)
    slab('Small amber protective visor',0,-.001,1.874,.852,.518,.148,.168,apricot)
    for side in (-1,1):
        x=side*.13
        box('Glazing gasket edging',(0,side*.214,1.228),(.508,.069,.912),deep,.056)
        box('Deep ocean orientation glass',(0,side*.257,1.222),(.420,.036,.824),glass,.042)
        for i in range(4):
            box('Backlit horizontal status strip',(x*.55,side*.280,1.393-i*.126),(.254-i*.029,.013,.026),sage,.005)
        box('Green local position indicator',(0,side*.281,1.527),(.240,.017,.072),lamp,.018)
    letters('CAMPUS',0,-.246,1.783,.079,deep)


def courtyard_deck():
    slab('Rounded slate foundation',0,0,.015,10.2,7.8,.030,.413,deep)
    for row in range(3):
        y = (row-1)*2.55
        for column in range(4):
            x = (column-1.5)*2.50
            slab('Mineral composite deck tile',x,y,.042,2.473,2.520,.038,.060,stone if (row+column)%2 else paving)
    for side in (-1,1):
        x = side*4.763
        for index in range(8):
            y = (index-3.5)*.82
            box('Recessed terracotta deck edge',(x,y,.062),(.067,.58,.006),apricot,.003)
        for y in (-3.53,3.53):
            box('Flush narrow drainage grille',(side*4.394,y,.062),(.271,.196,.006),deep,.005)
            for line in range(4):
                box('Inset grate rib',(side*4.394+(line-1.5)*.052,y,.064),(.017,.135,.002),metal,.001)
    for x in (-.92,.92):
        for index in range(3):
            tread = box('Glazed approach paving marker',(x,-3.54+index*.158,.062),(.507,.057,.006),sage,.004)
            tread.rotation_euler.z = (1 if x > 0 else -1)*.125


def rain_trough():
    slab('Lightweight composite base',0,0,.066,2.42,.87,.132,.179,deep)
    slab('Glazed retaining vessel',0,0,.290,2.35,.82,.368,.152,sage)
    slab('Raised porcelain rain lip',0,0,.490,2.41,.86,.060,.145,ivory)
    slab('Submerged gravel and loam',0,0,.525,2.21,.65,.034,.113,soil)
    for x in (-1.13,-.58,0,.58,1.13):
        disc('Captive glazed foot bolt',(x,.290,.154),.032,.019,metal)
    for index,x in enumerate((-.87,-.58,-.29,0,.29,.58,.87)):
        for leaf in range(6):
            theta = index*.83 + leaf*pi/3
            dx,dy = cos(theta),sin(theta)
            z = .836 + .029*(leaf%3)
            mid = (x+dx*.053,dy*.044,z-.12)
            tip = (x+dx*.169,dy*.138,z+.072)
            lateral = (-dy*.039,dx*.039)
            verts = [(x,0,.527), (mid[0]+lateral[0],mid[1]+lateral[1],mid[2]),
                (mid[0],mid[1],mid[2]+.017), (mid[0]-lateral[0],mid[1]-lateral[1],mid[2]), tip]
            blade = kit.mesh('Folded rain-garden leaf',verts,[(0,1,2),(0,2,3),(2,1,4),(3,2,4)],reed if leaf%2 else new_growth)
            blade.modifiers.new('Leaf thickness','SOLIDIFY').thickness = .005
        if index in (1,3,5):
            tube('Thin flower stalk',[(x,.015,.525),(x+.044,.022,.845),(x+.052,.025,.972)],.009,reed)
            for petal in range(5):
                angle = petal*2*pi/5
                disc('Wax petal',(x+.052+.027*cos(angle),.025+.022*sin(angle),.994),.022,.018,blossom)
            disc('Amber flower throat',(x+.052,.025,1.013),.016,.024,apricot)


def court_bollard():
    disc('Satin concrete foot',(0,0,.055),.255,.11,stone)
    disc('Insulated base ring',(0,0,.137),.189,.076,deep)
    disc('Tall fine-grained enamel post',(0,0,.432),.111,.63,sage)
    for z in (.24,.3):
        disc('Machined lower grip band',(0,0,z),.121,.025,metal)
    disc('Radial guide lens gasket',(0,0,.733),.162,.077,deep)
    disc('Diffuse amber courtyard lens',(0,0,.806),.146,.109,lamp)
    disc('Porcelain cap with glare lip',(0,0,.894),.186,.105,ivory)
    box('Outdoor test access cap',(0,-.106,.471),(.08,.039,.143),metal,.016)


def rainwater_channel():
    slab('Dressed basal stone',0,0,.057,2.62,8.60,.114,.23,deep)
    slab('Continuous wet ceramic bed',0,0,.179,2.41,8.38,.148,.195,channel_stone)
    for side in (-1,1):
        x = side*1.151
        box('Pre-cast curb heel',(x,0,.272),(.27,8.32,.207),channel_stone,.075)
        for panel in range(8):
            y = (panel-3.5)*1.032
            slab('Accessible rounded limestone edging',x,y,.442,.314,1.021,.166,.071,paving)
            if panel in (1,3,5,7):
                box('Inset blue ceramic depth index',(side*1.144,y,.529),(.136,.278,.014),sage,.006)
        for y in (-2.35,2.35):
            box('Recessed leveling clamp',(side*.997,y,.370),(.073,.248,.086),metal,.020)

    # Subdivide the surface so the Worlds shader can move the reflected ripples.
    points = []
    for row in range(81):
        for col in range(17):
            x,y = (col/16-.5)*2.10,(row/80-.5)*7.77
            ripples = .009*sin(y*6.7+sin(x*4.36)) + .003*sin(y*10.8-x*9.6)
            points.append((x,y,.381+ripples))
    quads = [(row*17+col,row*17+col+1,(row+1)*17+col+1,(row+1)*17+col)
             for row in range(80) for col in range(16)]
    kit.mesh('Single moving surface inside the channel',points,quads,water)
    for y in (-4.043,4.043):
        slab('Grated inspection weir',0,y,.439,2.04,.444,.233,.089,sage)
        slab('Raised enamel hatch cover',0,y,.547,2.02,.407,.049,.083,ivory)
        for i in range(13):
            box('Recessed open-ended weir slit',((i-6)*.138,y,.575),(.065,.265,.012),deep,.006)
        for x in (-.925,.925):
            disc('Flush weir lifting eye',(x,y,.573),.037,.016,metal)
    for x in (-.54,0,.54):
        box('Porcelain recirculation spout',(x,3.826,.409),(.31,.249,.14),cloud,.034)
        box('Blue intake aperture',(x,3.691,.412),(.196,.034,.064),deep,.016)


def garden_footbridge():
    def level(x):
        return .145 + .69 * (1 - (abs(x)/2.70)**2.1)

    for x in (-2.24,2.24):
        slab('Low-profile stone ramp abutment',x,0,.154,.915,1.92,.308,.165,channel_stone)
        for y in (-.65,.65):
            disc('Captive ramp fastener',(x+(.33 if x>0 else -.33),y,.325),.034,.021,metal)
    u = [-2.7+i*.15 for i in range(37)]
    beam_top = [(x,level(x)-.02) for x in u]
    beam_bottom = [(x,max(.021,level(x)-.165)) for x in reversed(u)]
    for y in (-.644,.644):
        kit.profile('Sculpted sea-glass bridge beam',beam_top+beam_bottom,y,.207,sage,.038)
    for i in range(29):
        x = -2.604 + .186*i
        plank = box('Finger-jointed cross-laminated decking',(x,0,level(x)),(.183,1.90,.086),
                    timber_light if i%4 in (1,2) else timber,.017)
        plank.rotation_euler.y = -.77*(level(x+.018)-level(x-.018))/.036
        for y in (-.735,.735):
            disc('Closed brass pin head',(x,y,level(x)+.046),.015,.011,metal)
    for y in (-.838,.838):
        tube('Warm ceramic continuous handrail',[(x,y,level(x)+.74) for x in u],.061,ivory)
        tube('Curved horizontal verdigris safety rail',[(x,y,level(x)+.38) for x in u],.025,sage)
        for x in (-2.43,-1.61,-.82,0,.82,1.61,2.43):
            z = level(x)
            box('Enamel handrail upright',(x,y,z+.373),(.079,.098,.73),deep,.025)
            box('Rounded footplate sleeve',(x,y,z+.054),(.168,.134,.058),sage,.024)
    for x in (-2.55,2.55):
        for offset in (-.032,.032):
            box('Flush textured anti-slip bar',(x+offset,0,level(x)+.059),(.029,1.72,.022),apricot,.008)


def wetland_planter():
    slab('Permeable planting island sub-base',0,0,.059,2.82,1.21,.118,.31,deep)
    slab('Hand-spun glazed rainwater vessel',0,0,.235,2.70,1.16,.267,.29,sage)
    slab('Rounded planter rim',0,0,.374,2.76,1.18,.058,.275,ivory)
    slab('Capillary soil insert',0,0,.406,2.52,.93,.046,.24,wetland_soil)
    for i,(x,y) in enumerate([(-1.1,.05),(-.81,-.15),(-.34,.16),(.17,-.19),(.62,.04),(.98,-.10)]):
        for leaf in range(7):
            theta = i*.71+leaf*.896
            dx,dy = cos(theta),sin(theta)
            rise = .28 + ((leaf+i*2)%6)*.075
            bend = .19 + .051*((leaf+2*i)%3)
            tip = (x+dx*bend,y+dy*bend,.526+rise)
            mx,my,mz = x+dx*bend*.48,y+dy*bend*.48,.54+rise*.59
            half = .026 + (leaf%3)*.012
            blade = kit.mesh('Split-folded marsh blade',[(x,y,.421),(mx-dy*half,my+dx*half,mz),
                 (mx,my,mz+.025),(mx+dy*half,my-dx*half,mz),tip],
                 [(0,1,2),(0,2,3),(2,1,4),(3,2,4)],marsh if leaf%3 else marsh_new)
            blade.modifiers.new('Satin stalk cross-section','SOLIDIFY').thickness = .005
        if i in (1,3,4):
            height = .926 + i*.035
            tube('Arched flowering stem',[(x,y,.42),(x+.044,y-.013,.642),(x+.07,y-.039,height)],.013,marsh)
            for petal in range(6):
                angle = petal*pi/3
                crown = box('Pale enamel iris petal',(x+.07+.041*cos(angle),y-.039+.029*sin(angle),height),
                            (.096,.038,.029),iris if i%3 else blossom,.011)
                crown.rotation_euler.z = angle
            disc('Iris pollen heart',(x+.07,y-.039,height+.020),.035,.024,apricot)
    for i in range(9):
        x = -1.075 + i*.268
        y = .307 if i%4 else -.24
        stone = disc('Rounded river gravel wash',(x,y,.433),.068+(i%3)*.021,.054,channel_stone)
        stone.scale.y = .66 + .08*(i%5)


def sampling_station():
    foot(1.80,1.46)
    slab('Recessed molded service base',0,0,.231,1.46,1.11,.162,.23,deep)
    slab('Eggshell field electronics housing',0,0,.533,1.41,1.06,.560,.25,ivory)
    slab('Apricot weatherproof shoulder line',0,0,.815,1.437,1.085,.082,.26,apricot)
    slab('Jade service access lid',0,0,.908,1.35,.99,.106,.24,sage)
    slab('Recessed field reader fascia',0,-.495,.574,1.048,.116,.367,.101,deep)
    box('Coated panel glass',(-.116,-.563,.570),(.635,.024,.229),glass,.041)
    letters('SAMPLE',-.136,-.583,.597,.086,ivory)
    for i, height in enumerate((.026,.043,.063,.049,.034)):
        box('Etched optical response bar',(-.27+i*.078,-.58,.507+height/2),(.048,.014,height),cloud,.006)
    for side in (-1,1):
        box('Gripped side access handle',(side*.692,.055,.512),(.095,.279,.163),apricot,.044)
        for level in (.422,.476,.530):
            box('Stamped ventilation slot',(side*.487,.541,level),(.24,.018,.022),deep,.007)
        for y in (-.316,.316):
            disc('Recessed top service fastener',(side*.501,y,.968),.024,.014,metal)
    disc('Instrument collar',(0,0,1.003),.321,.101,deep)
    disc('Glazed taper sleeve',(0,0,1.21),.223,.357,sage)
    disc('Satin stainless spindle',(0,0,1.498),.139,.457,metal)
    for z in (1.143,1.293,1.577,1.679):
        disc('Fine machined captive sleeve',(0,0,z),.187,.046,deep if z==1.293 else ivory)
    disc('Fluted optical head bearing',(0,0,1.728),.266,.119,sage)

    rotor = model.anchor('SurveyRotor',(0,0,1.84))
    moving = [slab('Swept porcelain optical housing',0,0,1.953,1.066,.759,.353,.25,ivory),
        slab('Dark isolation seam around the gimbal',0,0,1.811,1.029,.687,.094,.23,deep),
        slab('Terracotta lens sunshade',0,-.125,2.128,1.100,.654,.140,.22,apricot),
        disc('Optical crown and diffuse sky sensor',(0,.093,2.213),.233,.144,sage),
        disc('Frosted upward-facing sky cell',(0,.093,2.321),.169,.116,cloud)]
    for x, radius in ((-.211,.129),(.190,.167)):
        moving.extend([disc('Stepped lens bezel',(x,-.351,1.962),radius+.052,.151,deep,(pi/2,0,0)),
            disc('Machined chamfer around coated optics',(x,-.420,1.962),radius+.022,.063,metal,(pi/2,0,0)),
            disc('Blue-green compound camera lens',(x,-.448,1.962),radius,.058,glass,(pi/2,0,0)),
            disc('Inner lens reflection',(x-.023,-.480,2.002),radius*.38,.011,cloud,(pi/2,0,0))])
    for x in (-.31,-.155,0,.155,.31):
        moving.append(box('Shallow ventilation grille',(x,.375,1.970),(.077,.023,.108),deep,.012))
    model.attach(rotor,moving)
    status = model.anchor('SurveyLamp',(0,0,0))
    model.attach(status,[disc('Weatherproof scan state halo',(0,0,1.065),.302,.048,ivory),
        disc('Diffused field readout',(.285,-.552,.593),.072,.079,ivory,(pi/2,0,0))])
    model.keys(rotor,'rotation_euler',[(1,(0,0,0)),(36,(0,0,-pi/2)),(72,(0,0,-3*pi/2)),(109,(0,0,-2*pi))])
    rotor.animation_data.action.name = 'Optical sweep'
    return rotor,status


def calibration_mat():
    slab('Extruded rubber ground skirt',0,0,.044,4.24,3.18,.088,.269,deep)
    slab('Pale ceramic calibration deck',0,0,.100,4.16,3.10,.086,.262,ivory)
    for side in (-1,1):
        box('Glazed terracotta field stripe',(side*1.842,0,.141),(.154,2.53,.017),apricot,.008)
        for y in (-1.298,1.298):
            disc('Countersunk deck screw',(side*1.947,y,.146),.035,.012,metal)
            box('Fine deck alignment rail',(side*1.605,y,.147),(.278,.077,.010),sage,.007)
    for x, y, turn in ((-.988,-.67,0),(.988,-.67,1),(-.988,.67,2),(.988,.67,3)):
        box('Weatherproof optical fiducial tile',(x,y,.141),(.90,.90,.019),deep,.033)
        for row,col in ((0,0),(1,0),(2,0),(0,1),(2,1),(0,2),(2,2),(1,2),(1,1+turn%2)):
            if row==1 and col==2 and turn % 2:
                continue
            shade = cloud if (row+col+turn)%3 else sage
            box('Glazed ceramic fiducial pixel',(x+(col-1)*.223,y+(row-1)*.223,.154),(.205,.205,.008),shade,.005)
    for i, mat in enumerate((deep,sage,ivory,deep,apricot,ivory)):
        disc('Nested optical reflectance rings',(0,0,.145+i*.001),.557-i*.079,.014,mat)
    for y in (-1.238,1.238):
        for side in (-1,1):
            box('High contrast fiducial centerline',(side*.309,y,.147),(.441,.057,.012),deep,.005)


def meadow_bud(name, center, radius, height, material, sides=9):
    x,y,z = center
    vertices = [(x+cos(i*2*pi/sides)*radius*r,y+sin(i*2*pi/sides)*radius*r,z+height*level)
                for r,level in ((.73,-.5),(1,0),(.73,.5)) for i in range(sides)]
    faces = [tuple(reversed(range(sides)))] + [(ring*sides+i,ring*sides+(i+1)%sides,(ring+1)*sides+(i+1)%sides,(ring+1)*sides+i)
             for ring in range(2) for i in range(sides)] + [tuple(range(2*sides,3*sides))]
    bud = kit.mesh(name, vertices, faces, material)
    for face in bud.data.polygons:
        face.use_smooth = face.loop_total == 4
    return bud


def meadow_soil():
    slab('Coal-gray mineral foundation gasket',0,0,.041,2.56,1.58,.082,.40,deep)
    slab('Soft jade porcelain garden bed',0,0,.151,2.52,1.54,.195,.38,sage)
    slab('Hand-finished glazed rim',0,0,.266,2.54,1.56,.062,.39,ivory)
    slab('Shallow soil reservoir',0,0,.291,2.377,1.397,.031,.35,wetland_soil)
    seeds = Random(43)
    for k in range(19):
        x,y = seeds.uniform(-1.03,1.03),seeds.uniform(-.59,.59)
        stone = meadow_bud('Ocher river grit',(x,y,.309),seeds.uniform(.027,.065),.015,timber if k%3 else channel_stone)
        stone.scale.y = seeds.uniform(.56,.94)


def folded_leaf(base, theta, length, width, rise, material):
    x,y,z = base
    u,v = cos(theta),sin(theta)
    def point(t, s, lift):
        return (x+u*t*length-v*s, y+v*t*length+u*s, z+rise*sin(1.85*t)+lift)
    verts = [point(0,0,0)]
    for t, w in ((.29,.73),(.57,1),(.81,.52)):
        verts.extend((point(t,-width*w,0),point(t,0,.022*w),point(t,width*w,0)))
    verts.append(point(1,0,0))
    faces = [(0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,8,5),(5,8,9,6),(7,10,8),(8,10,9)]
    blade = kit.mesh('Hand-shaped leaf with raised central rib',verts,faces,material)
    blade.modifiers.new('Softly rolled leaf edge','SOLIDIFY').thickness = .004


def meadow_stems(seed, count, reaches):
    meadow_soil()
    chance = Random(seed)
    stems = []
    for i in range(count):
        x = -.925 + i * 1.85 / (count-1)
        y = (-.21 if i%2 else .25) + chance.uniform(-.17,.17)
        z = reaches[i % len(reaches)]
        lean, drift = chance.uniform(-.14,.14),chance.uniform(-.16,.12)
        tube('Slender arched forb stem',[(x,y,.303),(x+.18*lean,y+.16*drift,.57),
            (x+.53*lean,y+.58*drift,(z+.57)/2),(x+lean,y+drift,z)],.015 if z>1.2 else .010,stem_green)
        for leaf in range(6):
            theta = leaf*2.22+i*.46
            folded_leaf((x+lean*.15,y+drift*.10,.319+(leaf%3)*.067),theta,
                chance.uniform(.181,.371),chance.uniform(.033,.071),chance.uniform(.095,.24),stem_green if leaf%3 else spring_green)
        for leaf in range(3):
            t = .29+.17*leaf
            folded_leaf((x+lean*t,y+drift*t,.41+(z-.41)*t),i+leaf*2.44,
                chance.uniform(.113,.228),.031,.085,stem_green)
        stems.append((x+lean,y+drift,z))
    return stems


def coneflower_bed():
    for flower,(x,y,z) in enumerate(meadow_stems(71,8,(1.018,1.214,.964,1.359,1.160,1.284,1.031,1.145))):
        if flower in (1,3,6):
            model.anchor('MeadowForage', (x,y,z+.083))
        disc('Domed coneflower seed head',(x,y,z+.020),.079,.107,pollen_dark)
        for seed in range(21):
            theta = seed*2.39996
            radius = .067*((seed+.6)/21)**.53
            meadow_bud('Raised copper pollen bead',(x+cos(theta)*radius,y+sin(theta)*radius,z+.075-.39*radius),.013,.017,
                pollen_gold if seed%6 == 2 else pollen_dark)
        for petal in range(12):
            theta = petal*pi/6 + flower*.15
            folded_leaf((x+.047*cos(theta),y+.047*sin(theta),z-.012),theta,
                .118+.015*((petal+flower)%3),.021,-.041,coneflower_pale if petal%3 else coneflower_rose)


def foxglove_flower(base, theta, length, material):
    x,y,z = base
    u,v = cos(theta),sin(theta)
    points = []
    rings = ((0,.016),(.28,.033),(.74,.041),(1,.048))
    for t,radius in rings:
        for edge in range(10):
            a = edge*2*pi/10
            petal = 1 + (.11 if t==1 else .01)*cos(5*a)
            points.append((x+u*t*length-v*radius*cos(a)*petal,y+v*t*length+u*radius*cos(a)*petal,
                z-.51*length*t+radius*sin(a)*petal))
    quads = [(ring*10+edge,ring*10+(edge+1)%10,(ring+1)*10+(edge+1)%10,(ring+1)*10+edge)
             for ring in range(3) for edge in range(10)]
    bell = kit.mesh('Open foxglove bell and rolled lobed lip',points,quads,material)
    for poly in bell.data.polygons:
        poly.use_smooth = True
    bell.modifiers.new('Visible inner corolla wall','SOLIDIFY').thickness = .004


def foxglove_bed():
    for flower,(x,y,z) in enumerate(meadow_stems(42,7,(1.485,1.69,1.46,1.809,1.591,1.713,1.47))):
        if flower in (1,3,5):
            model.anchor('MeadowForage', (x,y,z+.049))
        for bell in range(15):
            theta = bell*2.39996 + flower*.51
            level = z-.56+bell*.037
            length = .137-.0028*bell
            foxglove_flower((x,y,level),theta,length,foxglove_pearl if (bell+flower)%4 else foxglove_purple)
        disc('Unopened foxglove crown',(x,y,z+.018),.036,.064,spring_green)


def yarrow_bed():
    for flower,(x,y,z) in enumerate(meadow_stems(87,9,(.902,1.046,.936,1.123,1.166,1.007,.891,1.059,.938))):
        if flower in (1,4,7):
            model.anchor('MeadowForage', (x,y,z+.044))
        for branch in range(5):
            theta = branch*1.2566+flower*.54
            dx,dy = cos(theta)*.098,sin(theta)*.098
            tube('Dichotomous yarrow stem',[(x,y,z-.157),(x+dx*.44,y+dy*.44,z-.052),(x+dx,y+dy,z)],.007,stem_green)
        for floret in range(19):
            theta = floret*2.39996
            radius = (.126*((floret+.5)/19)**.56)
            u,v = x+cos(theta)*radius,y+sin(theta)*radius
            dz = (1-radius/.135)*.035
            meadow_bud('Golden flattened yarrow floret',(u,v,z+dz),.027,.021,pollen_gold if floret%6==1 else yarrow_cream)
            meadow_bud('Yarrow corolla pollen point',(u,v,z+dz+.014),.011,.010,yarrow_cream)


def reed_sleeve(x,y,z,radius,bore,material):
    sides = 12
    vertices = [(x+radius*r*cos(i*2*pi/sides),y+offset,z+radius*r*sin(i*2*pi/sides))
                for r,offset in ((1,.054),(1,-.052),(.90,-.057),(bore,-.057),(bore,.038)) for i in range(sides)]
    faces = [(ring*sides+i,ring*sides+(i+1)%sides,(ring+1)*sides+(i+1)%sides,(ring+1)*sides+i)
             for ring in range(4) for i in range(sides)] + [tuple(range(4*sides,5*sides))]
    cane = kit.mesh('Hollow reed with a recessed nesting tunnel',vertices,faces,material)
    cane.data.materials.append(deep)
    cane.data.polygons[-1].material_index = 1
    for face in cane.data.polygons[:sides]:
        face.use_smooth = True


def pollinator_tower():
    foot(1.69,1.15)
    for x in (-.49,.49):
        box('Glazed ceramic pedestal riser',(x,.042,.539),(.179,.63,.85),sage,.042)
        box('Inlaid anchor sleeve',(x,-.287,.596),(.186,.028,.198),apricot,.026)
    slab('Integrated nesting bank sill',0,0,.945,1.48,.96,.135,.22,deep)
    slab('Curved weatherproof cabinet',0,.04,1.621,1.425,.89,1.30,.237,sage)
    box('Recessed shadow behind nesting blocks',(0,-.423,1.643),(1.142,.039,1.135),deep,.091)
    for z in (1.12,1.43,1.77,2.14):
        box('Rounded ash timber dividers',(0,-.445,z),(1.18,.11,.051),timber,.014)
    rng = Random(59)
    for row in range(9):
        for col in range(9):
            x = -.492 + col*.123+(row%2)*.020
            z = 1.18+row*.111
            if any(abs(z-m)<.044 for m in (1.43,1.77,2.14)):
                continue
            radius = rng.uniform(.039,.055)
            sleeve = -rng.uniform(.475,.516)
            reed_sleeve(x,sleeve,z,radius,rng.uniform(.41,.63),timber if col%5 else timber_light)
    slab('Apricot perimeter drip cap',0,-.008,2.290,1.54,1.014,.127,.25,apricot)
    for side in (-1,1):
        contour = [(0,2.294),(.762,2.294),(.818,2.382),(.489,2.532),(0,2.664)]
        kit.profile('Porcelain shelter wing',[(side*x,z) for x,z in contour],0,1.116,ivory,.032)
    letters('POLLINATORS',0,-.506,2.269,.074,ivory)


BUILDERS = {
    'field-power-bank': power_bank, 'water-recovery': water_recovery, 'spares-locker': spares_locker,
    'mesh-relay-mast': relay_mast, 'field-rest-shelter': rest_shelter, 'campus-status-pylon': status_pylon,
    'courtyard-deck': courtyard_deck, 'rain-trough': rain_trough, 'court-bollard': court_bollard,
    'rainwater-channel': rainwater_channel, 'garden-footbridge': garden_footbridge, 'wetland-planter': wetland_planter,
    'sampling-station': sampling_station, 'calibration-mat': calibration_mat,
    'coneflower-bed': coneflower_bed, 'foxglove-bed': foxglove_bed, 'yarrow-bed': yarrow_bed, 'pollinator-tower': pollinator_tower,
}

if __name__ == '__main__':
    params = ArgumentParser(description=__doc__)
    names = (*BUILDERS, *walkway_kit.NAMES)
    params.add_argument('assets', choices=names, nargs='*')
    params.add_argument('--render', type=Path)
    args = params.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    catalog = loads((ROOT/'src/shared/luma-site-kit.json').read_text())
    assert {name+'.glb' for name in names} <= {entry['file'] for entry in catalog.values()}, 'Every site kit recipe needs a catalog entry'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm porcelain composite','F2ECE0',.34,.10)
    stone = rgb('Light mineral pre-cast material','C6C7B5',.74,.05)
    sage = rgb('Sea-glass jade satin enamel','82AE9F',.36,.13)
    deep = rgb('Marine rubber and panel shadows','334C50',.59,.13)
    glass = rgb('Twilight coated display glass','3A6973',.26,.29)
    solar = rgb('Blue-green photovoltaic glazing','42616B',.30,.36)
    mist = rgb('Chalk blue instrument trim','9BB9BE',.34,.23)
    apricot = rgb('Soft terracotta edge enamel','DEA277',.41,.08)
    metal = rgb('Champagne brushed aluminum','C6B89B',.34,.55)
    lamp = rgb('Mint-white instrument glass','DFFFDD',.32,.14,1.1)
    paving = rgb('Limestone composite in warm gray','DAD5C5',.77,.05)
    soil = rgb('Mulched soil between folded leaves','5A6250',.93,.0)
    reed = rgb('Mature satin garden leaf','668D71',.69,.04)
    new_growth = rgb('Young sage garden leaf','8CAE74',.60,.03)
    blossom = rgb('Ivory primrose petal','F4DCBA',.54,.03)
    channel_stone = rgb('Water-washed dark bronze limestone','839293',.72,.04)
    water = rgb('LUMA flowing water','447F88',.21,.16)
    # The Blender source uses true micro-normal ripples when rendered. Worlds animates the same surface finish.
    nodes = water.node_tree.nodes
    ripple = nodes.new('ShaderNodeTexNoise')
    ripple.inputs['Scale'].default_value = 27
    ripple.inputs['Detail'].default_value = 2
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .20
    bump.inputs['Distance'].default_value = .10
    water.node_tree.links.new(ripple.outputs['Fac'],bump.inputs['Height'])
    water.node_tree.links.new(bump.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])
    cloud = rgb('Wash-resistant pale blue ceramic','C1D8D5',.33,.09)
    timber = rgb('Natural bronze timber deck','B69A76',.53,.04)
    timber_light = rgb('Lightly oiled wood grain','C5AC8A',.54,.03)
    wetland_soil = rgb('Leafy peat topsoil','485A4F',.89,.0)
    marsh = rgb('Rain garden reed, blue stem','698E71',.69,.04)
    marsh_new = rgb('Rain garden reed, spring leaf','9BAD75',.62,.04)
    iris = rgb('Rose-cream iris petal','D7B2BE',.50,.02)
    stem_green = rgb('Meadow stem deep leaf','51754B',.69,.0)
    spring_green = rgb('Meadow stem new foliage','83A362',.65,.0)
    coneflower_rose = rgb('Meadow petal coneflower mauve','B36786',.56,.0)
    coneflower_pale = rgb('Meadow petal coneflower rose','DD9EBC',.57,.0)
    foxglove_purple = rgb('Meadow petal foxglove lilac','A57EA9',.5,.0)
    foxglove_pearl = rgb('Meadow petal foxglove blush','E1B7C7',.53,.0)
    pollen_dark = rgb('Meadow petal copper seed head','9D5C32',.67,.0)
    pollen_gold = rgb('Meadow petal warm gold pollen','D8AE4B',.60,.0)
    yarrow_cream = rgb('Meadow petal pale yellow yarrow','F0D693',.58,.0)
    offsets = [(0,-2.3,0),(-3.2,1.7,0),(-3.7,-2.2,0),(3.8,1.7,0),(.55,2.15,0),(3.45,-2.30,0),
        (11.0,.51,0),(2.0,4.5,0),(5.12,-2.79,0),
        (18.1,1.0,0),(18.1,1.0,0),(20.36,-1.33,0),(25.8,2.0,0),(25.8,-.53,0),
        (20.2,6.2,0),(23.1,6.2,0),(26.0,6.2,0),(23.05,8.3,0),
        (33.3,6.8,0),(26.7,13.7,0),(33.3,1.8,0),(31.9,11.5,0),(22.2,11.5,0)]
    builders = {**BUILDERS, **walkway_kit.recipes(model,(ivory,stone,sage,deep,metal,apricot,lamp,timber,paving,solar))}
    assemblies = [model.assembly(name,build,at) for (name,build),at in zip(builders.items(),offsets,strict=True)]
    surface_materials.lay_out_uvs(assemblies)
    dressed_inputs = surface_materials.dress(bpy.data.materials, packed=True)
    model.studio()
    scene = bpy.context.scene
    scene.name = 'LUMA outdoor infrastructure kit'
    scene.frame_end = 109
    scene.frame_set(1)
    focus = Vector((14.1,4.0,1.14))
    scene.camera.location = (17,-20.9,16.7)
    scene.camera.data.ortho_scale = 43.0
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[assemblies[0][0].name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.type = 'MATERIAL'
        view.region_3d.view_location, view.region_3d.view_distance = focus, 27.5
        view.region_3d.view_rotation = (focus-scene.camera.location).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'site-kit.blend'))
    if args.render:
        scene.render.filepath = str(args.render)
        bpy.ops.render.render(write_still=True)
    surface_materials.disconnect(dressed_inputs)
    for collection, root, moving in assemblies:
        if not args.assets or collection.name in args.assets:
            model.publish(collection, root, moving or ())
