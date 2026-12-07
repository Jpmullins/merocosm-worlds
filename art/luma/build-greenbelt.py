"""Author three placeable greenbelt assemblies and render the original Blender models."""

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

spec = spec_from_file_location('luma_greenbelt_modeling',SOURCE/'build-meadow-kit.py')
meadow = module_from_spec(spec)
spec.loader.exec_module(meadow)
model, kit = meadow.model, meadow.kit
MeshParts, UP = meadow.MeshParts, meadow.UP
tube, leaf, grass_tuft = meadow.tube, meadow.leaf, meadow.grass_tuft
slab = model.slab


def canopy(mesh, center, radii, phase, finish, ribs=10):
    rx, ry, rz = radii
    rings = (0.13,0.58,1,0.89,0.53,0.10)
    steps = (-1.0,-.64,-.11,.49,.86,1)
    points = []
    for index,(scale,height) in enumerate(zip(rings,steps)):
        for side in range(ribs):
            angle = side*tau/ribs + index*.143
            lobes = 1+.16*sin(angle*3+phase)+.097*cos(angle*5-phase*.6)
            points.append(center+Vector((cos(angle)*rx*scale*lobes + (height+.1)*.11*rx,
                                         sin(angle)*ry*scale*lobes,
                                         rz*(height+.21*sin(angle*2+phase)*scale))))
    faces = [tuple(reversed(range(ribs)))]
    for index in range(len(rings)-1):
        row = index*ribs
        faces.extend((row+i,row+(i+1)%ribs,row+ribs+(i+1)%ribs,row+ribs+i) for i in range(ribs))
    faces.append(tuple((len(rings)-1)*ribs+i for i in range(ribs)))
    colors = [0]+[(finish + (index//ribs>=3) + (index%7==0)) % len(mesh.materials) for index in range(len(faces)-2)]+[finish]
    mesh.add(points,faces,colors)


def wind_pine(detail=True):
    rng = Random(7374)
    trunks, crowns, needles, undergrowth = MeshParts(bark),MeshParts(pines),MeshParts(pines),MeshParts(grass)
    for index,(x,y,height,lean) in enumerate([(-1.47,.53,6.7,.72),(.71,.22,8.80,1.32),(1.99,-.89,4.9,1.0)]):
        base = Vector((x,y,0))
        def stem(t):
            return base+Vector((-lean*.25*sin(pi*t)+lean*t*t,-.18*t*sin(t*3.2),height*t))
        tube(trunks,[stem(t) for t in (0,.11,.29,.43,.62,.79,.92,1)],
             [height*f for f in (.034,.025,.019,.015,.011,.008,.004,.0018)],10,index%2)
        for root_index in range(5 if detail else 0):
            angle = (root_index+.18*index)*tau/5
            end = base + Vector((.44*cos(angle),.44*sin(angle),.035))
            tube(trunks,[base+UP*.22,base.lerp(end,.54)+UP*.11,end],[.11,.071,.014],5,1)
        for branch in range(11 if detail else 8):
            t = .35+(.055 if detail else .075)*branch
            angle = branch*2.39996 + index*.82
            direction = Vector((cos(angle),sin(angle),0))
            breadth = height * (.235-.126*t)*rng.uniform(.78,1.24)
            start = stem(t)
            elbow = start+direction*breadth*.53+UP*(.07*height)
            tip = start+direction*breadth+Vector((.27,0,.065*height))
            tube(trunks,[start,elbow,tip],[height*.014,height*.007,.010],6,(branch+index)%2)
            cross = Vector((-sin(angle),cos(angle),0))
            for j in range(3 if detail else 2):
                center = tip+direction*(.35*j)+cross*(j-1)*breadth*.51+UP*(.055*j)
                canopy(crowns,center,(breadth*.63,breadth*.442,height*.063),.39*branch+.62*j,(branch+j)%3,12 if detail else 7)
                spray = Random(7411 + index*1401 + branch*49 + j)
                for leaf_index in range(22 if detail else 0):
                    a=leaf_index*2.39996 + branch
                    ray=Vector((cos(a),sin(a),spray.uniform(.11,.39)))
                    reach=spray.uniform(.67,1.04)
                    root=center+Vector((ray.x*breadth*.625*reach,ray.y*breadth*.446*reach,
                        height*(.034 + .023*(1-reach)) + spray.uniform(-.16,.16)))
                    for twig in range(3):
                        needle=ray+spray.uniform(-.42,.42)*cross+UP*(twig*.18)
                        leaf(needles,root+UP*(twig*.017),needle*spray.uniform(.11,.24),.023 + twig*.007,
                             (leaf_index+twig+branch)%3,.021)
        canopy(crowns,stem(.98)+Vector((.12,0,.07)),(.76,.61,.43),index,1)
    for i in range(12 if detail else 0):
        x=(i%6-2.5)*.71
        y=((i//6)*2-1)*(.82+.16*cos(i*1.92))
        grass_tuft(undergrowth,3913+i,Vector((x,y,0)),rng.uniform(.22,.50),14,i)
    trunks.finish('Forked coastal pine trunks and exposed rootwork')
    crowns.finish('Compressed foliage shelves with broken silhouettes')
    if detail:
        needles.finish('Individual pine needle sprays around the canopy edge')
        undergrowth.finish('Ground cover at the foot of the exposed pines')


def copper_grove(detail=True):
    rng = Random(4934)
    trunks, crowns, margins, undergrowth = MeshParts(bark),MeshParts(copper),MeshParts(copper),MeshParts(grass)
    for index,(x,y,height,lean) in enumerate([(-1.70,-.74,5.7,-.34),(.01,.60,7.45,.50),(1.71,-.73,6.57,.26)]):
        base = Vector((x,y,0))
        def stem(t):
            return base+Vector((lean*t*t,.11*t*sin(t*3.5),height*t))
        tube(trunks,[stem(t) for t in (0,.15,.33,.52,.72,.92,1)],[height*f for f in (.028,.023,.016,.012,.007,.004,.001)],9,1)
        for limb in range(10 if detail else 8):
            a=limb*2.39996+index*.91
            ray=Vector((cos(a),sin(a),0))
            perp=Vector((-sin(a),cos(a),0))
            t=.42+limb*(.056 if detail else .071)
            spread=(1-.54*t)*height*.34*rng.uniform(.81,1.09)
            root=stem(t)
            elbow=root+ray*spread*.46+UP*(height*.094)
            tip=root+ray*spread+UP*(height*.142)
            tube(trunks,[root,elbow,tip],[height*.011,height*.005,.008],5,0)
            for j in range(3 if detail else 2):
                c=tip-perp*(j-1)*spread*.39+UP*(.21*j)
                canopy(crowns,c,(spread*.53,spread*.458,height*.068),limb*.62+j*.44,(index+2*limb+j)%4,11 if detail else 7)
                for k in range(28 if detail else 0):
                    a=k*2.39996+limb*.32
                    blade=Vector((cos(a),sin(a),.2*sin(k*.82)))
                    reach=rng.uniform(.70,1.06)
                    root=c+Vector((blade.x*spread*.52*reach,blade.y*spread*.457*reach,
                                  height*(.025+.055*(1-reach))+rng.uniform(-.22,.25)))
                    leaf(margins,root,blade*rng.uniform(.16,.35),.089,(limb+k)%4,.052)
                    leaf(margins,root+UP*.07,(blade+perp*.47)*rng.uniform(.15,.23),.066,(limb+k+1)%4,.037)
        canopy(crowns,stem(1),(.67,.59,.63),index+.2,2)
    for i in range(12 if detail else 0):
        x=(i%6-2.5)*.68
        y=((i//6)*2-1)*(.82+.17*sin(i*1.79))
        grass_tuft(undergrowth,1331+i,Vector((x,y,0)),rng.uniform(.18,.39),12,i)
    trunks.finish('Lean hornbeam trunks with branching collars')
    crowns.finish('Layered honey and copper leaf clusters')
    if detail:
        margins.finish('Leaf silhouettes along the grove margins')
        undergrowth.finish('Soft understory along the copperleaf rootline')


def limestone_bluff(detail=True):
    rng = Random(3155)
    sediment = MeshParts([chalk,weathered,shale,moss])
    tufts = MeshParts(grass)
    # Long, slightly tilted fracture seams run through the group.
    for i,(x,y,w,d,h) in enumerate([(-2.11,.28,1.96,1.23,2.35),(0.63,.40,2.1,1.34,2.01),
                                   (2.22,-.34,1.44,.96,1.52),(-.26,-.92,1.46,.92,.91),
                                   (-2.12,-1.22,1.12,.76,.83),(1.78,1.14,1.60,.85,1.19)]):
        facings = (0,.15,.20,.33,.48,.54,.65,.71,.76,1)
        count = 11
        vertices = []
        for layer,rise in enumerate(facings):
            reach = (1.02,.98,.99,.87,.83,.82,.84,.76,.76,.51)[layer]
            for side in range(count):
                angle = side*tau/count+i*.106+sin(layer*.74+side)*.058
                width = reach*(1+.102*sin(side*2.213+i)+.11*cos(side*4+i*.2))
                xx=x+cos(angle)*w*width+rise*.31
                yy=y+sin(angle)*d*width+.12*rise
                zz=h*rise+.069*sin(side*2+i)*rise+.22*cos(angle+.23)*rise
                vertices.append((xx,yy,zz))
        faces,colors=[],[]
        for layer in range(len(facings)-1):
            for side in range(count):
                nxt=(side+1)%count
                faces.append((layer*count+side,layer*count+nxt,(layer+1)*count+nxt,(layer+1)*count+side))
                colors.append(2 if layer in (1,4) else 3 if layer in (6,8) and (side+i)%7<3 else (side+i+layer)%6==0)
        faces.append(tuple((len(facings)-1)*count+i for i in range(count)))
        sediment.add(vertices,faces,colors+[0])
    for i in range(26 if detail else 0):
        x = rng.uniform(-3.9,3.7)
        y = rng.choice((rng.uniform(-2.15,-1.65),rng.uniform(1.57,2.12)))
        grit = rng.uniform(.095,.37)
        meadow.rock(sediment,x,y,grit,grit*.72,0,grit*.53,rng,i%2)
        if i%2:
            grass_tuft(tufts,2621+i,Vector((x,y,0)),rng.uniform(.18,.42),12,i)
    shape = sediment.finish('Exposed chalk layers, shale interbeds and moss joints',False)
    if detail:
        bevel = shape.modifiers.new('Weathered ledge edges','BEVEL')
        bevel.width,bevel.segments = .033,1
        tufts.finish('Wind-swept grasses at the limestone edge')


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    bark = [rgb('Fissured alder bark '+str(index),color,.86) for index,color in enumerate(('665747','887158'))]
    pines = [rgb('LUMA greenbelt crown pine '+str(index),color,.77) for index,color in enumerate(('375D4B','4B7051','668663'))]
    copper = [rgb('LUMA greenbelt crown copperleaf '+str(index),color,.79) for index,color in enumerate(('596F43','7B884D','96894D','A88553'))]
    grass = [rgb('LUMA meadow grass greenbelt '+str(index),color,.82) for index,color in enumerate(('648658','7F985A','8A9D69'))]
    chalk = rgb('Fine mineral aggregate','B4AF9E',.79)
    weathered = rgb('Light mineral pre-cast material','ACA590',.80)
    shale = rgb('Limestone composite in warm gray','817968',.86)
    moss = rgb('Moss of the limestone fracture','728058',.91)
    scene=bpy.context.scene
    scene.name='LUMA Greenbelt'
    assemblies = [model.assembly('wind-pine-copse',wind_pine,(-8.25,1.8,0)),
                  model.assembly('copperleaf-grove',copper_grove,(7.1,2.0,0)),
                  model.assembly('stratified-limestone',limestone_bluff,(0,-3.4,0))]
    distant = [model.assembly(name+'-overview',lambda: make(False),(0,0,0)) for name,make in [
        ('wind-pine-copse',wind_pine),('copperleaf-grove',copper_grove),('stratified-limestone',limestone_bluff)
    ]]
    for collection,_,_ in distant:
        collection.hide_viewport = collection.hide_render = True
    surface_materials.lay_out_uvs(assemblies + distant)
    model.studio()
    scene.camera.location=(15,-35,20)
    focus=Vector((0,0,3.52))
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=28.9
    scene.render.resolution_x,scene.render.resolution_y=1560,970
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'greenbelt.blend'),compress=True)
    if '--' in sys.argv and (output := sys.argv[sys.argv.index('--')+1:]):
        dressing = surface_materials.dress(bpy.data.materials)
        scene.render.filepath=output[0]
        bpy.ops.render.render(write_still=True)
        surface_materials.disconnect(dressing)
    for collection,root,_ in distant:
        collection.hide_viewport = False
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root)
