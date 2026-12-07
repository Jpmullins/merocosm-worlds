"""Author an articulated rotor transfer and balancing cell and its workshop kit."""

from importlib.util import module_from_spec, spec_from_file_location
from math import acos, atan2, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_maintenance_modeling', SOURCE/'build-campus-tram.py')
parts = module_from_spec(spec)
spec.loader.exec_module(parts)
kit = parts.kit
box, disc, slab, letters = parts.box, parts.disc, parts.slab, parts.letters
anchor, attach, component = parts.anchor, parts.attach, parts.component
tube = parts.equipment.tube

BASE = (.77,.37,1.873)
UPPER, LOWER = .87,.785
PARK, TRAY, SPINDLE = (.47,-.17),(.02,-.482),(-.766,.24)
TRAY_Z, SPINDLE_Z = 1.269,1.360
PICK_HEIGHT = .128


def specimen(name, center, scale=1):
    origin = anchor(name, (0,0,0))
    before = set(bpy.context.scene.objects)
    collection = bpy.context.collection
    bpy.ops.import_scene.gltf(filepath=str(kit.LIBRARY/'survey-impeller.glb'))
    objects = set(bpy.context.scene.objects)-before
    for obj in objects:
        if collection not in obj.users_collection:
            collection.objects.link(obj)
            for owner in list(obj.users_collection):
                if owner != collection:
                    owner.objects.unlink(obj)
    attach(origin,[obj for obj in objects if not obj.parent])
    origin.location = center
    origin.scale = (scale,scale,scale)
    return origin


def desk():
    slab('Non-marking floor mount',0,.025,.045,3.02,1.865,.09,.24,seal)
    slab('Poured mineral plinth',0,.025,.147,3.08,1.90,.13,.246,sandstone)
    for x in (-1.081,1.081):
        outline = [(-.62,.196),(.675,.196),(.686,.38),(.548,.644),(.504,.935),
                   (.745,1.105),(.714,1.19),(-.665,1.19),(-.696,1.069),(-.476,.902),
                   (-.437,.675),(-.595,.391)]
        kit.extrusion('Structural pressed porcelain end casting',outline,.369,porcelain,
                      lambda y,z,depth:(x+depth,y,z),.052)
        box('Inset folded access gasket',(x,.278,.654),(.378,.668,.525),sage,.086)
        disc('Recessed service access fastener',(x,-.063,.664),.035,.025,metal,(pi/2,0,0))
    slab('Protected belt drive housing',0,.18,.534,1.672,1.073,.677,.173,seal)
    for x in (-.46,-.36,-.26,-.16,-.06):
        box('Tapered underframe motor vent',(x,-.359,.666),(.046,.014,.175),sage,.007)
    slab('Shadow joint under bench top',0,.028,1.09,2.96,1.767,.082,.202,seal)
    slab('Service bench solid surface',0,.025,1.176,3.11,1.887,.156,.274,porcelain)
    slab('Enamel anti-slip service inset',.339,-.185,1.252,2.209,1.245,.024,.176,sage)
    box('Porcelain equipment name strip',(-.483,-.92,1.181),(1.42,.052,.084),porcelain,.021)
    letters('ROTOR BALANCE',-.483,-.951,1.174,.065,seal)
    box('Flush airframe readout surround',(-1.087,.605,1.412),(.542,.147,.327),seal,.053)
    box('Low glare diagnostic screen',(-1.087,.525,1.414),(.454,.031,.236),glass,.030)
    for k,height in enumerate((.045,.058,.084,.112,.074,.05,.033)):
        box('Etched rotor vibration spectrum',(-1.234+.035*k,.507,1.37+height/2),(.014,.008,height),signal,.002)
    letters('BAL',-.975,.504,1.462,.041,signal)
    for x in (-1.39,1.36):
        for y in (-.48,.55):
            disc('Countersunk worktop anchor',(x,y,1.257),.042,.014,metal)

    # The spindle has enough clearance for the impeller and the slotted magnetic head.
    x,y = SPINDLE
    disc('Ceramic instrument well',(x,y,1.264),.341,.094,seal)
    disc('Concentric brass dial trim',(x,y,1.319),.322,.034,metal)
    disc('Elastomer vibration isolation face',(x,y,1.339),.286,.020,sage)
    disc('Balance spindle datum',(x,y,1.352),.047,.032,metal)
    for i in range(16):
        angle = i*tau/16
        tick = box('Laser marked phase index',(x+.303*cos(angle),y+.303*sin(angle),1.338),(.017,.005,.005),ivory,.001)
        tick.rotation_euler.z = angle
    x,y = TRAY
    slab('Molded rotor loading tray',x,y,1.250,.635,.562,.066,.138,seal)
    disc('Recessed elastomer cradle',(x,y,1.271),.215,.021,slate)
    for a in (.33,2.41,4.51):
        disc('Damped rotor seat foot',(x+.188*cos(a),y+.188*sin(a),1.271),.038,.020,apricot)
    for i in range(2):
        disc('Sealed jog control',(.57+.15*i,-.61,1.272),.046,.030,metal)
        disc('Jog control lamp',(.57+.15*i,-.61,1.288),.024,.010,signal if i==0 else ivory)
    box('Tapered enclosure to route the spindle cable',(-.74,.63,1.254),(.175,.237,.047),seal,.016)


