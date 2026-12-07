"""Author two alder silhouettes and a fern with matching geometry for aerial views."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_grove_modeling',SOURCE/'build-meadow-kit.py')
meadow = module_from_spec(spec)
spec.loader.exec_module(meadow)
MeshParts, model, kit = meadow.MeshParts, meadow.model, meadow.kit
UP = Vector((0,0,1))


class Bark(MeshParts):
    def __init__(self, material):
        super().__init__([material])
        self.uvs = []

    def limb(self, line, radii, sides, phase=0, flutes=.09):
        path = [Vector(point) for point in line]
        points, faces = [], []
        dist, circum = 0, max(.10,tau*radii[0]/.78)
        guide = UP if abs((path[-1]-path[0]).normalized().z)<.85 else Vector((1,0,0))
        for i,(point,radius) in enumerate(zip(path,radii,strict=True)):
            tangent = (path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
            side = tangent.cross(guide).normalized()
            radial = tangent.cross(side).normalized()
            if i:
                dist += (point-path[i-1]).length
            for j in range(sides):
                angle = tau*j/sides
                edge = radius*(1+flutes*cos(angle*5+phase)+flutes*.5*sin(angle*8+phase*.1+i*.7))
                points.append(point+edge*(side*cos(angle)+radial*sin(angle)))
                self.uvs.append((j/sides,dist/1.75,circum, phase*.071))
        for i in range(len(path)-1):
            for j in range(sides):
                k = (j+1)%sides
                faces.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
        faces.extend([tuple(reversed(range(sides))),tuple((len(path)-1)*sides+j for j in range(sides))])
        self.add(points,faces)

    def finish(self, name, smooth=True):
        obj = super().finish(name,smooth)
        uvs = obj.data.uv_layers.new(name='Bark wrap')
        for face in obj.data.polygons:
            coords = [self.uvs[obj.data.loops[i].vertex_index] for i in face.loop_indices]
            seam = len(coords)==4 and max(u for u,_,_,_ in coords)-min(u for u,_,_,_ in coords)>.6
            for i,(u,v,circum,offset) in zip(face.loop_indices,coords,strict=True):
                uvs.data[i].uv = ((u+int(seam and u<.1))*circum+offset,v+offset)
        return obj


def direction(angle):
    return Vector((cos(angle),sin(angle),0))


def leaf(mesh, origin, heading, length, pitch, tone, detail):
    forward, side = direction(heading)+UP*pitch,direction(heading+pi/2)
    n = forward.cross(side).normalized()
    if not detail:
        points = [origin,origin+length*(forward*.37+side*.39),origin+length*forward,
                  origin+length*(forward*.39-side*.41),origin+length*(forward*.49+n*.087)]
        mesh.add(points,[(4,i,(i+1)%4) for i in range(4)],tone)
        return
    outline = [(0,0),(.14,.247),(.26,.400),(.43,.449),(.60,.385),(.76,.276),(.87,.193),(1,0)]
    outline += [(u,-v*.93) for u,v in reversed(outline[1:-1])]
    points = [origin+length*(u*forward+v*side+n*(.04*sin(u*pi)+.07*u*u)) for u,v in outline]
    points.append(origin+length*(forward*.49+n*.11))
    mesh.add(points,[(len(outline),i,(i+1)%len(outline)) for i in range(len(outline))],tone)


def spray(mesh, seed, center, ray, limit, detail):
    rng = Random(seed)
    for i in range(10 if detail else 2):
        phase = i*2.399963+rng.uniform(-.39,.39)
        point = center + meadow.oval(rng,limit*.69,limit*.68)+UP*rng.uniform(-.37,.42)*limit
        angle = phase + ray
        length = rng.uniform(.157,.279) if detail else rng.uniform(.47,.71)
        leaf(mesh,point,angle,length,rng.uniform(-.38,.50),rng.choices((0,1,2),(3,7,6))[0],detail)


def alder(seed, stems, detail=True):
    bark = Bark(trunk if detail else distant_trunk)
    leaves = MeshParts(alder_leaves)
    catkins = MeshParts([catkin])
    rng = Random(seed)
    for leader,(x,y,lean_x,lean_y,height,base_radius,branch_count) in enumerate(stems):
        ground, lean = Vector((x,y,0)),Vector((lean_x,lean_y,0))
        turn = rng.uniform(0,tau)
        def main(t):
            return ground + UP*(height*t) + lean*(t*t) + direction(turn+1.9*t)*(.19*sin(pi*t))

        positions = (0,.031,.097,.19,.34,.53,.72,.86,1) if detail else (0,.076,.33,.63,.85,1)
        radii = [max(.009,base_radius*(1-t)**.88*(1+.48*max(0,1-t*15))) for t in positions]
        bark.limb([main(t) for t in positions],radii,17 if detail else 8,turn)
        for root in range(6):
            a = turn+tau*root/6
            radial = direction(a)
            stretch = rng.uniform(.39,.83)*(base_radius/.28)**.62
            points = [ground+UP*.38+radial*base_radius*.24,ground+UP*.16+radial*stretch*.54,
                      ground+UP*.063+radial*stretch*.90,ground+UP*.026+radial*stretch]
            if detail or root%2==0:
                bark.limb(points,[base_radius*.42,.077,.041,.009],8 if detail else 4,turn,.18)

        for index in range(branch_count):
            u = index / (branch_count-1)
            a = index*2.399963+turn+rng.uniform(-.22,.22)
            ray, side = direction(a), direction(a+pi/2)
            root = main(.27+.68*u)
            reach = (1.88-.99*u)*rng.uniform(.78,1.27)*(height/7.1)**.49
            lift = (.50+.34*u)*rng.uniform(.72,1.19)
            elbow = root+ray*(.46*reach)+UP*(lift*.34)+side*.12
            tip = root+ray*reach+UP*lift+side*rng.uniform(-.17,.17)
            back = root.lerp(elbow,.49)+UP*.03
            branch_radius = base_radius*(.36-.24*u)*rng.uniform(.89,1.11)
            if detail:
                bark.limb([root,back,elbow,elbow.lerp(tip,.63),tip],[branch_radius,branch_radius*.72,branch_radius*.51,.018,.004],9,a)
            else:
                bark.limb([root,elbow,tip],[branch_radius,branch_radius*.49,.004],4,a)

            for fork in range(6):
                t = .19+fork*.126
                sway = -1 if fork%2 else 1
                anchor = elbow.lerp(tip,t)
                spread = reach*(.34-.14*t)*rng.uniform(.84,1.21)
                rise = rng.uniform(.14,.45)
                bud = anchor + spread*side*sway+UP*rise+ray*spread*.58
                if detail:
                    bark.limb([anchor,anchor.lerp(bud,.56),bud],[.021,.010,.003],5,a,.04)
                elif fork%3==1:
                    continue
                for k in range(2 if detail else 1):
                    locus = anchor.lerp(bud,.35+k*.56 if detail else .69)
                    spray(leaves,seed+leader*14591+index*715+fork*35+k,locus,a,.36+(1-u)*.19,detail)
                if detail and fork==4 and index%3 == 0:
                    for k in range(2):
                        p = bud+side*.062*k
                        meadow.tube(catkins,[p,p-UP*.076,p-UP*(.158+.022*k)],[.009,.024,.011],7)
            spray(leaves,seed+leader*545+index*31,tip,a,.46,detail)
        for i in range(5):
            spray(leaves,seed+leader*167+i*39,main(.92+i*.015)+direction(i*2.39)*(.27-i*.027),i*.75,.31,detail)

    bark.finish('Root flares, tapered leaders and branching bark')
    leaves.finish('Rounded toothed alder leaf sprays')
    if detail and catkins.vertices:
        catkins.finish('Short amber catkins on outer branches')


def lady_fern(detail=True):
    seed = Random(8851)
    green = MeshParts(fern_greens)
    stems = MeshParts([fern_stem])
    spores = MeshParts([fern_spore])
    for index in range(16):
        phase = index*2.399963+seed.uniform(-.21,.21)
        ray, across = direction(phase), direction(phase+pi/2)
        length = seed.uniform(.67,1.17) if index<12 else seed.uniform(.36,.59)
        height = seed.uniform(.51,.97) if index<12 else seed.uniform(.37,.63)
        def spine(t):
            return ray*length*(.12*t+.88*t*t)+UP*(height*sin(t*2.52))
        line = [spine(i/12) for i in range(13)]
        if detail:
            meadow.tube(stems,line,[.0135-.010*i/12 for i in range(13)],5)
        for row in range(13 if detail else 7):
            t = .18 + row*(.062 if detail else .124)
            center = spine(t)
            width = .204*length*sin(pi*t)**.72+.013
            for sign in (-1,1):
                spread = across*sign*width+ray*width*.49
                if not detail:
                    meadow.leaf(green,center,spread+UP*.011,width*.42,row%3,.021)
                    continue
                base = center+across*sign*.007
                for i in range(4):
                    p = base+spread*(.14+i*.185)+UP*.023*i/3
                    stroke = (across*sign*.45+ray*.79+UP*.18)*(width*(.53-i*.109))
                    meadow.leaf(green,p,stroke,width*(.163-i*.031),(row+i)%3,.009)
                meadow.leaf(green,base,spread*.83- ray*.031+UP*.022,.020,row%3,.022)
                if sign==1 and index%3==0 and row%3==1:
                    for k in range(2):
                        p = base+spread*(.35+k*.24)+UP*.008
                        spores.add([p+ray*.008,p+across*.009,p-ray*.007,p-across*.008],[(0,1,2,3)])
        meadow.leaf(green,spine(.90),spine(1)-spine(.90),.026,2,.016)
    green.finish('Arching fronds with individually cut pinnules')
    if detail:
        stems.finish('Dark rachises curving away from the crown')
        spores.finish('Sienna sori along the fern pinnae')


SILVER = [(0,0,-.28,.23,7.17,.275,17)]
COPPICE = [(-.21,.12,-.73,-.42,5.16,.172,10),(.19,-.08,.72,-.09,5.96,.198,12),(.02,.31,-.07,.82,5.43,.155,10)]


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    trunk = rgb('Riven alder bark','857862',.86,.01)
    distant_trunk = rgb('Distant alder bark','776B56',.86,.01)
    alder_leaves = [rgb('LUMA woodland leaf alder '+str(i),tint,.65) for i,tint in enumerate(('4C7546','6B9453','90AB65'))]
    fern_greens = [rgb('LUMA fern pinnate alder understory '+str(i),tint,.68) for i,tint in enumerate(('43804D','609951','8EAF60'))]
    fern_stem = rgb('Olive alder fern rachis','6F7846',.80)
    fern_spore = rgb('Ochre fern sori','A77542',.76)
    catkin = rgb('Amber alder catkin','A48442',.83)
    builders = [('silver-alder',lambda full: alder(8171,SILVER,full),(-2.26,.55,0)),
                ('alder-coppice',lambda full: alder(4813,COPPICE,full),(2.12,1.09,0)),
                ('woodland-lady-fern',lady_fern,(.42,-2.17,0))]
    for name,build,location in builders:
        model.assembly(name,lambda:build(True),location)
        overview, _, _ = model.assembly(name+'-overview',lambda:build(False),(0,0,0))
        overview.hide_viewport = overview.hide_render = True
    model.studio()
    scene = bpy.context.scene
    scene.name = 'LUMA Alder Grove'
    scene.camera.location = (6.4,-16.9,8.3)
    focus = Vector((0,-.08,3.73))
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 11.24
    scene.render.resolution_x,scene.render.resolution_y = 1500,1220
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-grove.blend'),compress=True)
    if '--' in sys.argv and (outputs := sys.argv[sys.argv.index('--')+1:]):
        meadow.surface_materials.dress(bpy.data.materials)
        scene.render.filepath = outputs[0]
        bpy.ops.render.render(write_still=True)
        if len(outputs)>1:
            scene.camera.location = (3.23,-5.42,2.69)
            focus = Vector((.42,-2.17,.39))
            scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale = 2.66
            scene.render.resolution_x,scene.render.resolution_y = 1200,900
            scene.render.filepath = outputs[1]
            bpy.ops.render.render(write_still=True)
