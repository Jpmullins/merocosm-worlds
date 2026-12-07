"""Sculpt the Meridian moonflower planter and its articulated silk moth."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
from random import Random
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True

def source_module(name, file):
    spec = spec_from_file_location(name,SOURCE/file)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = source_module('meridian_night_parts','build-meridian-deck.py')
textures = source_module('meridian_night_textures','build-saltglass-headland.py')
model,kit = base.model,base.kit
box,disc,slab,tube = base.box,base.disc,base.slab,base.tube
rng = Random(87137)
FORE = ((.018,-.015),(.062,-.095),(.142,-.150),(.222,-.179),(.291,-.158),(.281,-.121),
        (.242,-.071),(.239,-.014),(.186,.045),(.130,.067),(.071,.047))
HIND = ((.019,.004),(.112,-.014),(.207,.020),(.233,.071),(.211,.114),(.159,.139),
        (.146,.189),(.171,.238),(.158,.259),(.127,.229),(.108,.175),(.115,.128),(.062,.105),(.032,.067))
SPOTS = ((.151,-.059,.024,.015),(.126,.069,.027,.019))


def loft_outline(points, divisions=5):
    for i in range(len(points)):
        a,b,c,d = [points[(i+j)%len(points)] for j in (-1,0,1,2)]
        for k in range(divisions):
            t = k/divisions
            yield tuple(.5*(2*v + (-u+w)*t + (2*u-5*v+4*w-x)*t*t + (-u+3*v-3*w+x)*t*t*t)
                        for u,v,w,x in zip(a,b,c,d))


def wing_panel_pigment(shape, spot, tail, row, col):
    x,y=col*.320,row*.48-.202
    distance=np.full_like(col,1.0)
    def line_distance(ax,ay,bx,by):
        u,v=bx-ax,by-ay
        t=np.clip(((x-ax)*u+(y-ay)*v)/(u*u+v*v),0,1)
        return np.hypot(x-ax-t*u,y-ay-t*v)
    outline=tuple(loft_outline(shape,5))
    for a,b in zip(outline,outline[1:]+outline[:1]):
        distance=np.minimum(distance,line_distance(*a,*b))
    pigments=np.full((*col.shape,3),(.718,.803,.544))
    def tint(color, weight):
        weight=np.clip(weight,0,1)[...,None]
        pigments[:]=pigments*(1-weight)+np.asarray(color)*weight
    tint((.492,.674,.468),.36+.23*np.sin(row*tau*.75)+.15*np.cos(col*tau+row*3))
    tint((.895,.865,.661),.50*np.clip((1-col)*1.12,0,1))
    veins=np.full_like(col,1.)
    origin=(.024,.041 if tail else -.014)
    for i,(px,py) in enumerate(shape):
        if px<.057 or i%2:
            continue
        elbow=(origin[0]+(px-origin[0])*.51,origin[1]+(py-origin[1])*.67)
        veins=np.minimum(veins,np.minimum(line_distance(*origin,*elbow),line_distance(*elbow,px,py)))
    tint((.654,.690,.449),np.clip((.0021-veins)*240,0,.53))
    edge_care=.0027+.0014*np.sin((y+col*.17)*144)
    tint((.639,.333,.297),np.clip((edge_care+.004-distance)*130,0,1)*.92)
    tint((.395,.209,.287),np.clip((edge_care+.001-distance)*197,0,1)*.67)
    sx,sy,ex,ey=spot
    u,v=(x-sx)/ex,(y-sy)/ey
    u,v=.91*u+.30*v,-.30*u+.91*v
    r=np.hypot(u,v)
    tint((.919,.807,.521),np.clip((1.25-r)*5.2,0,.65))
    tint((.645,.343,.241),np.clip((1.01-r)*8,0,1))
    tint((.268,.172,.235),np.clip((.79-r)*8,0,1))
    tint((.680,.829,.657),np.clip((.54-r)*11,0,1))
    tint((.349,.433,.418),np.clip((.36-np.hypot(u+.17,v-.07))*18,0,1))
    return pigments


def wings_material():
    h,w=576,640
    row,col=np.mgrid[0:1:complex(0,h),0:1:complex(0,w)]
    pigments=np.concatenate([wing_panel_pigment(shape,spot,tail,row,col)
        for shape,spot,tail in zip((FORE,HIND),SPOTS,(False,True),strict=True)])
    rng=np.random.default_rng(7349)
    fine=rng.normal(0,.018,(h*2,w))+.014*np.tile(np.sin(row*1280+col*397),(2,1))
    pigments+=fine[...,None]
    dx=(np.roll(fine,1,1)-np.roll(fine,-1,1))*.79
    dy=(np.roll(fine,1,0)-np.roll(fine,-1,0))*.41
    axis=np.dstack((dx,dy,np.ones_like(dx)))
    normal=.5+.5*axis/np.linalg.norm(axis,axis=-1,keepdims=True)
    material=kit.material('Meridian silk moth iridescent wing scales','BBC987',.63)
    tree=material.node_tree
    shader=tree.nodes.get('Principled BSDF')
    shader.inputs['Sheen Weight'].default_value=.24
    color=tree.nodes.new('ShaderNodeTexImage')
    color.image=textures.packed_image('Moth eyespots and scalloped margins',pigments)
    tree.links.new(color.outputs['Color'],shader.inputs['Base Color'])
    map_node=tree.nodes.new('ShaderNodeTexImage')
    map_node.image=textures.packed_image('Moth overlapping micro scale normal',normal,True)
    bump=tree.nodes.new('ShaderNodeNormalMap')
    bump.inputs['Strength'].default_value=.63
    tree.links.new(map_node.outputs['Color'],bump.inputs['Color'])
    tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    return material


def bead(name,center,sizes,finish,steps=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=steps,ring_count=10 if steps>=18 else 7,location=center)
    ball=kit.add(name,bpy.context.object,finish)
    ball.scale=sizes
    return ball


def wing_surface(side, shape, tail=False):
    # Triangulate the concave outline before bending the surface. Radial strips can overlap at the tail.
    outline=[Vector((x,y,0)) for x,y in loft_outline(shape,6)]
    divisions=5
    vertices,polys,indices=[],[],{}
    def vertex(point):
        x,y=point.x,point.y
        key=(round(x,7),round(y,7))
        if key not in indices:
            u=min(1,x/.289)
            height=(.005 if tail else .010)+.022*sin(pi*u)-.026*x+.009*sin(15*y+9*x)*u
            indices[key]=len(vertices)
            vertices.append((side*x,y,height))
        return indices[key]
    for triangle in tessellate_polygon([outline]):
        a,b,c=(outline[index] for index in triangle)
        if (b-a).cross(c-a).z*side<0:
            b,c=c,b
        grid={(i,j):vertex(a+(b-a)*i/divisions+(c-a)*j/divisions)
              for i in range(divisions+1) for j in range(divisions-i+1)}
        for i in range(divisions):
            for j in range(divisions-i):
                polys.append((grid[i,j],grid[i+1,j],grid[i,j+1]))
                if i+j+1<divisions:
                    polys.append((grid[i+1,j],grid[i+1,j+1],grid[i,j+1]))
    wing=kit.mesh('Ruffled hindwing and curved streamer' if tail else 'Mint forewing with amber eyespot',vertices,polys,silk)
    uv=wing.data.uv_layers.new(name='Wing painted UV')
    for face in wing.data.polygons:
        face.use_smooth=True
        for corner in face.loop_indices:
            x,y,_=wing.data.vertices[wing.data.loops[corner].vertex_index].co
            uv.data[corner].uv=(abs(x)/.320,((y+.202)/.48+int(tail))*.5)
    wing.modifiers.new('Fine scale-bearing membrane','SOLIDIFY').thickness=.00075


def moth():
    model.anchor('MothThoraxCenter',(0,-.024,.010))
    bead('Fur-lined moth thorax',(0,-.024,.010),(.028,.049,.034),fur)
    bead('Tapered moth abdomen',(0,.050,.004),(.021,.072,.025),down)
    bead('Soft gray moth head',(0,-.077,.015),(.023,.025,.025),fur)
    for side in (-1,1):
        bead('Dark faceted compound eye',(side*.019,-.088,.025),(.010,.015,.015),eye,18)
        antenna=[(side*.011,-.087,.035),(side*.027,-.109,.049),(side*.058,-.147,.053),(side*.073,-.184,.047)]
        tube('Curved feathery antenna',antenna,.0020,hazel)
        for index in range(1,10):
            t=index/11
            x=side*(.023+.050*t)
            y=-.104-.081*t
            z=.044+.010*sin(pi*t)
            for flank in (-1,1):
                reach=.011*sin(pi*t)**.6
                tube('Comb-like antenna barb',[(x,y,z),(x+side*reach*.30,y+flank*reach*.54,z+.004),
                     (x+side*reach*.69,y+flank*reach,z+.003)],.00067,hazel)
        for row in range(3):
            y=-.053+row*.028
            tube('Segmented folded moth leg',[(side*.011,y,.000),(side*.031,y-.004,-.017),
                 (side*.046,y+.014,-.028),(side*.040,y+.019,-.033)],.0015,limb)
        for strand in range(34):
            a=pi*strand/34
            y=rng.uniform(-.060,.025)
            x=side*cos(a)*.027
            z=.010+sin(a)*.029
            tube('Velvety thorax filament',[(x,y,z),(x+side*rng.uniform(.002,.006),y-.003,z+.008)],.00062,down)
    for side,label in ((-1,'Left'),(1,'Right')):
        wing=model.component('MothWing'+label,(0,0,0),lambda side=side:wing_surface(side,FORE))
        rear=model.component('MothHind'+label,(0,0,0),lambda side=side:wing_surface(side,HIND,True))
        model.attach(wing,[rear])
        values=[(i,-side*(.070+.790*sin((i-1)*tau/6))) for i in range(1,38)]
        model.keys(wing,'rotation_euler',[(i,(.04*sin((i-1)*tau/12),angle,.038*cos((i-1)*tau/6))) for i,angle in values])
        model.keys(rear,'rotation_euler',[(i,(.035*sin((i-1)*tau/6),side*.167*sin((i-2)*tau/6),
              side*.052*cos((i-1)*tau/6))) for i in range(1,38)])
        wing.animation_data.action.name='Silk moth wingbeat'
        rear.animation_data.action.name='Silk moth wingbeat'


def leaf(name, at, tilt, rotation, span, width, tone):
    detail=3 if span>.33 else 2
    outline=tuple(loft_outline(((0,0),(-.32,.045),(-.52,.183),(-.52,.411),(-.40,.610),(-.19,.802),
                                (0,1),(.19,.802),(.41,.610),(.52,.411),(.52,.183),(.32,.045)),detail))
    def leaf_point(x,y):
        z=span*(.259*sin(pi*y)-.20*y**3-.23*abs(x)**1.45)
        return (x*width,y*span,z)
    levels=(.01,.38,.69,1) if detail==3 else (.01,.54,1)
    verts=[leaf_point(x*r,.43+(y-.43)*r) for r in levels for x,y in outline]
    count=len(outline)
    polys=[tuple(reversed(range(count)))]
    polys.extend(tuple(reversed((r*count+i,r*count+(i+1)%count,(r+1)*count+(i+1)%count,(r+1)*count+i)))
                 for r in range(len(levels)-1) for i in range(count))
    piece=kit.mesh(name,verts,polys,tone)
    piece.location=at
    piece.rotation_euler=(tilt,.08*sin(rotation),rotation)
    for poly in piece.data.polygons:
        poly.use_smooth=True
    piece.modifiers.new('Sculpted leaf thickness','SOLIDIFY').thickness=.005
    if span > .34:
        points=[tuple(Vector(leaf_point(0,y))+Vector((0,0,.0035))) for y in (.012,.133,.30,.49,.67,.86,.98)]
        prior=set(bpy.context.collection.objects)
        tube('Raised central moonflower leaf rib',points,.0033,leaf_rib)
        rib,=set(bpy.context.collection.objects)-prior
        rib.location=at
        rib.rotation_euler=piece.rotation_euler


def flower_shell(index):
    sides=55
    profile=((.022,.012),(.013,.041),(.022,.080),(.044,.129),(.083,.177),(.131,.209),
             (.175,.225),(.204,.228),(.225,.227))
    vertices=[]
    for row,(r,z) in enumerate(profile):
        t=row/(len(profile)-1)
        for i in range(sides):
            a=i*tau/sides
            petal=cos(5*a+.33*index)
            radius=r*(1+.127*t**2*petal+.031*t**3*sin(15*a))
            crest=z+t**2*(.035*petal+.005*cos(15*a+.6))
            vertices.append((radius*cos(a),radius*sin(a),crest))
    faces=[(r*sides+j,r*sides+(j+1)%sides,(r+1)*sides+(j+1)%sides,(r+1)*sides+j)
            for r in range(len(profile)-1) for j in range(sides)]
    obj=kit.mesh('Continuous ruffled moonflower corolla',vertices,faces,bloom)
    colors=obj.data.color_attributes.new(name='Corolla tint',type='FLOAT_COLOR',domain='POINT')
    for i,datum in enumerate(colors.data):
        row,j=divmod(i,sides)
        t=row/(len(profile)-1)
        vane=.031*cos(5*j*tau/sides+index*.33)*t+.009*sin(j*tau/sides*20)
        throat=(1-t)**2.3
        datum.color=(.87+.08*t+vane,.82+.12*t+.02*throat+vane,.70+.214*t-.14*throat+vane,1)
    for face in obj.data.polygons:
        face.use_smooth=True
    obj.modifiers.new('Paper-thin petal undersides','SOLIDIFY').thickness=.005
    for i in range(5):
        a=i*tau/5
        x,y=cos(a),sin(a)
        tube('Pale golden stamen filament',[(x*.010,y*.010,.037),(x*.027,y*.027,.125),(x*.053,y*.053,.186)],.0042,filament)
        bead('Gentle golden anther',(x*.053,y*.053,.190),(.008,.008,.018),pollen,12)
    tube('Central moonflower pistil',[(0,0,.041),(.005,-.005,.121),(.011,-.011,.208)],.0053,filament)
    for i in range(5):
        a=i*tau/5
        leaf('Fused chalice sepal',(0,0,.017),.61,a,.084,.043,young)


def shell_bowl():
    outline=((.643,.006),(.673,.028),(.698,.102),(.761,.211),(.837,.365),(.878,.510),(.883,.558),
             (.851,.580),(.804,.558),(.785,.474),(.702,.334),(.618,.194),(.561,.100),(.199,.081))
    vertices=[]
    sides=84
    for r,z in outline:
        for i in range(sides):
            a=i*tau/sides
            scallop=1+.031*cos(15*a)*sin(z*pi/.60)**2
            vertices.append((r*scallop*cos(a),r*scallop*sin(a),z))
    faces=[tuple(reversed(range(sides)))]
    for k in range(len(outline)-1):
        faces.extend((k*sides+j,k*sides+(j+1)%sides,(k+1)*sides+(j+1)%sides,(k+1)*sides+j) for j in range(sides))
    faces.append(tuple(range(len(vertices)-sides,len(vertices))))
    vessel=kit.mesh('Fluted porcelain irrigation vessel',vertices,faces,pearl)
    vessel.data.materials.append(celadon)
    for f in vessel.data.polygons:
        f.use_smooth=True
        if f.index > 0 and (f.index-1)//sides in (3,4,5):
            f.material_index=1
    disc('Inset living soil and coir',(0,0,.448),.768,.068,earth)
    base.ring('Thin satin bronze planter rim',(0,0,.565),.886,.847,.035,brass,'up',sides=72)
    for _ in range(43):
        a=rng.random()*tau
        dist=sqrt(rng.random())*.746
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,location=(cos(a)*dist,sin(a)*dist,.484))
        flake=kit.add('Porous nursery grit',bpy.context.object,grit)
        flake.scale=(.023,.019,.010)


def planter():
    shell_bowl()
    # Curved support and warm downward light under a small shade keep the flowers in view.
    for side in (-1,1):
        tube('Satin bronze vine support rib',[(side*.49,.132,.500),(side*.47,.174,1.04),(side*.39,.218,1.52),
             (side*.24,.189,1.80),(side*.061,.112,1.907)],.022,brass)
    tube('Bent ash trellis spine',[(-.49,.138,.79),(-.33,.175,1.05),(0,.205,1.156),(.33,.175,1.05),(.49,.138,.79)],.018,wood)
    for z in (.808,1.043,1.274,1.531):
        tube('Fine bronze vine training cable',[(-.47,.155,z),(0,.212,z+.030),(.47,.155,z)],.009,brass)
    disc('Spun porcelain overhead lamp hood',(0,.071,1.883),.258,.098,pearl)
    base.ring('Machined amber lip below the lamp shade',(0,.071,1.854),.257,.231,.024,brass,'up',sides=48)
    disc('Dark underside glare shield',(0,.071,1.826),.232,.046,dark)
    disc('Recessed low amber diffuser',(0,.071,1.805),.156,.024,opal)
    for x in (-.105,.105):
        disc('Captive slot screw in the enamel shade',(x,.071,1.937),.020,.014,brass)
    slab('Sealed low-voltage switch housing',.459,.160,.767,.143,.135,.211, .046,celadon)
    box('Small amber switch pilot',(.460,.084,.786),(.051,.018,.029),opal,.009)
    base.source.practical('Shielded moonflower light',(0,-.021,1.752),8.4,3.2)
    vines=(
      ((-.30,-.38,.478),(-.505,-.329,.757),(-.592,-.224,1.016),(-.534,-.236,1.231)),
      ((.219,-.363,.480),(.229,-.454,.759),(.374,-.414,1.110),(.478,-.355,1.377)),
      ((-.086,.185,.479),(-.099,.049,.854),(-.258,.067,1.266),(-.263,-.082,1.566)),
      ((.406,.178,.480),(.495,.077,.738),(.476,.220,1.022),(.646,.229,1.138)),
      ((-.533,.265,.480),(-.584,.297,.720),(-.569,.383,.949),(-.674,.453,1.013)),
    )
    for index,vine in enumerate(vines):
        tube('Twisting moonflower leader',vine,.016 if index<3 else .013,stem)
        for i in range(9):
            row=min(i//3,len(vine)-2)
            r=(i%3)/3
            at=Vector(vine[row]).lerp(Vector(vine[row+1]),r)
            a=index*.89+i*2.22
            span=rng.uniform(.25,.49)*(1-.18*i/9)
            leaf('Ridged cordate moonflower leaf',at,rng.uniform(-.54,.34),a,span,span*.91,(foliage,young,shade)[i%3])
            branch=at+Vector((-.092*sin(a),.092*cos(a),.022))
            tube('Visible curling leaf petiole',[at,branch],.007,stem)
    directions=((-1,-.25,.55),(.72,-.67,.54),(-.24,-.70,.88),(.90,.15,.55),(-.74,.47,.74))
    for index,(vine,axis) in enumerate(zip(vines,directions,strict=True)):
        pivot=model.component('MoonflowerCorolla'+str(index+1),(0,0,0),lambda index=index:flower_shell(index))
        pivot.location=vine[-1]
        pivot.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
        model.keys(pivot,'scale',[(1,(.24,.24,1.08)),(8+index*4,(.24,.24,1.08)),
             (34+index*5,(.58,.58,1.02)),(114-index*3,(1,1,1)),(121,(1,1,1))])
        pivot.animation_data.action.name='Unfurl the moonflowers'
    for x,y,z,size in ((-.39,.49,.604,.92),(.52,-.14,.668,.71),(-.31,-.514,.744,.85)):
        tube('Upright tightly whorled young bud',[(x*.80,y*.8,.48),(x*.91,y*.93,z-.093),(x,y,z)],.012,stem)
        bead('Unopened pearly bud',(x,y,z+.039),(.029*size,.030*size,.083*size),bud)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=kit.material
    silk=wings_material()
    fur=mat('Ivory velvet silk moth thorax','ECCDB2',.84)
    down=mat('Faint saffron abdomen and soft down','CE9469',.85)
    eye=mat('Dark aubergine compound eye','301D2B',.28,.08)
    hazel=mat('Cinnamon moth antennae','875147',.59)
    limb=mat('Umber chitin walking legs','78564B',.72)
    pearl=mat('Warm porcelain composite','E4DBCB',.39,.08)
    celadon=mat('Sea-glass jade satin enamel','759A87',.40,.12)
    brass=mat('Brushed antique brass trellis','BD976A',.36,.61)
    wood=mat('Ash service joinery','B68C68',.63)
    dark=mat('Matte blue-green glare shield','3C535B',.63,.28)
    opal=mat('Warm pearl glow below the shield','FFF0C5',.31,.02,.57)
    earth=mat('Dry dark coco coir','49413B',.90)
    grit=mat('Porous warm cedar grit','947647',.77)
    shade=mat('Dark glossy ivy leaf','527960',.43)
    foliage=mat('Twilight jade moonflower leaf','6D9E66',.42)
    young=mat('Mottled spring vine leaf','96AD72',.50)
    stem=mat('Twisting sage vine stems','64795E',.61)
    leaf_rib=mat('Pale branching leaf ribs','94A974',.60)
    bud=mat('Pale alabaster unopened flower','DADDBA',.57)
    filament=mat('Cream filament at flower throat','DDD49C',.60)
    pollen=mat('Warm moonflower anthers','C8AC59',.59)
    bloom=mat('Moonflower thin satin corolla','F5F4D7',.60)
    nodes=bloom.node_tree.nodes
    pigment=nodes.new('ShaderNodeVertexColor')
    pigment.layer_name='Corolla tint'
    shader=nodes.get('Principled BSDF')
    bloom.node_tree.links.new(pigment.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['Subsurface Weight'].default_value=.10
    shader.inputs['Sheen Weight'].default_value=.22
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Meridian Night Garden',24,121
    planting=model.assembly('meridian-moonflower-planter',planter,(0,0,0))
    insect=model.assembly('meridian-silk-moth',moth,(0,-.45,1.49))
    base.source.surface_materials.lay_out_uvs([planting,insect])
    model.studio()
    scene.render.resolution_x,scene.render.resolution_y=1480,1140
    focus=Vector((0,-.06,.97))
    scene.camera.location=(3.08,-5.17,2.75)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=2.97
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'meridian-night-garden.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.source.surface_materials.dress(bpy.data.materials)
        insect[1].location=(-.10,-.643,1.50)
        insect[1].rotation_euler=(.36,0,-.85)
        scene.frame_set(121)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            planting[0].hide_render=True
            insect[1].location=(0,0,.071)
            insect[1].rotation_euler=(0,0,.17)
            focus=Vector((0,-.007,.090))
            scene.camera.location=(.18,-.44,1.97)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=.778
            scene.frame_set(1)
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
