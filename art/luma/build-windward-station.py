"""Build the LUMA Windward tethered weather observatory and breeze seat."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_windward_modeling', SOURCE/'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, tube, disc, letters = base.box, base.slab, base.tube, base.disc, base.letters

UP = Vector((0,0,1))
GROUND_RING = Vector((0,.122,1.844))
AIR_RING = Vector((0,-.502,-1.754))
PROFILE = (
    (-2.775,.017,-.074),(-2.705,.329,-.047),(-2.48,.720,-.012),(-2.12,1.026,.035),
    (-1.59,1.251,.074),(-.84,1.384,.104),(-.07,1.398,.124),(.65,1.281,.111),
    (1.34,1.026,.069),(1.93,.743,.013),(2.39,.447,-.014),(2.73,.191,-.045),(2.83,.017,-.050),
)


def cross_section(rows, offset, angle):
    y,r,z = rows
    strain = 1+.008*cos(angle*16)
    return (r*strain*cos(angle),y,z+r*.831*strain*sin(angle)+offset)


def smooth_profile():
    for i in range(len(PROFILE)-1):
        a,b,c,d = (PROFILE[max(0,i-1)],PROFILE[i],PROFILE[i+1],PROFILE[min(i+2,len(PROFILE)-1)])
        for j in range(5):
            t=j/5
            yield tuple(.5*((2*y)+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+(-x+3*y-3*z+w)*t**3)
                        for x,y,z,w in zip(a,b,c,d))
    yield PROFILE[-1]


def fabric_map(materials):
    size=64
    def weave(x,y):
        warp=tau*x/8
        weft=tau*y/8
        return .23*sin(warp)+.22*cos(weft)+.07*cos(warp+weft)*sin(2*warp-2*weft)
    pixels=[]
    for y in range(size):
        for x in range(size):
            normal=Vector((weave(x-1,y)-weave(x+1,y),weave(x,y-1)-weave(x,y+1),1)).normalized()
            pixels.extend([.5+.5*value for value in normal]+[1])
    image=bpy.data.images.new('Windward loom weave normals',width=size,height=size,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(pixels)
    image.pack()
    for material in materials:
        tree=material.node_tree
        texture=tree.nodes.new('ShaderNodeTexImage')
        texture.image=image
        normal=tree.nodes.new('ShaderNodeNormalMap')
        normal.inputs['Strength'].default_value=.31
        tree.links.new(texture.outputs['Color'],normal.inputs['Color'])
        tree.links.new(normal.outputs['Normal'],tree.nodes.get('Principled BSDF').inputs['Normal'])


def solar_panel(rows, side):
    spans=[(-.94,-.540,-.398),(-.75,-.615,-.306),(-.51,-.664,-.239),(-.19,-.672,-.227),
           (.11,-.643,-.232),(.35,-.609,-.274),(.56,-.568,-.315),(.66,-.466,-.387)]
    def point(y,z,above=.034):
        for a,b in zip(rows,rows[1:]):
            if a[0] <= y < b[0]:
                t=(y-a[0])/(b[0]-a[0])
                radius=a[1]+(b[1]-a[1])*t
                middle=a[2]+(b[2]-a[2])*t
                x=radius*sqrt(1-((z-middle)/(radius*.831))**2)
                return (side*(x+above),y,z)
        raise ValueError('Solar panel is outside the envelope profile.')
    vertices=[point(y,lo+t*(hi-lo)) for y,lo,hi in spans for t in (0,.25,.5,.75,1)]
    faces=[(row*5+k,(row+1)*5+k,(row+1)*5+k+1,row*5+k+1) for row in range(len(spans)-1) for k in range(4)]
    kit.mesh('Curved photovoltaic laminate following the fabric',vertices,faces if side>0 else
             [tuple(reversed(face)) for face in faces],solar)
    for y,lo,hi in spans[1:-1]:
        tube('Fine inlaid solar busbar',[point(y,lo+(hi-lo)*t,.041) for t in (.12,.29,.50,.73,.90)],.0038,bronze)
    for edge in (1,2):
        tube('Milled metal strip sealing the flexible solar panel',[point(span[0],span[edge]) for span in spans],.010,mat_ink)


def envelope():
    rows=list(smooth_profile())
    steps=96
    vertices=[cross_section(row,0,j*tau/steps) for row in rows for j in range(steps)]
    faces=[tuple(range(steps))]
    for i in range(len(rows)-1):
        for j in range(steps):
            k=(j+1)%steps
            faces.append((i*steps+j,(i+1)*steps+j,(i+1)*steps+k,i*steps+k))
    faces.append(tuple(reversed(range(len(vertices)-steps,len(vertices)))))
    body=kit.mesh('Woven gores over the tapered weather envelope',vertices,faces,cream_canvas)
    for mat in (cloud_canvas,sky_canvas,sail_blue,fern_canvas,copper_canvas):
        body.data.materials.append(mat)
    uv=body.data.uv_layers.new(name='Envelope gore UV')
    for polygon in body.data.polygons:
        if 0<polygon.index<len(faces)-1:
            i,j=divmod(polygon.index-1,steps)
            y=rows[i][0]
            gore=j//6
            if y < -2.68:
                polygon.material_index=5
            elif -2.38<y<-2.15:
                polygon.material_index=3 if gore in (0,1,2,6,7,8,9,10,11,12,13,14,15) else 2
            elif y>1.88 or gore in (11,12):
                polygon.material_index=2 if gore%2 else 4
            elif gore in (0,7,8,15):
                polygon.material_index=2 if gore in (0,7) else 1
            else:
                polygon.material_index=gore%2
        polygon.use_smooth=True
        for loop in polygon.loop_indices:
            index=body.data.loops[loop].vertex_index
            angular=index%steps
            if angular==0 and 0<polygon.index<len(faces)-1 and j==steps-1:
                angular=steps
            uv.data[loop].uv=(vertices[index][1]*1.5,angular/steps*12)
    for i in range(16):
        angle=i*tau/16
        tube('Fine bonded seam tracing a fabric gore',[cross_section(row,.009,angle) for row in rows[2:-3:3]],
             .009,seam if i%4 else cream_canvas)
    for i,y in enumerate((-2.45,.94,2.41)):
        row=min(rows,key=lambda row:abs(row[0]-y))
        tube('Reinforced rolled band around the envelope',
             [cross_section(row,.009,j*tau/32) for j in range(33)],.025 if i!=1 else .018,sail_blue if i!=1 else seam)
    for side in (-1,1):
        solar_panel(rows,side)
        tube('Curved belly harness carrying the weather instruments',
             [(side*.96,-1.44,-.47),(side*.60,-1.39,-.91),(side*.42,-.69,-1.24),
              (side*.45,.52,-1.22),(side*.59,1.02,-.91),(side*.92,1.17,-.49)],.041,mat_ink)
        for y in (-.92,.70):
            disc('Rigid turnbuckle at an envelope-to-instrument lug',(side*.43,y,-1.16),.069,.188,bronze,(0,.42*side,0))
        fin=[(1.52,.255),(2.67,.37),(2.89,.282),(2.55,.124),(2.05,-.101),(1.58,-.161)]
        kit.extrusion('Tailplane with a swept tapered edge',fin,.079,fern_canvas,
                      lambda y,t,d:(side*(.30+t*1.53),y,.124+t*.27+d),.025)
        tube('Bronze piping along the tailplane',[(side*(.30+t*1.53),y,.168+t*.27) for y,t in fin[:-2]],.014,bronze)
    for sign in (-1,1):
        fin=[(1.61,.31),(2.05,.619),(2.66,.882),(2.96,.74),(2.51,.515),(2.19,.224)]
        kit.extrusion('Swept directional fin at the tapered end',fin,.101,sky_canvas,lambda y,z,d:(d,y,z*sign),.030)
        tube('Small stitched binding on the aerial tail',[(0,y,z*sign) for y,z in fin],.018,cream_canvas)


def instrument():
    length=[(-1.18,.02),(-1.003,.198),(-.634,.274),(-.10,.259),(.56,.198),(.91,.085),(1.04,0)]
    outline=length+[(y,-x) for y,x in reversed(length) if x > .001]
    kit.extrusion('Swept ceramic weather instrument hull',outline,.272,pearl,
                  lambda y,x,d:(x,y,-1.29+d-.071*y*y),.055)
    slab('Celadon equipment keel under the envelope',0,-.104,-1.416,.438,1.674,.179,.152,enamel)
    for x in (-.244,.244):
        tube('Belly instrument protective side bead',[(x,-.81,-1.28),(x*1.10,-.53,-1.38),
            (x*1.06,.55,-1.33),(x*.51,.829,-1.24)],.024,bronze)
    for y in (.34,.535,.702):
        box('Recessed instrument cooling fin',(0,y,-1.510),(.299,.034,.060),mat_ink,.013).rotation_euler.x=.23
    for x in (-.188,.188):
        box('Soft side light on the airborne sampler',(x,-.936,-1.306),(.055,.159,.071),warm,.018)
    tube('Central articulated tow-eye support',[(0,-.146,-1.456),(0,-.397,-1.575),AIR_RING],.037,mat_ink)
    disc('Bronze shackle at the tether termination',AIR_RING,.064,.031,bronze,(0,pi/2,0))


def lens():
    at=(0,-.791,-1.551)
    disc('Circular sample head gimbal',at,.164,.159,enamel,(pi/2,0,0))
    disc('Bronze lip at the front optical opening',(0,-.884,-1.551),.131,.046,bronze,(pi/2,0,0))
    disc('Dark multilayer instrument glass',(0,-.912,-1.551),.104,.029,optic,(pi/2,0,0))
    disc('Pale blue optical center',(0,-.933,-1.551),.062,.016,sky_canvas,(pi/2,0,0))


def capstan():
    at=(0,.133,.889)
    disc('Working tension reel',at,.276,.895,enamel,(0,pi/2,0))
    for side in (-1,1):
        x=side*.448
        disc('Rounded bronze reel flange',(x,.133,.889),.349,.106,bronze,(0,pi/2,0))
        disc('Dark inset guide wheel hub',(x+side*.065,.133,.889),.239,.063,mat_ink,(0,pi/2,0))
        for i in range(6):
            a=i*tau/6
            disc('Small exposed bore on the flange',(x+side*.064,.133+.255*cos(a),.889+.255*sin(a)),
                 .028,.029,pearl,(0,pi/2,0))
    for i in range(24):
        x=-.368+i*.032
        tube('Spiral winding of dark braided line',[(x+.032*j/24,.133+.289*cos(tau*j/24),.889+.289*sin(tau*j/24))
             for j in range(25)],.0135,thread)


def ground_works():
    slab('Low-radius limestone foundation for the tether',0,0,.112,3.94,3.61,.224,.490,stone)
    slab('Inset pale porcelain platform around the winch',0,0,.223,3.608,3.19,.034,.384,pearl)
    for i in range(12):
        y=-1.39+i*.249
        tube('Thin bevel seam across the non-slip deck',[(-1.56,y,.240),(1.56,y,.240)],.0055,grain)
    for side in (-1,1):
        x=side*.877
        outline=[(-.593,.236),(.741,.236),(.753,.516),(.622,.86),(.528,1.120),(.312,1.595),
                 (.152,1.809),(-.094,1.868),(-.384,1.610),(-.331,1.400),(-.088,1.307),
                 (.106,1.092),(.201,.861),(-.086,.558),(-.583,.424)]
        kit.extrusion('Single curved porcelain arch beside the working winch',outline,.272,pearl,
                      lambda y,z,d:(x+d,y,z),.064)
        tube('Brushed visibility stripe tracing the porcelain winch arch',
             [(x-.135*side,-.459,.266),(x-.135*side,-.37,.435),(x-.135*side,-.11,.622),
              (x-.135*side,.288,1.35),(x-.135*side,.103,1.785),(x-.135*side,-.112,1.796)],.018,bronze)
        box('Glazed linear housing along the winch base',(x,.593,.352),(.691,.751,.247),enamel,.084)
        for y in (.315,.588,.832):
            disc('Recessed arch assembly bolt',(x-.28*side,y,.479),.031,.028,bronze)
        disc('Alignment bearing on the winch shaft',(x-.171*side,.133,.889),.159,.139,bronze,(0,pi/2,0))
    tube('Arch bridge carrying the fixed tether eye',[( -.885,-.076,1.688),(-.46,.055,1.797),GROUND_RING,
         (.46,.055,1.797),(.885,-.076,1.688)],.066,bronze)
    disc('Hard ceramic guide eye through which the line runs',GROUND_RING,.127,.099,mat_ink)
    tube('Short braided line from the reel to the fixed guide',[(0,.393,1.001),(0,.349,1.322),
        (0,.187,1.650),GROUND_RING],.014,thread)
    slab('Black glass winch status display',0,-1.265,.628,1.488,.239,.281,.084,mat_ink)
    tube('Curved enamel kiosk stand',[(0,-1.21,.261),(0,-1.241,.443),(0,-1.24,.652)],.066,enamel)
    letters('WINDWARD  /  AIR SAMPLER',0,-1.414,.674,.081,pearl)
    for x,m in ((-.33,warm),(0,sky_canvas),(.33,warm)):
        box('Status diode recessed under sampler lettering',(x,-1.388,.593),(.149,.038,.025),m,.009)
    for x in (-1.51,1.51):
        for y in (-.977,.907):
            disc('Soft white ground locator for the mast platform',(x,y,.253),.084,.047,warm)


def aerostat():
    ground_works()
    model.anchor('WindwardGuide',GROUND_RING)
    reel=model.component('WindwardCapstan',(0,.133,.889),capstan)
    hull=model.anchor('WindwardEnvelope',(0,0,0))
    before=set(bpy.context.collection.objects)
    envelope()
    instrument()
    model.attach(hull,[obj for obj in bpy.context.collection.objects if obj not in before])
    tow_eye=model.anchor('WindwardTowEye',AIR_RING)
    tow_eye.parent=hull
    camera=model.component('WindwardOptics',(0,-.791,-1.551),lens)
    camera.parent=hull
    cable=[]
    for i in range(8):
        design='WindwardTether'+str(i+1).zfill(2)
        joint=model.component(design,(0,0,0),
                             lambda:tube('Short continuous braided section',[(0,0,-.006),(0,0,1.007)],.015,thread))
        joint.rotation_mode='QUATERNION'
        cable.append(joint)

    location, rotation, optics, reel_motion = [], [], [], []
    cable_motion=[([],[],[]) for _ in cable]
    for frame in range(1,242):
        # Hold the reference pose at both ends before moving into the wind loop.
        t=max(0,min(1,(frame-4)/234))*tau
        center=Vector((.35+.74*sin(t),.16+.56*cos(t+1.1)+.106*sin(2*t),7.31+.226*sin(2*t+.31)))
        angles=(.049*cos(t+.32),.102*sin(t+.59),.156*sin(t-.28))
        orientation=Euler(angles).to_quaternion()
        tail=center+orientation@AIR_RING
        location.append((frame,center))
        rotation.append((frame,angles))
        optics.append((frame,(.26*sin(2*t-.22),0,.32*sin(t+.72))))
        reel_motion.append((frame,(.51*(tail-GROUND_RING).length+.15*sin(t),0,0)))

        def line_at(u):
            bow=Vector((.302+.16*sin(t),.106+.129*cos(t),0))
            return GROUND_RING.lerp(tail,u)+bow*sin(pi*u)

        for i,(positions,turns,scales) in enumerate(cable_motion):
            start,end=line_at(i/len(cable)),line_at((i+1)/len(cable))
            delta=end-start
            positions.append((frame,start))
            turns.append((frame,UP.rotation_difference(delta.normalized())))
            scales.append((frame,(1,1,delta.length)))
    model.keys(hull,'location',location)
    model.keys(hull,'rotation_euler',rotation)
    model.keys(camera,'rotation_euler',optics)
    model.keys(reel,'rotation_euler',reel_motion)
    for joint,(positions,turns,scales) in zip(cable,cable_motion):
        model.keys(joint,'location',positions)
        model.keys(joint,'rotation_quaternion',turns)
        model.keys(joint,'scale',scales)


def reading_bench():
    slab('Chamfered observation seat foundation',0,0,.079,3.68,1.86,.158,.325,stone)
    for sign in (-1,1):
        x=sign*1.34
        tube('Continuous curved porcelain seat and back support',
             [(x,-.58,.147),(x,-.509,.388),(x,-.375,.552),(x,-.035,.621),
              (x,.388,.728),(x,.470,1.128)],.062,pearl)
        disc('Warm recessed floor fastening disc',(x,-.54,.184),.118,.065,bronze)
    slab('Warm ash seating beam on curved supports',0,-.087,.581,3.04,.666,.124,.184,ash)
    for i in range(5):
        y=-.350+i*.127
        tube('Fine seat drainage line',[(-1.38,y,.649),(0,y+.012,.650),(1.38,y,.649)],.007,grain)
    for end in (-1,1):
        x=end*1.26
        tube('Jade structural branch beside the wind vanes',[(x,.337,.674),(x,.411,1.087),
             (x*.940,.452,1.632),(x*.863,.467,1.806)],.039,enamel)
    slab('Small bronze upper wind instrument rim',0,.467,1.800,2.39,.092,.059,.044,bronze)
    for i in range(7):
        x=(i-3)*.287
        z=1.439+.079*cos(i*.63)
        pivot=(x,.467,z)

        def leaf():
            shape=[(-.103,-.148),(-.073,-.292),(.032,-.283),(.117,-.168),(.135,.080),(.108,.229),
                   (.039,.292),(-.032,.247),(-.095,.120)]
            kit.extrusion('Shaped ceramic foil in the breeze seat',shape,.033,
                          (sky_canvas,fern_canvas,cream_canvas)[i%3],
                          lambda a,b,d:(x+a,.467+d+.09*cos(a/.14*pi),z+b),.010)
            tube('Pale spine across the wind foil',[(x-.04,.436,z-.243),(x,.492,z),(x+.032,.437,z+.24)],
                 .009,bronze)

        vane=model.component(f'WindwardSeatVane{i+1:02d}',pivot,leaf)
        turns=[]
        for frame in range(1,194,3):
            t=(frame-1)/192*tau
            turns.append((frame,(.046*sin(2*t+i*.38),.087*cos(t+i*.57),.213*sin(t+i*.42))))
        model.keys(vane,'rotation_euler',turns)
    letters('WINDWARD OBSERVATION',0,-.429,.594,.078,pearl)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=kit.material
    cream_canvas=mat('Warm woven ivory envelope','F1E7CF',.76)
    cloud_canvas=mat('Sun-touched natural envelope','D8D4BD',.77)
    sky_canvas=mat('Glacier blue envelope gore','7EB6C1',.70,.06)
    sail_blue=mat('Deep blue binding tape on the envelope','446D7C',.67,.07)
    fern_canvas=mat('Soft celadon woven tail and gore','9DBBA9',.68,.05)
    copper_canvas=mat('Muted persimmon reinforcing fabric','CD8056',.72,.03)
    seam=mat('Warm gray bonded seam tape','B3AE93',.74)
    solar=mat('Deep indigo photovoltaic laminates','264452',.37,.22)
    pearl=mat('Warm porcelain composite','EEE9DB',.40,.08)
    enamel=mat('Sea-glass jade satin enamel','80AA9F',.42,.14)
    stone=mat('Limestone composite in warm gray','BEB199',.79,.04)
    ash=mat('Ash service joinery','A88160',.58,.04)
    grain=mat('Recessed ash grain seam','695443',.71,.03)
    bronze=mat('Warm satin structural bronze','B59464',.37,.52)
    mat_ink=mat('Ink-blue protective rubber','314B53',.64,.05)
    thread=mat('Graphite blue braided tether','405B63',.68,.11)
    optic=mat('Glossy blue instrument optical coating','2A6B78',.16,.24)
    warm=mat('Warm opal platform marker','F6D99E',.33,.07,.63)
    fabric_map((cream_canvas,cloud_canvas,sky_canvas,sail_blue,fern_canvas,copper_canvas))
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Windward Station',24,241
    assemblies=[model.assembly('windward-aerostat',aerostat,(0,0,0)),
                model.assembly('windward-observation-seat',reading_bench,(4.37,.40,0))]
    base.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((1.02,.16,4.12))
    scene.camera.location=(13.1,-15.6,10.14)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=14.1
    scene.render.resolution_x,scene.render.resolution_y=1500,1160
    for obj in scene.objects:
        if obj.type=='LIGHT':
            obj.location*=1.43
            obj.data.energy*=2.62
            obj.data.size*=1.54
            obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'windward-station.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials)
        scene.frame_set(69)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            focus=Vector((.59,-.12,7.13))
            scene.camera.location=(12.8,-11.3,12.4)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=7.13
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
