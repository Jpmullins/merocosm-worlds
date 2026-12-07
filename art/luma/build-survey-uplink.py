"""Author a two-axis relay tracker with a ceramic reflector and a mechanical link display."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_uplink_modeling', SOURCE/'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, disc, tube, letters = base.box, base.slab, base.disc, base.tube, base.letters
height = loads((SOURCE.parents[1]/'src/shared/luma-survey-uplink.json').read_text())['pivotHeight']
front = (pi/2,0,0)
radius = 1.07


def profile(name,x,y,z,width,vertical,r,depth,material,bevel=.024):
    outline=[(x+u,v) for u,v in kit.rounded_outline(width,vertical,r,z)]
    return kit.profile(name,outline,y,depth,material,bevel)


def reflector_at(r, angle, inset=0):
    return (r*cos(angle), .14-.44*(r/radius)**2+inset, height+r*sin(angle))


def reflector():
    for panel in range(7):
        start=panel*tau/7+.020
        end=(panel+1)*tau/7-.020
        vertices=[reflector_at(.133+(radius-.133)*ring/12,start+(end-start)*i/16)
                  for ring in range(13) for i in range(17)]
        faces=[(17*row+i,17*row+i+1,17*(row+1)+i+1,17*(row+1)+i)
               for row in range(12) for i in range(16)]
        tile=kit.mesh('Pressure-formed porcelain reflector petal',vertices,faces,cream if panel%3 else fog)
        for polygon in tile.data.polygons:
            polygon.use_smooth=True
        tile.modifiers.new('Glazed ceramic thickness','SOLIDIFY').thickness=.026
        edging=tile.modifiers.new('Rolled edge of the porcelain panel','BEVEL')
        edging.width,edging.segments=.009,2
        a=(start+end)/2
        tube('Anodised contour rib on the dish back',
             [reflector_at(.18+.85*t/12,a,.048) for t in range(13)],.024,jade)
        for distance in (.82,.89,.96):
            tube('Fine inlaid index on the glazed dish',
                 [reflector_at(distance,a+d,-.003) for d in (-.053,-.028,0,.028,.053)],.006,champagne)
    for r, wall, finish in ((1.095,.043,bronze),(1.044,.021,jade)):
        tube('Rolled reflector perimeter', [reflector_at(r,i*tau/77,.016) for i in range(78)],wall,finish)
    disc('Deep celadon saddle behind the reflector',(0,.225,height),.34,.151,jade,front)
    disc('Brushed feed collar',(0,.092,height),.192,.157,bronze,front)
    disc('Dark ceramic throat in the reflector center',(0,-.003,height),.123,.054,ink,front)
    for i, angle in enumerate((pi/2,pi/2+tau/3,pi/2+2*tau/3)):
        def point(r,y,bend=0):
            return (r*cos(angle+bend),y,height+r*sin(angle+bend))
        tube('Swept stay holding the opal feed', [point(.89,-.20),point(.79,-.374,.035),
             point(.51,-.615,.064),point(.28,-.715,.052),point(.149,-.732)],.032,champagne)
        disc('Captive pin at the feed-stay toe',point(.876,-.225),.038,.038,bronze,front)
        p=point(.89,-.235)
        box('Apricot index marker at the feed mounting point',p,(.069,.018,.043),apricot,.012)
    disc('Machined body around the ceramic feed',(0,-.744,height),.158,.266,jade,front)
    disc('Champagne feed trim',(0,-.867,height),.145,.043,bronze,front)
    disc('Opal feed window',(0,-.894,height),.112,.045,opal,front)
    disc('Recessed circular feed lens',(0,-.920,height),.062,.019,glass,front)


def moving_yoke():
    slab('Dark inset atop the rotary foot',0,.274,2.177,1.53,.81,.224,.245,ink)
    slab('Rear celadon bridge clearing the reflector sweep',0,.493,2.337,2.47,.59,.262,.226,jade)
    outline=[(-.435,2.34),(.47,2.34),(.473,2.53),(.295,2.692),(.207,2.98),
             (.213,3.28),(.103,3.44),(-.112,3.47),(-.266,3.323),(-.313,3.03),(-.339,2.75)]
    for side in (-1,1):
        x=1.19*side
        kit.extrusion('Swept porcelain cast trunnion',outline,.248,cream,lambda y,z,d:(x+d,y,z),.057)
        disc('Numbered dark bearing ring',(x+side*.11,0,height),.241,.094,ink,(0,pi/2,0))
        disc('Satin champagne elevation bearing',(x+side*.164,0,height),.179,.081,bronze,(0,pi/2,0))
        disc('Sea-glass keeper in the elevation bearing',(x+side*.209,0,height),.110,.037,jade,(0,pi/2,0))
    tube('Curved armored lead to the elevation control',[(.82,.34,2.353),(1.08,.48,2.52),
         (1.33,.487,2.81),(1.41,.31,3.08),(1.38,.10,3.15)],.033,blue)


def body():
    slab('Honed mineral service plinth',0,0,.065,3.62,3.46,.13,.39,stone)
    slab('Fine dark seam below the raised deck',0,0,.154,3.44,3.29,.07,.34,ink)
    slab('Beveled pale ash maintenance deck',0,0,.221,3.36,3.22,.105,.32,ash)
    for y in (-1.32,-1.06,-.79,-.51,-.23,.05,.33,.61,.89,1.17,1.42):
        box('Routed joint in the ash platform',(0,y,.274),(3.14,.010,.010),ink,.002)
    for x in (-1.42,1.42):
        for y in (-1.32,1.32):
            disc('Flush keeper screw in the perimeter deck',(x,y,.28),.033,.016,bronze)
    slab('Ceramic base around the azimuth drive',0,.04,.373,1.89,1.43,.209,.31,cream)
    slab('Deep equipment seal below the mast',0,.032,.512,1.36,1.16,.106,.23,ink)
    outline=[(-.644,.57),(.645,.57),(.661,.77),(.538,.969),(.429,1.276),(.422,1.59),
             (.465,1.839),(.383,2.016),(-.339,2.017),(-.471,1.859),(-.445,1.572),
             (-.444,1.234),(-.550,.923),(-.637,.751)]
    kit.profile('Swept porcelain mast casting',outline,.050,.936,cream,.066)
    profile('Recessed celadon service cover',0,-.454,1.177,.642,.931,.148,.094,jade,.031)
    for z in (.895,.980,1.065):
        box('Recessed cooling grille louver',(0,-.511,z),(.393,.044,.031),ink,.008)
    for x in (-.218,.218):
        for z in (1.155,1.494):
            disc('Champagne captive cover screw',(x,-.523,z),.029,.017,bronze,front)
    disc('Fixed azimuth gimbal collar',(0,0,1.919),.588,.156,ink)
    disc('Milestone index ring in brushed bronze',(0,0,2.014),.578,.078,bronze)
    for i in range(18):
        a=tau*i/18
        mark=box('Raised index at the azimuth bearing',(.525*cos(a),.525*sin(a),2.058),(.061,.015,.010),cream,.003)
        mark.rotation_euler.z=a

    slab('Apricot tactile mounting strip',0,-1.422,.287,1.69,.146,.033,.058,apricot)
    profile('Small porcelain enclosure for the link indicator',0,-1.10,.654,1.49,.69,.158,.394,cream,.047)
    profile('Inset marine enamel status frame',0,-1.329,.663,1.318,.517,.121,.063,ink)
    letters('SURVEY UPLINK',0,-1.374,.800,.091,cream)
    for x in (-.497,.497):
        disc('Frosted window alongside the readout',(x,-1.389,.581),.044,.042,opal,front)


def status_drum():
    center=(0,-1.378,.582)
    def faces():
        box('Glazed four-face status roller',center,(.838,.112,.112),ink,.013)
        for i,(caption,finish) in enumerate((('STANDBY',blue),('ACQUIRING',bronze),('LINKED',jade),('RECOVERY',apricot))):
            def face(caption=caption,finish=finish):
                profile('Glazed enamel status band',0,center[1]-.059,center[2],.805,.103,.035,.017,finish,.008)
                letters(caption,0,center[1]-.073,center[2]+.001,.066,cream)
            badge=model.component('Status '+caption.title(),center,face)
            badge.rotation_euler.x=-i*pi/2
    drum=model.component('UplinkStatus',center,faces)
    model.keys(drum,'rotation_euler',[(i,(turn*pi/2,0,0)) for i,turn in
        ((1,0),(26,0),(51,1),(78,1),(103,2),(155,2),(181,3),(203,3),(223,4),(241,4))])


def station():
    body()
    status_drum()
    yaw=model.anchor('UplinkAzimuth',(0,0,2.113))
    before=set(bpy.context.collection.objects)
    moving_yoke()
    pitch=model.component('UplinkElevation',(0,0,height),reflector)
    model.attach(yaw,[part for part in bpy.context.collection.objects if part not in before and not part.parent])
    model.keys(yaw,'rotation_euler',[(i,(0,0,a)) for i,a in
        ((1,0),(24,0),(64,-.80),(106,.25),(152,.68),(184,-.24),(221,0),(241,0))])
    model.keys(pitch,'rotation_euler',[(i,(-a,0,0)) for i,a in
        ((1,.18),(26,.18),(64,1.04),(106,.57),(151,.72),(183,.27),(221,.18),(241,.18))])


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    stone=rgb('Warm silver limestone','CFC6B5',.73,.05)
    ash=rgb('Satin honey ash joinery','B79363',.59,.08)
    jade=rgb('Deep glazed sea-glass enamel','6B9C8E',.32,.24)
    cream=rgb('Warm porcelain composite','F1EBDD',.32,.12)
    fog=rgb('Fog glazed ceramic reflector','D5E6DE',.40,.14)
    bronze=rgb('Brushed champagne bearing bronze','B9955D',.37,.57)
    champagne=rgb('Satin pale gold tension stays','D1BA8E',.33,.66)
    ink=rgb('Midnight spruce drive housing','18383F',.51,.22)
    blue=rgb('Blue slate rubber seals','406373',.50,.12)
    apricot=rgb('Kiln-glazed apricot safety enamel','CE8056',.38,.17)
    opal=rgb('Warm diffused opal','D6EFDD',.30,.03,.46)
    glass=rgb('Polarized lagoon glass','28665E',.22,.50)
    scene=bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps='LUMA Survey Uplink',241,24
    assembly=model.assembly('survey-uplink',station,(0,0,0))
    base.surface_materials.lay_out_uvs([assembly])
    model.studio()
    focus=Vector((0,-.13,2.05))
    scene.camera.location=(6.0,-11.4,6.2)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=5.22
    scene.render.resolution_x,scene.render.resolution_y=1260,1380
    scene.cycles.samples=40
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-uplink.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials,packed=True)
        scene.frame_set(110)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
