"""Author the compact LUMA survey aircraft for single and fleet views."""

from importlib.util import module_from_spec, spec_from_file_location
from json import dumps, loads
from math import cos, pi, sin
from pathlib import Path
from struct import pack, unpack_from
from subprocess import run
from tempfile import TemporaryDirectory
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_campus_modeling', SOURCE / 'build-campus.py')
campus = module_from_spec(spec)
spec.loader.exec_module(campus)
kit = campus.kit
box, disc, letters = kit.box, kit.disc, campus.letters
ROTOR_PIVOTS = [(-.65,-.49,.088),(.65,-.49,.088),(-.60,.49,.097),(.60,.49,.097)]


def cowling(name, cross_sections, mat, detail):
    sides = 24 if detail else 12
    rows = [[(width*cos(2*pi*i/sides), y, mid+height*sin(2*pi*i/sides)) for i in range(sides)]
            for y,mid,width,height in cross_sections]
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(rows)-1):
        faces.extend((row*sides+i, row*sides+(i+1)%sides, (row+1)*sides+(i+1)%sides, (row+1)*sides+i) for i in range(sides))
    faces.append(tuple(range((len(rows)-1)*sides, len(rows)*sides)))
    obj = kit.mesh(name, [point for row in rows for point in row], faces, mat)
    if detail:
        obj.modifiers.new('Soft composite shell', 'SUBSURF').levels = 1


def rim(name, at, outer, inner, height, mat, detail):
    x,y,z = at
    count = 28 if detail else 12
    verts = [(x+r*cos(2*pi*i/count),y+r*sin(2*pi*i/count),z+dz)
             for r,dz in [(outer,-height/2),(outer,height/2),(inner,height/2),(inner,-height/2)] for i in range(count)]
    faces = [(row*count+i,row*count+(i+1)%count,((row+1)%4)*count+(i+1)%count,((row+1)%4)*count+i)
             for row in range(4) for i in range(count)]
    kit.mesh(name,verts,faces,mat,.012 if detail else 0)


def brace(name, start, end, width, thickness, mat, edge=.023):
    axis=Vector(end)-Vector(start)
    obj=box(name,Vector(start)+axis*.5,(width,thickness,axis.length),mat,edge)
    obj.rotation_euler=axis.to_track_quat('Z','Y').to_euler()


def overview_disc(name, center, radius, thickness, material, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=radius,depth=thickness,location=center,rotation=rotation)
    return kit.add(name,bpy.context.object,material)


def shell(detail):
    cap = disc if detail else overview_disc
    cowling('Rounded ivory survey pod', [
        (-.651,.120,.076,.057),(-.579,.152,.252,.132),(-.368,.163,.338,.174),
        (-.041,.159,.365,.177),(.319,.149,.306,.139),(.567,.133,.170,.090),(.620,.119,.057,.045)
    ], ivory,detail)
    cowling('Overlapping graphite belly', [
        (-.537,.011,.094,.042),(-.388,-.025,.252,.063),(-.103,-.031,.351,.084),
        (.279,-.009,.282,.075),(.495,.031,.128,.052)
    ], graphite,detail)
    cowling('Swept sea-glass maintenance hatch', [
        (-.332,.285,.065,.025),(-.241,.31,.180,.042),(-.027,.331,.230,.046),
        (.197,.308,.187,.035),(.366,.247,.068,.026)
    ], formation,detail)
    kit.profile('Rubber-surrounded black camera visor',kit.rounded_outline(.342,.149,.071,.091),-.648,.13,graphite,.028 if detail else 0)
    for x in (-.086,.086):
        cap('Anodized navigation lens bezel',(x,-.720,.092),.052,.046,enamel,(pi/2,0,0))
        cap('Sea-green stereo optic',(x,-.749,.092),.037,.021,lens,(pi/2,0,0))
    if detail:
        for i in range(4):
            box('Avionics cooling fin',((i-1.5)*.065,.073,.357),(.027,.125,.013),graphite,.005)
        for i in range(3):
            box('Ready confirmation strip',((i-1)*.068,.249,.323),(.036,.036,.009),lens,.004)
        letters('S 12',0,-.649,.211,.067,graphite)
        for x in (-.18,.18):
            box('Porcelain equipment clip',(x,.382,-.075),(.059,.213,.068),alloy,.016)
        disc('Nadir camera gasket',(0,-.177,-.119),.116,.092,graphite)
        disc('Nadir coated optic',(0,-.177,-.173),.076,.021,lens)
    for i,(x,y,z) in enumerate(ROTOR_PIVOTS):
        side = 1 if x>0 else -1
        accent = coral if side<0 else enamel
        brace('Low swept structural arm',(side*.187,y*.60,.047),(x,y,z-.073),.123,.070,ivory,.023 if detail else 0)
        rim('Guarded air duct',(x,y,z),.274,.216,.114,ivory,detail)
        rim('Wide glazed crew sleeve on the intake',(x,y,z+.074),.276,.227,.033,formation,detail)
        if detail:
            disc('Brushless fan core',(x,y,z-.019),.067,.116,graphite)
            rim('Milled champagne seam at the guard edge',(x,y,z+.090),.277,.265,.010,alloy,detail)
            box('Secondary color witness on the guard',(x+side*.271,y-.046,z+.045),(.025,.052,.029),accent,.008)
            rim('Toughened lower impact band',(x,y,z-.064),.279,.246,.028,graphite,detail)
            for arm in (-1,1):
                theta = (i/4 + arm*.25)*pi
                end = (x+.228*cos(theta),y+.228*sin(theta),z-.049)
                brace('Fan duct stator',(x,y,z-.06),end,.033,.032,alloy)
            box('Outboard indicator glass',(x+side*.258,y,z+.002),(.055,.098,.054),warm if side<0 else lens,.019)
        else:
            cap('Distant rotor face',(x,y,z+.025),.193,.021,graphite)
        box('Soft landing foot',(side*.241,y*.57,-.145),(.094,.223,.094),graphite,.024 if detail else 0)