def manipulators():
    bx,by,bz = BASE
    elbow_x, tip_x = bx+UPPER,bx+UPPER+LOWER
    disc('High-friction robot mounting foot',(bx,by,1.274),.278,.063,seal)
    disc('Soft ceramic coaxial drive housing',(bx,by,1.463),.232,.355,porcelain)
    disc('Bronze shoulder base band',(bx,by,1.636),.214,.052,metal)
    disc('Sealed cast lower arm collar',(bx,by,1.713),.199,.134,sage)
    tube('Recessed termination loop',[(bx+.182,by+.068,1.45),(bx+.288,by+.13,1.39),
          (bx+.310,by+.159,1.298),(bx+.362,by+.195,1.254)],.022,seal)

    def shoulder_body():
        disc('Ribbed servo gasket',(bx,by,bz-.099),.187,.086,seal)
        slab('Porcelain lower swing link',bx+UPPER*.5,by,bz-.016,UPPER+.342,.334,.185,.145,porcelain)
        slab('Apricot link face insert',bx+UPPER*.43,by,bz+.076,.569,.151,.036,.065,apricot)
        for x in (bx,elbow_x):
            disc('Machined link pivot flange',(x,by,bz+.057),.146,.037,metal)
        for x in (bx+.20,bx+.32,bx+.44,bx+.56):
            box('Inlaid shoulder traction detail',(x,by,bz+.096),(.034,.093,.008),ivory,.004)
    shoulder = component('Balancer shoulder',BASE,shoulder_body)

    def elbow_body():
        disc('Swivel bearing at the elbow',(elbow_x,by,bz+.108),.139,.106,sage)
        slab('Soft tapered swing arm',elbow_x+LOWER*.49,by,bz+.108,LOWER+.264,.251,.122,.106,porcelain)
        slab('Enamel link inlay',elbow_x+LOWER*.49,by,bz+.176,.591,.101,.030,.049,sage)
        disc('Anodized wrist guide housing',(tip_x,by,bz+.084),.119,.170,metal)
        disc('Low-wear guide top seal',(tip_x,by,bz+.180),.126,.044,seal)
        disc('Mint wrist status diode',(tip_x,by,bz+.214),.073,.032,signal)
    elbow = component('Balancer elbow',(elbow_x,by,bz),elbow_body)

    # The sliding quill spans the full vertical stroke. Its magnet sits flush on the hub.
    def quill():
        disc('Inspectable satin guide shaft',(tip_x,by,bz+.250),.049,.590,metal)
        disc('Wrist fiber routing gasket',(tip_x,by,bz-.012),.082,.051,seal)
        disc('Soft ceramic pickup body',(tip_x,by,bz-.046),.123,.088,porcelain)
        disc('Two-tone floating magnetic pad',(tip_x,by,bz-.106),.072,.044,slate)
        anchor('Balancer contact',(tip_x,by,bz-PICK_HEIGHT))
    wrist = component('Balancer wrist slide',(tip_x,by,bz),quill)
    fingers = []
    for index in range(3):
        a = index*tau/3
        dx,dy = cos(a),sin(a)
        def jaw(dx, dy, angle):
            finger = box('Padded centering finger',(tip_x+.103*dx,by+.103*dy,bz-.087),(.086,.041,.073),sage,.013)
            finger.rotation_euler.z = angle
            pad = box('Soft jaw face',(tip_x+.083*dx,by+.083*dy,bz-.120),(.034,.039,.017),seal,.006)
            pad.rotation_euler.z = angle
        fingers.append((component('Rotor jaw '+str(index+1),(tip_x,by,bz),lambda: jaw(dx,dy,a)),dx,dy))
    attach(wrist,[obj for obj,_,_ in fingers])
    attach(elbow,[wrist])
    attach(shoulder,[elbow])
    return shoulder, elbow, wrist, fingers


