"""Build the Alder canopy ascent, observation deck, and articulated leaf vane."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_alder_canopy_modeling', SOURCE / 'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, disc, slab, tube, letters = base.box, base.disc, base.slab, base.tube, base.letters
design = loads((SOURCE.parents[1] / 'src/shared/luma-walkways.json').read_text())
path = design['courses']['luma/alder-canopy-ramp']['path']
DECK = 3.0


def feet(x,y,length=.57):
    slab('Soft-edged concrete foundation shoe',x,y,.093,length,.57,.184,.106,stone)
    slab('Champagne metal mounting collar',x,y,.197,length*.72,.410,.065,.109,bronze)
    for east in (-1,1):
        for north in (-1,1):
            disc('Recessed stainless foundation fixing',(x+east*.162,y+north*.145,.239),.036,.025,graphite)


def marker(x,y,z):
    disc('Satin brass cap rail socket',(x,y,z+.069),.067,.042,bronze)
    tube('Inclined porcelain baluster',[(x,y,z+.086),(x+.021,y,z+.335),
            (x-.014,y,z+.715),(x,y,z+.942)],.033,pearl)
    box('Small opal pathfinder insert',(x,y-.029,z+.735),(.060,.034,.082),opal,.016)


def walkway_band(name, sections, lower, upper, color):
    points=[]
    for x,y,z,w in sections:
        points.extend([(x-w,y,z+lower),(x+w,y,z+lower),(x-w,y,z+upper),(x+w,y,z+upper)])
    faces=[(0,1,3,2)]
    for i in range(len(sections)-1):
        a,b=i*4,(i+1)*4
        faces.extend([(a+2,a+3,b+3,b+2),(a+1,a,b,b+1),(a+2,b+2,b,a),(a+1,b+1,b+3,a+3)])
    a=(len(sections)-1)*4
    faces.append((a+1,a,a+2,a+3))
    obj=kit.mesh(name,points,faces,color)
    for face in obj.data.polygons:
        face.use_smooth=False


def port_anchors(name):
    piece = 'Ramp' if name.endswith('-ramp') else 'Overlook'
    for p in design['ports'][name]:
        port = model.anchor(f'{piece}WalkwayPort_{p["face"]}',(p['x'],-p['z'],p.get('y', design['deckHeight'])))
        port.rotation_euler.z = p['face']*pi/2


def canopy_ramp():
    overhang=lambda i: 1.79 if i in (0,len(path)-1) else 1.36+.285*(.5+.5*cos(i*tau/(len(path)-1)))**3
    sections=[(.38*p['x'],-p['z'],p['y'],overhang(i)) for i,p in enumerate(path)]
    walkway_band('Segmented porcelain box girder under the rising path',sections,-.179,-.075,pearl)
    walkway_band('Laminated ash deck tracked to the walking course',sections,-.075,0,wood)
    narrow=[(x,y,z,w-.125) for x,y,z,w in sections]
    for sign in (-1,1):
        for height,radius,finish in ((-.061,.028,bronze),(.908,.050,wood),(.264,.025,enamel),(.578,.017,bronze)):
            line=[(x+sign*w,y,z+height) for x,y,z,w in narrow]
            tube('Bending timber cap rail' if height>.8 else 'Marine-metal infill cable',line,radius,finish)
        for i,(x,y,z,w) in enumerate(narrow):
            if i in (0,len(narrow)-1):
                continue
            marker(x+sign*w,y,z)
    for j,(a,b) in enumerate(zip(sections,sections[1:])):
        for i in (1,2):
            t=i/3
            x,y,z,w=(u+(v-u)*t for u,v in zip(a,b))
            if -7.45<y<7.45:
                # Flush bronze lines follow the transverse slope instead of building miniature steps.
                tube('Fine ash plank slip seam',[(x-w+.113,y,z+.001),(x+w-.113,y,z+.001)],.007,grip)
        if j % 3 == 1:
            x,y,z,w=(u+(v-u)*.56 for u,v in zip(a,b))
            for sign in (-1,1):
                peg=box('Milled flared guard fastener',(x+sign*(w-.206),y,z+.007),(.075,.053,.012),bronze,.006)
                peg.rotation_euler.x=.20
    for j in (2,4,6,8,10,11):
        x,y,z,w=sections[j]
        spread=w-.23
        for s in (-1,1):
            x0=x+s*(spread*.64)
            if z>.87:
                feet(x0,y)
                rib=[(x0,y,.223),(x0+.021*s,y,z*.43),(x+s*spread,y,z-.174)]
                tube('Canted porcelain Y-bent under the deck',rib,.079,pearl)
                tube('Bronze cross stay bolted to a Y-bent',[(x-s*spread*.64,y,.32),
                     (x+s*spread,y,z-.202)],.027,bronze)
                box('Flat gasket under the sloping beam',(x+s*spread,y,z-.186),(.219,.234,.071),enamel,.034)
            else:
                foot=box('Granular low approach footing',(x0,y,.112),(.402,.454,.224),stone,.044)
                foot.rotation_euler.z=(j%2)*.19
                tube('Short porcelain support below the approach',[(x0,y,.091),(x+s*spread,y,z-.174)],.056,pearl)
    # Both ends meet real deck sockets, including the high landing.
    port_anchors('luma/alder-canopy-ramp')


OUTLINE=[(-1.78,-3.4),(1.78,-3.4),(1.78,-2.84),(2.40,-2.80),(2.92,-2.41),(3.10,-1.68),
         (3.10,1.72),(2.93,2.45),(2.24,3.13),(.83,3.4),(-.83,3.4),(-2.24,3.13),
         (-2.93,2.45),(-3.10,1.72),(-3.10,-1.68),(-2.92,-2.41),(-2.40,-2.80),(-1.78,-2.84)]


def platform_surface():
    for name,lower,upper,mat in (('Cast porcelain observing platform',2.766,2.908,pearl),
                                 ('Ash wear surface over the floor plate',2.907,DECK,wood)):
        kit.extrusion(name,OUTLINE,upper-lower,mat,lambda x,y,z:(x,y,(lower+upper)/2+z),.025)
    for i in range(21):
        y=-3.28+i*.311
        ends=[]
        for (x0,y0),(x1,y1) in zip(OUTLINE,OUTLINE[1:]+OUTLINE[:1]):
            if min(y0,y1) < y < max(y0,y1):
                ends.append(x0+(x1-x0)*(y-y0)/(y1-y0))
        if len(ends) == 2:
            left,right=sorted(ends)
            tube('Fine sealed joint between observation planks',[(left+.12,y,3.001),(right-.12,y,3.001)],.007,grip)
    for x in (-1.93,1.93):
        for y in (-1.81,1.98):
            feet(x*.94,y,.78)
            tube('Sculpted structural stem below the viewing deck',
                 [(x*.94,y,.228),(x*.92,y+.07,1.06),(x*.97,y+.09,1.91),(x*1.15,y,2.756)],.143,pearl)
            for side in (-1,1):
                tube('Curving support branch under the cantilever',[(x*.97,y,1.98),
                     (x*.69,y+side*.38,2.409),(x*.44,y+side*.68,2.767)],.082,enamel)
            slab('Soft isolating foot at the observing plate',x*1.15,y,2.696,.330,.343,.135,.083,bronze)
    for y in (-1.81,1.98):
        tube('Brushed transverse tie beneath the deck',[(-2.48,y,2.669),(0,y,2.507),(2.48,y,2.669)],.082,bronze)
    # The front opening is the full-width entrance from the ramp.
    trace=[(x*.936,y*.944) for x,y in OUTLINE[1:]+OUTLINE[:1]]
    for height,thickness,mat in ((.965,.061,wood),(.305,.023,bronze),(.606,.020,bronze)):
        tube('Steam-bent perimeter handrail' if height>.9 else 'Round bronze perimeter cable',
             [(x,y,3+height) for x,y in trace],thickness,mat)
    for x,y in trace:
        marker(x,y,DECK)
    for x,y in ((-2.22,.06),(2.24,.08),(-1.,2.79),(1.7,2.56)):
        box('Small lit wayfinding key on the ash deck',(x,y,3.012),(.179,.077,.019),opal,.022)


def canopy_shelter():
    for side in (-1,1):
        x=side*2.04
        tube('One-piece curved column supporting the woodland shade',
             [(x,1.93,3.014),(x,1.94,3.588),(x*.91,1.99,4.276),(x*.77,1.97,4.975),(x*.65,1.88,5.283)],
             .094,enamel)
        disc('Recessed column foot mounted to the planked deck',(x,1.93,3.05),.132,.097,bronze)
        tube('Brushed bronze strut branching from the glazed column',
             [(x*.88,1.996,4.511),(x*.73,1.239,4.986),(x*.70,.620,5.160)],.037,bronze)
    roof=lambda x,y: 5.306+.277*(1-(abs(x)/2.48)**1.7)+.064*sin(y*.96)
    for y in (.48,1.54,2.83):
        tube('Rolled bronze rib following the shelter roof',[(2.40*(-1+j/13),y,roof(2.40*(-1+j/13),y))
             for j in range(27)],.040,bronze)
    for j in range(21):
        x=(j-10)*.223
        drift=.08*sin(j*.20)
        strut=box('Laminated ash sunlight louver',(x,1.64+drift,roof(x,1.64)+.031),(.173,2.52+.20*cos(j*.36),.056),
                  wood,.014)
        strut.rotation_euler.y=(roof(x-.02,1.64)-roof(x+.02,1.64))/.04
    for x in (-1.28,1.28):
        box('Indirect warm light suspended below the louvers',(x,1.54,roof(x,1.54)-.079),(.089,1.44,.044),opal,.028)
    left=.05
    feet_x=-.40
    for x in (-1.72,-.66,.40):
        box('Porcelain supports under the rear observation bench',(x,2.62,3.229),(.124,.345,.426),enamel,.043)
    slab('Curved ash rest seat in the lookout',(left- .71),2.60,3.498,2.519,.487,.104,.178,wood)
    for i in range(4):
        box('Fine drainage line in the rear observation seat',(-.66,2.40+i*.124,3.551),(2.219,.014,.009),grip,.004)
    slab('Raised field plaque next to the bench',feet_x+.69,1.14,4.067,1.076,.123,.244,.057,pearl)
    letters('ALDER CANOPY',feet_x+.69,1.072,4.066,.086,graphite)
    tube('Dark bronze stand for the lookout plaque',[(feet_x+.99,1.175,3.008),(feet_x+1.0,1.175,3.881),
         (feet_x+.70,1.155,4.008)],.035,bronze)


def wind_leaves():
    x,y,z=-1.36,2.24,5.721
    disc('Rounded hub on the rotating leaf vane',(x,y,z),.112,.126,bronze)
    shape=[(.20,-.044),(.328,-.095),(.558,-.125),(.754,-.080),
           (.892,.013),(.725,.138),(.523,.19),(.302,.095)]
    for i in range(3):
        angle=i*tau/3
        ray=Vector((cos(angle),sin(angle),0))
        rim=Vector((-sin(angle),cos(angle),0))
        center=Vector((x,y,z))
        tube('Brushed stem joining a leaf to the wind hub',[center+ray*.085,
             center+ray*.29+UP*.028,center+ray*.57+UP*.090],.018,bronze)
        def surface(u,v,d):
            return center+ray*u+rim*(v*.63-d*.75)+UP*(.052*u+v*.72+d*.63)
        kit.extrusion('Cupped tinted ceramic leaf on the woodland vane',shape,.037,
                      (enamel,reed,enamel)[i],surface,.012)
        tube('Fine embossed leaf vein',[surface(.223,0,.024),surface(.512,.024,.025),surface(.845,.031,.024)],
             .007,opal)


def canopy_overlook():
    platform_surface()
    canopy_shelter()
    tube('Leaf vane mast carried above the lookout roof',
         [(-1.49,2.31,3.013),(-1.48,2.31,4.31),(-1.41,2.263,5.293),(-1.36,2.24,5.69)],.040,bronze)
    disc('Wide ceramic collar at the vane bearing',(-1.36,2.24,5.653),.085,.096,pearl)
    rotor=model.component('AlderCanopyVane',(-1.36,2.24,5.721),wind_leaves)
    model.keys(rotor,'rotation_euler',[(f,(0,0,a)) for f,a in
               ((1,0),(49,pi/2),(97,pi),(145,pi*1.5),(193,tau))])
    action=rotor.animation_data.action
    curves=action.layers[0].strips[0].channelbag(rotor.animation_data.action_slot).fcurves
    for curve in curves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'
    port_anchors('luma/alder-canopy-overlook')


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=kit.material
    stone=mat('Limestone composite in warm gray','B6AC96',.78,.03)
    pearl=mat('Warm porcelain composite','F0E8D9',.38,.09)
    wood=mat('Ash service joinery','AB835E',.56,.03)
    bronze=mat('Milled champagne bronze','BDA788',.38,.54)
    enamel=mat('Satin mineral celery enamel','80A99B',.35,.17)
    reed=mat('Satin young alder leaf green','AAC0A0',.44,.08)
    graphite=mat('Dark forest grey fittings','394E50',.63,.04)
    grip=mat('Ash deck grain seams','715B48',.80,.03)
    opal=mat('Opal edge marker','F7E3B1',.37,.05,.58)
    UP=Vector((0,0,1))
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Alder Canopy',24,193
    assemblies=[model.assembly('alder-canopy-ramp',canopy_ramp,(0,0,0)),
                model.assembly('alder-canopy-overlook',canopy_overlook,(0,11.,0))]
    base.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((.0,3.184,1.99))
    scene.camera.location=(18.2,-24.9,14.5)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=26.
    scene.render.resolution_x,scene.render.resolution_y=1590,1130
    for obj in scene.objects:
        if obj.type=='LIGHT':
            obj.location*=2.3
            obj.data.energy*=4.80
            obj.data.size*=2.20
            obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-canopy.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials)
        scene.frame_set(36)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            focus=Vector((.22,10.46,3.37))
            scene.camera.location=(14.7,-1.86,8.64)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=11.38
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