def impeller():
    disc('Fan locking cap',(0,0,0),.073,.042,alloy)
    outline=[(.034,-.013),(.058,-.014),(.111,-.028),(.186,-.028),(.209,-.009),
             (.201,.028),(.129,.056),(.073,.048),(.034,.017)]
    for i in range(5):
        theta=2*pi*i/5
        blade=[(x*cos(theta)-y*sin(theta),x*sin(theta)+y*cos(theta)) for x,y in outline]
        kit.extrusion('Curved reinforced fan blade',blade,.014,graphite,lambda x,y,d:(x,y,d+.045*x),.003)


def metadata(path):
    data=path.read_bytes()
    length=unpack_from('<I',data,12)[0]
    document=loads(data[20:20+length])
    document['scenes'][document.get('scene',0)].setdefault('extras',{})['lumaRotorPivots']=[
        (x,z,-y) for x,y,z in ROTOR_PIVOTS]
    chunk=dumps(document,separators=(',',':')).encode()
    chunk+=b' '*(-len(chunk)%4)
    payload=data[20+length:]
    path.write_bytes(pack('<4sIIII',b'glTF',2,20+len(chunk)+len(payload),len(chunk),0x4E4F534A)+chunk+payload)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name='LUMA survey drone'
    scene.render.fps=24
    scene.frame_start,scene.frame_end=1,37
    rgb=kit.material
    ivory=rgb('Satin warm avionics composite','F1EDE1',.30,.10)
    enamel=rgb('LUMA sea-glass shell','7AB4A5',.34,.18)
    formation=rgb('LUMA formation enamel','7AB4A5',.30,.21)
    coral=rgb('Apricot port side marker','DF976B',.39,.08)
    graphite=rgb('Graphite air duct polymer','304446',.52,.16)
    alloy=rgb('Brushed champagne hubs','BEB1A0',.27,.57)
    lens=rgb('Seafoam optical glass','A4F1DB',.22,.22,1.37)
    warm=rgb('Warm amber lamp','FFD5AE',.30,.16,1.11)
    models={'survey-drone':lambda:shell(True),'survey-drone-overview':lambda:shell(False),'survey-impeller':impeller}
    with TemporaryDirectory(prefix='merocosm-luma-survey-') as temporary:
        output=Path(temporary)
        kit.OUTPUT=output
        finished=output/'finished'
        finished.mkdir()
        layer=bpy.context.view_layer
        for name,build in models.items():
            collection=bpy.data.collections.new(name)
            scene.collection.children.link(collection)
            layer.active_layer_collection=layer.layer_collection.children[name]
            build()
            kit.export(name,list(collection.objects))
            result=finished/f'{name}.glb'
            run(['npx','--yes','@gltf-transform/cli@4.2.1','optimize',str(output/f'{name}.glb'),str(result),
                 '--instance','false','--compress','false','--simplify','false','--texture-compress','false',
                 '--palette','false'],check=True)
            collection.hide_viewport=collection.hide_render=name!='survey-drone'
            if name=='survey-drone':
                metadata(result)
        reference=bpy.data.collections['survey-impeller']
        detail=bpy.data.collections['survey-drone']
        for i,at in enumerate(ROTOR_PIVOTS):
            rotor=bpy.data.objects.new('Fan rotor '+str(i+1),None)
            detail.objects.link(rotor)
            rotor.location=at
            rotor.instance_type='COLLECTION'
            rotor.instance_collection=reference
            for frame in range(1,38,3):
                rotor.rotation_euler.z=(1 if i in (0,3) else -1)*2*pi*(frame-1)/12
                rotor.keyframe_insert(data_path='rotation_euler',frame=frame)
        # Collection instances need a render-enabled reference that isn't directly linked to the scene.
        reference.hide_viewport=reference.hide_render=False
        scene.collection.children.unlink(reference)
        layer.active_layer_collection=layer.layer_collection.children['survey-drone']
        scene.frame_set(1)
        bpy.ops.object.select_all(action='DESELECT')
        for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
            view=area.spaces.active
            view.shading.color_type='MATERIAL'
            view.region_3d.view_distance=3.7
            view.region_3d.view_rotation=Vector((-.65,1.15,-.83)).to_track_quat('-Z','Y')
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-drone.blend'))
        for artifact in finished.glob('*.glb'):
            (kit.LIBRARY/artifact.name).write_bytes(artifact.read_bytes())