def sample_track(track,frame):
    for (first,start),(last,finish) in zip(track,track[1:]):
        if frame <= last:
            t = (frame-first)/(last-first)
            blend = t*t*(3-2*t)
            return tuple(a+(b-a)*blend for a,b in zip(start,finish,strict=True))
    return track[-1][1]


def pose_tracks():
    above = 1.67
    pickup = TRAY_Z+PICK_HEIGHT
    seated = SPINDLE_Z+PICK_HEIGHT
    hand = [
        (1,(*PARK,above)), (12,(*PARK,above)), (26,(*TRAY,above)), (39,(*TRAY,pickup)),
        (49,(*TRAY,pickup)), (65,(*TRAY,above)), (87,(*SPINDLE,above)), (101,(*SPINDLE,seated)),
        (110,(*SPINDLE,seated)), (124,(*SPINDLE,above)), (139,(*PARK,above)), (153,(*PARK,above)),
        (167,(*SPINDLE,above)), (180,(*SPINDLE,seated)), (188,(*SPINDLE,seated)), (201,(*SPINDLE,above)),
        (215,(*TRAY,above)), (224,(*TRAY,pickup)), (229,(*TRAY,pickup)), (242,(*TRAY,above)),
        (258,(*PARK,above)), (265,(*PARK,above)),
    ]
    gap = [(1,(.042,)),(39,(.042,)),(49,(0,)),(101,(0,)),(110,(.042,)),
           (180,(.042,)),(188,(0,)),(224,(0,)),(229,(.042,)),(265,(.042,))]
    rotation = [(1,(0,)),(113,(0,)),(125,(tau,)),(145,(5*tau,)),(170,(7*tau,)),(265,(7*tau,))]
    return hand,gap,rotation


def balancing_cell():
    desk()
    shoulder, elbow, wrist, fingers = manipulators()
    rotor = specimen('Transfer impeller',(*TRAY,TRAY_Z),1.06)
    hand,gap,rotation = pose_tracks()
    bx,by,bz = BASE
    for frame in range(1,266):
        x,y,z = sample_track(hand,frame)
        opening, = sample_track(gap,frame)
        distance = hypot(x-bx,y-by)
        # Solve the two horizontal links against the same point used for the rigid handoff.
        turn = acos((distance*distance-UPPER*UPPER-LOWER*LOWER)/(2*UPPER*LOWER))
        bearing = atan2(y-by,x-bx)
        if bearing > 0:
            bearing -= tau
        yaw = bearing-atan2(LOWER*sin(turn),UPPER+LOWER*cos(turn))
        shoulder.rotation_euler.z = yaw
        elbow.rotation_euler.z = turn
        wrist.rotation_euler.z = -yaw-turn
        wrist.location.z = z-bz
        shoulder.keyframe_insert('rotation_euler',frame=frame)
        elbow.keyframe_insert('rotation_euler',frame=frame)
        wrist.keyframe_insert('rotation_euler',frame=frame)
        wrist.keyframe_insert('location',frame=frame)
        for jaw,dx,dy in fingers:
            jaw.location.x = dx*opening
            jaw.location.y = dy*opening
            jaw.keyframe_insert('location',frame=frame)
        carried = 49 <= frame <= 101 or 188 <= frame <= 224
        rotor.location = (x,y,z-PICK_HEIGHT) if carried else (*SPINDLE,SPINDLE_Z) if 101 < frame < 188 else (*TRAY,TRAY_Z)
        spin, = sample_track(rotation,frame)
        rotor.rotation_euler.z = spin
        rotor.keyframe_insert('location',frame=frame)
        rotor.keyframe_insert('rotation_euler',frame=frame)
    for obj,name in [(shoulder,'Shoulder positioning'),(elbow,'Elbow positioning'),(wrist,'Wrist lift and alignment'),
                     (rotor,'Impeller transfer and spin'),*((jaw,'Magnetic pad centering') for jaw,_,_ in fingers)]:
        obj.animation_data.action.name = name
    bpy.context.scene.frame_set(1)


