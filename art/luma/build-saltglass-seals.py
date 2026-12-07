"""Sculpt a harbor seal, skin its resting motions and build its tidal ledge."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
import numpy as np
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('seal_terrain', SOURCE/'build-saltglass-headland.py')
shore = module_from_spec(spec)
spec.loader.exec_module(shore)
spec = spec_from_file_location('seal_anatomy', SOURCE/'build-windward-hare.py')
anatomy = module_from_spec(spec)
spec.loader.exec_module(anatomy)
model, kit = shore.model, shore.kit
smooth, sections = anatomy.smooth, anatomy.sections

BODY = (
    (-.938,.009,.308,.008),(-.915,.068,.312,.043),(-.864,.111,.325,.077),
    (-.774,.143,.367,.110),(-.682,.158,.384,.128),(-.566,.157,.356,.126),
    (-.443,.178,.290,.145),(-.308,.231,.249,.188),(-.130,.282,.248,.220),
    (.075,.286,.241,.218),(.233,.253,.213,.192),(.388,.195,.170,.150),
    (.524,.127,.129,.107),(.651,.075,.090,.063),(.744,.045,.067,.038),(.782,.006,.063,.006),
)
BONES = {
    'SealPelvis': ((0,.177,.170),None),
    'SealChest': ((0,-.225,.229),'SealPelvis'),
    'SealNeck': ((0,-.430,.273),'SealChest'),
    'SealHead': ((0,-.619,.361),'SealNeck'),
    'SealTail': ((0,.509,.103),'SealPelvis'),
    'SealForeL': ((-.163,-.310,.122),'SealChest'),
    'SealForeR': ((.163,-.310,.122),'SealChest'),
    'SealHindL': ((-.030,.683,.058),'SealTail'),
    'SealHindR': ((.030,.683,.058),'SealTail'),
}
SEAT = 1.087
rng = Random(63139)


def pelt():
    length, width = 768, 640
    v,u = np.mgrid[0:1:complex(0,length),0:1:complex(0,width)]
    dorsal = np.sin(u*tau)
    rng = np.random.default_rng(17671)
    broad = .035*np.sin(tau*(3*v+u)) + .031*np.cos(tau*(5*u-6*v))
    silver = np.array((.603,.583,.545))
    pearl = np.array((.755,.727,.662))
    slate = np.array((.300,.334,.351))
    coat = np.broadcast_to(silver,(length,width,3)).copy()
    def mix(target, amount):
        amount = np.clip(amount,0,1)[...,None]
        coat[:] = coat*(1-amount) + np.asarray(target)*amount
    mix(pearl,np.clip(-dorsal*1.15+.21,0,1))
    mix(slate,.74*np.clip((dorsal+.08)*1.1,0,1)*(.80+.20*np.sin(pi*v)))
    muzzle = np.clip((.19-v)*6.3,0,1)*(1-.47*np.clip(dorsal,0,1))
    mix((.783,.750,.690),muzzle*.58)
    cells = np.zeros_like(v)
    freckles = np.zeros_like(v)
    for _ in range(285):
        x,y = rng.uniform(0,1), rng.uniform(.077,.99)
        span,reach = rng.uniform(.0045,.017),rng.uniform(.006,.024)
        dx = (u-x+.5)%1-.5
        dy = v-y
        angle = np.arctan2(dy/reach,dx/span)
        shape = ((dx+dy*.18)/span)**2 + (dy/reach)**2
        rim = 1.0+.24*np.sin(3*angle+x*tau)+.18*np.sin(7*angle-y*tau)
        spot = np.clip((rim-shape)*2.85,0,1)*rng.uniform(.40,1.0)
        cells = np.maximum(cells,spot)
        freckles = np.maximum(freckles,np.clip((rim*1.48-shape)*1.30,0,1)*.36)
    visibility = np.clip(.58+dorsal*.48,.30,1)
    mix((.343,.321,.305),freckles*visibility)
    mix((.187,.224,.235),cells*visibility*.75)
    grain = rng.normal(0,.035,(length,width))
    silk = grain*.46 + np.roll(grain,1,0)*.30 + np.roll(grain,2,0)*.16
    coat += (broad+silk)[...,None]
    roughness = np.clip(.51+freckles*.10+silk*1.5,0,1)
    dx = (np.roll(silk,1,1)-np.roll(silk,-1,1))*.66
    dy = (np.roll(silk,1,0)-np.roll(silk,-1,0))*.34
    axis = np.dstack((dx,dy,np.ones_like(dx)))
    normals = .5+.5*axis/np.linalg.norm(axis,axis=-1,keepdims=True)
    animation_surface = kit.material('Silver-gray harbor seal pelt','928C80',.50)
    tree = animation_surface.node_tree
    shader = tree.nodes['Principled BSDF']
    shader.inputs['Coat Weight'].default_value = .16
    shader.inputs['Coat Roughness'].default_value = .27
    def image_texture(name, pixels, linear):
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = shore.packed_image(name,pixels,linear)
        return node.outputs['Color']
    tree.links.new(image_texture('Saltglass mottled seal coat',coat,False),shader.inputs['Base Color'])
    tree.links.new(image_texture('Seal wet and dry roughness',np.repeat(roughness[...,None],3,axis=2),True),shader.inputs['Roughness'])
    normal = tree.nodes.new('ShaderNodeNormalMap')
    normal.inputs['Strength'].default_value = .48
    tree.links.new(image_texture('Short seal coat normal',normals,True),normal.inputs['Color'])
    tree.links.new(normal.outputs['Normal'],shader.inputs['Normal'])
    return animation_surface


def rig_for_seal():
    armature = bpy.data.armatures.new('Saltglass seal anatomy')
    rig = bpy.data.objects.new('SaltglassSealSkeleton',armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(position,parent) in BONES.items():
        bone = armature.edit_bones.new(name)
        bone.head = position
        bone.tail = (position[0],position[1]+.135,position[2])
        if parent:
            bone.parent = armature.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.show_in_front = True
    return rig


def skin(rig, obj, weights):
    groups = {}
    for index,influences in enumerate(weights):
        for joint,weight in influences:
            if weight <= .0001:
                continue
            if joint not in groups:
                groups[joint] = obj.vertex_groups.new(name=joint)
            groups[joint].add([index],weight,'REPLACE')
    modifier = obj.modifiers.new('Seal skin deformation','ARMATURE')
    modifier.object = rig
    modifier.use_deform_preserve_volume = True
    obj.parent = rig


def continuous_mesh(name, rows, sides, rig, weights, reverse=False):
    vertices = [point for row in rows for point in row]
    polygons = [tuple(reversed(range(sides)))]
    for i in range(len(rows)-1):
        polygons.extend((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j) for j in range(sides))
    polygons.append(tuple(range(len(vertices)-sides,len(vertices))))
    if reverse:
        polygons = [tuple(reversed(poly)) for poly in polygons]
    obj = kit.mesh(name,vertices,polygons,coat)
    uv = obj.data.uv_layers.new(name='Coat unwrap')
    for face in obj.data.polygons:
        face.use_smooth = True
        for corner in face.loop_indices:
            row,angle = divmod(obj.data.loops[corner].vertex_index,sides)
            if angle == 0 and 0 < face.index < len(polygons)-1 and (face.index-1)%sides == sides-1:
                angle = sides
            uv.data[corner].uv = (angle/sides,row/(len(rows)-1))
    skin(rig,obj,weights)
    return obj


def body_weights(y):
    for start,finish,a,b in ((-.765,-.530,'SealHead','SealNeck'),(-.54,-.290,'SealNeck','SealChest'),
                             (-.20,.268,'SealChest','SealPelvis'),(.424,.681,'SealPelvis','SealTail')):
        if y < finish:
            t = smooth(start,finish,y)
            return [(a,1-t),(b,t)]
    return [('SealTail',1)]


def sculpt_body(rig):
    rings,weights = [],[]
    sides = 60
    for y,radius,z,half_height in sections(BODY,6):
        ring = []
        for j in range(sides):
            a = tau*j/sides
            v = sin(a)
            x = radius*cos(a)*(1+.026*sin(4*a+y*13))
            height = z + half_height*v
            # Keep the weight-bearing belly broad where it meets the stone.
            floor = .020 + .016 * (abs(x)/.30)**3
            ring.append((x,y,max(floor,height)))
        rings.append(ring)
        weights.extend([body_weights(y)]*sides)
    continuous_mesh('Continuous neck, muzzle and resting torso',rings,sides,rig,weights,reverse=True)


def fin(rig, side, rear):
    if rear:
        profile = ((.032,.672,.077,.047,.031),(.098,.741,.079,.078,.026),
                   (.148,.836,.079,.116,.023),(.169,.916,.072,.107,.018),
                   (.193,.977,.064,.076,.014),(.219,1.023,.059,.005,.003))
        name,parent = 'SealHind','SealTail'
    else:
        profile = ((.141,-.303,.122,.052,.056),(.221,-.272,.098,.084,.049),
                   (.309,-.223,.065,.077,.034),(.397,-.159,.049,.058,.022),
                   (.439,-.086,.041,.037,.016),(.476,-.046,.044,.004,.003))
        name,parent = 'SealFore','SealChest'
    joint = name+('L' if side<0 else 'R')
    sides = 32
    rings,weights = [],[]
    rows = list(sections(profile,6))
    for index,(x,y,z,half_width,half_height) in enumerate(rows):
        ring = []
        t = index/(len(rows)-1)
        for j in range(sides):
            a = tau*j/sides
            ridge = (.20*cos(a*6+t*1.7)+.15*cos(a*4))*smooth(.36,.93,t)
            ring.append((side*(x + cos(a)*half_width*(.82 if rear else .46)),
                         y + cos(a)*half_width*(-.55 if rear else .85),
                         z + sin(a)*half_height*(1+ridge)))
        rings.append(ring)
        share = smooth(0,.43,t)
        weights.extend([[(parent,1-share),(joint,share)]]*sides)
    continuous_mesh(('Rear webbed flipper ' if rear else 'Tapered foreflipper ')+joint[-1],rings,sides,rig,weights,reverse=side>0)


def head_part(rig, name, location, scale, material, turn=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,location=location,rotation=(0,0,turn))
    obj = kit.add(name,bpy.context.object,material)
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    skin(rig,obj,[[('SealHead',1)]]*len(obj.data.vertices))
    return obj


def whisker(rig, name, points, start, material):
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions = '3D'
    data.resolution_u = 8
    data.bevel_resolution = 1
    data.bevel_depth = start
    spline = data.splines.new('BEZIER')
    spline.bezier_points.add(len(points)-1)
    for index,(p,co) in enumerate(zip(spline.bezier_points,points)):
        p.co = co
        p.handle_left_type = p.handle_right_type = 'AUTO'
        p.radius = max(.12,1-index/len(points))
    obj = bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')
    skin(rig,obj,[[('SealHead',1)]]*len(obj.data.vertices))


def face(rig):
    head_part(rig,'Soft triangular seal nose',(0,-.925,.332),(.067,.030,.030),nose)
    for side in (-1,1):
        head_part(rig,'Cream whisker cushion',(side*.041,-.888,.294),(.062,.056,.035),muzzle,side*.27)
        head_part(rig,'Sealed nostril',(side*.029,-.948,.341),(.018,.008,.007),shadow,side*.26)
        x,y,z = side*.119,-.749,.421
        head_part(rig,'Slate eyelid rim',(x,y,z),(.026,.043,.033),lid,side*.35)
        head_part(rig,'Polished dark harbor seal eye',(x+side*.014,y-.008,z+.001),(.022,.033,.025),eye,side*.35)
        whisker(rig,'Raised upper lid rim',[(x+side*.017,y-.036,z+.007),(x+side*.020,y-.024,z+.023),
                (x+side*.025,y,z+.027),(x+side*.017,y+.026,z+.014)],.006,lid)
        whisker(rig,'Downturned muzzle seam',[(0,-.939,.284),(side*.043,-.922,.272),(side*.092,-.878,.271),
                (side*.103,-.835,.284)],.007,lid)
        for i in range(8):
            row,column = divmod(i,4)
            a = (side*(.058+.011*column),-.929+.015*column,.284+.019*row)
            length = .13+.033*column+.035*row+rng.uniform(-.012,.012)
            b = (a[0]+side*length*.51,a[1]-.029+.028*column,a[2]+.019-.013*row)
            c = (a[0]+side*length,a[1]-.064+.049*column,a[2]-.033+.015*column)
            whisker(rig,'Tapered muzzle whisker',[a,b,c],.0031,silver)
        head_part(rig,'Tiny external ear opening',(side*.148,-.609,.412),(.006,.009,.007),lid)


def resting_motion(rig):
    rig.animation_data_create()
    for bone in rig.pose.bones:
        bone.rotation_mode = 'XYZ'
    def bell(t,start,peak,settle,end):
        return smooth(start,peak,t)*(1-smooth(settle,end,t))
    for frame in range(1,337):
        t = (frame-1)/24
        lift = bell(t,2.1,3.57,6.75,8.2)
        second_look = bell(t,9.05,10.8,11.23,12.62)
        turn = bell(t,3.36,5.19,6.03,7.46) - .67*second_look
        stretch = bell(t,5.49,6.32,6.83,7.83)
        breath = sin(t*tau/4.25)*sin(pi*t/14)**2
        controls = {
            'SealPelvis': ((0,0,0),(1,1,1+.014*breath)),
            'SealChest': ((-.041*lift,0,.029*turn),(1+.021*breath,1,1+.044*breath)),
            'SealNeck': ((-.392*lift-.198*second_look,-.088*turn,.242*turn),(1,1,1)),
            'SealHead': ((-.145*lift-.198*second_look,-.121*turn,.211*turn),(1,1,1)),
            'SealTail': ((-.058*stretch,.050*stretch,0),(1,1,1)),
            'SealForeL': ((.10*stretch,-.36*stretch,-.31*stretch),(1,1,1)),
            'SealForeR': ((.10*stretch,.26*stretch,.26*stretch),(1,1,1)),
            'SealHindL': ((-.041*stretch,-.25*stretch,-.14*stretch),(1,1,1)),
            'SealHindR': ((-.041*stretch,.21*stretch,.18*stretch),(1,1,1)),
        }
        fin_lifts = {'SealForeL': .091, 'SealForeR': .072, 'SealHindL': .071, 'SealHindR': .078}
        for name,(rotation,scale) in controls.items():
            bone = rig.pose.bones[name]
            bone.rotation_euler, bone.scale = rotation,scale
            bone.keyframe_insert('rotation_euler',frame=frame)
            if name in ('SealPelvis','SealChest'):
                bone.keyframe_insert('scale',frame=frame)
            if name in fin_lifts:
                bone.location.z = fin_lifts[name]*stretch
                bone.keyframe_insert('location',index=2,frame=frame)
    rig.animation_data.action.name = 'Breathe and listen'


def seal():
    rig = rig_for_seal()
    sculpt_body(rig)
    for side in (-1,1):
        fin(rig,side,False)
        fin(rig,side,True)
    face(rig)
    resting_motion(rig)
    return rig


def stone_outcrop(name,x,y,w,d,height,phase,flat=False):
    sides = 46
    levels = ((0,.72),(.12,.87),(.21,.95),(.31,.89),(.43,.97),(.54,1.0),(.58,.95),
              (.65,.94),(.78,.82),(.83,.85),(.94,.77),(1,.67))
    vertices,polygons = [],[]
    for k,(rise,ratio) in enumerate(levels):
        for i in range(sides):
            a = tau*i/sides
            width = ratio*(1+.064*cos(a*3+phase)+.054*sin(a*5+phase*.6)+.026*sin(a*11-k*.3))
            z = height*(rise + min(rise,1-rise)*(.09*cos(a*3+phase)+.02*sin(k+a*10)))
            if k == len(levels)-1 and not flat:
                z += .06 * height * cos(a*2+phase)
            vertices.append((x+w*width*cos(a)/2,y+d*width*sin(a)/2,z))
    polygons.append(tuple(reversed(range(sides))))
    for row in range(len(levels)-1):
        polygons.extend((row*sides+j,row*sides+(j+1)%sides,(row+1)*sides+(j+1)%sides,(row+1)*sides+j) for j in range(sides))
    polygons.append(tuple(range(len(vertices)-sides,len(vertices))))
    obj = kit.mesh(name,vertices,polygons,marble)
    for material in (wet,shale,fleck):
        obj.data.materials.append(material)
    for face in obj.data.polygons:
        row = max(0,(face.index-1)//sides)
        face.material_index = 1 if row < 5 else (2 if row in (5,8) else 3 if row in (6,9) else 0)
    shore.dress_mesh(obj,.67)
    return obj


def barnacle(x,y,z,scale,angle):
    points = []
    for ring,radius in enumerate((.48,.37,.21,.115)):
        for i in range(7):
            a = tau*i/7+angle
            points.append((x+scale*radius*cos(a),y+scale*radius*sin(a),z+scale*(0,.26,.42,.30)[ring]))
    faces = [(i+row*7,(i+1)%7+row*7,(i+1)%7+(row+1)*7,i+(row+1)*7) for row in range(3) for i in range(7)]
    faces.append(tuple(range(21,28)))
    obj = kit.mesh('Open calcite barnacle shell',points,faces,shell)
    obj.data.materials.append(shadow)
    obj.data.polygons[-1].material_index = 1


def rock_ledge():
    stone_outcrop('Layered tidal bench with a flat haul-out crown',0,0,3.52,2.69,SEAT,.94,True)
    stone_outcrop('Broken tawny bedding beyond the seal ledge',-1.29,.44,1.02,1.23,.73,3.4)
    stone_outcrop('Wet flint foot at the mouth of the inlet',1.25,-.65,1.08,1.03,.68,2.55)
    for x,y,w,d,h,a in ((-1.68,-.44,.62,.72,.46,4),(.91,.91,.96,.81,.58,1.98),
                        (-.73,-1.13,1.06,.66,.61,3.32),(.51,-1.21,.76,.58,.49,3.23)):
        stone_outcrop('Fractured limestone around the tide margin',x,y,w,d,h,a)
    for center in ((1.26,-.63,.683),(-1.35,.45,.737),(-.78,-1.09,.619),(.84,.93,.592)):
        for _ in range(12):
            x,y,z = center
            barnacle(x+rng.uniform(-.16,.16),y+rng.uniform(-.12,.12),z-.008,rng.uniform(.038,.077),rng.random()*tau)
    for x,y,z in ((-1.18,.47,.735),(-1.66,.47,.728),(.99,-.66,.68),(.88,.89,.59),(-.68,-1.079,.615)):
        for _ in range(7):
            length = rng.uniform(.086,.20)
            angle = rng.random()*tau
            tip = (x+sin(angle)*length,y+cos(angle)*length,z+.045+rng.random()*.04)
            mid = ((x+tip[0])*.5,(y+tip[1])*.5,z+.041)
            blade = kit.mesh('Forked olive rockweed frond',[(x,y,z),(mid[0]-.025,mid[1],mid[2]),tip,
                (mid[0]+.025,mid[1],mid[2])],[(0,1,2,3)],rockweed)
            blade.modifiers.new('Thin leathery blade','SOLIDIFY').thickness = .004


def studio_tide():
    material = kit.material('Studio tide surface','437B79',.26,.20)
    tree = material.node_tree
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 34
    noise.inputs['Detail'].default_value = 2
    coordinates = tree.nodes.new('ShaderNodeTexCoord')
    tree.links.new(coordinates.outputs['Object'],noise.inputs['Vector'])
    bump = tree.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .18
    bump.inputs['Distance'].default_value = .039
    tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'],tree.nodes.get('Principled BSDF').inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,.58))
    kit.add('Studio water at the harbor tide line',bpy.context.object,material)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = kit.material
    coat = pelt()
    nose = mat('Wet smoky seal nose','524947',.30)
    muzzle = mat('Pale warm muzzle guard hairs','AAA298',.68)
    eye = mat('Glazed dark brown seal eyes','261E1A',.13)
    lid = mat('Charcoal eyelid skin','555552',.49)
    silver = mat('Silvery keratin whiskers','D3CBBD',.45)
    shadow = mat('Shadow inside the soft nostrils and shells','262828',.66)
    marble,wet,shale,fleck,*_ = shore.terrain_finishes()
    shell = mat('Cream calcite and limpet shells','CEC7AC',.78)
    rockweed = mat('Glazed coastal olive rockweed','557356',.51)
    scene = bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end = 'LUMA Saltglass seals',24,337
    model.assembly('saltglass-seal-ledge',rock_ledge,(0,0,0))
    wildlife = model.assembly('saltglass-harbor-seal',seal,(-.30,-.06,SEAT))
    model.studio()
    studio_tide()
    focus = Vector((-.068,-.083,.91))
    scene.camera.location = (3.34,-5.14,2.60)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 4.65
    scene.render.resolution_x,scene.render.resolution_y = 1560,1120
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-seals.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        wildlife[1].rotation_euler.z = -.49
        scene.frame_set(130)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            focus = Vector((-.47,-.41,1.39))
            scene.camera.location = (2.65,-3.05,2.11)
            scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale = 2.43
            scene.render.filepath = args[1]
            bpy.ops.render.render(write_still=True)
