"""Author the Pebble courtyard sweeper, induction dock, and pedestrian crossing."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import atan2, cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
spec=spec_from_file_location('luma_sweeper_modeling',SOURCE/'build-lantern-court.py')
base=module_from_spec(spec)
spec.loader.exec_module(base)
model,kit=base.model,base.kit
box,slab,disc,tube,letters=base.box,base.slab,base.disc,base.tube,base.letters
layout=loads((SOURCE.parents[1]/'src/shared/luma-sweeper-court.json').read_text())
front=(pi/2,0,0)
axle=(0,pi/2,0)


def profile(name,x,y,z,width,height,radius,depth,material,edge=.021):
    outline=[(x+u,v) for u,v in kit.rounded_outline(width,height,radius,z)]
    return kit.profile(name,outline,y,depth,material,edge)


def keys(obj, channel, values, linear=False):
    model.keys(obj,channel,values)
    if linear:
        animation=obj.animation_data
        for curve in animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves:
            for key in curve.keyframe_points:
                key.interpolation='LINEAR'


def sweep_head(side):
    x=side*.406
    y=-.467
    z=.101
    disc('Molded amber root of the sweeping whisker',(x,y,z+.034),.146,.065,apricot)
    disc('Dark silicone bristle bed',(x,y,z),.165,.050,graphite)
    for i in range(25):
        a=i*tau/25
        def point(r,h,bend=0):
            return (x+r*cos(a+bend),y+r*sin(a+bend),z+h)
        tube('Bundled flexible bristles with feathered tips',
             [point(.111,.004),point(.175,-.036,.038),point(.232,-.070,.088),point(.272,-.078,.151)],
             .012,bristles if i%4 else champagne)
    disc('Bronze spindle in the removable whisker',(x,y,z+.070),.054,.025,brass)


def wheel(side):
    x=side*.521
    y=.025
    z=layout['wheelRadius']
    for delta,r,h,mat in ((0,.171,.145,graphite),(.072,.135,.033,slate),(.092,.103,.028,champagne),
                          (.108,.068,.035,mint),(.126,.031,.014,opal)):
        disc('Turned concentric assembly of the traction wheel',(x+side*delta,y,z),r,h,mat,axle)
    for i in range(18):
        a=i*tau/18
        cleat=box('Soft chevron traction rib on the tire',(x,y+.158*cos(a),z+.158*sin(a)),(.118,.034,.025),rubber,.005)
        cleat.rotation_euler.x=a
    for i in range(5):
        a=i*tau/5
        disc('Five recessed rim fasteners',(x+side*.114,y+.079*cos(a),z+.079*sin(a)),.017,.014,brass,axle)


def pebble():
    slab('Deep green reinforced drive chassis',0,.060,.185,.987,1.221,.183,.222,graphite)
    slab('Folded celadon apron over the two electric motors',0,.058,.337,1.104,1.362,.261,.279,mint)
    slab('Rounded warm porcelain cover of the transfer bin',0,.084,.501,1.116,1.287,.254,.285,cream)
    slab('Satin upper collar around the sensor crown',0,.027,.612,.911,1.002,.099,.261,lilac)
    slab('Pale ash carry handle behind the sensor',0,.309,.691,.723,.315,.075,.103,ash)
    profile('Inset smoky translucent window to the swept leaf cassette',0,.725,.496,.671,.271,.099,.090,tinted)
    profile('Fine glazed lip around the cassette',0,.768,.413,.623,.100,.041,.024,brass,.012)
    for x in (-.236,-.118,0,.118,.236):
        box('Vertical level tick on the cassette inspection window',(x,.779,.505),(.015,.017,.108),cream,.003)
    box('Recessed rear carrying handle',(0,.753,.632),(.293,.099,.044),graphite,.011)
    for side in (-1,1):
        x=side*.505
        slab('Carved porcelain wheel guard outside the electric motor',x,.022,.351,.253,.906,.199,.117,cream)
        disc('Low-profile ventilation collar over the wheel arch',(side*.597,.03,.419),.092,.036,brass,axle)
        for i in range(4):
            box('Inset cassette cooling vent',(side*.542,.314+i*.044,.438),(.031,.023,.116),graphite,.007)
        disc('Soft amber service light at the rear',(side*.376,.689,.429),.043,.042,opal,front)
        disc('Copper side induction socket',(side*.565,.347,.286),.083,.034,brass,axle)
        disc('Ceramic contact insulator',(side*.582,.347,.286),.063,.024,graphite,axle)
    slab('Soft impact bumper wrapping the nozzle intake',0,-.466,.236,1.031,.421,.152,.186,apricot)
    profile('Recess behind the front suction inlet',0,-.676,.268,.553,.126,.058,.067,graphite)
    for x in (-.176,-.088,0,.088,.176):
        box('Champagne rib across the dust intake',(x,-.719,.271),(.037,.036,.080),brass,.006)
    profile('Small raised enameled name panel',0,-.613,.466,.536,.145,.055,.045,mint)
    letters('PEBBLE',0,-.640,.463,.087,cream)
    for side in (-1,1):
        disc('Soft amber headlamp behind the bumper',(side*.346,-.648,.385),.055,.060,opal,front)
    for x in (-.273,.273):
        disc('Small rear steering castor',(x,.533,.101),.101,.099,rubber,axle)

    def eye():
        slab('Low rounded lilac housing of the stereo sensor',0,-.089,.804,.691,.393,.237,.166,lilac)
        profile('Smoked front visor with carved porcelain surround',0,-.267,.824,.584,.169,.073,.066,cream)
        profile('Dark recess between the stereo lenses',0,-.303,.825,.512,.124,.052,.036,graphite,.011)
        for x in (-.145,.145):
            disc('Milled bronze iris in the stereo sensor',(x,-.336,.829),.056,.031,brass,front)
            disc('Deep blue-green sensor glass',(x,-.355,.831),.039,.018,glass,front)
            disc('Glint of opal next to the camera iris',(x-.012,-.367,.844),.011,.011,opal,front)
        box('Single mint status bar between the optics',(0,-.342,.819),(.072,.026,.020),mint,.007)
        disc('Opal lens above the sensor baffle',(0,-.061,.928),.050,.031,opal)
    visor=model.component('PebbleSensor',(0,-.03,.710),eye)
    keys(visor,'rotation_euler',[(1,(0,0,0)),(41,(0,0,-.36)),(84,(0,0,.37)),(138,(0,0,-.15)),(193,(0,0,0))])
    for side, suffix in [(-1,'Left'),(1,'Right')]:
        rolling=model.component('PebbleWheel'+suffix,(side*.521,.025,layout['wheelRadius']),lambda: wheel(side))
        keys(rolling,'rotation_euler',[(1,(0,0,0)),(193,(4*tau,0,0))],True)
        whisker=model.component('PebbleBrush'+suffix,(side*.406,-.467,.101),lambda: sweep_head(side))
        keys(whisker,'rotation_euler',[(1,(0,0,0)),(193,(0,0,side*9*tau))],True)


def dock():
    slab('Honed limestone island under the charging contacts',0,0,.077,1.93,1.510,.154,.249,stone)
    slab('Ash strip laid beneath the induction charging points',0,0,.187,1.810,1.438,.065,.222,ash)
    slab('Soft graphite isolation foot beneath the charger',0,.123,.273,1.323,.930,.143,.201,graphite)
    profile('Sculpted porcelain charging cabinet',0,.146,.804,1.32,1.139,.251,.816,cream,.054)
    profile('Lilac face of the induction cabinet',0,-.266,.791,1.180,.974,.196,.152,lilac,.043)
    profile('Dark recess around the robot charging contacts',0,-.348,.607,.603,.394,.103,.089,graphite,.020)
    for x in (-.143,.143):
        disc('Copper induction contact recessed into the dock',(x,-.401,.596),.076,.037,brass,front)
        disc('Sea-glass contact center',(x,-.426,.596),.047,.020,mint,front)
    profile('Glazed service nameplate',0,-.372,.977,.730,.161,.058,.035,cream)
    letters('PEBBLE SERVICE',0,-.401,.978,.072,graphite)
    for x in (-.456,.456):
        disc('Warm opal charging status lens',(x,-.363,.801),.038,.045,opal,front)
    slab('Chamfered porcelain visor over the service unit',0,-.048,1.355,1.557,1.172,.184,.272,cream)
    slab('Deep glazed charging apron drip edge',0,-.171,1.342,1.466,1.071,.071,.254,mint)
    for x in (-.512,.512):
        tube('Rounded apron guard flanking the dock socket',
             [(x,-.49,.234),(x,-.602,.343),(x,-.600,.506),(x,-.498,.563)],.047,brass)
    for i in range(6):
        box('Thin ceramic alignment bar at the charging court stop',(-.63+i*.252,-.618,.220),(.084,.105,.026),apricot,.008)


def court():
    w,d,top=layout['width'],layout['depth'],layout['surface']
    slab('Continuous limestone apron beneath the garden crossing',0,0,.088,w,d,.176,.315,stone)
    slab('Soft pale terrace surface at the walkway socket datum',0,0,top-.031,w-.045,d,.062,.263,paving)
    for j in range(-6,7):
        box('Narrow mineral movement joint in the courtyard',(j*.898,0,top+.002),(.014,d-.226,.006),mortar,.003)
    for i in range(-4,5):
        if i in (-3,3):
            continue
        box('Chamfered tile joint across the courtyard run',(0,i*.919,top+.002),(w-.241,.014,.006),mortar,.003)
    points=[Vector((x,-z,top+.012)) for x,z in layout['course']]
    for j in range(len(points)):
        a,b=points[j],points[(j+1)%len(points)]
        if abs(a.x) < .015 or abs(b.x) < .015:
            trim_a=a.lerp(b,.34 if abs(a.x)<.015 else 0)
            trim_b=b.lerp(a,.34 if abs(b.x)<.015 else 0)
        else:
            trim_a,trim_b=a,b
        edge=trim_b-trim_a
        for i in range(1,max(2,round(edge.length/.35))):
            p=trim_a.lerp(trim_b,i/max(2,round(edge.length/.35)))
            mark=box('Bronze inlaid guidance dash in the sweeping lane',p,(.148,.045,.013),brass,.009)
            mark.rotation_euler.z=atan2(edge.y,edge.x)
    for x,z in layout['crossings']:
        for y in (-.553,-.354,-.155,.155,.354,.553):
            slab('Apricot pedestrian crossing inlay',x,-z+y,top+.006,1.873,.075,.012,.026,apricot)
    for x in (-2.045,2.045):
        slab('Paired inset nickel border of the planted court beds',x,0,top+.075,2.113,2.651,.149,.208,slate)
        slab('Contoured damp soil in the two court beds',x,0,top+.142,1.950,2.449,.053,.154,soil)
        for j in range(7):
            yy=-.987+j*.326
            for side in (-1,1):
                xx=x+side*(.366+.039*sin(2.7*j))
                for k in range(4):
                    a=k*2.39996+j*.41+side*.34
                    blade=[(xx,yy,top+.145),
                           (xx+.115*cos(a)-.077*sin(a),yy+.115*sin(a)+.077*cos(a),top+.263),
                           (xx+.319*cos(a),yy+.319*sin(a),top+.348+.039*(k%3)),
                           (xx+.114*cos(a)+.075*sin(a),yy+.114*sin(a)-.075*cos(a),top+.285)]
                    kit.mesh('Folded sedge leaf in the inset garden bed',blade,[(0,1,2),(0,2,3)],fern if k%2 else leaf)
                if j%2==0:
                    tube('Upright meadow blossom stem',[(xx,yy,top+.145),(xx+.017,yy+.009,top+.365),
                         (xx+.054,yy+.043,top+.491)],.012,fern)
                    disc('Warm porcelain-white flower head',(xx+.054,yy+.043,top+.492),.074,.032,opal)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    cream=rgb('Warm porcelain composite','F1E8D9',.35,.12)
    mint=rgb('Sea-glass jade satin enamel','71A594',.32,.24)
    lilac=rgb('Glazed lilac service enamel','958EBD',.34,.24)
    graphite=rgb('Deep spruce drive gaskets','233D41',.56,.14)
    slate=rgb('Wash-resistant pale blue ceramic','A2B9B8',.43,.21)
    paving=rgb('Fine aggregate estuary limestone','D6CCB8',.72,.08)
    stone=rgb('Fine mineral aggregate','C8BEAB',.75,.10)
    ash=rgb('Ash service joinery','AF906C',.61,.10)
    rubber=rgb('Textured dark graphite traction rubber','3F4C4A',.78,.06)
    apricot=rgb('Satin apricot bumper glaze','D0946C',.42,.14)
    brass=rgb('Brushed warm champagne bronze','BE9E64',.38,.57)
    champagne=rgb('Pale satin alloy inserts','D3B782',.34,.46)
    opal=rgb('Diffused warm opal','EDF0D6',.32,.05,.55)
    glass=rgb('Polarized deep lagoon optics','2A6170',.18,.49)
    tinted=rgb('Smoked gray-green cassette glazing','709E97',.24,.26)
    tinted.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.41
    tinted.surface_render_method='DITHERED'
    bristles=rgb('Sandy nylon brush filaments','AB8254',.63,.05)
    mortar=rgb('Warm shade in the limestone joints','A5977D',.83,.05)
    soil=rgb('Damp dark meadow root bed','4E4A3C',.91,.03)
    fern=rgb('Folded soft meadow fern','638960',.69,.04)
    leaf=rgb('Pale early growing foliage','92A978',.66,.04)
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Pebble Maintenance Court',24,193
    robot=model.assembly('pebble-sweeper',pebble,(0,0,0))
    berth=model.assembly('pebble-charging-dock',dock,(0,0,0))
    paving_kit=model.assembly('sweeper-court',court,(0,0,0))
    base.surface_materials.lay_out_uvs([robot,berth,paving_kit])
    stage=bpy.data.scenes.new('Editable crossing court')
    stage.collection.children.link(paving_kit[0])
    scene.collection.children.unlink(paving_kit[0])
    robot[1].location=(-.88,-.55,0)
    berth[1].location=(1.08,.35,0)
    model.studio()
    focus=Vector((.085,-.17,.58))
    scene.camera.location=(4.2,-8.2,4.72)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=4.66
    scene.render.resolution_x,scene.render.resolution_y=1540,1050
    scene.cycles.samples=42
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'sweeper-court.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        robot[1].rotation_euler.z=.17
        base.surface_materials.dress(bpy.data.materials,packed=True)
        scene.frame_set(37)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
