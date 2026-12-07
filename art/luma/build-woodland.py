"""Author Woodland understory assets and their lower-detail fleet-view meshes."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_woodland_modeling',SOURCE/'build-meadow-kit.py')
meadow = module_from_spec(spec)
spec.loader.exec_module(meadow)
model, kit = meadow.model, meadow.kit
MeshParts, UP, tube, leaf, grass_tuft = meadow.MeshParts, meadow.UP, meadow.tube, meadow.leaf, meadow.grass_tuft


def ribbed_berry(mesh, point, length, width, phase, finish, rings=4):
    vertices, faces = [], []
    for index in range(rings):
        t = index/(rings-1)
        radius=(.26+.74*sin(pi*t))*width
        for side in range(8):
            angle=phase+side*tau/8
            vertices.append(point + Vector((radius*cos(angle),radius*sin(angle),t*length)))
    faces.append(tuple(reversed(range(8))))
    for index in range(rings-1):
        row=index*8
        faces.extend((row+j,row+(j+1)%8,row+8+(j+1)%8,row+8+j) for j in range(8))
    faces.append(tuple((rings-1)*8+j for j in range(8)))
    mesh.add(vertices,faces,finish)


def petal(mesh, base, angle, length, width, finish):
    ray=Vector((cos(angle),sin(angle),0))
    side=Vector((-ray.y,ray.x,0))
    points=[base,base+ray*length*.44-side*width*.66+UP*length*.08,
            base+ray*length*.88-side*width*.73+UP*length*.31,
            base+ray*length+UP*length*.62,
            base+ray*length*.73+side*width*.64+UP*length*.45,
            base+ray*length*.37+side*width*.52+UP*length*.21,
            base+ray*length*.63+UP*length*.37]
    mesh.add(points,[(6,i,(i+1)%6) for i in range(6)],finish)


def lupines(detail=True):
    rng=Random(71830)
    foliage = MeshParts(lupine_leaves)
    flowers = MeshParts(lupine_petals)
    stems = MeshParts([lupine_leaves[1]])
    sites=[(-.88,-.16,.72),(-.55,.41,.87),(-.43,-.34,1.15),(-.03,.21,1.41),
           (.21,-.44,.95),(.50,.40,1.08),(.72,-.09,.99),(1.00,.16,.72),
           (-.72,.09,.87),(.35,.08,1.13),(-.22,.48,.82),(.74,.47,.66)]
    for index,(x,y,height) in enumerate(sites):
        base=Vector((x,y,0))
        lean=Vector((.07*sin(index*1.32),.105*cos(index*2.4),0))
        def stem(t):
            return base+lean*t*t+UP*height*t
        tube(stems,[stem(t) for t in (0,.23,.51,.79,1)],[.012,.010,.008,.005,.003],6 if detail else 4)
        for level in range(4 if detail else 2):
            t=.13+.13*level if detail else .14+.27*level
            angle=level*2.39996+index*.49
            reach=.15+.10*rng.random()
            tip=stem(t)+reach*Vector((cos(angle),sin(angle),.45))
            tube(stems,[stem(t),stem(t).lerp(tip,.6)+UP*.014,tip],[.007,.005,.002],4)
            for fraction in (-.80,-.39,0,.38,.76):
                a=angle+fraction
                length=reach*(1-.35*abs(fraction))
                leaf(foliage,tip,(cos(a)*length,sin(a)*length,.048),length*.143,(index+level)%3,.032)
                if detail:
                    leaf(stems,tip,(cos(a)*length*.80,sin(a)*length*.80,.032),.004,0,.007)
        for row in range(12 if detail else 6):
            t=.61+.37*row/(11 if detail else 5)
            scale=(.045+.025*(1-t))*(1.24-.56*(t-.61)/.37)
            petals=5 if detail else 3
            for point in range(petals):
                angle=point*tau/petals+row*.91+index*.2
                petal_root=stem(t)+Vector((cos(angle)*.010,sin(angle)*.010,0))
                petal(flowers,petal_root,angle,scale*1.3,scale*.92,(index//3+row//4)%4)
                if detail:
                    petal(flowers,petal_root+Vector((cos(angle)*.044,sin(angle)*.044,.017)),angle,scale*.43,scale*.43,3)
    foliage.finish('Palmate lupine leaves with folded leaflets')
    stems.finish('Slender flower spires and pale veins')
    flowers.finish('Pea flowers and violet apex blossoms')
    if detail:
        for index, point in enumerate([(-.49,-.28,1.10),(-.04,.17,1.38),(.51,.42,1.06)],1):
            model.anchor('MeadowForage' + str(index),point)


def juniper(detail=True):
    rng=Random(4270)
    bark = MeshParts(wood_bark)
    foliage = MeshParts(juniper_tips)
    fruit = MeshParts(juniper_berries)
    for index,(x,y,z,total) in enumerate([(-1.10,.12,.055,1.13),(0,.37,.071,1.36),(.78,-.31,.03,1.08),(.21,-.68,.043,.83)]):
        root=Vector((x,y,z))
        for branch in range(8 if detail else 5):
            a=branch*2.39996+index*.92
            ray=Vector((cos(a),sin(a),0))
            width=Vector((-ray.y,ray.x,0))
            reach=total*rng.uniform(.40,.90)
            height=total*rng.uniform(.20,.57)
            elbow=root+ray*reach*.51+UP*height*.24
            tip=root+ray*reach+UP*height
            tube(bark,[root,elbow,tip],[.056,.026,.007],6 if detail else 4,branch%3)
            for twig in range(9 if detail else 5):
                t=.28+.69*twig/(8 if detail else 4)
                start=elbow.lerp(tip,t)
                sign=1 if twig%2 else -1
                sprig=ray*(.13+.08*(1-t))+width*(sign*.15)+UP*.11
                end=start+sprig
                for layer in range(3 if detail else 2):
                    tip_part=start.lerp(end,.25+.36*layer)
                    for side in (-1,1):
                        leaf(foliage,tip_part,sprig*.7+side*width*(.090-.016*layer),
                             .036-.005*layer,(branch+layer+index)%3,.014)
                if twig in (2,5) or detail and twig%4==3:
                    ribbed_berry(fruit,start+sprig*.74,.052,.031,rng.random(),branch%3,4 if detail else 3)
                    if detail:
                        ribbed_berry(fruit,start+sprig*.61+width*.04,.044,.027,twig,(branch+1)%3)
    bark.finish('Low forked juniper branches')
    foliage.finish('Overlapping blue-green scale-leaf sprays')
    fruit.finish('Slate berries with waxed seams')


def mushroom(mesh, stem, center, radius, finish):
    ribbed_berry(stem,center,.11,.018,.3,0)
    points = [center+Vector((sin(a)*radius*r,cos(a)*radius*r,z)) for r,z in ((.42,.095),(1,.12),(.74,.17),(.04,.185))
              for a in (tau*i/10 for i in range(10))]
    faces=[(r*10+i,r*10+(i+1)%10,(r+1)*10+(i+1)%10,(r+1)*10+i) for r in range(3) for i in range(10)]
    faces.append(tuple(30+i for i in range(10)))
    mesh.add(points,faces,finish)


def fallen_log(detail=True):
    rng=Random(6814)
    bark, wood, mosses, caps, stems = MeshParts(wood_bark),MeshParts(inside_wood),MeshParts(woodland_floor),MeshParts(mushroom_caps),MeshParts(mushroom_stems)
    sides=36 if detail else 15
    rings=[(-2.28,-.12,.48,.49),(-1.87,-.072,.51,.47),(-1.30,.012,.49,.45),
           (-.57,.11,.47,.42),(.19,.17,.43,.37),(.91,.11,.41,.34),(1.55,-.05,.38,.31),(2.02,-.17,.39,.28)]
    def vertex(row, side, extra=0):
        x,y,z,radius=rings[row]
        a=side*tau/sides
        width=(radius+extra)*(1+.09*sin(a*5+row*.35)+.026*cos(13*a))
        return Vector((x+.073*sin(a*4+row*.52),y+width*cos(a),z+width*sin(a)))
    points=[vertex(row,i) for row in range(len(rings)) for i in range(sides)]
    faces, finishes = [], []
    for row in range(len(rings)-1):
        for i in range(sides):
            nxt=(i+1)%sides
            faces.append((row*sides+i,row*sides+nxt,(row+1)*sides+nxt,(row+1)*sides+i))
            finishes.append(2 if i%9==0 else ((i*(101+row%2))//3)%3)
    bark.add(points,faces,finishes)
    for row, side in ((1,4),(3,11),(5,3)):
        angle=side*tau/15
        root=vertex(row,angle*sides/tau)
        end=root+Vector((.34,.41*cos(angle),.43+.13*sin(angle)))
        tube(bark,[root,root.lerp(end,.59)+UP*.06,end],[.135,.114,.076],10 if detail else 6,1)
        tube(wood,[end-UP*.008,end+UP*.018],[.067,.05],10 if detail else 6,1)
    for row,direction in ((0,-1),(7,1)):
        x,y,z,radius=rings[row]
        count=9 if detail else 4
        cuts=[]
        for layer in range(count):
            k=1-.74*(layer/(count-1))
            for i in range(sides):
                rim=vertex(row,i)
                tr=sin(i*3.7+layer*.71)*.023
                cuts.append((rim.x+.018*direction+layer*.025*(-direction),
                             y+(rim.y-y)*(k+tr),z+(rim.z-z)*(k+tr)))
        faces=[(layer*sides+i,layer*sides+(i+1)%sides,(layer+1)*sides+(i+1)%sides,(layer+1)*sides+i)
               for layer in range(count-1) for i in range(sides)]
        if row==0:
            faces=[tuple(reversed(f)) for f in faces]
        wood.add(cuts,faces,[layer%3 for layer in range(count-1) for _ in range(sides)])
        dark_center=(x-.24*direction,y,z)
        points=cuts[-sides:]+[dark_center]
        wood.add(points,[(i,(i+1)%sides,sides) if row else ((i+1)%sides,i,sides) for i in range(sides)],3)
    if detail:
        for i in range(sides):
            if i%3 == 0:
                trace=[vertex(row,i+.16,.012) for row in range(len(rings))]
                tube(bark,trace,[.012,.011,.010,.013,.009,.011,.012,.010],4,2)
    for k in range(30 if detail else 12):
        row=1+k%6
        angle = rng.uniform(.25,2.85) / tau*sides
        p=vertex(row,angle,.012)
        angle=rng.uniform(0,tau)
        for j in range(5 if detail else 3):
            ray=Vector((cos(angle+j),sin(angle+j),.17))
            leaf(mosses,p+Vector((.026*j,0,0)),ray*rng.uniform(.08,.17),.084,(row+j)%3,.019)
    for index,(x,y,size) in enumerate([(-1.57,.42,.115),(-1.43,.52,.102),(-1.23,.58,.082),(.45,-.19,.094),(.65,-.18,.127),(.77,-.17,.10)]):
        mushroom(caps,stems,Vector((x,y,.58 if index<3 else .63)),size,index%2)
    for index,(x,y) in enumerate([(-1.81,-.48),(-1.11,-.52),(.23,-.62),(1.66,.33),(1.95,-.38)]):
        grass_tuft(mosses,119+index,Vector((x,y,0)),.23+index*.019,9 if detail else 4,index)
    bark.finish('Layered bark and broken branches',False)
    wood.finish('Concentric heartwood and hollowed end grain',False)
    mosses.finish('Green moss fans and young woodland grasses')
    caps.finish('Fanned ochre mushroom caps')
    stems.finish('Ivory stems under the mushroom caps')


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    lupine_leaves=[rgb('LUMA woodland leaf lupine '+str(i),color,.63) for i,color in enumerate(('597E50','789959','9BAB71'))]
    lupine_petals=[rgb('LUMA woodland leaf petal '+str(i),color,.57) for i,color in enumerate(('8679B1','6D5E9B','9F81BD','DBABC7'))]
    juniper_tips=[rgb('LUMA woodland needle '+str(i),color,.73) for i,color in enumerate(('446B5E','5C8473','769581'))]
    juniper_berries=[rgb('Juniper waxed seed cone '+str(i), color,.42) for i,color in enumerate(('47657D','718198','68788B'))]
    wood_bark=[rgb('Ridged weathered bark '+str(i),color,.89) for i,color in enumerate(('675743','786652','4F493A'))]
    inside_wood=[rgb('Alder heartwood outer','AF926C',.68),rgb('Ash service joinery','C19F77',.66),
                 rgb('Alder porous grain','947B5E',.73),rgb('Old wood hollow shade','514332',.92)]
    woodland_floor=[rgb('LUMA woodland leaf moss '+str(i),color,.85) for i,color in enumerate(('748650','5D7449','88995B'))]
    mushroom_caps=[rgb('Milk cap outer','B89666',.61),rgb('Ochre fan fruiting body','DABA82',.61)]
    mushroom_stems=[rgb('Dusty mushroom gill','E0CCA8',.77)]
    scene=bpy.context.scene
    scene.name='LUMA Woodland understory'
    builders=[('woodland-lupine',lupines,(-2.50,-.28,0)),('woodland-juniper',juniper,(2.00,1.34,0)),
              ('woodland-fallen-log',fallen_log,(1.0,-1.96,0))]
    assemblies=[model.assembly(name,build,location) for name,build,location in builders]
    distant=[model.assembly(name+'-overview',lambda:build(False),(0,0,0)) for name,build,_ in builders]
    for collection,_,_ in distant:
        collection.hide_viewport=collection.hide_render=True
    surface_materials.lay_out_uvs(assemblies+distant)
    model.studio()
    scene.camera.location=(7.3,-15.8,10.5)
    focus=Vector((.05,-.40,.62))
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=9.7
    scene.render.resolution_x,scene.render.resolution_y=1500,940
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'woodland.blend'),compress=True)
    if '--' in sys.argv and (output := sys.argv[sys.argv.index('--')+1:]):
        dressing=surface_materials.dress(bpy.data.materials)
        scene.render.filepath=output[0]
        bpy.ops.render.render(write_still=True)
        surface_materials.disconnect(dressing)
    for collection,root,_ in distant:
        collection.hide_viewport=False
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root)
