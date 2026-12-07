"""Build the LUMA meadow foliage, limestone and low terrain as reusable assets."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_meadow_modeling',SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit

UP = Vector((0,0,1))


class MeshParts:
    def __init__(self, materials):
        self.materials = materials
        self.vertices = []
        self.faces = []
        self.finishes = []

    def add(self, vertices, faces, finish=0):
        start = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(i+start for i in face) for face in faces)
        self.finishes.extend([finish]*len(faces) if isinstance(finish,int) else finish)

    def finish(self, name, smooth=True):
        obj = kit.mesh(name,self.vertices,self.faces,self.materials[0])
        for material in self.materials[1:]:
            obj.data.materials.append(material)
        for face in obj.data.polygons:
            face.material_index = self.finishes[face.index]
            face.use_smooth = smooth
        return obj


def oval(rng, width, depth):
    angle = rng.uniform(0,tau)
    radius = sqrt(rng.random())
    return Vector((width*radius*cos(angle),depth*radius*sin(angle),0))


def leaf(mesh, base, direction, width, finish=0, curl=.04):
    direction = Vector(direction)
    width_axis = direction.cross(UP)
    if width_axis.length < .001:
        width_axis = Vector((1,0,0))
    width_axis.normalize()
    w = width_axis*width
    spine = width_axis.cross(direction).normalized()
    vertices = [base,base+direction*.33+w*.84,base+direction*.72+w*.62,base+direction+spine*curl,
                base+direction*.73-w*.61,base+direction*.32-w*.78,base+direction*.47+spine*width*.29]
    mesh.add(vertices,[(6,i,(i+1)%6) for i in range(6)],finish)


def tube(mesh, points, radii, sides, finish=0):
    points = [Vector(p) for p in points]
    vertices = []
    for i,(point,radius) in enumerate(zip(points,radii)):
        tangent = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        ref = UP if abs(tangent.dot(UP))<.92 else Vector((1,0,0))
        side = tangent.cross(ref).normalized()
        radial = tangent.cross(side)
        vertices.extend(point+radius*(side*cos(tau*j/sides)+radial*sin(tau*j/sides)) for j in range(sides))
    faces = [tuple(reversed(range(sides)))]
    for i in range(len(points)-1):
        for j in range(sides):
            k = (j+1)%sides
            faces.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
    faces.append(tuple(((len(points)-1)*sides+j) for j in range(sides)))
    mesh.add(vertices,faces,finish)


def grass_tuft(mesh, seed, origin, height, stems=16, finish=0):
    rng = Random(seed)
    for i in range(stems):
        a = i*2.399963+rng.uniform(-.38,.38)
        reach = rng.uniform(.13,.43)*height
        rise = rng.uniform(.46,1.04)*height
        side = Vector((-sin(a),cos(a),0))
        ray = Vector((cos(a),sin(a),0))
        root = origin+oval(rng,.08,.055)
        # Root, crease, bend and tapered tip. Both sides remain visible when the blade turns.
        points = [root,root+.26*reach*ray+.37*rise*UP,root+.60*reach*ray+.71*rise*UP,root+reach*ray+rise*UP]
        width = rng.uniform(.014,.032)*height
        widths = [.58,1,.60,0]
        vertices = [pt+side*width*w*f + ray*(width*.31 if f==0 else 0)
                    for pt,w in zip(points[:3],widths) for f in (-1,0,1)]+[points[-1]]
        faces = [(j*3+k,(j+1)*3+k,(j+1)*3+k+1,j*3+k+1) for j in range(2) for k in range(2)]
        faces += [(6,9,7),(7,9,8)]
        mesh.add(vertices,faces,(finish+i//4)%len(mesh.materials))


def silvergrass():
    rng = Random(4318)
    mesh = MeshParts(grasses)
    stalks = MeshParts([grasses[1],seedhead,tan])
    centers=[Vector((x,y,0)) for x,y in [(-.62,.02),(-.39,.32),(-.19,-.25),(.15,.17),(.51,-.19),(.64,.24),(.12,.41)]]
    for k, center in enumerate(centers):
        grass_tuft(mesh,4321+k,center,rng.uniform(.44,.74),19,k)
        for i in range(3):
            angle = i*2.399963+k
            reach = Vector((.19*cos(angle),.16*sin(angle),rng.uniform(.65,.91)))
            root = center+oval(rng,.08,.08)
            tip = root+reach
            tube(stalks,[root,root+reach*.51+UP*.045,tip],[.010,.006,.003],4,k%2)
            for j in range(8):
                top = tip+UP*(.093+j*.017)
                leaf(stalks,top,(.15*cos(j*2.4),.15*sin(j*2.4),.068),.021,1+j%2,.018)
    mesh.finish('Fine folded meadow grass')
    stalks.finish('Silvery bent seedheads')


def daisies():
    rng = Random(510)
    ground = MeshParts([grasses[0],grasses[1],grasses[2]])
    bloom = MeshParts([flower_stem,petal, blush, pollen, sepal])
    marks=[]
    for i in range(22):
        p = oval(rng,1.22,.76)
        height = rng.uniform(.19,.66)
        angle = rng.uniform(0,tau)
        tip = p+Vector((.11*cos(angle),.11*sin(angle),height))
        tube(bloom,[p,p.lerp(tip,.56),tip],[.011,.008,.006],4)
        for j in range(4):
            scale = .106+rng.random()*.085
            a = angle+j*2.39
            leaf(ground,p+UP*height*(.20+.12*j),(scale*cos(a),scale*sin(a),scale*.43),.020,j%3)
        radius = rng.uniform(.046,.081)
        tube(bloom,[tip-UP*.016,tip+UP*.019],[radius*.32,radius*.42],8,3)
        for j in range(10):
            a = j*tau/10
            leaf(bloom,tip,(radius*cos(a),radius*sin(a),.009),radius*.19,1+(i%5==0),.008)
        if i in (2,14,19):
            marks.append(tip+UP*.047)
    for i in range(14):
        grass_tuft(ground,321+i,oval(rng,1.25,.79),rng.uniform(.17,.32),6,i)
    ground.finish('Grass and lance-shaped oxeye leaves')
    bloom.finish('Ivory oxeye and blush daisy flowers')
    for index,point in enumerate(marks):
        model.anchor('MeadowForageDaisy'+str(index),point)


def ferns():
    rng = Random(823)
    foliage = MeshParts(fern_finishes)
    stems = MeshParts([grasses[0],tan])
    for plant,(x,y,span) in enumerate([(-.35,-.18,.94),(.34,.20,1.0),(.53,-.25,.63)]):
        base = Vector((x,y,0))
        for branch in range(9):
            theta = tau*(branch+.22*plant)/9
            ray = Vector((cos(theta),sin(theta),0))
            lateral = Vector((-sin(theta),cos(theta),0))
            length = rng.uniform(.66,.93)*span
            def spine(t):
                return base+ray*(length*t**1.12)+UP*(span*(.71*sin(1.74*t)+.03*t))
            tube(stems,[spine(j*.2) for j in range(6)],[.013,.011,.010,.008,.005,.002],4,branch%2)
            for index in range(10):
                t = (index+1)/11
                width = span*(.155*sin(pi*t)**.74+.018)
                for side in (-1,1):
                    root = spine(t)+lateral*side*.014
                    leaf(foliage,root,lateral*width*side+ray*width*.43-UP*(width*.29),width*.30,(branch+index)%4,.014)
            leaf(foliage,spine(.9),ray*.16-UP*.02,.039,1,.012)
    foliage.finish('Alternating fern pinnates')
    stems.finish('Arched fern stems')


def rock(mesh, x, y, width, depth, z, height, rng, flip=False):
    sides = 12
    start = rng.uniform(-.35,.35)
    silhouette = [rng.uniform(.80,1.08) for _ in range(sides)]
    rings = [(.89,0),(.99,.16),(.90,.48),(.83,.56),(.76,.75),(.42,1)]
    vertices=[]
    for r,(scale,h) in enumerate(rings):
        for j in range(sides):
            a = tau*j/sides+start+.070*sin(r+j)
            xx = x+width*scale*silhouette[j]*cos(a)+.12*width*h
            yy = y+depth*scale*silhouette[j]*sin(a)-.08*depth*h
            ridge = (.122*sin(a*2+int(flip))+.047*cos(a*4))*h
            vertices.append((xx,yy,z+height*(h+ridge)))
    faces,finishes = [],[]
    for layer in range(len(rings)-1):
        for j in range(sides):
            k = (j+1)%sides
            faces.append((layer*sides+j,layer*sides+k,(layer+1)*sides+k,(layer+1)*sides+j))
            finishes.append(2 if layer in (0,2) and (j+int(flip)*5)%sides < 5 else int(layer<2 or j%7==1))
    mesh.add(vertices,faces+[tuple(range(5*sides,6*sides))],finishes+[0])


def limestone():
    rng=Random(3129)
    rocks=MeshParts([chalk,weathered,seam])
    clusters=[(-.54,.05,1.02,.65,0,.94),(.63,.12,.74,.58,0,.59),(.68,-.57,.53,.39,0,.38),(-.71,-.60,.53,.31,0,.29),(.33,.51,.74,.54,0,.41)]
    for i,shape in enumerate(clusters):
        rock(rocks,*shape,rng,i%2)
    for j in range(21):
        p=oval(rng,1.60,.88)
        size=rng.uniform(.055,.15)
        rock(rocks,p.x,p.y,size,size*.77,0,size*.43,rng,j%2)
    stone = rocks.finish('Folded limestone strata and stone chips',False)
    bevel=stone.modifiers.new('Water-rounded broken edges','BEVEL')
    bevel.width=.027
    bevel.segments=1
    weeds=MeshParts(grasses)
    for i,(x,y) in enumerate([(-1.1,-.56),(-.48,-.56),(.4,-.76),(.58,.55),(1.24,.25)]):
        grass_tuft(weeds,153+i,Vector((x,y,0)),.24+i*.018,9,i)
    weeds.finish('Tufts in the limestone joints')


def bank():
    rng=Random(845)
    radial=36
    rings=10
    vertices=[(0,0,.60)]
    # Irregular low bank slopes to grade, with a vertex tint that blends into the grass.
    for ring in range(1,rings+1):
        r=ring/rings
        for i in range(radial):
            a=tau*i/radial
            edge=1+.072*cos(3*a+.5)+.049*sin(5*a)
            u=r*edge
            h=.60*(1-r*r)**1.55*(1+.20*sin(a*2)*r)
            vertices.append((2.55*u*cos(a),1.86*u*sin(a),h))
    colors=[]
    for x,y,z in vertices:
        noise=.025*sin(x*5+y*2)*cos(x*2-y*5)+.016*sin(x*8+y*7)
        age=max(0,1-z/.60)
        colors.append((.22+noise+.045*age,.334+noise+.055*age,.137+noise+.033*age,1))
    faces=[(0,1+i,1+(i+1)%radial) for i in range(radial)]
    for ring in range(rings-1):
        at=1+ring*radial
        for i in range(radial):
            k=(i+1)%radial
            faces.append((at+i,at+i+radial,at+k+radial,at+k))
    soil=kit.mesh('Folded turf and gentle earth contours',vertices,faces,turf)
    color=soil.data.color_attributes.new(name='Meadow tint',type='FLOAT_COLOR',domain='POINT')
    for i,value in enumerate(colors):
        color.data[i].color=value
    grasses_on_bank=MeshParts(grasses)
    for i in range(20):
        a=rng.uniform(0,tau)
        r=rng.uniform(.18,.79)
        edge=1+.072*cos(3*a+.5)+.049*sin(5*a)
        p=Vector((2.55*r*edge*cos(a),1.86*r*edge*sin(a),.60*(1-r*r)**1.55*(1+.20*sin(a*2)*r)))
        grass_tuft(grasses_on_bank,8831+i,p,rng.uniform(.12,.31),8,i)
    grasses_on_bank.finish('Grasses rooted into the shaped earth')


def birch():
    rng=Random(61793)
    limbs=MeshParts(birch_bark)
    leaves=MeshParts(birch_leaves)
    marks=MeshParts(birch_bark)
    for index,(x,y,lean,height) in enumerate([(-.35,0,-.60,5.25),(.31,.10,.50,4.74),(.18,-.42,.13,4.24)]):
        base=Vector((x,y,0))
        centerline=[base,base+Vector((.19*lean,.05,.92)),base+Vector((.58*lean,.026,2.41)),
                    base+Vector((.86*lean,.07,height*.73)),base+Vector((lean,.13,height))]
        radii=[.175,.129,.078,.043,.008]
        tube(limbs,centerline,radii,11,index%2)
        for branch in range(9):
            a=branch*2.399963+index*1.3
            t=branch/8
            ray=Vector((cos(a),sin(a),0))
            across=Vector((-sin(a),cos(a),0))
            start=base+Vector((lean*(.43+.5*t),.04,1.91+(height-2.45)*t))
            reach=(1.4-.64*t)*rng.uniform(.71,1.15)
            elbow=start+reach*.53*ray+UP*.12
            tip=start+ray*reach+UP*rng.uniform(.25,.86)
            tube(limbs,[start,elbow,tip],[.051,.031,.005],6,2)
            for j in range(3):
                twig=tip+across*(j-1)*rng.uniform(.23,.44)-ray*rng.uniform(.1,.38)
                twig.z+=rng.uniform(.08,.44)
                tube(limbs,[elbow,elbow.lerp(twig,.56)+UP*.04,twig],[.021,.013,.003],4,2)
                for n in range(16):
                    leaf_angle=rng.uniform(0,tau)
                    reach_leaf=rng.uniform(.145,.292)
                    pos=twig+oval(rng,.35,.33)+UP*rng.uniform(-.21,.30)
                    leaf(leaves,pos,(reach_leaf*cos(leaf_angle),reach_leaf*sin(leaf_angle),rng.uniform(-.073,.071)),
                         reach_leaf*rng.uniform(.25,.43),rng.choices([0,1,2,3],[2,5,8,3])[0],rng.uniform(.01,.04))
        for i in range(18):
            section=rng.randrange(3)
            amount=rng.uniform(.11,.92)
            point=centerline[section].lerp(centerline[section+1],amount)
            radius=radii[section]*(1-amount)+radii[section+1]*amount+.003
            a=rng.uniform(0,tau)
            span=rng.uniform(.23,.8)
            pts=[point+Vector((radius*cos(a+u*span),radius*sin(a+u*span),v*.026))
                 for u,v in [(0,0),(.33,.25),(.74,.16),(1,.47),(.72,.74),(.22,.63)]]
            marks.add(pts,[tuple(range(6))],2 if i%3 else 3)
    limbs.finish('Three pale leaders and tapered birch branches',True)
    marks.finish('Fine horizontal birch bark scars')
    leaves.finish('Individually formed birch leaves')
    roots=MeshParts(grasses)
    for i in range(7):
        grass_tuft(roots,901+i,oval(rng,.83,.53),rng.uniform(.19,.30),9,i)
    roots.finish('Sheltered grasses around the birch roots')


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    grasses=[rgb('LUMA meadow grass '+str(i),color,.80) for i,color in enumerate(('63784A','7D8B51','93A66A','B0AF76'))]
    fern_finishes=[rgb('LUMA fern pinnate '+str(i),color,.67) for i,color in enumerate(('436943','59834F','6D9956','81A367'))]
    seedhead=rgb('LUMA meadow grass silver seed head','D1C79F',.82)
    tan=rgb('LUMA meadow grass honey stems','AF935D',.86)
    flower_stem=rgb('Meadow stem oxeye green','627B4A',.78)
    petal=rgb('Meadow petal warm white','F4E9C7',.67)
    blush=rgb('Meadow petal light blush','EBCDBA',.66)
    pollen=rgb('Meadow petal oxeye centre','D8AD46',.70)
    sepal=rgb('Meadow stem calyx olive','526744',.79)
    chalk=rgb('Limestone composite in warm gray','ABA999',.74)
    weathered=rgb('Exposed limestone flank','919176',.87)
    seam=rgb('Moss in limestone strata','777D4E',.93)
    turf=rgb('Meadow soil with vertex tint','FFFFFF',.88)
    tint=turf.node_tree.nodes.new('ShaderNodeVertexColor')
    tint.layer_name='Meadow tint'
    turf.node_tree.links.new(tint.outputs['Color'],turf.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    birch_bark=[rgb('Birch bark '+str(i),color,.80) for i,color in enumerate(('BDAE90','DACCB0','817969','706350'))]
    birch_leaves=[rgb('LUMA birch leaflet '+str(i),color,.72) for i,color in enumerate(('527047','66834F','869C5D','A3AB64'))]
    builders={
        'meadow-silvergrass':(silvergrass,(-5.3,-2.5,0)),
        'meadow-daisies':(daisies,(-2.5,-2.6,0)),
        'meadow-fern':(ferns,(.35,-2.5,0)),
        'meadow-limestone':(limestone,(3.45,-2.45,0)),
        'meadow-bank':(bank,(3.6,2.1,0)),
        'meadow-birch':(birch,(-3.98,2.35,0)),
    }
    assemblies=[model.assembly(name,recipe,staged) for name,(recipe,staged) in builders.items()]
    bpy.context.view_layer.update()
    for collection,root,_ in assemblies:
        foot = min((obj.matrix_world @ Vector(point)).z for obj in collection.objects if obj.type=='MESH' for point in obj.bound_box)
        for child in root.children:
            child.location.z -= foot
    surface_materials.lay_out_uvs(assemblies)
    dressed=surface_materials.dress(bpy.data.materials,packed=True)
    bpy.context.scene.name='LUMA meadow kit'
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view=area.spaces.active
        view.shading.type='MATERIAL'
        view.region_3d.view_location=(0,0,1.15)
        view.region_3d.view_distance=17
        view.region_3d.view_rotation=Vector((-5,11,-8)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'meadow-kit.blend'))
    surface_materials.disconnect(dressed)
    for collection,root,_ in assemblies:
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root)
