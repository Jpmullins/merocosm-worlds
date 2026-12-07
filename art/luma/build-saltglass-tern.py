"""Sculpt and animate the Saltglass tern with layered, solid flight feathers."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_tern_modeling', SOURCE / 'build-lantern-court.py')
source = module_from_spec(spec)
spec.loader.exec_module(source)
model, kit = source.model, source.kit
tube = source.tube


def closed_loft(name, rows, material, pigment=None):
    sides = len(rows[0])
    vertices = [point for row in rows for point in row]
    faces = [tuple(reversed(range(sides)))]
    for j in range(len(rows)-1):
        for i in range(sides):
            a, b = j*sides+i, j*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.append(tuple(range((len(rows)-1)*sides,len(vertices))))
    obj = kit.mesh(name,vertices,faces,material)
    if pigment:
        secondary, choose = pigment
        for mat in secondary:
            obj.data.materials.append(mat)
        for j in range(len(rows)-1):
            for i in range(sides):
                obj.data.polygons[j*sides+i+1].material_index = choose(j,i)
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(mesh,faces=list(mesh.faces))
    mesh.to_mesh(obj.data)
    mesh.free()
    return obj


def body():
    profiles = [(-.275,.060,.010,.014),(-.253,.062,.033,.032),(-.225,.068,.050,.052),
                (-.193,.067,.058,.061),(-.155,.050,.059,.059),(-.118,.027,.056,.048),
                (-.075,.009,.073,.058),(-.023,.001,.090,.074),(.034,-.002,.088,.073),
                (.096,.000,.074,.058),(.155,.011,.054,.039),(.207,.020,.034,.024),
                (.250,.024,.019,.013),(.265,.026,.008,.008)]
    sides = 32
    rows = [[(w*cos(tau*i/sides),y,z+h*sin(tau*i/sides)) for i in range(sides)] for y,z,w,h in profiles]

    def pigment(j,i):
        upper = sin(tau*(i+.5)/sides)
        if j < 5 and upper > .12 + .20*(j==4):
            return 1 if upper>.42 or i%3 else 2
        if j >= 6 and upper > .44:
            return 3 if upper>.61 else 4
        return 0

    closed_loft('Continuous sculpted cap, cheek, shoulder and breast',rows,ivory,([ink,slate,silver,fog],pigment))


def bill():
    profiles = [(-.362,.038,.001,.002),(-.339,.041,.008,.005),(-.315,.045,.012,.009),
                (-.280,.051,.017,.012),(-.259,.053,.018,.013)]
    rows = [[(w*cos(tau*i/20),y,z+h*sin(tau*i/20)) for i in range(20)] for y,z,w,h in profiles]
    closed_loft('Tapered terracotta bill with a darker tip',rows,vermillion,([warm_ink],lambda j,i:int(j==0)))
    for s in (-1,1):
        tube('Fine lower mandible seam',[(s*.016,-.268,.050),(s*.013,-.296,.045),
             (s*.008,-.327,.041),(s*.003,-.350,.039)],.0019,warm_ink)


def bead(name, position, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=position)
    obj = kit.add(name,bpy.context.object,material)
    obj.scale=scale
    return obj


def face():
    for s in (-1,1):
        bead('Scalloped slate eye surround',(s*.048,-.218,.082),(.011,.015,.014),slate)
        bead('Warm pearl iris rim',(s*.054,-.224,.083),(.006,.011,.0105),ash)
        bead('Gloss black cornea',(s*.059,-.224,.084),(.0045,.0092,.0093),eye)
        bead('Small opal corneal highlight',(s*.062,-.227,.088),(.0016,.0021,.0019),ivory)


def feather(name, start, end, width, camber, material, pigment=None):
    start, end = Vector(start), Vector(end)
    span = end-start
    cross = Vector((-span.y,span.x,0)).normalized()
    ribs = ((0,.27),(.11,.56),(.30,.89),(.49,1),(.68,.89),(.83,.64),(.94,.32),(1,.035))
    rings = []
    for t, opening in ribs:
        center = start.lerp(end,t)
        center.z += camber*sin(pi*t)
        rings.append([center + cross*(width*opening*cos(tau*i/8)/2) +
                      Vector((0,0,(.0011+.0018*sin(pi*t))*sin(tau*i/8))) for i in range(8)])
    colored = None if pigment is None else ([pigment],lambda j,i:int(j>=5))
    return closed_loft(name,rings,material,colored)


def wing_blade(side, sections):
    rows=[]
    for x, front, rear, rise, depth in sections:
        rows.append([(side*x,(front+rear)/2-(rear-front)/2*cos(tau*i/20),
                      rise+depth*sin(tau*i/20)) for i in range(20)])
    closed_loft('Swept lifting surface with a pale underwing',rows,silver,
                ([ivory,fog],lambda j,i:1 if i>=10 else 2 if j==0 else 0))


def wrist(side):
    def point(x,y,z): return (side*x,y,z)
    wing_blade(side,[(.270,-.071,.079,.019,.011),(.318,-.050,.088,.015,.009),
                    (.359,-.024,.078,.017,.006),(.398,.006,.084,.022,.005),(.449,.044,.073,.030,.002)])
    tips = [(.558,.102),(.546,.134),(.516,.163),(.480,.181),(.439,.185),(.397,.185),(.358,.171)]
    for i,(x,y) in enumerate(tips):
        root_x = .298+(6-i)*.019
        feather('Slender overlapping outer primary',point(root_x,-.033+i*.003,.029-i*.0016),
                point(x,y,.021-.003*i),.041+.002*i,.010,silver if i>1 else fog,ink if i<5 else slate)
        feather('Short pale primary covert',point(root_x,-.031+i*.003,.034-i*.0011),
                point((x+root_x)*.50,.048+i*.008,.032-i*.0013),.031,.004,ivory if i%3==0 else fog)


def shoulder(side):
    def point(x,y,z): return (side*x,y,z)
    wing_blade(side,[(.049,-.120,.088,.005,.027),(.110,-.120,.096,.013,.021),
                  (.171,-.108,.100,.019,.016),(.224,-.088,.096,.023,.012),(.279,-.066,.084,.019,.010)])
    for i in range(10):
        x=.063+i*.022
        feather('Soft overlapping secondary feather',point(x,-.063+i*.001,.008+i*.0014),
                point(x+.056,.190-.0038*i+.008*sin(i*.85),-.010+i*.002),.050-i*.0015,.009,
                fog if i%3==0 else silver,slate if i in (6,8) else None)
        feather('Short silver covert over the secondary quills',point(x,-.080+i*.001,.034),
                point(x+.050,.062-.002*i,.023+i*.001),.036,.005,ivory if i%4==0 else fog)
    name = 'Left' if side<0 else 'Right'
    hand=model.component('Tern'+name+'Wrist',point(.275,-.025,.021),lambda:wrist(side))
    return hand


def tail():
    for side in (-1,1):
        for index in range(5):
            feather('Forked tail streamer' if index==4 else 'Overlaid tail feather',
                    (side*(.013+index*.007),.170,.026-index*.001),
                    (side*(.021+index*.025),.294+.046*index,.029+index*.005),
                    .046 if index<4 else .032,.006,ivory if index<3 else fog,slate if index==4 else None)


def tucked_feet():
    for side in (-1,1):
        x=side*.031
        tube('Small terracotta folded leg',[(x,.082,-.041),(x,.111,-.064),(x,.149,-.053)],.008,vermillion)
        for finger in (-1,0,1):
            end=(x+finger*.009,.179-abs(finger)*.004,-.051)
            tube('Narrow folded toe',[(x,.145,-.054),(x+finger*.005,.164,-.054),end],.0037,vermillion)
            tube('Dark tip of the folded toe',[end,(end[0],end[1]+.005,end[2]-.001)],.0025,warm_ink)


def bake_flight_feather_colors():
    name = 'Tern feather pigments'
    plumage = kit.material('Tern feather surface','FFFFFF',.75)
    nodes = plumage.node_tree.nodes
    pigments = nodes.new('ShaderNodeVertexColor')
    pigments.layer_name = name
    plumage.node_tree.links.new(pigments.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    for anchor in ('TernLeftShoulder','TernRightShoulder','TernTail'):
        for obj in bpy.data.objects[anchor].children_recursive:
            if obj.type != 'MESH':
                continue
            mesh = obj.data
            colors = mesh.color_attributes.new(name,'BYTE_COLOR','CORNER')
            palette = [mat.diffuse_color[:] for mat in mesh.materials]
            for polygon in mesh.polygons:
                color = palette[polygon.material_index]
                for corner in polygon.loop_indices:
                    colors.data[corner].color = color
                polygon.material_index = 0
            mesh.materials.clear()
            mesh.materials.append(plumage)


def bird():
    body()
    bill()
    face()
    tucked_feet()
    model.anchor('TernBodyCenter',(0,0,0))
    tail_rig=model.component('TernTail', (0,.157,.023),tail)
    plane=[(1,.035),(4,.42),(7,-.47),(10,.40),(13,-.44),(16,.32),(19,-.29),
           (23,.074),(29,.036),(37,.089),(47,.052),(58,.019),(65,.035)]
    for side in (-1,1):
        label='Left' if side<0 else 'Right'
        initial=set(bpy.context.collection.objects)
        hand=shoulder(side)
        upper=model.anchor('Tern'+label+'Shoulder',(side*.053,-.026,.006))
        model.attach(upper,[obj for obj in bpy.context.collection.objects
                           if obj!=upper and obj not in initial and not obj.parent])
        model.keys(upper,'rotation_euler',[(frame,(0,-side*(angle-.035),side*.054*angle)) for frame,angle in plane])
        model.keys(hand,'rotation_euler',[(frame,(.11*angle,side*.49*(angle-.035),-side*.24*angle)) for frame,angle in plane])
    model.keys(tail_rig,'rotation_euler',[(frame,(.16*(angle-.035),0,.046*sin((frame-1)*tau/64))) for frame,angle in plane])
    bake_flight_feather_colors()


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pigment=kit.material
    ivory=pigment('Tern matte ivory plumage','EEE8DA',.71)
    fog=pigment('Tern silver-white coverts','CACDCB',.78)
    silver=pigment('Tern soft oyster-gray mantle','A7B3B7',.77)
    slate=pigment('Tern cool storm-gray quills','526371',.78)
    ink=pigment('Tern satin charcoal cap and wing tips','232F39',.64)
    warm_ink=pigment('Tern dark oxblood bill tip','582C34',.53)
    vermillion=pigment('Tern coral beak and tucked feet','C56956',.57)
    ash=pigment('Tern warm ivory eye ring','EBDCC8',.62)
    eye=pigment('Tern obsidian cornea','151E25',.16)
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='Low tide flight',24,65
    model.assembly('saltglass-tern',bird,(0,0,.35))
    model.studio()
    sweep = next(obj for obj in bpy.context.collection.objects if obj.type=='MESH')
    sweep.data.materials[0] = pigment('Hazy inlet studio sweep','83A6AD',.82)
    scene.camera.data.ortho_scale=1.37
    scene.camera.location=(.95,-2.19,1.31)
    focus=Vector((0,.019,.338))
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x,scene.render.resolution_y=1490,995
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-tern.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        scene.frame_set(29)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            scene.frame_set(4)
            scene.camera.data.ortho_scale=1.26
            scene.camera.location=(.75,-2.39,.821)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
