"""Sculpt a skinned meadow hare, its grazing and bounding cycle, and a planted refuge."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_hare_modeling', SOURCE/'build-meadow-kit.py')
meadow = module_from_spec(spec)
spec.loader.exec_module(meadow)
model,kit = meadow.model,meadow.kit
MeshParts, UP, tube, leaf, grass_tuft = meadow.MeshParts,meadow.UP,meadow.tube,meadow.leaf,meadow.grass_tuft

TORSO = (
    (-.477,.033,.398,.034),(-.438,.069,.415,.053),(-.387,.104,.443,.075),
    (-.320,.111,.464,.094),(-.260,.102,.454,.102),(-.198,.089,.386,.111),
    (-.120,.105,.314,.127),(-.014,.129,.282,.133),(.105,.162,.288,.149),
    (.225,.191,.296,.160),(.310,.165,.305,.143),(.386,.108,.295,.098),(.426,.015,.293,.017),
)
SPINE = {
    'Pelvis': ((0,.187,.283),(0,.343,.297)),
    'Spine': ((0,-.012,.281),(0,.157,.304)),
    'Neck': ((0,-.139,.312),(0,-.285,.418)),
    'Head': ((0,-.288,.419),(0,-.455,.426)),
    'Tail': ((0,.357,.302),(0,.520,.357)),
}
# The upper ears flare outward from a narrow root. Each has a flexible tip.
EARS = (
    ((.082,-.292,.515),.026,.025),((.105,-.271,.567),.045,.028),
    ((.131,-.246,.645),.056,.022),((.147,-.218,.720),.053,.017),
    ((.159,-.193,.788),.042,.013),((.167,-.181,.844),.031,.010),
    ((.170,-.188,.881),.015,.007),((.169,-.193,.894),.002,.002),
)
HIND = ((.115,.228,.289),(.157,.100,.156),(.141,.352,.074),(.147,.074,.028))
FORE = ((.091,-.169,.300),(.111,-.131,.161),(.123,-.210,.056),(.122,-.299,.025))


def smooth(low, high, value):
    t=max(0,min(1,(value-low)/(high-low)))
    return t*t*(3-2*t)


def lerp(a,b,t):
    return a+(b-a)*t


def sections(profile, divisions=4):
    for i in range(len(profile)-1):
        a,b,c,d=(profile[max(0,i-1)],profile[i],profile[i+1],profile[min(i+2,len(profile)-1)])
        for j in range(divisions):
            t=j/divisions
            yield tuple(.5*(2*y+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+(-x+3*y-3*z+w)*t**3)
                        for x,y,z,w in zip(a,b,c,d))
    yield profile[-1]


def skin(obj, weights):
    groups={}
    for index, row in enumerate(weights):
        for bone, amount in row:
            if amount < .0001:
                continue
            if bone not in groups:
                groups[bone]=obj.vertex_groups.new(name=bone)
            groups[bone].add([index],amount,'REPLACE')
    arm=obj.modifiers.new('Hare skeletal deformation','ARMATURE')
    arm.object=RIG
    arm.use_deform_preserve_volume=True


def ring_mesh(name, rows, sides, coloring, weight):
    points=[point for _,ring in rows for point in ring]
    polygons=[tuple(reversed(range(sides)))]
    for i in range(len(rows)-1):
        polygons.extend((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for j in range(sides))
    polygons.append(tuple(range(len(points)-sides,len(points))))
    obj=kit.mesh(name,points,polygons,fur_coat)
    coat=obj.data.color_attributes.new(name='FurColor',type='FLOAT_COLOR',domain='POINT')
    for row,(t,_) in enumerate(rows):
        for j in range(sides):
            coat.data[row*sides+j].color=coloring(t,j*tau/sides)
    uv=obj.data.uv_layers.new(name='Fur length and circumference')
    for face in obj.data.polygons:
        face.use_smooth=True
        for loop in face.loop_indices:
            row,angle=divmod(obj.data.loops[loop].vertex_index,sides)
            if angle==0 and 0<face.index<len(polygons)-1 and (face.index-1)%sides==sides-1:
                angle=sides
            uv.data[loop].uv=(angle/sides*6,row/(len(rows)-1)*5)
    skin(obj,[weight(t,j*tau/sides) for t,_ in rows for j in range(sides)])
    return obj


def pigment(material):
    return Vector(material.diffuse_color)


def trunk_color(y, angle):
    dorsal=sin(angle)
    side=abs(cos(angle))
    irregular=.038*sin(y*33)+.038*cos(y*61+angle*12)
    tawny_flank=pigment(tawny).lerp(pigment(caramel),.34+.19*cos(y*13+angle*2))
    upper=tawny_flank.lerp(pigment(saddle),smooth(.34,.82,dorsal+irregular)*.84)
    face=1-smooth(-.311,-.164,y)
    under=lerp(-.33,.17,face)+.098*side*face
    warmth=upper.lerp(pigment(caramel),face*.61)
    return warmth.lerp(pigment(chin),1-smooth(under-.14,under+.19,dorsal-irregular))


def trunk_weights(y,angle):
    if y<-.295:
        return [('Head',1)]
    if y<-.18:
        t=smooth(-.295,-.18,y)
        return [('Head',1-t),('Neck',t)]
    if y<-.015:
        t=smooth(-.18,-.015,y)
        return [('Neck',1-t),('Spine',t)]
    t=smooth(.023,.257,y)
    return [('Spine',1-t),('Pelvis',t)]


def core():
    sides=48
    rows=[]
    for y,r,z,h in sections(TORSO):
        ring=[]
        for i in range(sides):
            a=-tau*i/sides
            cheek=exp(-((y+.357)/.089)**2) * (1-abs(sin(a)))
            muzzle=exp(-((y+.439)/.058)**2)
            asym=.003*sin(5*a+8*y)*sin(pi*(y+.477)/.903)**2
            ring.append(Vector((cos(a)*(r+.013*cheek+asym),y,z+h*sin(a)+.012*muzzle*cos(a*2))))
        rows.append((y,ring))
    ring_mesh('Seamless tawny haunch, chest, neck and tapered head',rows,sides,
              lambda y,a:trunk_color(y,-a),trunk_weights)


def ears(side,label):
    base='EarBase'+label
    tip='EarTip'+label
    sides=30
    rows=[]
    for i,(at,wide,deep) in enumerate(EARS):
        x,y,z=at
        ring=[]
        for j in range(sides):
            a=tau*j/sides
            spill=(.24+i*.03)*wide*sin(a)
            ring.append((side*(x+wide*cos(a)),y+deep*sin(a)+spill,z+.006*sin(a)))
        if side<0:
            ring.reverse()
        rows.append((i/(len(EARS)-1),ring))

    def finish(t,angle):
        fold=sin(angle) if side>0 else -sin(angle)
        back=pigment(caramel).lerp(pigment(saddle),smooth(.23,.91,fold)*.47)
        inner=(1-smooth(-.88,-.41,fold))*smooth(.08,.24,t)*(1-smooth(.69,.83,t))
        pink=pigment(chin).lerp(pigment(ear_rose),.84)
        return back.lerp(pink,inner).lerp(pigment(otter),smooth(.75,.96,t)*.91)

    def weights(t,_):
        f=smooth(.44,.79,t)
        return [(base,1-f),(tip,f)]
    ring_mesh('Long folded ear with a dark tip and rose interior',rows,sides,finish,weights)
    # Rounded profile supports twitches without turning the ear into a thin sign.
    skin_glints=[]
    for i in range(1,6):
        x,y,z=EARS[i][0]
        skin_glints.append((side*(x-.016*side),y-EARS[i][2]-.003,z))
    marker=MeshParts([ear_rose])
    tube(marker,skin_glints,[.0022,.0026,.0029,.0024,.0018],5)
    ridge=marker.finish('Subtle pale ridge in the folded pinna')
    skin(ridge,[weights(smooth(.546,.814,vertex.co.z),0) for vertex in ridge.data.vertices])


def limbed(name, points, widths, side, label, tag):
    coords=[Vector((side*x,y,z)) for x,y,z in points]
    attachment=[tag+n+label for n in ('Upper','Lower','Paw')]
    profiles=[]
    for i in range(3):
        start,end=coords[i:i+2]
        samples=(-.35,-.16,0,.24,.48,.70,.90) if i==0 else (.10,.24,.48,.70,.90) if i==1 else (.10,.24,.48,.70,.90,1.10)
        for t in samples:
            w=lerp(widths[i][0],widths[i+1][0],max(0,min(t,1))) * (1+.19*sin(pi*max(0,min(t,1))))
            d=lerp(widths[i][1],widths[i+1][1],max(0,min(t,1)))
            if i==2:
                taper=1-.94*smooth(.74,1.12,t)
                w*=taper
                d*=taper
            if i==0 and t<0:
                start_curve=smooth(-.40,-.04,t)
                w*=start_curve
                d*=start_curve
            profiles.append((i+max(0,min(t,1)),start.lerp(end,t),w,d))
    rows=[]
    for i,(t,mid,w,d) in enumerate(profiles):
        axis=(profiles[min(i+1,len(profiles)-1)][1]-profiles[max(i-1,0)][1]).normalized()
        outer=axis.cross(Vector((side,0,0))).normalized()
        across=outer.cross(axis).normalized()
        rows.append((t,[mid+across*w*cos(tau*j/20)+outer*d*sin(tau*j/20) for j in range(20)]))

    def weights(t, _):
        if t<1.47:
            f=smooth(.67,1.27,t)
            return [(attachment[0],1-f),(attachment[1],f)]
        f=smooth(1.68,2.31,t)
        return [(attachment[1],1-f),(attachment[2],f)]

    def color(t, a):
        outer=pigment(tawny).lerp(pigment(caramel),.37+.32*cos(a))
        socks=smooth(1.92,2.61,t)*smooth(-.39,.32,cos(a))
        return outer.lerp(pigment(chin),socks*.94)

    obj=ring_mesh(name,rows,20,color,weights)
    # Recalculate the limbs' normals where loft sections cross at tightly folded hocks.
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')


def ellipsoid(name,at,radii,mat,bone,turn=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=at)
    obj=bpy.context.object
    obj.name,obj.scale,obj.rotation_euler.z=name,radii,turn
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    obj.data.materials.append(mat)
    for f in obj.data.polygons:
        f.use_smooth=True
    skin(obj,[[(bone,1)]]*len(obj.data.vertices))
    return obj


def face():
    # Small eye anatomy, eyelid folds and whisker pads sit above the continuous head skin.
    for side in (-1,1):
        eye=(side*.102,-.343,.480)
        ellipsoid('Warm almond rim around the eye',eye,(.011,.040,.032),eye_rim,'Head',-.29*side)
        ellipsoid('Near-black glossy hazel eye',(side*.111,-.343,.485),(.012,.034,.027),iris,'Head',-.29*side)
        ellipsoid('Small dark wet pupil',(side*.121,-.354,.484),(.0028,.018,.017),pupil,'Head',-.24*side)
        ellipsoid('Soft tiny light reflected on the eye',(side*.125,-.355,.496),(.0019,.0048,.0041),glint,'Head')
        ellipsoid('Pale cheek under the whiskers',(side*.041,-.436,.405),(.037,.047,.027),chin,'Head')
        whiskers=MeshParts([whisker,whisker_dark])
        for i in range(6):
            start=Vector((side*(.052+.004*(i%3)),-.451+.012*(i%3),.404-.014*(i//3)))
            reach=.132+.016*cos(i*.8)
            points=[start,start+Vector((side*.053,-.024,.008-.009*i)),
                start+Vector((side*reach*.73,-.052,.022-.014*i)),
                start+Vector((side*reach,-.073,.028-.017*i))]
            tube(whiskers,points,[.0016,.00135,.00078,.00026],5,i%2)
        fiber=whiskers.finish('Six rooted tapered whiskers')
        skin(fiber,[[('Head',1)]]*len(fiber.data.vertices))
    ellipsoid('Triangular soft hare nose bridge',(0,-.470,.426),(.030,.019,.020),nose,'Head')
    for side in (-1,1):
        ellipsoid('Small dark nostril at the muzzle',(side*.017,-.483,.429),(.010,.006,.006),eye_dark,'Head',-.41*side)
    lips=MeshParts([nose])
    for side in (-1,1):
        tube(lips,[(0,-.473,.417),(0,-.470,.396),(side*.013,-.466,.387),
                   (side*.042,-.442,.384),(side*.047,-.430,.391)],[.0039,.0037,.0032,.0021,.0011],6)
    mouth=lips.finish('Subtle dark line in the split hare muzzle')
    skin(mouth,[[('Head',1)]]*len(mouth.data.vertices))


def tail():
    ellipsoid('Short rufous tail with a rich dark top',(0,.435,.327),(.061,.100,.058),saddle,'Tail',.09)
    ellipsoid('White flashes on the underside of the tail',(0,.447,.300),(.056,.085,.033),chin,'Tail')


def fur_normals(materials):
    size=96
    def tuft(x,y):
        a=tau*x/8
        b=tau*y/16
        return .115*sin(2*a+.39*cos(b))+.042*cos(3*a-.45*sin(2*b))+.021*cos(3*b+a)
    pixels=[]
    for j in range(size):
        for i in range(size):
            normal=Vector((tuft(i-1,j)-tuft(i+1,j),tuft(i,j-1)-tuft(i,j+1),1)).normalized()
            pixels.extend([.5+.5*v for v in normal]+[1])
    image=bpy.data.images.new('Windward microfur normal',width=size,height=size,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(pixels)
    image.pack()
    for mat in materials:
        tree=mat.node_tree
        tex=tree.nodes.new('ShaderNodeTexImage')
        tex.image=image
        normal=tree.nodes.new('ShaderNodeNormalMap')
        normal.inputs['Strength'].default_value=.24
        tree.links.new(tex.outputs['Color'],normal.inputs['Color'])
        tree.links.new(normal.outputs['Normal'],tree.nodes.get('Principled BSDF').inputs['Normal'])


def limbs():
    for sign,label in ((-1,'L'),(1,'R')):
        yield sign,label,'Hind',HIND,((.109,.101),(.104,.088),(.026,.027),(.025,.019))
        yield sign,label,'Fore',FORE,((.052,.048),(.027,.028),(.020,.022),(.021,.018))


def bone_map():
    bones={name: (Vector(a),Vector(b)) for name,(a,b) in SPINE.items()}
    for side,label in ((-1,'L'),(1,'R')):
        centers=[Vector((side*x,y,z)) for (x,y,z),_,_ in EARS]
        bones['EarBase'+label]=centers[0],centers[4]
        bones['EarTip'+label]=centers[4],centers[-1]
    for side,label,tag,points,_ in limbs():
        knots=[Vector((side*x,y,z)) for x,y,z in points]
        for i,name in enumerate(('Upper','Lower','Paw')):
            bones[tag+name+label]=(knots[i],knots[i+1])
    return bones


def setup_armature():
    data=bpy.data.armatures.new('Windward hare anatomy')
    rig=bpy.data.objects.new('MeadowHareSkeleton',data)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(head,tip) in BONES.items():
        bone=data.edit_bones.new(name)
        bone.head,bone.tail=head,tip
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front=True
    return rig


def bend(start,foot,a,b,habit):
    axis=(foot-start).normalized()
    distance=max(.001,min(a+b-.0002,(foot-start).length))
    height=(a*a + distance*distance - b*b)/(2*distance)
    bend_dir=(habit-axis*habit.dot(axis)).normalized()
    return start+axis*height+bend_dir*sqrt(max(0,a*a-height*height))


def hare_cycle(track):
    # Four short bounds with a listening pause, separated by feeding and settling.
    jumps=((4.65,5.41,0,0,.258,-.443), (5.41,6.20,.258,-.443,.555,-.956),
           (8.38,9.16,.555,-.956,.284,-.482), (9.16,9.95,.284,-.482,0,0))
    for frame in range(1,338):
        t=(frame-1)/24
        yaw=.518*(smooth(3.78,4.65,t)-smooth(10.27,11.16,t))
        yaw+=pi*(smooth(7.44,8.34,t)-smooth(9.96,11.10,t))
        gait=0
        step=0
        x,y,z=0,0,0
        for a,b,x0,y0,x1,y1 in jumps:
            if a<=t<=b:
                step=(t-a)/(b-a)
                x,y=lerp(x0,x1,step),lerp(y0,y1,step)
                z=.147*sin(step*pi)**1.11
                gait=sin(step*pi)
                break
            if t>b:
                x,y=x1,y1
        track.location=(x,y,z)
        track.rotation_euler.z=yaw
        track.keyframe_insert('location',frame=frame)
        track.keyframe_insert('rotation_euler',frame=frame)
        graze=(1-smooth(2.1,3.15,t))+.53*(smooth(6.45,6.87,t)-smooth(7.25,7.46,t))+smooth(11.38,12.49,t)
        sniff=.006*sin(t*tau*1.8)*graze*sin(pi*t/14)**2
        breath=.006*sin(t*tau*.5)*sin(pi*t/14)**2
        listen=max(0,1-graze-gait*.83)
        body=Vector((0,.013*gait,.032*listen+.023*gait+breath))
        pose={name:(a.copy(),b.copy()) for name,(a,b) in BONES.items()}
        for name in ('Pelvis','Spine','Tail'):
            pose[name]=tuple(point+body for point in pose[name])
        pose['Tail']=(pose['Tail'][0],pose['Tail'][1]+Vector((0,.035*gait,.025*sin(step*tau)*gait)))
        head_shift=Vector((.018*sin(tau*t/7)*listen,-.028*graze,-.129*graze+.017*listen+sniff))
        neck_start,neck_end=BONES['Neck']
        pose['Neck']=(neck_start+body,neck_end+head_shift)
        head_start,head_end=BONES['Head']
        head_pitch=Vector((.025*sin(tau*t/7)*listen,-.015*graze,-.071*graze+.024*listen))
        pose['Head']=(head_start+head_shift,head_end+head_shift+head_pitch)
        for side,label in ((-1,'L'),(1,'R')):
            a,b=BONES['EarBase'+label]
            c,d=BONES['EarTip'+label]
            flick=exp(-((t-(3.13+side*.219))/.126)**2)+.6*exp(-((t-(11.61+side*.389))/.137)**2)
            ear_bend=Vector((side*(.014*graze+.067*flick),.13*gait+.065*graze+.068*flick, -.052*gait-.057*graze))
            pose['EarBase'+label]=(a+head_shift,b+head_shift+ear_bend)
            pose['EarTip'+label]=(c+head_shift+ear_bend,d+head_shift+ear_bend*1.4)
        for side,label,tag,source,_ in limbs():
            upper,lower,paw=(tag+n+label for n in ('Upper','Lower','Paw'))
            hip,rest_knee=BONES[upper]
            ankle,toe=BONES[paw]
            hip=hip+body
            roll=sin(step*tau)*gait
            fore=tag=='Fore'
            if fore:
                ankle=ankle+Vector((side*.008*gait,-.094*roll-.033*gait,.053*gait))
                toe=toe+Vector((side*.008*gait,-.094*roll-.033*gait,.057*gait))
            else:
                ankle=ankle+Vector((side*.006*gait,.150*roll-.012*gait,.057*gait))
                toe=toe+Vector((side*.006*gait,.150*roll-.012*gait,.053*gait))
            u=(BONES[upper][1]-BONES[upper][0]).length
            l=(BONES[lower][1]-BONES[lower][0]).length
            knee=bend(hip,ankle,u,l,Vector((side*.25,1 if fore else -1,-.02)))
            pose[upper]=(hip,knee)
            pose[lower]=(knee,ankle)
            pose[paw]=(ankle,toe)
        for name,(a,b) in pose.items():
            bone=RIG.pose.bones[name]
            rest_head,rest_tip=BONES[name]
            q=(rest_tip-rest_head).normalized().rotation_difference((b-a).normalized())
            matrix=(q.to_matrix() @ bone.bone.matrix_local.to_3x3()).to_4x4()
            matrix.translation=a
            bone.rotation_mode='QUATERNION'
            bone.matrix=matrix
            bone.keyframe_insert('location',frame=frame)
            bone.keyframe_insert('rotation_quaternion',frame=frame)


def hare():
    global RIG
    RIG=setup_armature()
    core()
    for side,label in ((-1,'L'),(1,'R')):
        ears(side,label)
    for side,label,tag,points,widths in limbs():
        limbed(('Long folded hind leg' if tag=='Hind' else 'Tapered foreleg')+' '+label,points,widths,side,label,tag)
    face()
    tail()
    track=model.anchor('WindwardHareTrack',(0,0,0))
    track.empty_display_type='ARROWS'
    track.empty_display_size=.31
    model.attach(track,[obj for obj in bpy.context.collection.objects if obj!=track])
    hare_cycle(track)


def refuge():
    rng=Random(280221)
    grasses=MeshParts(greens)
    flower=MeshParts([petal,cream_flower,stem])
    rock=MeshParts([rock_dark,rock_pale,lichen])
    for i,(x,y,h) in enumerate(((-1.43,-1.02,.63),(-1.20,-.56,.56),(-1.5,.08,.75),(-1.18,.62,.46),
                                  (-1.35,1.19,.68),(1.3,1.21,.54),(1.56,.64,.71),(1.35,-.01,.49),
                                  (1.43,-.53,.61),(1.26,-1.01,.42),(.02,-1.49,.49),(-.78,-1.39,.58),
                                  (.72,-1.53,.39),(-.90,.84,.32),(.85,1.23,.30))):
        grass_tuft(grasses,76390+i,Vector((x,y,0)),h,13,i%3)
        if i%3!=1:
            for branch in range(4):
                angle=rng.uniform(0,tau)
                root=Vector((x,y,0))+meadow.oval(rng,.29,.14)
                high=rng.uniform(.30,.64)
                point=root+Vector((.08*cos(angle),.08*sin(angle),high))
                tube(flower,[root,root.lerp(point,.6)+Vector((-.01,.009,0)),point],[.011,.007,.003],6,2)
                for j in range(6):
                    a=tau*j/6+branch*.14
                    leaf(flower,point,(.066*cos(a),.066*sin(a),.014),.020,(j+i)%2,.012)
    for i,(x,y,width,height) in enumerate(((-1.16,.33,.49,.213),(-1.34,.62,.36,.160),(1.46,-.88,.39,.146),
                                            (-1.35,-.82,.31,.121),(1.31,1.24,.35,.145))):
        faces,points,finishes=[],[],[]
        for row,(z,factor) in enumerate(((0,.58),(.28,.96),(.66,.91),(.94,.65),(1,.24))):
            for j in range(12):
                a=tau*j/12
                factor2=factor*(1+.106*cos(a*3+i)+.044*sin(a*5))
                points.append((x+factor2*width*cos(a),y+factor2*width*.61*sin(a),z*height))
            if row:
                n=(row-1)*12
                for j in range(12):
                    k=(j+1)%12
                    faces.append((n+j,n+k,n+k+12,n+j+12))
                    finishes.append(2 if row>2 and (j+i)%4==0 else row%2)
        faces.append(tuple(range(48,60)))
        finishes.append(2)
        rock.add(points,faces,finishes)
    rock.finish('Rounded meadow granite with fractured lichen caps')
    grasses.finish('Individually creased meadow grasses around the open run')
    flower.finish('Low clover flowers and thin tapered stems')


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=kit.material
    tawny=mat('Honey tawny hare side fur','A77B54',.84,.03)
    caramel=mat('Pale wheat cheek and flank fur','B89162',.82,.02)
    saddle=mat('Rich umber dorsal and tail fur','775B42',.86,.02)
    chin=mat('Warm ivory lower jaw and belly fur','E3D0B0',.88)
    otter=mat('Dark smoked umber ear tips','463830',.86)
    ear_rose=mat('Warm rose shadow inside the hare’s ears','AD7770',.83)
    fur_coat=mat('Soft russet and ivory vertex coat','FFFFFF',.86)
    tree=fur_coat.node_tree
    pigment_node=tree.nodes.new('ShaderNodeVertexColor')
    pigment_node.layer_name='FurColor'
    tree.links.new(pigment_node.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    eye_rim=mat('Soft fawn eyelid','B78B62',.72)
    iris=mat('Honey hazel cornea','503328',.19,.12)
    eye_dark=mat('Deep umber eyelid and nostril','332320',.46,.03)
    pupil=mat('Near-black glossy pupil','1A1815',.17,.12)
    glint=mat('Pale window light in eye','EADFC8',.32,.03)
    nose=mat('Dark clay hare nose and airway','5F3F39',.53,.02)
    whisker=mat('Pale wheat fur fibers','CFB795',.76)
    whisker_dark=mat('Dark warm umber whisker','88715D',.75)
    greens=[mat('LUMA meadow grass Refuge '+str(i),color,.86) for i,color in enumerate(('647D49','7E995B','9AA370'))]
    petal=mat('Meadow petal Refuge mauve','AD8DA1',.77)
    cream_flower=mat('Meadow petal Refuge pearl','D4C4B0',.80)
    stem=mat('Meadow stem Refuge clover','687F55',.85)
    rock_dark=mat('Light mineral pre-cast material','8A8B7A',.88)
    rock_pale=mat('Variegated pale granite stratum','ACA396',.87)
    lichen=mat('Sage-green stone lichen','828F67',.91)
    fur_normals((fur_coat,saddle,chin))
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Windward meadow hare',24,337
    BONES=bone_map()
    assemblies=[model.assembly('windward-hare',hare,(0,0,0)),model.assembly('windward-hare-refuge',refuge,(0,0,0))]
    meadow.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((-.02,-.172,.41))
    scene.camera.location=(-2.49,-3.37,1.55)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=2.39
    scene.render.resolution_x,scene.render.resolution_y=1560,1120
    for obj in scene.objects:
        if obj.type=='LIGHT':
            obj.location*=.59
            obj.data.energy*=.37
            obj.data.size*=.61
            obj.rotation_euler=(focus-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'windward-hare.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        meadow.surface_materials.dress(bpy.data.materials)
        scene.frame_set(93)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            focus=Vector((.001,-.333,.549))
            scene.camera.location=(-1.17,-1.64,.84)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=.91
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
        if len(args)>2:
            scene.frame_set(139)
            focus=Vector((.38,-.65,.51))
            scene.camera.location=(-2.17,-3.0,1.14)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=2.06
            scene.render.filepath=args[2]
            bpy.ops.render.render(write_still=True)
