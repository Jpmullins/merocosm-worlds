"""Model the Alder heron, its grounded fishing cycle, and a planted silt shelf."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE=Path(__file__).resolve().parent
ROOT=SOURCE.parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec=spec_from_file_location('luma_alder_heron_modeling',SOURCE/'build-campus-tram.py')
model=module_from_spec(spec)
spec.loader.exec_module(model)
kit=model.kit
disc,slab=model.disc,model.slab
tube,bead=model.equipment.tube,model.equipment.bead
design=loads((ROOT/'src/shared/luma-alder-heron.json').read_text())

COILED=((0,-.185,.759),(0,-.295,.881),(0,-.163,1.079),(0,-.277,1.178))
WATCH=((0,-.185,.759),(0,-.365,.887),(0,-.436,.946),(0,-.491,1.002))
STRIKE=((0,-.185,.759),(0,-.411,.680),(0,-.583,.374),(0,-.729,.176))
SWALLOW=((0,-.185,.759),(0,-.324,.910),(0,-.255,1.172),(0,-.234,1.264))

LEFT_STEPS=((.49,1.17,-.231),(1.92,2.58,-.501),(6.81,7.43,-.292),(8.23,8.99,-.072))
RIGHT_STEPS=((1.18,1.89,-.362),(2.61,3.25,-.577),(7.44,8.17,-.341),(9.00,9.75,.073))


def ease(v):
    v=max(0,min(1,v))
    return v*v*(3-2*v)


def pose_values(table,t):
    for (a,start),(b,end) in zip(table,table[1:]):
        if t<=b:
            w=ease((t-a)/(b-a))
            return tuple(x+(y-x)*w for x,y in zip(start,end))
    return table[-1][1]


def feather(name,start,tip,width,color,edge=None):
    a,b=Vector(start),Vector(tip)
    tangent=(b-a).normalized()
    across=Vector((0,0,1)).cross(tangent).normalized()
    if across.length<.1:
        across=Vector((1,0,0))
    vertices=[]
    for i in range(8):
        t=i/7
        center=a.lerp(b,t)
        center.z+=.029*sin(pi*t)
        breadth=width*max(.045,sin(pi*t))**.72
        for u in (-1,-.53,0,.53,1):
            vertices.append(center+across*breadth*u+Vector((0,0,.017*abs(u)*sin(pi*t))))
    faces=[(j*5+i,(j+1)*5+i,(j+1)*5+i+1,j*5+i+1) for j in range(7) for i in range(4)]
    obj=kit.mesh(name,vertices,faces,color)
    if edge:
        obj.data.materials.append(edge)
    for face in obj.data.polygons:
        face.use_smooth=True
        if edge and (face.index%4 in (0,3) or face.index//4==6):
            face.material_index=1
    obj.modifiers.new('Paper-thin feather leaflet','SOLIDIFY').thickness=.004


def breast():
    # Coverts are layered over long swept primaries rather than etched onto an oval.
    bead('Tapered slate-blue chest',(0,-.080,.772),(.178,.289,.166),slate,(-.22,0,0))
    bead('Soft silver breast below the folded wing',(0,-.149,.710),(.139,.215,.103),pale,(-.31,0,0))
    bead('Tail coverts under the folded flight feathers',(0,.186,.742),(.132,.196,.087),deep)
    for side in (-1,1):
        for j in range(11):
            start=(side*(.128+.014*sin(j*.9)),-.136+j*.017,.872-j*.008)
            end=(side*(.097+.012*j),.327+j*.011,.701-j*.008)
            feather('Layered dark primary feather',start,end,.032,deep,slate if j%3 else blue)
        for row in range(3):
            for j in range(9):
                x=side*(.107+.022*row+.009*sin(j*.7))
                y=-.264+.045*j+.045*row
                z=.828+.034*(2-row)-.014*abs(4-j)
                feather('Silver coated wing covert',(x,y,z),(x+side*.016,y+.152,z-.057),.034,blue if (j+row)%3 else slate,pale)
        for j in range(7):
            feather('Cream dropped throat plume',(side*(.025+j*.014),-.232,.861-j*.005),
                    (side*(.016+j*.019),-.312,.594+j*.010),.021,pale,cream)
    for i in range(7):
        off=(i-3)*.025
        feather('Slate tail fan feather',(off*.66,.168,.750),(off*1.7,.442,.692+.020*sin(i)),.030,deep,slate)


def neck_points(control):
    a,b,c,d=map(Vector,control)
    rows=27
    vertices=[]
    for row in range(rows):
        t=row/(rows-1)
        v=1-t
        base=a*v**3+b*3*v*v*t+c*3*v*t*t+d*t**3
        along=(3*v*v*(b-a)+6*v*t*(c-b)+3*t*t*(d-c)).normalized()
        across=Vector((1,0,0))
        normal=along.cross(across).normalized()
        radius=.121*(1-t)**2+.033+.011*sin(pi*t)
        for i in range(24):
            angle=tau*i/24
            vertices.append(base+across*(cos(angle)*radius)+normal*(sin(angle)*radius*.92))
    return vertices


def neck():
    rows,sides=27,24
    faces=[(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j)
           for i in range(rows-1) for j in range(sides)]
    obj=kit.mesh('Continuous deforming throat with contrasting feathers',neck_points(COILED),faces,pale)
    for pigment in (cream,deep,slate):
        obj.data.materials.append(pigment)
    uv=obj.data.uv_layers.new(name='Direction of throat plumage')
    for face in obj.data.polygons:
        rib=face.index%sides
        face.use_smooth=True
        row=face.index//sides
        face.material_index=2 if row<18 and rib in (3+row%2,7) and row%4 else 1 if 3<=rib<=7 else 3 if 17<=rib<=19 else 0
        for loop in face.loop_indices:
            row,col=divmod(obj.data.loops[loop].vertex_index,sides)
            uv.data[loop].uv=(col/sides,row/(rows-1))
    obj.shape_key_add(name='Coiled')
    keys=[]
    for name,control in (('Attend',WATCH),('Strike',STRIKE),('Swallow',SWALLOW)):
        key=obj.shape_key_add(name=name)
        for vertex,xyz in zip(key.data,neck_points(control)):
            vertex.co=xyz
        keys.append(key)
    return keys


def head():
    bead('Blue gray crown and cheeks',(0,-.039,.019),(.075,.131,.072),pale,(-.055,0,0))
    bead('White ear-coverts and jaw skin',(0,-.073,-.008),(.067,.091,.047),cream)
    for side in (-1,1):
        feather('Black eyebrow stripe over the yellow iris',(side*.062,-.142,.044),
                (side*.048,.056,.077),.020,deep)
        bead('Amber-yellow translucent iris',(side*.067,-.092,.034),(.013,.019,.018),gold)
        bead('Deep glossy pupil',(side*.075,-.096,.035),(.009,.009,.011),pupil)
        bead('Small reflected flash on the iris',(side*.081,-.102,.040),(.0028,.0037,.0038),cream)
        for j in range(3):
            feather('Swept back narrow breeding crest plume',(side*.026,-.006,.072+j*.008),
                    (side*(.024+j*.010),.194+j*.039,.058-.043*j),.009-j*.0017,deep,slate)
    # Broad at the nares, then a progressively narrower spear tip.
    rings=[(-.119,.050,.035),(-.164,.039,.029),(-.223,.031,.025),(-.300,.021,.020),
           (-.373,.011,.014),(-.434,.002,.003)]
    verts=[]
    for y,w,h in rings:
        verts.extend((w*cos(tau*i/8),y,.005+h*sin(tau*i/8)) for i in range(8))
    beak=kit.mesh('Long golden fishing bill with sharp upper ridge',verts,
        [(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(len(rings)-1) for i in range(8)],
        bill)
    for face in beak.data.polygons:
        face.use_smooth=True
    for side in (-1,1):
        tube('Dark mandible division along the bill',
             [(side*w*.89,y,-.005) for y,w,_ in rings],.003,stem)
        bead('Bronze culmen nostril',(side*.037,-.177,.021),(.003,.014,.005),stem)
    model.anchor('HeronBeakTip',(0,-.432,.003))


def little_fish():
    bead('Small silver fish held across the bill',(0,-.372,.002),(.060,.022,.025),silver)
    verts=[(.041,-.373,.008),(.096,-.379,.030),(.078,-.373,.001),(.098,-.372,-.025)]
    fin=kit.mesh('Translucent minnow tail fin',verts,[(0,1,2,3)],blue)
    fin.modifiers.new('Thin tail cartilage','SOLIDIFY').thickness=.003
    bead('Minnow eye',(-.037,-.392,.009),(.005,.004,.004),pupil)


def segment(size):
    radii=[(0,size*.90),(.07,size),(.28,size*.77),(.55,size*.60),(.89,size*.55),(.984,size*.64),(1,size*.57)]
    vertices=[(r*cos(tau*i/12),r*sin(tau*i/12),z) for z,r in radii for i in range(12)]
    obj=kit.mesh('Tapered scaled lower limb',vertices,
       [(j*12+i,j*12+(i+1)%12,(j+1)*12+(i+1)%12,(j+1)*12+i)
        for j in range(len(radii)-1) for i in range(12)],stem)
    for face in obj.data.polygons:
        face.use_smooth=True


def toes(side):
    bead('Slim dark toe root',(0,0,.029),(.019,.027,.024),stem)
    for i in range(3):
        x=(i-1)*.037+.010*side
        y=-.092+.014*abs(i-1)
        tube('Three long spread creekbed toes',[(0,0,.041),(x*.31,-.037,.026),(x*.69,y*.71,.015),(x,y,.008)],.006,stem)
        tube('Short curved toe hook',[(x,y+.004,.010),(x*1.061,y-.014,.008),(x*1.09,y-.021,.003)],.0042,pupil)
    tube('Rear balance toe',[(0,.009,.034),(-side*.015,.039,.021),(-side*.022,.058,.007)],.005,stem)


def foot(t, initial, steps):
    previous=initial
    for start,end,target in steps:
        if t<start:
            return previous,0
        if t<end:
            s=(t-start)/(end-start)
            return previous+(target-previous)*ease(s),.075*sin(pi*s)**1.17
        previous=target
    return previous,0


def follow_bone(node,a,b,frame):
    delta=b-a
    node.location=a
    node.rotation_mode='QUATERNION'
    node.rotation_quaternion=Vector((0,0,1)).rotation_difference(delta.normalized())
    node.scale=(1,1,delta.length)
    for key in ('location','rotation_quaternion','scale'):
        node.keyframe_insert(data_path=key,frame=frame)


def heron():
    body=model.component('HeronBreast',(0,0,0),breast)
    before=set(bpy.context.collection.objects)
    keys=neck()
    model.attach(body,[obj for obj in bpy.context.collection.objects if obj not in before])
    face=model.component('HeronHead',(0,0,0),head)
    model.attach(body,[face])
    catch=model.component('HeronCatch',(0,0,0),little_fish)
    model.attach(face,[catch])
    limbs=[]
    for side,name in ((-1,'Left'),(1,'Right')):
        limbs.append((side,model.component('Heron'+name+'Thigh',(0,0,0),lambda:segment(.035)),
                      model.component('Heron'+name+'Shin',(0,0,0),lambda:segment(.019)),
                      model.component('Heron'+name+'Foot',(0,0,0),lambda:toes(side))))
    poses=((0,(0,0,0,0)),(1.5,(.17,0,0,.08)),(3.28,(.54,0,0,.20)),
           (4.34,(.92,0,0,.28)),(4.67,(.84,0,0,.24)),(4.92,(0,1,0,.51)),
           (5.03,(.03,.97,0,.47)),(5.42,(.81,.19,0,.15)),(5.91,(0,0,1,-.35)),
           (6.44,(0,0,.96,-.31)),(6.86,(0,0,0,0)),(10,(0,0,0,0)))
    for frame in range(1,242):
        time=(frame-1)/24
        f0,h0=foot(time,-.072,LEFT_STEPS)
        f1,h1=foot(time,.073,RIGHT_STEPS)
        weights=pose_values(poses,time)
        y=(f0+f1)/2-.0005
        crouch=-.055*weights[1]+.010*sin(time*tau/.72)*(h0+h1)/.092
        body.location=(0,y,crouch)
        body.keyframe_insert(data_path='location',frame=frame)
        for key,w in zip(keys,weights[:3]):
            key.value=w
            key.keyframe_insert(data_path='value',frame=frame)
        face.location=Vector(COILED[-1])+sum(((Vector(p[-1])-Vector(COILED[-1]))*w
                       for p,w in zip((WATCH,STRIKE,SWALLOW),weights[:3])),Vector())
        face.rotation_euler.x=weights[3]
        face.keyframe_insert(data_path='location',frame=frame)
        face.keyframe_insert(data_path='rotation_euler',frame=frame)
        caught=mix_catch(time)
        catch.scale=(caught,)*3
        catch.keyframe_insert(data_path='scale',frame=frame)
        for (side,thigh,shin,paw),fy,fh in zip(limbs,(f0,f1),(h0,h1)):
            hip=Vector((side*.093,y+.072,.702+crouch))
            middle=Vector((side*.118,fy+.157+(fy-y)*.12,.302+fh*.69+crouch*.24))
            end=Vector((side*.105,fy,fh+.026))
            follow_bone(thigh,hip,middle,frame)
            follow_bone(shin,middle,end,frame)
            paw.location=(side*.105,fy,fh)
            paw.keyframe_insert(data_path='location',frame=frame)
    bpy.context.scene.frame_set(1)


def mix_catch(t):
    if t<5.04 or t>6.17:
        return .0001
    return max(.0001,ease((t-5.04)/.11)*ease((6.17-t)/.27))


def silt_shelf():
    # The bird stands on a real flattened shelf just at the waterline.
    levels=[(.90,.034),(1,.148),(.97,.268),(.90,.367),(.817,.485),(.70,design['shelfHeight']),(.44,design['shelfHeight'])]
    vertices=[]
    for scale,z in levels:
        for i in range(36):
            angle=i*tau/36
            r=1+.10*sin(angle*3+.27)+.058*cos(5*angle)
            vertices.append((1.293*scale*r*cos(angle),1.63*scale*r*sin(angle),z))
    faces=[tuple(reversed(range(36)))]
    for row in range(len(levels)-1):
        faces.extend((row*36+i,row*36+(i+1)%36,(row+1)*36+(i+1)%36,(row+1)*36+i)
                     for i in range(36))
    faces.append(tuple(range(len(vertices)-36,len(vertices))))
    rock=kit.mesh('Eroded slate shelf with irregular silt ledges',vertices,faces,stone)
    rock.data.materials.append(silt)
    rock.data.materials.append(moss)
    for p in rock.data.polygons:
        p.use_smooth=len(p.vertices)==4
        if p.index>=4*36:
            p.material_index=1
        elif p.index%13 in (0,1):
            p.material_index=2
    for i in range(31):
        a=i*2.39996
        scale=.80+.12*sin(i*4)
        x,y=(.96*scale*cos(a),1.29*scale*sin(a))
        pebble=bead('Rounded water-worn slate pebble',(x,y,.433+.052*sin(i*3.73)),
                   (.051+.061*sin(i*4.81)**2,.064+.049*cos(i*2.91)**2,.031+.043*sin(i)**2),stone if i%3 else moss)
        pebble.rotation_euler.z=a
    for i,(x,y) in enumerate(((-.95,.82),(-.902,-.710),(.862,.902),(.996,-.64),(.02,1.334),(-.55,-1.17))):
        for j in range(9):
            a=j*2.399+i*.70
            rad=.11+.073*sin(j*3.2)**2
            length=.26+.29*sin(j*7+i)**2
            verts=[]
            for k in range(7):
                t=k/6
                for u in (-1,0,1):
                    w=u*.022*max(.013,sin(pi*t))**.68
                    reach=rad*t**1.6
                    verts.append((x+cos(a)*reach-sin(a)*w,y+sin(a)*reach+cos(a)*w,.497+t*length-.08*t**4+.57*abs(w)))
            leaf=kit.mesh('Bending soft river rush',verts,[(j*3+k,j*3+k+1,(j+1)*3+k+1,(j+1)*3+k)
                       for j in range(6) for k in range(2)],reeds[j%len(reeds)])
            for face in leaf.data.polygons:
                face.use_smooth=True
            leaf.modifiers.new('Fine leaf edge','SOLIDIFY').thickness=.005
        for j in range(3):
            a=j*2.09+i
            tip=(x+.151*cos(a),y+.132*sin(a),.972+.116*sin(i+j))
            tube('Thin jointed sedge seed stem',[(x,y,.52),((x+tip[0])/2,(y+tip[1])/2,.77),tip],.007,reeds[0])
            seed=bead('Gold-green sedge seedhead',tip,(.019,.023,.043),gold)
            seed.rotation_euler.x=sin(a)*.29


def materials():
    rgb=kit.material
    global slate,blue,deep,pale,cream,stem,bill,gold,pupil,silver,stone,silt,moss,reeds
    slate=rgb('Heron layered slate-blue plumage','607888',.63)
    blue=rgb('Silver blue heron coverts','7C92A4',.63)
    deep=rgb('Deep indigo heron primaries','364859',.67)
    pale=rgb('Pearl silver throat plumage','CFD0CB',.71)
    cream=rgb('Ivory soft neck feather edges','F0E8CF',.71)
    stem=rgb('Grey olive scales and mandible lines','514E41',.57)
    bill=rgb('Warm amber keratin bill','D1A359',.39,.07)
    gold=rgb('Amber iris and sedge tips','DAB865',.42,.04)
    pupil=rgb('Wet black eye surface','171D1F',.13,.11)
    silver=rgb('Pale green minnow scale sheen','81B8AA',.31,.24)
    stone=rgb('Alder striated stream limestone','83968D',.69,.04)
    silt=rgb('Moist silt and fine gravel','82745D',.76,.03)
    moss=rgb('Rooted stream ledge moss','68816B',.83)
    reeds=[rgb('Rain garden reed '+name,color,.7) for name,color in
           [('alder olive','4F7561'),('river straw','8C9863'),('young sedge','95AD6A')]]


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='Alder Heron Shallows',24,241
    bird=model.assembly('alder-blue-heron',heron,(-1.40,0,0))
    shelf=model.assembly('alder-heron-shelf',silt_shelf,(1.03,0,0))
    surface_materials.lay_out_uvs([bird,shelf])
    model.studio()
    focus=Vector((-.12,.015,.586))
    scene.camera.location=(5.1,-8.3,4.2)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=6.95
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-heron.blend'),compress=True)
