"""Model a silver minnow with a flexible tail and a planted clear-water reach."""

from array import array
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, exp, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector
from mathutils.noise import noise


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_shoal_creek', SOURCE/'build-alder-run.py')
creek = module_from_spec(spec)
spec.loader.exec_module(creek)
model, kit = creek.model, creek.kit
box, tube = creek.box, creek.tube
bead = model.equipment.bead
LAST = 49


def skin_texture(material):
    width,height=512,256
    pixels=array('f')
    light=(.76,.84,.737)
    back=(.227,.359,.296)
    flank=(.468,.623,.555)
    for row in range(height):
        v=row/(height-1)
        dorsal=(1+sin(v*tau))*.5
        band=exp(-((dorsal-.56)/.063)**2)
        stripe=exp(-((dorsal-.69)/.104)**2)
        for column in range(width):
            u=column/(width-1)
            filigree=abs(sin(u*40*pi + cos(v*54*pi)*.68))
            dimple=sin(u*33*tau+v*17*tau+.6*sin(v*41))
            fine=(.011*dimple+.019*filigree**8)*sin(pi*u)**.6
            smear=.022*sin(28*u+6*v)+.012*cos(87*u-15*v)
            tint=.23*stripe+.52*dorsal
            tail=.1*exp(-((u-.872)/.035)**2)
            for low,middle,upper in zip(light,flank,back):
                pigment=(low*(1-tint)+middle*tint)*(1-dorsal**5)+upper*dorsal**5
                pixels.append(max(0,min(1,pigment+.145*band+fine+smear-tail)))
            pixels.append(1)
    image=bpy.data.images.new('Brushed silver and olive minnow scales',width,height,alpha=False)
    image.pixels.foreach_set(pixels)
    image.pack()
    shader=material.node_tree.nodes.get('Principled BSDF')
    texture=material.node_tree.nodes.new('ShaderNodeTexImage')
    texture.image=image
    material.node_tree.links.new(texture.outputs['Color'],shader.inputs['Base Color'])


def swimming_mesh(name, coords, faces, finish, uv=None):
    obj=kit.mesh(name,coords,faces,finish)
    for face in obj.data.polygons:
        face.use_smooth=True
    if uv:
        layer=obj.data.uv_layers.new(name='Along the silver scales')
        for face in obj.data.polygons:
            for loop in face.loop_indices:
                row,column=divmod(obj.data.loops[loop].vertex_index,28)
                v=column/28 if column or all(index%28<14 for index in face.vertices) else 1
                layer.data[loop].uv=(uv[row],v)
    obj.shape_key_add(name='Straight')
    for name,side in (('TailLeft',1),('TailRight',-1)):
        shape=obj.shape_key_add(name=name)
        for vertex,(x,y,z) in zip(shape.data,coords):
            weight=max(0,min(1,(y+.073)/.255))
            vertex.co=(x+side*.074*weight**1.73,y-.017*weight**3,z)
        phases=((1,0),(4,0),(11,1 if side>0 else 0),(17,0),(23,1 if side<0 else 0),(29,0),
                (35,1 if side>0 else 0),(41,0),(47,1 if side<0 else 0),(LAST,0))
        for frame,value in phases:
            shape.value=value
            shape.keyframe_insert(data_path='value',frame=frame)
    return obj


def fin(membranes, root, outline, hue, rib=True):
    def append(material, vertices, faces):
        target,polygons=membranes.setdefault(material,([],[]))
        first=len(target)
        target.extend(vertices)
        polygons.extend(tuple(first+i for i in face) for face in faces)

    a=Vector(root)
    # Curved translucent membranes taper toward the tips, with soft raised rays on both faces.
    edge=list(map(Vector,outline))
    points=[tuple(a)]
    for t in (.31,.62,1):
        points.extend(tuple(a.lerp(point,t)+Vector((.004*sin(pi*t),0,0))) for point in edge)
    count=len(edge)
    faces=[(0,index+1,index+2) for index in range(count-1)]
    for row in range(2):
        faces.extend((row*count+1+i,(row+1)*count+1+i,(row+1)*count+2+i,row*count+2+i)
                     for i in range(count-1))
    append(hue,points,faces)
    if rib:
        vertices=[]
        faces=[]
        for end in edge[1:-1]:
            if (end-a).length<.008:
                continue
            for side in (-1,1):
                first=len(vertices)
                for t in (.08,.31,.62,.90):
                    u=a.lerp(end,t)+Vector((.004*sin(pi*t)+.00083*side,0,0))
                    offset=.00093*(1.1-t)
                    vertices.extend([(u.x,u.y,u.z-offset),(u.x,u.y,u.z+offset)])
                faces.extend((first+j,first+j+2,first+j+3,first+j+1) for j in (0,2,4))
        append(ray_color,vertices,faces)