def wash_cabinet():
    slab('Damped drain-pan floor mount',0,0,.062,1.86,1.054,.124,.145,seal)
    slab('Slip-resistant front sill',0,-.044,.159,1.89,1.102,.105,.176,sandstone)
    slab('Porcelain lower water recovery pedestal',0,.106,.450,1.78,.882,.566,.145,porcelain)
    for x in (-.780,.780):
        slab('Poured porcelain wash chamber stile',x,.114,1.443,.246,.867,1.464,.105,porcelain)
    box('Dark inner wash chamber wall',(0,.421,1.425),(1.36,.163,1.423),seal,.044)
    for x in (-.645,.645):
        box('Folded stainless inner liner',(x,.112,1.416),(.096,.633,1.414),metal,.023)
    box('Insulated chamber roof',(0,.108,2.130),(1.347,.756,.177),sage,.043)
    slab('Sloped removable wash basin',0,.065,.759,1.365,.686,.128,.105,slate)
    disc('Flush screened basin drain',(0,-.19,.828),.126,.022,metal)
    for z in (1.010,1.397,1.785):
        box('Completed rotor drying rack',(0,.086,z),(1.309,.553,.046),sage,.020)
        for x in (-.530,-.411,-.292,-.173,-.055,.064,.182,.301,.420,.538):
            box('Stainless drying rack grate',(x,.062,z+.031),(.024,.440,.019),metal,.006)
    for x,y,z in [(-.349,.102,1.04),(.338,.102,1.04),(.313,.112,1.43),(-.299,.118,1.818)]:
        specimen('Clean drying rotor',(x,y,z),.9)
    box('Sealed chamber work light',(0,.048,2.035),(1.19,.071,.048),signal,.019)
    for x in (-.540,0,.540):
        disc('Wide fan spray nozzle',(x,.364,1.926),.054,.102,metal,(pi/2,0,0))
    for z in (1.108,1.798):
        disc('Captured door hinge',(-.699,-.333,z),.068,.154,metal)
    def door():
        for x in (-.693,.706):
            box('Glazed porcelain wash door stile',(x,-.386,1.423),(.105,.104,1.281),sage,.039)
        for z in (.802,2.048):
            box('Glazed porcelain wash door rail',(.007,-.388,z),(1.483,.109,.106),sage,.038)
        box('Translucent polycarbonate inspection panel',(.007,-.405,1.423),(1.361,.022,1.186),glazing,.057)
        box('Engineered glazing lower reflectance',(.014,-.419,.907),(1.274,.005,.017),frost,.004)
        tube('Insulated vertical door pull',[(.626,-.433,1.18),(.654,-.515,1.25),
             (.654,-.515,1.57),(.623,-.433,1.64)],.027,metal)
    opening = component('Open wash cabinet door',(-.698,-.344,1.430),door)
    opening.rotation_euler.z = -1.105
    box('Sealed controls recessed into lower bezel',(.079,-.401,.734),(.996,.090,.132),seal,.032)
    for k in range(5):
        box('Drain and rinse status segment',(-.239+.119*k,-.45,.740),(.083,.015,.027),signal if k<3 else sage,.005)
    disc('Cream washer stop switch',(.439,-.449,.739),.034,.025,apricot,(pi/2,0,0))
    slab('Apricot wash top band',0,-.095,2.224,1.77,.890,.119,.158,apricot)
    box('Recessed wash signage',(0,-.558,2.230),(.704,.031,.079),apricot,.017)
    letters('ROTOR RINSE',0,-.579,2.23,.061,seal)
    for x in (-.637,-.481,-.325):
        box('Water recovery vent',(x,-.262,.443),(.092,.044,.071),sage,.012)
    disc('Pressure retaining clean pipe',(.617,-.208,.376),.176,.188,metal,(pi/2,0,0))
    disc('Celadon drain filter release',(.617,-.308,.376),.142,.046,sage,(pi/2,0,0))


