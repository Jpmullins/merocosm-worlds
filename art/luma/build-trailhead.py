"""Build the solar ribbon sculpture and trail field desk for LUMA Trailhead."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec=spec_from_file_location('luma_trailhead_modeling',SOURCE/'build-campus-tram.py')
model=module_from_spec(spec)
spec.loader.exec_module(model)
kit=model.kit
box,disc,slab,letters=model.box,model.disc,model.slab,model.letters
tube=model.equipment.tube


def ribbon_sail(angle, part):
    vertices=[]
    for t in (0,.13,.29,.50,.72,.88,1):
        radial=.30+t*1.04
        height=.115+.512*sin(t*pi*.83)
        breadth=.013+.205*sin(t*pi)**.68
        twist=.64*t+.19*sin(pi*t)
        for side in (-1,0,1):
            x=radial+.10*sin(pi*t)*side
            y=side*breadth
            z=height+side*breadth*sin(twist)+(1-abs(side))*.045*sin(pi*t)
            vertices.append((x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle),2.247+z))
    folds=[(row*3+j,row*3+j+1,(row+1)*3+j+1,(row+1)*3+j) for row in range(6) for j in range(2)]
    panel=kit.mesh('Twisted enamel solar ribbon',vertices,folds,teal if part%3 else apricot)
    for poly in panel.data.polygons:
        poly.use_smooth=True
    shell=panel.modifiers.new('Rounded laminated photovoltaic skin','SOLIDIFY')
    shell.thickness=.018
    for side in (0,2):
        tube('Satin brass sail perimeter',[vertices[i+side] for i in range(0,21,3)],.0125,metal)
    tube('Dark solar cell seam',[vertices[i+1] for i in range(3,18,3)],.0118,ink)
    for row in (2,3,4):
        start=Vector(vertices[row*3])
        end=Vector(vertices[row*3+2])
        p=start.lerp(end,.37)+Vector((0,0,.014))
        q=start.lerp(end,.81)+Vector((0,0,.014))
        tube('Fine etched reflective grid at the leaf fold',[p,q],.0068,metal)


def heliograph():
    slab('Honed travertine stage',0,0,.091,3.12,3.02,.182,.393,stone)
    slab('Rounded timber and ceramic plinth',0,0,.274,2.76,2.69,.202,.36,wood)
    slab('Ceramic inset stage with copper trim',0,0,.397,2.44,2.38,.112,.32,white)
    for a in (pi*.12,pi*.61,pi*1.12,pi*1.61):
        x,y=cos(a)*1.06,sin(a)*1.06
        disc('Set-in cast floor rosette',(x,y,.466),.085,.032,metal)
        disc('Deep sea-glass rosette indicator',(x,y,.487),.048,.013,glass)
    slab('Enamel interpretation strip',0,-1.118,.532,.873,.266,.056,.072,ink)
    letters('HELIOGRAPH',0,-1.26,.522,.073,white)
    disc('Ceramic mast base collar',(0,0,.547),.271,.201,white)
    disc('Cast shell mid-post',(0,0,1.314),.113,1.664,teal)
    disc('Tapered satin shaft ring',(0,0,2.101),.200,.146,metal)
    for index in range(3):
        a=tau*index/3+.26
        local=[(.29,.43),(.56,.445),(.57,.58),(.40,.743),(.316,1.124),(.24,1.446),
               (.131,1.554),(.088,1.43),(.14,.972),(.194,.65)]
        kit.extrusion('Curved ceramic mast saddle',local,.145,white,
                      lambda r,z,d:(r*cos(a)-d*sin(a),r*sin(a)+d*cos(a),z),.021)
        tube('Fine bronze load return',[(r*cos(a),r*sin(a),z) for r,z in ((.49,.57),(.30,.75),(.195,1.21),(.146,1.40))],.022,metal)
    disc('Reflective gimbal ring',(0,0,2.194),.263,.096,ink)
    disc('Ivory lens band on the compass base',(0,0,2.259),.271,.054,white)
    for i in range(8):
        a=tau*i/8
        disc('Countersunk service captive screw',(.216*cos(a),.216*sin(a),2.297),.028,.027,metal)
    def sail_pack():
        disc('Floating brass disk at the crown',(0,0,2.31),.277,.119,metal)
        for index in range(7):
            angle=tau*index/7
            tube('Tapered droplet arm into the tilted solar blade',[(.125*cos(angle),.125*sin(angle),2.352),
                (.252*cos(angle),.252*sin(angle),2.357),(.445*cos(angle),.445*sin(angle),2.40)],.016,metal)
            ribbon_sail(angle,index)
        disc('Peaked color inset on the sculpture',(.0,0,2.459),.147,.128,teal)
        disc('Frosted compass jewel',(0,0,2.537),.118,.056,glass)
    drive=model.component('SolarRibbonDrive',(0,0,2.259),sail_pack)
    frames=[(frame,(0,0,tau*(frame-1)/192)) for frame in range(1,194,6)]
    model.keys(drive,'rotation_euler',frames)
    drive.animation_data.action.name='Solar ribbons'
    for curve in drive.animation_data.action.layers[0].strips[0].channelbag(drive.animation_data.action_slot).fcurves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'


def trail_desk():
    slab('Warm gray limestone field station foot',0,0,.087,4.05,2.49,.174,.276,stone)
    slab('Ash decking in the rest recess',0,.058,.182,3.82,2.23,.10,.23,wood)
    for y in (-.826,-.523,-.221,.080,.383,.688,.992):
        box('Dark routed threshold seam',(0,y,.234),(3.67,.009,.011),ink,.002)
    for side in (-1,1):
        x=side*1.624
        slab('Rounded ash weather guard post',x,.48,1.222,.198,.24,2.14,.083,wood)
        slab('Warm porcelain curb around support',x,.48,.412,.295,.34,.41,.102,white)
        slab('Removable bench seat inside field shelter',side*1.103,.54,.623,1.10,.618,.153,.143,wood)
        for dx in (-.36,.36):
            slab('Bronze isolated seat foot',side*1.103+dx,.54,.412,.119,.282,.333,.056,metal)
        box('Warm heel-kick guide under the seat',(side*1.103,.173,.543),(1,.037,.035),teal,.009)
    shell=[(-1.87,2.03),(-1.70,2.18),(-1.36,2.35),(-.88,2.475),(-.34,2.537),(.29,2.527),(.88,2.454),
           (1.34,2.324),(1.83,2.11),(1.86,1.995),(1.32,2.17),(.85,2.302),(.30,2.367),(-.35,2.37),(-.87,2.307),
           (-1.31,2.191),(-1.68,2.051)]
    kit.profile('Swept porcelain trail desk shade',shell,.34,1.61,white,.031)
    for y in (-.47,1.15):
        tube('Curved bronzed rain lip',[(-1.83,y,2.045),(-1.44,y,2.267),(-.92,y,2.432),
            (-.33,y,2.508),(.32,y,2.493),(.88,y,2.433),(1.35,y,2.30),(1.80,y,2.10)],.036,metal)
    for x in (-1.42,-.94,-.48,.05,.50,.96,1.38):
        h=2.49-.26*(x/1.57)**2
        box('Ceramic batten at the rear of the shade',(x,.685,h),(.046,.784,.037),teal,.014)
    slab('Rounded junction map housing',0,.456,1.334,1.383,.237,.865,.102,teal)
    frame=kit.rounded_outline(1.132,.652,.072,1.334)
    kit.profile('Recessed matte wayfinding insert',frame,.324,.053,ink,.016)
    letters('LUMA TRAILHEAD',0,.286,1.543,.112,white)
    letters('GROVE  /  QUAY',0,.286,1.114,.065,white)
    for p in [[(-.402,.288,1.28),(-.17,.288,1.35),(.045,.288,1.37),(.21,.288,1.303),(.401,.288,1.311)],
              [(.045,.288,1.37),(.13,.288,1.467),(.282,.288,1.45)]]:
        tube('Etched route running through the trail diagram',p,.014,glass)
    for x,z in ((-.40,1.28),(.044,1.37),(.40,1.31),(.282,1.45)):
        disc('Inlaid wayfinding endpoint',(x,.272,z),.025,.012,apricot,(pi/2,0,0))


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    stone=rgb('Fine mineral aggregate','CDC5B1',.76)
    white=rgb('Warm porcelain composite','EFE7D6',.35,.12)
    teal=rgb('Sea-glass jade satin enamel','76A496',.32,.26)
    apricot=rgb('Apricot ceramic','D89C74',.34,.15)
    ink=rgb('Dark graphite ceramic seal','304748',.59,.11)
    metal=rgb('Milled champagne bronze','BD9B70',.31,.57)
    glass=rgb('Pale paneled optic glass','B1D6CF',.22,.39,.46)
    wood=rgb('Ash service joinery','A88664',.62)
    scene=bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps='LUMA Trailhead equipment',193,24
    assemblies=[model.assembly('trail-heliograph',heliograph,(-2.02,0,0)),
                model.assembly('trail-field-desk',trail_desk,(2.29,.82,0))]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    scene.camera.location=(7.9,-16,8.1)
    focus=Vector((.1,.22,1.29))
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=9.8
    scene.render.resolution_x,scene.render.resolution_y=1500,950
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'trailhead.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        surface_materials.dress(bpy.data.materials)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
