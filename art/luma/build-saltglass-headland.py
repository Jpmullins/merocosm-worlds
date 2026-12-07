"""Sculpt a coastal chalk headland and wind-carved dune banks for Saltglass."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, exp, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
import numpy as np
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_headland_modeling', SOURCE / 'build-greenbelt.py')
plants = module_from_spec(spec)
spec.loader.exec_module(plants)
model, kit = plants.model, plants.kit
MeshParts, UP = plants.MeshParts, plants.UP


def packed_image(name, channels, linear=False):
    h,w=channels.shape[:2]
    rgba=np.ones((h,w,4),dtype=np.float32)
    rgba[:,:,:3]=np.clip(channels,0,1)
    image=bpy.data.images.new(name,width=w,height=h,alpha=False)
    image.colorspace_settings.name='Non-Color' if linear else 'sRGB'
    image.pixels.foreach_set(rgba.ravel())
    image.file_format='PNG'
    image.pack()
    return image


def terrain_finishes():
    rng=np.random.default_rng(315032)
    n=384
    v,u=np.mgrid[0:n,0:n] * (tau/n)
    wave=lambda x,y,phase: np.sin(x*u+y*v+phase)
    bedding=.19*wave(1,6,1.80)+.12*wave(-1,13,1.12)+.07*wave(3,25,1.66)
    grain=np.zeros((n,n))
    for scale in (4,11,21,48):
        for j in range(8):
            k,m=rng.integers(-scale,scale+1,size=2)
            grain+=wave(k,m,rng.uniform(0,tau)) * (.043 if scale<20 else .029)
    grit=rng.standard_normal((n,n))*.17
    pocks=np.clip((.07-grain-grit)*2.6,0,1)**2
    strata=bedding+grain*.55+grit*.49-pocks*.45
    def normal_map(name, profile, amount):
        dx=(np.roll(profile,-1,1)-np.roll(profile,1,1))*amount
        dy=(np.roll(profile,-1,0)-np.roll(profile,1,0))*amount
        axes=np.dstack((-dx,-dy,np.ones_like(dx)))
        return packed_image(name,.5+.5*axes/np.linalg.norm(axes,axis=-1,keepdims=True),True)
    rock_normal=normal_map('Chalk fissures and calcite grains',strata,.54)
    dune_height=.19*wave(0,18,1.7)+.08*wave(1,29,2.4)+.075*grain
    dune_normal=normal_map('Wind-scoured sand micro-ridges',dune_height,.66)
    moss_normal=normal_map('Turf stems and exposed soil',.15*grain+.12*wave(19,17,.4),.58)

    def paint(name, color, profile, normal, amplitude=.14):
        mat=kit.material(name,color,.88)
        nodes=mat.node_tree.nodes
        shader=nodes['Principled BSDF']
        hue=np.array([int(color[k:k+2],16)/255 for k in (0,2,4)])
        colors=hue[None,None,:]*(.99+amplitude*profile[...,None])
        tex=nodes.new('ShaderNodeTexImage')
        tex.name='Packed landscape albedo'
        tex.image=packed_image(name+' color',colors)
        tex.location=(-500,135)
        mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
        bump=nodes.new('ShaderNodeTexImage')
        bump.image=normal
        bump.location=(-510,-145)
        normals=nodes.new('ShaderNodeNormalMap')
        normals.inputs['Strength'].default_value=.84
        normals.location=(-255,-115)
        mat.node_tree.links.new(bump.outputs['Color'],normals.inputs['Color'])
        mat.node_tree.links.new(normals.outputs['Normal'],shader.inputs['Normal'])
        return mat

    chalk=paint('Saltglass pearl chalk','C3BCA6',strata,rock_normal,.31)
    marl=paint('Saltglass blue-grey marl','91958A',strata,rock_normal,.29)
    flint=paint('Saltglass exposed ochre beds','AA9A80',strata,rock_normal,.26)
    loam=paint('Saltglass windburnt bank soil','AA9E79',dune_height+grain*.5,dune_normal,.24)
    saltgrass=paint('Saltglass salt-meadow carpet','82937A',grain*.61+bedding*.28,moss_normal,.24)
    sand=paint('Saltglass fine dune sand','C1AB83',dune_height+grain*.55,dune_normal,.26)
    return [chalk,marl,flint,loam,saltgrass,sand]


def dress_mesh(mesh, spread=2.25):
    uvs=mesh.data.uv_layers.new(name='Packed geology UVs')
    for face in mesh.data.polygons:
        axis=max(range(3),key=lambda index:abs(face.normal[index]))
        u,v=((1,2),(0,2),(0,1))[axis]
        for corner in face.loop_indices:
            p=mesh.data.vertices[mesh.data.loops[corner].vertex_index].co
            uvs.data[corner].uv=(p[u]/spread,p[v]/spread)


# The front rising rows follow bedding across the whole face. The last rows are the back slope.
CONTOURS=(
  (-9.7,0),(-8.60,.055),(-7.55,.144),(-7.39,.204),(-7.22,.255),(-7.38,.28),
  (-7.01,.355),(-6.27,.386),(-6.25,.408),(-6.15,.475),(-6.41,.510),(-6.00,.554),
  (-5.90,.609),(-5.96,.641),(-5.83,.721),(-5.72,.749),(-5.92,.778),
  (-5.60,.836),(-5.44,.873),(-5.27,.915),(-4.31,.957),(-2.36,1.00),
  (-.75,.946),(1.20,.865),(3.10,.694),(5.05,.456),(7.3,.267),(8.6,.069),(9.6,0),
)


def headland_point(x, row, blend=0):
    y0,h0=CONTOURS[row]
    y1,h1=CONTOURS[min(row+1,len(CONTOURS)-1)]
    y=y0+(y1-y0)*blend
    rise=h0+(h1-h0)*blend
    t=x/16.8
    ends=max(0,1-abs(t)**4.1)**.79
    west=3.3*exp(-((x+7.05)/5.7)**4)
    east=2.55*exp(-((x-7.50)/4.2)**4)
    notch=2.25*exp(-((x-1.08)/2.2)**2)
    height=(7.4+west+east-notch+.31*sin(x*.58))*ends
    front=max(0,1-(y+9.7)/15)
    joint=x+.92*rise+.09*sin(rise*8+x)
    gullies=sum(d*exp(-((joint-c)/w)**2) for c,w,d in ((-12.5,.36,.82),(-7.4,.65,1.13),(-3.68,.41,.94),
                (.34,.61,.97),(5.8,.48,1.13),(9.3,.72,.95),(12.6,.37,.78)))
    fractures=(.70*sin(x*.34+.68)+.26*sin(x*1.52+.615*y)+.16*sin(x*3.31)+gullies) * front
    shelf=.38*sin(x*.41+.43)+.13*sin(x*1.12+1.2)
    y=y+fractures*(.41+.59*sin(pi*rise*.91))+.48*rise*ends*sin(x*.31)
    z=max(.015,rise*(height+shelf)+ends*rise*(.16*sin(y*.61+x*.89)))
    return (x*(1-.074*(abs(y0)/9.7)**2),y,z)


def chalk_face(detail):
    mesh=MeshParts(finishes)
    count=96 if detail else 24
    layers=len(CONTOURS)-1
    count_y=2 if detail else 1
    rows=[(row,split/count_y) for row in range(layers) for split in range(count_y)]
    rows.append((layers,0))
    points=[headland_point(16.8*(-1+2*i/count),row,t) for row,t in rows for i in range(count+1)]
    faces, pigments=[],[]
    for j,(row,t) in enumerate(rows[:-1]):
        for i in range(count):
            x=16.8*(-1+2*(i+.5)/count)
            k=j*(count+1)+i
            faces.append((k,k+1,k+count+2,k+count+1))
            if row in (4,8,15,17) and sin(x*.72 + row*1.61) > -.63:
                mat=1
            elif row in (1,6,11,14) and cos(x*.70 - row*1.61)>.03:
                mat=2
            elif row < 2 or row > 25:
                mat=3 if sin(x*.88+row) > -.1 else 5
            elif row >= 20 or row in (7,16,19) and sin(x*.49+row*1.65)>.53:
                mat=4
            else:
                mat=0
            pigments.append(mat)
    mesh.add(points,faces,pigments)
    out=mesh.finish('Folded chalk beds with narrow flint seams and turf ledges')
    if detail:
        for face in out.data.polygons:
            if face.normal.z < .38 and face.index % count in range(0,count,4):
                face.use_smooth=False
    dress_mesh(out,2.45)


def grit_at(mesh, rng, center, width, depth, height):
    n=8
    phases=[i*tau/n + rng.uniform(-.13,.13) for i in range(n)]
    radii=[rng.uniform(.74,1.12) for _ in phases]
    vertices=[]
    twist=rng.uniform(-.85,.85)
    for row,(z,spread) in enumerate(((0,.88),(.18,1),(.41,.91),(.49,.84),(.78,.73),(1,.48))):
        for angle,radius in zip(phases,radii):
            vertices.append((center[0]+width*cos(angle)*radius*spread+z*twist,
                             center[1]+depth*sin(angle)*radius*spread+z*.23,
                             center[2]+height*(z+.1*z*sin(angle*2+twist))))
    faces,colors=[],[]
    for row in range(5):
        for side in range(n):
            i,j=row*n+side,row*n+(side+1)%n
            faces.append((i,j,j+n,i+n))
            colors.append(1 if row==2 else 2 if (side+row)%5==0 else 0)
    faces.append(tuple(range(n*5,n*6)))
    mesh.add(vertices,faces,colors+[0])


def blade_patch(mesh, weights, origin, seed, blades, height, width, lean=1.0):
    rng=Random(seed)
    for i in range(blades):
        direction=(i*2.39996+.11*seed) % tau
        radial=rng.uniform(.04,.94)**.5
        base=Vector(origin)+Vector((width*radial*cos(direction),.54*width*radial*sin(direction),0))
        reach=rng.uniform(.17,.54)*lean*height
        blade_height=height*rng.uniform(.53,1.22)
        bend=Vector((.86*reach,.46*reach,0))
        lateral=Vector((cos(direction),sin(direction),0))*rng.uniform(.021,.046)*height
        points=[]
        for t,w in ((0,.52),(.34,1),(.70,.51),(1,.025)):
            mid=base+UP*blade_height*(1.19*t-.19*t*t)+bend*t*t
            points.extend((mid-w*lateral,mid+UP*.011*w,mid+w*lateral))
            weights.extend([t,t,t])
        faces=[(3*j+k,3*(j+1)+k,3*(j+1)+k+1,3*j+k+1) for j in range(3) for k in range(2)]
        fade=rng.randrange(len(leaf_pigments))
        mesh.add(points,faces,fade)


def finish_marram(mesh, weights, name):
    obj=mesh.finish(name)
    attribute=obj.data.attributes.new('_LUMA_WIND','FLOAT','POINT')
    attribute.data.foreach_set('value',weights)


def crown_pines(detail):
    rng=Random(18532)
    trunk, crowns=MeshParts(bark),MeshParts(needle_pigments)
    for index,(x,row,height,lean) in enumerate(((-10.4,21,3.79,1.41),(-7.45,22,4.31,1.16),
              (-4.94,23,2.63,.89),(6.34,22,3.24,1.08),(9.18,22,3.47,1.35),(10.60,24,2.27,.82))):
        base=Vector(headland_point(x,row,.34))-UP*.07
        def leader(t):
            return base+Vector((lean*t*t,.32*t*t,height*t))
        sections=(0,.26,.48,.68,.84,1)
        plants.tube(trunk,[leader(t) for t in sections],[height*r for r in (.039,.026,.019,.014,.008,.0029)],
                    8 if detail else 5,index%2)
        for limb in range(8 if detail else 4):
            t=.40+limb*(.078 if detail else .155)
            angle=limb*2.39996+index*1.23
            spread=height*(.37-.20*t)*rng.uniform(.87,1.18)
            ray=Vector((cos(angle),sin(angle),0))
            ray.x+=.49
            root=leader(t)
            tips=root+ray*spread+UP*(height*.105)
            plants.tube(trunk,[root,root.lerp(tips,.74)+UP*.14,tips],
                        [height*.018,height*.007,.008],6 if detail else 4,limb%2)
            for fan in range(3 if detail else 1):
                center=tips+Vector((spread*.24*fan, spread*.35*(fan-1), .05*fan))
                plants.canopy(crowns,center,(.79*spread,.62*spread,height*.065),
                              limb*.623+fan,limb%3,9 if detail else 6)
                for j in range(7 if detail else 0):
                    angle=j*2.39996
                    start=center+Vector((spread*.58*cos(angle),spread*.49*sin(angle),height*.025))
                    plants.leaf(crowns,start,Vector((.35*cos(angle),.35*sin(angle),.14)),
                                .027,(j+limb)%3,.027)
        plants.canopy(crowns,leader(1)+Vector((.27,0,.22)),(.75,.63,.28),index,1,9 if detail else 6)
    trunk.finish('Wind-bent pines with forked leaders and hand-shaped limbs')
    crowns.finish('Salt-pruned evergreen crowns and needle fans')


def headland(detail=True):
    chalk_face(detail)
    crown_pines(detail)
    talus=MeshParts(finishes)
    rng=Random(543807)
    for i in range(46 if detail else 12):
        x=rng.uniform(-15.7,15.7)
        row=rng.choice((0,1,2,7))
        at=Vector(headland_point(x,row,rng.uniform(.05,.68)))
        at.y-=rng.uniform(.08,.55)
        at.z=max(.012,at.z-.22)
        grit=rng.uniform(.15,1.17) if detail else rng.uniform(.61,1.32)
        grit_at(talus,rng,at,grit,grit*.63,grit*rng.uniform(.57,1.08))
    for i,(x,row,width,size) in enumerate(((-12.9,3,1.10,2.03),(-8.40,8,1.27,2.61),(-5.7,2,1.27,2.94),
            (-.12,5,1.23,2.14),(3.19,8,1.08,2.27),(8.76,3,1.33,2.86),(12.19,2,1.12,2.22))):
        p=Vector(headland_point(x,row,.44))
        p.y+=.24+.10*sin(i)
        p.z-=.39
        grit_at(talus,rng,p,width,.92,size)
    rock=talus.finish('Broken flint and chalk talus under the cliff',False)
    dress_mesh(rock,1.74)
    plants_mesh,weights=MeshParts(leaf_pigments),[]
    for i in range(83 if detail else 20):
        x=rng.uniform(-15.2,15.2)
        row=rng.choice((1,7,16,19,21,22,24,25))
        root=headland_point(x,row,rng.uniform(.21,.63))
        blade_patch(plants_mesh,weights,root,40+i,14 if detail else 6,rng.uniform(.26,.80),
                    rng.uniform(.15,.48))
    if detail:
        for cluster,(x,row) in enumerate(((-11.2,22),(-9.5,24),(-7.2,20),(-4.8,23),(-3.5,24),
                                         (1.8,19),(5.1,20),(7.3,24),(8.5,22),(12.0,22))):
            for tuft in range(4):
                root=headland_point(x+rng.uniform(-.65,.65),row,rng.uniform(.04,.83))
                blade_patch(plants_mesh,weights,root,835+cluster*4+tuft,12,rng.uniform(.27,.64),
                            rng.uniform(.22,.42))
    finish_marram(plants_mesh,weights,'Tufted salt meadow grasses across the rock shelves')


def dune_point(x,y):
    ends=max(0,1-(abs(x)/6.2)**3.0)*max(0,1-(abs(y)/3.65)**2.55)
    crest=1.01*exp(-((y+.39-.53*sin(x*.41))/1.03)**2)*(.70+.29*cos(x*.60))
    ripple=.056*sin(y*7.22+.34*x+.66*sin(x*.78)) * (.51+.49*sin(x*.56+y*.67))
    height=ends*(.53+.17*sin(x*.43+y*.33)+crest+ripple)
    return (x*(1-.14*(abs(y)/3.65)**2),y*(1-.12*(abs(x)/6.2)**2),max(.014,height))


def dune(detail=True):
    sand=MeshParts(finishes)
    columns,rows=(52,38) if detail else (18,12)
    points=[dune_point(-6.2+12.4*i/columns,-3.65+7.30*j/rows) for j in range(rows+1) for i in range(columns+1)]
    faces,colors=[],[]
    for j in range(rows):
        for i in range(columns):
            k=j*(columns+1)+i
            x,y,z=points[k]
            faces.append((k,k+1,k+columns+2,k+columns+1))
            colors.append(4 if z>.46 and sin(x*.87+y*.93)+cos(x*.62-y*1.07)>.32 else 3 if z>.26 and sin(x*.68-2*y)>.4 else 5)
    sand.add(points,faces,colors)
    beach=sand.finish('Curved dune with ripple-face asymmetry and windward sand')
    dress_mesh(beach,2.35)
    grass, weights=MeshParts(leaf_pigments),[]
    rng=Random(481709)
    for patch in range(71 if detail else 18):
        x,y=rng.uniform(-5.80,5.80),rng.uniform(-2.72,2.72)
        height=rng.uniform(.22,.72) * (.65+.40*max(0,cos(x*.85+y*.64)))
        blade_patch(grass,weights,dune_point(x,y),657+patch,15 if detail else 5,height,rng.uniform(.13,.39),1.52)
    finish_marram(grass,weights,'Fine salt-tolerant marram bending out of the dune')


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    finishes=terrain_finishes()
    material=kit.material
    bark=[material('Saltglass weathered pine bark','7B7565',.89),material('Saltglass bark resin','9A8B72',.88)]
    needle_pigments=[material('LUMA greenbelt crown windward pine '+str(i),hue,.86)
                     for i,hue in enumerate(('3B6054','4D745F','628674'))]
    leaf_pigments=[material('LUMA shore grass blade '+str(i),hue,.88)
                   for i,hue in enumerate(('83916D','9C9B74','B7AA7E','6E856D'))]
    scene=bpy.context.scene
    scene.name='LUMA Saltglass Headland'
    assemblies=[model.assembly('saltglass-chalk-headland',headland,(0,0,0)),
                model.assembly('saltglass-marram-dune',dune,(7.8,-12.8,0)),
                model.assembly('saltglass-chalk-headland-overview',lambda:headland(False),(0,0,0)),
                model.assembly('saltglass-marram-dune-overview',lambda:dune(False),(7.8,-12.8,0))]
    for collection,_,_ in assemblies[2:]:
        collection.hide_render=True
        collection.hide_viewport=True
    model.studio()
    focus=Vector((.0,-1.85,4.5))
    scene.camera.location=(28,-43,24.1)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=43.5
    scene.render.resolution_x,scene.render.resolution_y=1600,1100
    for obj in scene.objects:
        if obj.type=='LIGHT':
            obj.location*=3.5
            obj.data.energy*=11.2
            obj.data.size*=3.5
            obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-headland.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            focus=Vector((-4.6,-5.2,5.9))
            scene.camera.location=(9.5,-32.8,13.3)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=24.2
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
