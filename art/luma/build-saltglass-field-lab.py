"""Author the Saltglass optical bench, carousel archive, and hydrographic chart table."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
SHARED = SOURCE.parents[1] / 'src' / 'shared'
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_saltglass_lab_modeling', SOURCE / 'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, disc, slab, tube, letters = base.box, base.disc, base.slab, base.tube, base.letters


def ampoule_piece(name, center, radius, height, mat, round_edges=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=radius,depth=height,location=center)
    obj=kit.add(name,bpy.context.object,mat,min(height*.15,.007) if round_edges else 0)
    if round_edges:
        obj.modifiers['Soft edge'].segments=2
    return obj


def ampoule(x, y, z, height, tint):
    radius=.057 if height>.26 else .049
    ampoule_piece('Rounded sealed ampoule base',(x,y,z+.025),radius,.050,pearl)
    ampoule_piece('Tide sample inside the sealed ampoule',(x,y,z+height*.38),radius*.82,height*.58,tint)
    ampoule_piece('Clear outer ampoule jacket',(x,y,z+height*.48),radius,height*.86,glass,False)
    ampoule_piece('Knurled waterproof lid',(x,y,z+height-.025),radius*.95,.049,bronze)
    ampoule_piece('Ceramic label on the ampoule lid',(x,y,z+height+.003),radius*.73,.010,tint)


def optical_carriage():
    slab('Brass isolation shoe under the travelling sample tray',-.927,-.172,1.136,.505,.443,.068,.079,bronze)
    slab('Celadon cap on the travelling sample tray',-.927,-.172,1.189,.535,.440,.062,.089,enamel)
    for index,y in enumerate((-.295,-.168,-.041)):
        disc('Dark radial seat for a sample ampoule',(-.927,y,1.221),.068,.018,navy)
        ampoule(-.927,y,1.230,.158,(aqua,opal,honey)[index])
    tube('Rounded recessed loading handle',[(-1.179,-.322,1.184),(-1.233,-.284,1.207),
         (-1.246,-.157,1.214),(-1.233,-.035,1.208),(-1.173,-.002,1.184)],.014,pearl)


def reading_head():
    slab('Chamfered travelling housing over the array',.594,-.163,1.564,.259,.500,.157,.079,pearl)
    slab('Sea-glass shield over the sensor housing',.594,-.165,1.645,.221,.474,.035,.066,enamel)
    for y in (-.293,-.165,-.037):
        disc('Dark chamfer around the scanning lens',(.593,y,1.470),.045,.052,navy)
        disc('Translucent ring around the photodiode',(.593,y,1.438),.036,.020,mint)
    box('Fiducial witness on the forward edge',(.592,-.424,1.565),(.119,.023,.025),honey,.007)


def optical_bench():
    slab('Grounded stone plinth beneath the optical bench',0,0,.069,3.216,1.407,.138,.171,stone)
    for x in (-1.268,1.268):
        section=[(-.47,.145),(.45,.145),(.60,.296),(.55,.81),(.49,1.02),
                 (-.50,1.02),(-.57,.77),(-.56,.294)]
        kit.extrusion('Swept porcelain end casting',section,.381,pearl,lambda y,z,d:(x+d,y,z),.064)
        tube('Fine brass seam drawn through the pedestal',[(x,-.541,.205),(x,-.574,.511),
             (x,-.574,.762),(x,-.503,1.009)],.016,bronze)
        slab('Gasketed side panel with a recessed service catch',x,-.455,.555,.216,.126,.474,.052,enamel)
        box('Satin rectangular plug below the working deck',(x,-.535,.583),(.074,.026,.109),bronze,.011)
    slab('Rounded ash work surface',0,0,1.055,3.196,1.514,.140,.193,ash)
    slab('Elliptical porcelain draught shield under the instrument',.500,-.035,1.129,1.944,1.054,.076,.179,pearl)
    slab('Inset fume and spill tray',.282,-.170,1.163,2.716,.725,.026,.112,navy)
    for offset in (-.393,.071):
        tube('Milled stainless bearing rail',[(-1.301,offset,1.182),(-1.25,offset,1.184),
             (1.349,offset,1.184)],.013,bronze)
    for i in range(6):
        box('Numbered witness lines along the tray track',(-1.03+i*.324,-.480,1.181),(.102,.015,.008),opal,.003)

    # The tray enters through the open left end of the glazed photometer.
    for y in (-.478,.256):
        outline=[(.111,1.172),(.118,1.491),(.180,1.634),(.280,1.691),(.972,1.769),
                 (1.206,1.719),(1.315,1.629),(1.342,1.436),(1.328,1.174)]
        tube('Swept porcelain optics chamber frame',[(x,y,z) for x,z in outline],.047,pearl)
        tube('Brass seal following the glazed chamber',[(.198,y,1.493),(.284,y,1.653),(.967,y,1.724),
              (1.207,y,1.667),(1.291,y,1.502)],.014,bronze)
    # Thin sloping window panes leave the brass guide rails and physical lenses visible.
    front=[(.173,-.488,1.173),(1.288,-.488,1.173),(1.272,-.488,1.502),
           (1.234,-.488,1.612),(1.026,-.488,1.696),(.274,-.488,1.632),(.188,-.488,1.440)]
    kit.mesh('Tinted front observation window',front,[tuple(range(len(front)))],glass)
    kit.mesh('Tinted top observation window',[(.270,-.446,1.661),(1.067,-.446,1.742),
             (1.068,.215,1.742),(.270,.215,1.661)],[(0,1,2,3)],glass)
    for y in (-.384,.038):
        tube('Fixed overhead scanning guides',[(.225,y,1.681),(.613,y,1.684),(1.189,y,1.687)],.017,bronze)
    slab('A pale cyan bounce card behind the ampoules',.869,.248,1.418,.736,.062,.366,.084,mint)
    end_plate=kit.rounded_outline(.628,.364,.073,1.358)
    kit.extrusion('Rounded optical reference plate at the closed end',end_plate,.071,enamel,
                  lambda y,z,d:(1.327+d,-.113+y,z),.026)
    for z in (1.256,1.422,1.583):
        box('Three recessed radiometer cooling fins',(1.373,.177,z),(.028,.119,.040),navy,.008)

    slab('Porcelain monitor and wet-work controls to the left',-.898,.505,1.515,1.102,.426,.675,.149,pearl)
    kit.profile('Rounded inlaid display frame',[(x-.898,z) for x,z in kit.rounded_outline(.974,.432,.076,1.616)],.271,.068,navy,.029)
    letters('OPTICAL BENCH',-.900,.226,1.766,.065,opal)
    tube('Baseline of the optical trace',[(-1.295,.226,1.461),(-.518,.226,1.461)],.005,enamel)
    for y,z in ((1,1),(2,2)):
        tube('Engraved measurement trace',[(-1.272+i*.031,.221,1.482+.098*sin(i*.125)**4+
              .032*sin(i*.655+y)*z/2) for i in range(24)],.009 if y==1 else .004,mint if y==1 else bronze)
    box('Routed status lens under the panel',(-.883,.252,1.346),(.277,.067,.041),mint,.017)
    for i,x in enumerate((-1.294,-1.173,-1.048,-.926,-.788,-.664,-.541)):
        disc('Raised sealed test control',(x,.086,1.141),.039,.035,honey if i in (0,4) else enamel)
    # The sealed tray and the sensor head use independent, returning rigid motions.
    tray=model.component('SaltglassOpticalTray',(-.927,-.172,1.151),optical_carriage)
    sensor=model.component('SaltglassReadingHead',(.594,-.163,1.565),reading_head)
    model.keys(tray,'location',[(f,(-.927+travel,-.172,1.151)) for f,travel in
        ((1,0),(22,0),(61,1.537),(144,1.537),(183,0),(201,0))])
    model.keys(sensor,'location',[(f,(x,-.163,1.565)) for f,x in
        ((1,.594),(66,.594),(86,.323),(123,.927),(143,.594),(201,.594))])


def carousel():
    axis_x,axis_y=.542,.021
    disc('Champagne brass spindle of the archive turntable',(axis_x,axis_y,1.261),.049,1.644,bronze)
    for tier,z in enumerate((.614,1.18,1.746)):
        disc('Rounded porcelain magazine rim',(axis_x,axis_y,z),.427,.094,pearl)
        disc('Celadon top of the magazine',(axis_x,axis_y,z+.054),.403,.028,enamel)
        for index in range(8):
            angle=tau*index/8+tier*.18
            x,y=axis_x+.313*cos(angle),axis_y+.313*sin(angle)
            disc('Thin elastic ampoule cradle',(x,y,z+.075),.071,.022,navy)
            ampoule(x,y,z+.087,.273,(aqua,honey,mint,opal)[(index+tier)%4])
        tube('Tapered brass retention rim on the turntable',[(axis_x+.413*cos(tau*j/32),
              axis_y+.413*sin(tau*j/32),z+.071) for j in range(33)],.011,bronze)


def sample_archive():
    slab('Stone isolating foot under the coastal archive',0,0,.084,2.648,1.226,.167,.188,stone)
    slab('Recessed graphite kick rail',0,.022,.192,2.516,1.078,.109,.158,navy)
    slab('Swept porcelain shoulder over the storage chambers',0,.022,2.347,2.661,1.262,.273,.211,pearl)
    slab('Shelving cabinet base',0,.048,.409,2.553,1.123,.397,.214,pearl)
    slab('Cork sample preparation ledge',-.608,-.235,.619,1.183,.482,.087,.129,ash)
    for x in (-1.192,1.192):
        tube('Continuous champagne cabinet rim',[(x,.355,.501),(x,-.441,.501),(x,-.504,.681),
             (x,-.504,2.121),(x,-.411,2.332),(x,.317,2.367)],.029,bronze)
        slab('Double-walled porcelain panel ending the cabinet',x,.095,1.386,.217,1.007,1.556,.104,pearl)
    slab('Recessed sea-glass rear housing',0,.402,1.420,2.339,.337,1.907,.153,enamel)
    slab('Rear graphite baffle to the carousel chamber',.535,.204,1.394,1.012,.045,1.596,.113,navy)
    slab('Vertical porcelain mullion between the cases',-.038,-.045,1.373,.168,1.028,1.571,.075,pearl)
    for z in (.883,1.268,1.654):
        slab('Low slide-out sealed sample drawer',-.652,-.179,z,1.018,.788,.273,.091,enamel)
        slab('Ivory panel on the ventilated drawer',-.652,-.564,z,.924,.074,.213,.065,pearl)
        tube('Continuous label pull with bent ends',[(-.941,-.611,z-.012),(-.876,-.630,z+.016),
            (-.450,-.629,z+.015),(-.367,-.606,z-.010)],.020,bronze)
        box('Thin apricot isolation strip above the toolbox',(-.652,-.608,z+.053),(.558,.019,.025),honey,.009)
    kit.profile('Raised glazed celadon header label',
        kit.rounded_outline(2.22,.142,.048,2.342),-.624,.079,enamel,.020)
    letters('TIDAL SAMPLE ARCHIVE',-.122,-.668,2.339,.106,navy)
    for x in (.292,1.024):
        tube('Opal strip behind the magazine',[(x,.170,.654),(x,.170,2.140)],.017,mint)
    for z in (.552,1.045,1.610,2.125):
        tube('Rounded front guard hoop for the carousel',
             [(.542+.470*cos(pi+(j+.5)*pi/20),.021+.470*sin(pi+(j+.5)*pi/20),z)
               for j in range(21)],.018,bronze)
    # A window curved in plan protects the magazine without hiding the individual ampoules.
    curves=[]
    for z in (.542,2.151):
        curves.extend([(.542+.491*cos(pi+j*pi/18),.023+.491*sin(pi+j*pi/18),z) for j in range(19)])
    faces=[(i,i+1,i+20,i+19) for i in range(18)]
    kit.mesh('Curved glazed magazine shield',curves,faces,glass)
    rotor=model.component('SaltglassArchiveRotor',(.542,.021,1.319),carousel)
    model.keys(rotor,'rotation_euler',[(f,(0,0,a)) for f,a in
          ((1,0),(21,0),(74,pi/2),(127,pi),(180,1.5*pi),(233,tau),(255,tau))])
    action=rotor.animation_data.action
    bag=action.layers[0].strips[0].channelbag(rotor.animation_data.action_slot)
    for curve in bag.fcurves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'


def chart_table():
    for x in (-.884,.884):
        slab('Honed stone isolating shoe for the drafting table',x,.195,.067,.575,1.11,.134,.121,stone)
        outline=[(-.245,.143),(.642,.143),(.66,.552),(.579,.783),(.355,1.147),
                 (-.04,1.205),(-.31,.808),(-.326,.414)]
        kit.extrusion('Cross-laminated ash support fin',outline,.265,ash,lambda y,z,d:(x+d,y,z),.047)
        tube('Porcelain inset tracing the swept end',[ (x,.395,.196),(x,.393,.521),
            (x,.301,.720),(x,.109,1.035)],.026,pearl)
    box('Bronze torsion rail between the pedestal fins',(0,.286,.600),(1.684,.108,.117),bronze,.037)
    angle=.20
    tilt=lambda x,y,z:(x,y*cos(angle)-z*sin(angle),1.114+y*sin(angle)+z*cos(angle))
    def field(label,width,depth,radius,z,t,mat):
        outline=kit.rounded_outline(width,depth,radius,0)
        return kit.extrusion(label,outline,t,mat,lambda x,y,d:tilt(x,y,z+d),.035)

    field('Laminated ash drafting deck',3.017,1.882,.261,0,.148,ash)
    field('Soft graphite gasket surrounding the relief map',2.806,1.622,.175,.089,.051,navy)
    field('Raked porcelain chart surround',2.706,1.529,.156,.120,.043,pearl)
    field('Embossed blue chart of the tidal inlet',2.411,1.277,.118,.146,.034,chart_blue)

    def map_point(x,z,lift=.168):
        return tilt(x*.032-.075,-z*.032-.004,lift)

    layouts=loads((SHARED/'luma-site-layouts.json').read_text())
    scene=layouts['saltglass-harbor-walk']['items']
    position=lambda asset: next(item for item in scene if item['asset']==asset)
    cove=position('luma/saltglass-inlet')
    dock=position('luma/saltglass-service-dock')
    course=loads((SHARED/'luma-saltglass.json').read_text())['skiff']['course']
    shoreline=tuple((-24.3+2.05*sin(i*.49),-16+i*1.89) for i in range(17))
    kit.mesh('Raised mineral coastline in the drafting map',
             [map_point(x,z,.173) for x,z in [*shoreline,(-33.9,14.24),(-33.9,-16)]],
             [tuple(range(len(shoreline)+2))],chart_sand)
    for index in range(4):
        tube('Embossed depth contours beneath the tide lane',
            [map_point(x+2.43*index+.52*sin(j*.73),z,.171) for j,(x,z) in enumerate(shoreline)],.0038,
            chart_blue if index==0 else chart_line)
    for axis in (-12,-6,0,6,12):
        tube('Fine latitude grid marks',[map_point(-34,axis,.165),map_point(36,axis,.165)],.0024,chart_line)
    for axis in (-28,-14,0,14,28):
        tube('Fine longitude grid marks',[map_point(axis,-17,.165),map_point(axis,17,.165)],.0024,chart_line)
    lane=[map_point(dock['x']-z,dock['z']+x,.181) for x,z in course]
    tube('Amber embossed Tideglass course on the chart',[*lane,lane[0]],.0091,amber)
    for asset,mat in (('luma/saltglass-lighthouse',pearl),('luma/aerial-survey-station',mint),('luma/saltglass-service-dock',amber)):
        marker=position(asset)
        disc('Beveled geographic brass map pin',map_point(marker['x'],marker['z'],.189),.040,.044,mat)
    cx,cz=cove['x'],cove['z']
    tube('Inner harbor sounding ring on the map',[map_point(cx+3.3*cos(tau*k/25),cz+4.6*sin(tau*k/25),.179)
         for k in range(26)],.005,pearl)
    for i in range(7):
        obj=box('Embossed page control across the lower chart edge',tilt(.453+i*.119,-.646,.145),(.072,.080,.026),
                navy if i%3==0 else mint,.012)
        obj.rotation_euler.x=angle
    letters('SALTGLASS  /  INLET CHART',-.339,-.808,1.048,.053,navy)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material=kit.material
    pearl=material('Warm porcelain composite','EEE7D9',.40,.10)
    enamel=material('Glazed Saltglass celadon','8FB6A8',.37,.15)
    stone=material('Limestone composite in warm gray','B9AD97',.74,.05)
    ash=material('Ash service joinery','A78061',.54,.03)
    bronze=material('Fine champagne bronze fittings','BBA280',.40,.56)
    navy=material('Satin deep tidal indigo','2E4F59',.46,.08)
    opal=material('Opal bench diffuser','FFEAD0',.31,.07,.50)
    aqua=material('Pale turquoise water reference','69AAB1',.35,.06)
    mint=material('Sea-green optical witness light','BCE5D2',.31,.03,.73)
    honey=material('Warm amber water reference','D49C67',.38,.06)
    amber=material('Amber route marker','FFA45E',.30,.06,.48)
    chart_blue=material('Graphite blue chart bed','3B6871',.44,.09)
    chart_line=material('Muted hydrographic blue-gray','6B939A',.47,.05)
    chart_sand=material('Pale stone coastline on the chart','C9B698',.58,.03)
    glass=material('Pale tinted optical glazing','A9CCCE',.19,.05)
    glass.diffuse_color=(*glass.diffuse_color[:3],.21)
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.21
    glass.surface_render_method='DITHERED'

    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Saltglass Field Lab',24,255
    assemblies=[model.assembly('saltglass-optical-bench',optical_bench,(-2.94,-.64,0)),
                model.assembly('saltglass-sample-archive',sample_archive,(1.272,1.477,0)),
                model.assembly('saltglass-chart-table',chart_table,(2.183,-1.54,0))]
    base.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((-.14,-.16,1.14))
    scene.camera.location=(8.2,-15.7,10.12)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=10.8
    scene.render.resolution_x,scene.render.resolution_y=1620,1130
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-field-lab.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials)
        scene.frame_set(92)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            for collection,_,_ in assemblies[1:]:
                collection.hide_render=True
            focus=Vector((-2.84,-.76,1.036))
            scene.camera.location=(-.32,-11.1,5.37)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=4.51
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