def minnow():
    # Contours run from the softly tapered snout to the narrow caudal peduncle.
    rings=[
        (-.158,.003,.004,-.001),(-.149,.012,.012,.001),(-.132,.023,.022,.003),(-.111,.033,.031,.003),
        (-.079,.040,.043,.002),(-.039,.041,.044,.002),(.004,.038,.039,.001),(.045,.030,.032,.001),
        (.081,.022,.027,.002),(.113,.014,.019,.004),(.134,.010,.013,.004),(.151,.008,.010,.005)
    ]
    points=[(width*cos(tau*i/28),y,center+height*sin(tau*i/28)) for y,width,height,center in rings for i in range(28)]
    faces=[tuple(reversed(range(28)))]
    faces.extend((row*28+i,(row+1)*28+i,(row+1)*28+(i+1)%28,row*28+(i+1)%28)
                 for row in range(len(rings)-1) for i in range(28))
    faces.append(tuple(range(len(points)-28,len(points))))
    swimming_mesh('Silver scaled body with a flexible caudal peduncle',points,faces,skin,
                  [(ring[0]+.158)/.309 for ring in rings])
    membranes={}
    fin(membranes,(0,.136,.004),[(0,.150,-.009),(0,.204,-.047),(0,.218,-.042),
        (0,.192,-.015),(0,.181,.003),(0,.196,.024),(0,.222,.046),(0,.208,.048),
        (0,.158,.016),(0,.146,.012)],tail_color)
    fin(membranes,(0,.015,.039),[(0,-.027,.040),(0,-.010,.068),(0,.007,.086),
        (0,.026,.073),(0,.045,.047),(0,.066,.030)],fin_color)
    fin(membranes,(0,.064,-.020),[(0,.037,-.028),(0,.059,-.052),(0,.070,-.054),
        (0,.092,-.042),(0,.111,-.024)],fin_color)
    for side in (-1,1):
        fin(membranes,(side*.031,-.091,-.014),[(side*.037,-.082,-.017),
            (side*.064,-.053,-.031),(side*.070,-.024,-.036),(side*.056,-.025,-.035),
            (side*.043,-.044,-.030),(side*.030,-.067,-.021)],fin_color,False)
        fin(membranes,(side*.023,.013,-.026),[(side*.024,.024,-.035),
            (side*.040,.038,-.049),(side*.046,.064,-.052),(side*.027,.052,-.034)],fin_color,False)
        bead('Metallic iris on the minnow',(side*.028,-.123,.009),(.007,.012,.012),iris)
        bead('Small dark pupil',(side*.033,-.125,.010),(.004,.0074,.0074),pupil)
        bead('Glint at the edge of the iris',(side*.036,-.128,.013),(.0017,.0026,.0024),pearl)
        tube('Curved crease where the gill cover meets the scales',[
            (side*.022,-.080,.035),(side*.035,-.070,.019),(side*.040,-.070,.002),
            (side*.038,-.078,-.018),(side*.031,-.083,-.030)],.0018,crease)
        tube('Pale ridge on the edge of the gill plate',[(side*.031,-.076,.018),(side*.037,-.077,.006),
             (side*.035,-.088,-.019)],.0012,pearl)
    tube('Small curved mouth beneath the jaw',[(-.010,-.149,-.006),(0,-.158,-.007),
         (.010,-.149,-.006)],.0015,crease)
    for finish,(vertices,faces) in membranes.items():
        swimming_mesh(finish.name,vertices,faces,finish)
    model.anchor('MinnowOrigin',(0,0,0))