def screen():
    for x in (-.908,.908):
        slab('Floor leveling foot',x,0,.042,.407,.695,.084,.128,seal)
        slab('Rounded cast ash sled',x,0,.114,.361,.651,.099,.120,wood)
    for x in (-1.13,1.13):
        box('Satin ceramic frame stile',(x,0,1.164),(.105,.155,2.071),sage,.046)
    for z in (.311,2.188):
        box('Soft horizontal screen frame',(0,0,z),(2.315,.168,.118),sage,.05)
    for x in (-.746,0,.746):
        box('Felt absorber core panel',(x,.032,1.257),(.712,.068,1.774),felt,.035)
        for i in range(10):
            position = x+(i-4.5)*.068
            shade = ash[i%3]
            box('Routed solid ash acoustic flute',(position,-.025,1.261),(.054,.064,1.774),shade,.017)
            for z in (.535,.869,1.212,1.546,1.881):
                box('Dark inset workshop baffle slot',(position,-.061,z+.024*sin(i)),(.028,.010,.122),felt,.010)
    for x in (-1.127,1.127):
        box('Glazed apricot corner protector',(x,-.075,.485),(.091,.043,.275),apricot,.023)
        for z in (.392,2.11):
            disc('Countersunk frame fastener',(x,-.091,z),.030,.013,metal,(pi/2,0,0))


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    porcelain = rgb('Warm baked porcelain castings','EEEAE1',.31,.08)
    sage = rgb('Sea-glass enamel structural finish','79AC9F',.31,.14)
    seal = rgb('Low sheen deep marine elastomer','2A4146',.58,.055)
    slate = rgb('Medium blue-green silicone liner','557C7E',.58,.015)
    apricot = rgb('Baked apricot safety enamel','E3A178',.34,.10)
    metal = rgb('Champagne machined aluminum','B9A489',.30,.58)
    sandstone = rgb('Pale honed mineral composite','D3CBBD',.73,.04)
    ivory = rgb('Cream etched markings','EFE0C8',.46)
    signal = rgb('Soft mint status illumination','A9EDD4',.37,emission=1.2)
    glass = rgb('Smoke-green laminated readout','294D55',.26,.26)
    glazing = rgb('Clear tinted polycarbonate door','75A5A7',.21,.06)
    glazing.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = .22
    glazing.surface_render_method = 'BLENDED'
    frost = rgb('Desaturated reflection strip','76A3A3',.30,.14)
    felt = rgb('Woven graphite acoustic felt','48605B',.88)
    wood = rgb('Oiled solid ash floor skids','BE9B75',.60)
    ash = [rgb('Routed ash acoustic blade '+str(index),color,.65) for index,color in enumerate(('C6A77F','C09D72','D6BA94'))]
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA maintenance bay',24,265
    parts.assembly('rotor-balancing-cell',balancing_cell,(-.69,-.24,0))
    parts.assembly('rotor-wash-cabinet',wash_cabinet,(2.24,.48,0))
    parts.assembly('acoustic-workshop-screen',screen,(-2.72,1.02,0))
    parts.studio()
    scene.camera.location = (3.72,-12.7,6.2)
    focus = Vector((-.10,.25,1.06))
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 8.4
    scene.render.resolution_y = 910
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'maintenance.blend'),compress=True)
