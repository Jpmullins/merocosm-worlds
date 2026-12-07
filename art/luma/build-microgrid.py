"""Model the LUMA flywheel energy store and its mechanical power console."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_microgrid_modeling', SOURCE/'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, disc, tube, letters = base.box, base.slab, base.disc, base.tube, base.letters
FRONT = (pi/2,0,0)
HUB = (-.35,-.425,1.292)
DIAL_SWEEP = 4.32


def profile(name,x,y,z,width,height,radius,depth,material,bevel=.021):
    outline=[(x+u,v) for u,v in kit.rounded_outline(width,height,radius,z)]
    return kit.profile(name,outline,y,depth,material,bevel)


def ring(name, at, radius, wall, finish):
    x,y,z=at
    tube(name,[(x+radius*cos(i*tau/84),y,z+radius*sin(i*tau/84)) for i in range(85)],wall,finish)


def lens(at,radius,name):
    x,y,z=at
    disc('Recessed isolating rim for the '+name,(x,y+.010,z),radius,.043,bronze,FRONT)
    disc(name,(x,y-.022,z),radius*.82,.023,opal,FRONT)


def dial(name,label,at,radius,finish):
    x,y,z=at
    bezel=radius+.026
    disc('Countersunk champagne dial bezel',(x,y+.032,z),bezel+.022,.076,bronze,FRONT)
    disc('Fine dark seam around the glazed dial',(x,y-.007,z),bezel,.029,graphite,FRONT)
    disc('Ceramic face inside the dial bezel',(x,y-.021,z),radius,.021,face,FRONT)
    for index in range(21):
        a=.54+index*DIAL_SWEEP/20
        r=radius*.873
        tick=box('Recessed calibration tick on '+label,(x-r*sin(a),y-.035,z-r*cos(a)),
                 (radius*.031,.014,radius*(.104 if index%5==0 else .053)),finish if index%5==0 else text,.003)
        tick.rotation_euler.y=a
    letters(label,x,y-.046,z-radius*.447,radius*.291,text)

    def pointer():
        a=.54
        at=Vector((x,y-.052,z))
        tip=at+Vector((-radius*.827*sin(a),0,-radius*.827*cos(a)))
        left=at+Vector((radius*.059*cos(a),0,-radius*.059*sin(a)))
        right=at+Vector((-radius*.059*cos(a),0,radius*.059*sin(a)))
        cutter=kit.mesh('Thin tapered phosphor-bronze dial pointer',[tuple(left),tuple(right),tuple(tip)],[(0,1,2)],finish)
        cutter.modifiers.new('Pointer thickness','SOLIDIFY').thickness=.008
        disc('Ceramic pivot cap at the center of '+label,(x,y-.060,z),radius*.137,.033,bronze,FRONT)
    return model.component(name,(x,y-.051,z),pointer)


def face_keys(pointer, fractions):
    model.keys(pointer,'rotation_euler',[(frame,(0,power*DIAL_SWEEP,0)) for frame,power in fractions])


def rotor():
    x,y,z=HUB
    for d,r,material in ((.018,.654,graphite),(.038,.594,jade),(.042,.479,bronze),(.025,.185,porcelain)):
        ring('Indexed laminated band on the energy rotor',(x,y-d,z),r,.021,material)
    disc('Satin rotor backing ring',(x,y+.021,z),.644,.081,rotor_skin,FRONT)
    disc('Deep well beneath the swept rotor ribs',(x,y-.024,z),.564,.041,spruce,FRONT)
    for i in range(7):
        a=i*tau/7
        def point(r,twist=0,offset=.058):
            return (x+r*cos(a+twist),y-offset,z+r*sin(a+twist))
        coordinates=[point(.142),point(.271,.050),point(.392,.159),point(.492,.281),point(.608,.346)]
        tube('Hand-shaped ceramic spoke over the magnetic rotor',coordinates,.041,porcelain)
        tube('Fine champagne trace following the curved spoke',
             [point(.279,.055,.099),point(.395,.161,.101),point(.494,.279,.086),point(.602,.344,.074)],.011,bronze)
        disc('Countersunk ceramic adjustment pin on the rim',point(.611,.345,.072),.017,.026,light,FRONT)
        for j in range(3):
            r=.545+j*.016
            a2=a-.12+.020*j
            cut=box('Fine ceramic phase stripe',(x+r*cos(a2),y-.067,z+r*sin(a2)),(.049,.015,.012),jade,.003)
            cut.rotation_euler.y=-a2
    for d,r,mat in ((.062,.176,bronze),(.089,.131,jade),(.109,.083,porcelain),(.122,.032,opal)):
        disc('Stacked magnetic bearing spindle',(x,y-d,z),r,.048,mat,FRONT)


def reservoir():
    slab('Honed limestone isolation sill',0,.05,.076,2.73,1.342,.152,.276,limestone)
    slab('Shadow-line gasket below the energy store',0,.044,.172,2.53,1.148,.063,.233,graphite)
    profile('Peacock enamel chassis enclosing the flywheel',0,.133,1.225,2.391,2.141,.402,.725,jade,.055)
    profile('Soft porcelain face cast in a continuous curve',0,-.234,1.229,2.434,2.148,.414,.244,porcelain,.050)
    profile('Slender shaped green rotor inset',-.314,-.366,1.321,1.593,1.661,.414,.050,graphite,.019)
    ring('Deep jade shoulder below the sightglass',(-.35,-.452,1.292),.710,.079,jade)
    ring('Rolled champagne sightglass bezel',(-.35,-.552,1.292),.710,.044,bronze)
    ring('Dark polymer gasket inside the viewing window',(-.35,-.574,1.292),.665,.027,spruce)
    ring('Continuous warm tracing lamp behind the bezel',(-.35,-.565,1.292),.694,.012,light)
    # The annular frieze and spinning hardware sit behind a lightly tinted convex window.
    disc('Faint tinted pane over the exposed flywheel',(-.35,-.591,1.292),.657,.019,pane,FRONT)
    center=HUB
    flywheel=model.component('MicrogridFlywheel',center,rotor)
    model.keys(flywheel,'rotation_euler',[(1,(0,0,0)),(61,(0,-.9*tau,0)),
        (135,(0,-2.65*tau,0)),(213,(0,-4.2*tau,0)),(289,(0,-5*tau,0))])
    for curve in flywheel.animation_data.action.layers[0].strips[0].channelbag(flywheel.animation_data.action_slot).fcurves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'
    for side in (-1,1):
        x=side*1.101
        tube('Continuous handrail sweeping around the energy cabinet',
             [(x,.285,.359),(x*1.1,.390,.653),(x*1.1,.394,1.476),
              (x*1.06,.268,1.855),(x,.156,1.946)],.033,bronze)
        for h in (.411,.575):
            disc('Captive quarter-turn front service fastener',(x*.86,-.357,h),.025,.021,bronze,FRONT)
    profile('Ash equipment data plate above the stores',.753,-.369,1.940,.477,.337,.071,.042,ash)
    letters('FLYWHEEL',.753,-.397,1.987,.059,porcelain)
    letters('RESERVE',.753,-.397,1.882,.055,porcelain)
    reserve=dial('MicrogridStoreNeedle','STORE',(.743,-.380,1.394),.279,celadon)
    face_keys(reserve,[(1,.45),(38,.45),(132,.91),(169,.91),(240,.53),(289,.45)])
    profile('Narrow deep field hiding the cooling vents',.703,-.367,.789,.486,.311,.074,.045,jade)
    for k in range(5):
        box('Rounded horizontal cooling slot',(.703,-.399,.683+k*.053),(.321,.028,.023),spruce,.008)
    for x in (.581,.724,.858):
        lens((x,-.381,.451),.033,'Reserve enclosure operation light')


def console():
    slab('Low limestone foot below the visitor meter',0,.021,.061,1.43,.824,.122,.194,limestone)
    slab('Shadow seam under the porcelain meter body',0,.032,.143,1.296,.698,.057,.178,graphite)
    for side in (-1,1):
        shape=[(.443,.164),(.643,.169),(.648,.428),(.562,.725),(.457,1.001),
               (.433,1.442),(.360,1.687),(.193,1.680),(.241,1.360),(.236,1.025),(.275,.691),(.319,.369)]
        kit.extrusion('Sculpted tapered porcelain frame for the power console',shape,.346,porcelain,
                      lambda x,z,d:(side*x,.048+d,z),.045)
        tube('Routed ash rail beside each meter support',[(side*x,-.137,z) for x,z in
             ((.522,.205),(.541,.465),(.449,.753),(.359,1.098),(.337,1.419),(.277,1.618))],.031,ash)
    profile('Continuous celadon instrument face',0,.016,1.295,1.621,.977,.239,.281,jade,.042)
    profile('Recessed graphite insert below the meter dials',0,-.145,1.323,1.459,.831,.166,.080,graphite,.029)
    slab('Rounded chalk-white visor over the meters',0,-.072,1.796,1.691,.466,.130,.156,porcelain)
    tube('Fine opal illumination under the overhanging visor',[(-.657,-.266,1.742),(-.482,-.306,1.733),
         (.482,-.306,1.733),(.657,-.267,1.742)],.013,light)
    profile('Flush ash route label in the lower lip',0,-.187,.951,1.071,.132,.047,.037,ash,.014)
    letters('CAMPUS POWER',0,-.214,.950,.066,porcelain)
    first=dial('MicrogridSolarNeedle','SOLAR',(-.445,-.190,1.454),.179,warm)
    second=dial('MicrogridWindNeedle','WIND',(0,-.190,1.454),.179,glacier)
    third=dial('MicrogridLoadNeedle','LOAD',(.445,-.190,1.454),.179,celadon)
    for x in (-.634,.634):
        lens((x,-.221,1.073),.034,'Opal light next to the power flow readout')

    center=(0,-.191,1.097)
    def flag():
        box('Rotating glazed four-face status index',center,(.797,.126,.126),graphite,.013)
        for i,(label,material) in enumerate((('BALANCED',slate),('STORING',jade),('SUPPLYING',sand_blue),('LOW RESERVE',warm))):
            def face(label=label,material=material):
                profile('Enamel power-flow status face',0,center[1]-.067,center[2],.732,.106,.034,.019,material,.006)
                letters(label,0,center[1]-.081,center[2]+.002,.051,porcelain)
            painted=model.component('Glaze for '+label.lower(),center,face)
            painted.rotation_euler.x=-i*pi/2
    roller=model.component('MicrogridFlowFlag',center,flag)
    model.keys(roller,'rotation_euler',[(1,(0,0,0)),(32,(0,0,0)),(55,(pi/2,0,0)),
        (125,(pi/2,0,0)),(155,(pi,0,0)),(237,(pi,0,0)),(263,(2*pi,0,0)),(289,(2*pi,0,0))])
    face_keys(first,[(1,.31),(65,.82),(122,.82),(166,.12),(229,.12),(289,.31)])
    face_keys(second,[(1,.19),(65,.30),(121,.64),(172,.54),(231,.18),(289,.19)])
    face_keys(third,[(1,.12),(98,.16),(162,.77),(226,.54),(289,.12)])


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    limestone=rgb('Honed mineral limestone','C4B79F',.76,.05)
    porcelain=rgb('Warm porcelain composite','F2E9D6',.32,.12)
    jade=rgb('Deep sea-glass jade enamel','5D988E',.33,.26)
    celadon=rgb('Kiln fired celadon pointer','84B9A7',.30,.19,.13)
    bronze=rgb('Brushed champagne bronze','BEA077',.36,.57)
    ash=rgb('Ash service joinery','AE7F57',.63,.06)
    opal=rgb('Warm opal status lens','FCF0C4',.29,.05,.68)
    light=rgb('Soft phosphor green trace light','C8EFCC',.30,.08,.72)
    graphite=rgb('Midnight spruce glass ceramic','203E41',.48,.20)
    spruce=rgb('Deep spruce inside an operating well','1F333A',.47,.18)
    rotor_skin=rgb('Satin blue-green structural ring','45676E',.40,.41)
    face=rgb('Soft fog ceramic instrument faces','D6E4D2',.66,.03)
    text=rgb('Blue-green etched meter lettering','254A4B',.66,.06)
    warm=rgb('Fired apricot energy index glaze','B57150',.43,.19)
    glacier=rgb('Ocean glass wind pointer','3D7D99',.39,.20)
    slate=rgb('Oxidized blue slate indication','4E7074',.52,.11)
    sand_blue=rgb('Marine-blue power flow indicator','477B93',.44,.13)
    pane=rgb('Thin tinted safety glazing','BBDACE',.34,.17)
    pane.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.10
    pane.surface_render_method='DITHERED'
    scene=bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps='LUMA Courtyard Microgrid',289,24
    battery=model.assembly('microgrid-flywheel',reservoir,(-.99,.28,0))
    meter=model.assembly('microgrid-console',console,(1.50,-.34,0))
    base.surface_materials.lay_out_uvs([battery,meter])
    model.studio()
    focus=Vector((.13,-.04,1.05))
    scene.camera.location=(4.62,-8.65,3.85)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=5.35
    scene.render.resolution_x,scene.render.resolution_y=1540,1040
    scene.cycles.samples=38
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'microgrid.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials,packed=True)
        scene.frame_set(79)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