def eelgrass(x,y,base,seed):
    rng=Random(seed)
    vertices=[]
    faces=[]
    for index in range(13):
        lean=rng.uniform(.12,.31)
        height=rng.uniform(.10,.265)
        spin=index*2.39996
        spread=rng.uniform(.011,.027)
        root=len(vertices)
        for i in range(7):
            t=i/6
            cx=x+cos(spin)*lean*t*t
            cy=y+sin(spin)*lean*t*t
            z=base+height*sin(t*2.0)
            w=spread*(1-t*.96)
            for side in (-1,1):
                vertices.append((cx+side*sin(spin)*w,cy-side*cos(spin)*w,z))
        faces.extend((root+i,root+i+1,root+i+3,root+i+2) for i in range(0,12,2))
    obj=kit.mesh('Silky tapered ribbons of submerged pondweed',vertices,faces,pondweed)
    obj.data.materials.append(young_pondweed)
    for face in obj.data.polygons:
        face.use_smooth=True
        if face.index%17 in (2,3,6):
            face.material_index=1


def pool():
    creek.banks(162,clear_at=-1)
    creek.water_surface()
    # One continuous contoured bed blends to the ordinary creek's level at both ends.
    rows=[]
    for i in range(36):
        y=2.5-i*5/35
        rows.append([(x,y,-.541+sin(pi*i/35)*(.022+.013*noise(Vector((x*5,y*3,3.6)))+
                      .014*cos(y*3.8+x*9.2))) for x in [1.45*(j/10-1) for j in range(21)]])
    creek.grid('Sculpted fine sand ripples beneath the shoal',rows,sand)
    rng=Random(715)
    for index in range(92):
        x=rng.uniform(-1.27,1.23)
        y=rng.uniform(-2.35,2.36)
        r=rng.uniform(.034,.105)*(1+.44*abs(x))
        creek.boulder('Stream-rounded flint in the sand',(x,y,-.531),
                      (r,r*rng.uniform(.76,1.53),r*.54),2070+index,index%13==0)
    for index,(x,y) in enumerate(((-1.00,1.78),(-.66,1.43),(-1.04,.38),(-1.12,-.66),
                                  (.97,1.77),(1.07,.8),(1.14,-.22),(.97,-1.64),(-.99,-1.70),(-.51,-1.89))):
        eelgrass(x,y,-.525,752+index)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    skin=rgb('Soft satin silver fish scales','C0CEC0',.36,.30)
    skin_texture(skin)
    fin_color=rgb('Pearl and amber fin membrane','A4AC85',.42,.15)
    tail_color=rgb('Copper-olive caudal fin membrane','A79D6F',.40,.20)
    ray_color=rgb('Warm sunlit fin ray','DAC79A',.51,.12)
    iris=rgb('Golden minnow iris','D8A957',.27,.40)
    pupil=rgb('Very dark polished eye','142427',.18,.08)
    pearl=rgb('Warm pearl reflection','FFF3CF',.30,.20,.10)
    crease=rgb('Soft dusky green at the gill','45645B',.53,.08)
    creek.basalt=rgb('Limestone composite in warm gray','788A79',.78,.05)
    creek.shale=rgb('Bedded green shale','546C62',.86,.02)
    creek.seam=rgb('Pale mineral bedding on shale','A29E80',.79,.04)
    creek.moss=rgb('Woodland moss crest','7D8D5B',.93,.01)
    creek.moss_texture(creek.moss)
    creek.silt=rgb('Mossy bank soil','70825D',.96,.01)
    creek.reed=rgb('LUMA meadow grass alder sedge','89A866',.87,.01)
    creek.water=rgb('LUMA alder shoal','74A89C',.27,.10)
    water=creek.water.node_tree.nodes.get('Principled BSDF')
    water.inputs['Alpha'].default_value=.33
    creek.water.surface_render_method='DITHERED'
    sand=rgb('Scalloped sand in the alder shallows','A99879',.86,.06)
    pondweed=rgb('LUMA alder pondweed mature','547653',.60,.04)
    young_pondweed=rgb('LUMA alder pondweed young','7C965F',.62,.03)
    scene=bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps='LUMA Alder clear-water shoal',LAST,24
    fish_asset=model.assembly('alder-minnow',minnow,(0,0,0))
    pool_asset=model.assembly('alder-shoal-pool',pool,(0,-4.5,0))
    creek.source.surface_materials.lay_out_uvs([pool_asset])
    model.studio()
    camera=scene.camera
    camera.location=(.52,-.45,.30)
    camera.rotation_euler=(Vector((0,.018,0))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=.56
    ground=next(obj for obj in bpy.data.collections['Daylit transit product studio'].objects if obj.type=='MESH')
    ground.location.z=-.17
    scene.render.resolution_x,scene.render.resolution_y=1180,820
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-shoal.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        scene.frame_set(10)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
