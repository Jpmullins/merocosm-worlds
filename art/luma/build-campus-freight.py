"""Author the LUMA freight rover, field tote and articulated transfer lift."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec=spec_from_file_location('luma_freight_modeling',SOURCE/'build-campus-tram.py')
model=module_from_spec(spec)
spec.loader.exec_module(model)
spec=spec_from_file_location('luma_freight_chassis',SOURCE/'build-ground-mobility.py')
mobility=module_from_spec(spec)
spec.loader.exec_module(mobility)
kit=model.kit
box,disc,slab,letters=model.box,model.disc,model.slab,model.letters


def tote():
    slab('Resilient tote sole',0,0,.032,.646,.567,.064,.104,carbon)
    slab('Moulded apricot cargo shell',0,0,.177,.652,.554,.277,.107,apricot)
    slab('Sealed ivory lid',0,0,.329,.671,.569,.067,.105,ivory)
    slab('Inlaid lid service panel',0,0,.367,.51,.402,.016,.082,sage)
    for x in (-.213,.213):
        box('Protected upper stacking rib',(x,0,.376),(.031,.341,.014),ivory,.005)
    for side in (-1,1):
        box('Deep shadow under fold-flat handle',(side*.327,0,.195),(.027,.218,.097),carbon,.035)
        box('Recessed champagne side handle',(side*.348,0,.203),(.030,.152,.038),metal,.013)
        for y in (-.179,.179):
            box('Clay edge scuff pad',(side*.290,y,.080),(.063,.092,.091),sage,.018)
    for x in (-.194,.194):
        box('Sealed travel latch',(x,-.27,.263),(.065,.043,.100),sage,.013)
        disc('Captive latch fastener',(x,-.298,.255),.015,.015,metal,(pi/2,0,0))
    box('Charcoal cargo tag',(0,-.279,.188),(.311,.029,.098),carbon,.021)
    letters('FIELD  06',0,-.297,.193,.054,ivory)


def transfer_lift():
    x=-1.025
    slab('Recessed stock cradle',x,0,.09,.73,.72,.142,.145,carbon)
    slab('Ceramic pedestal sleeve',x,0,.398,.59,.58,.514,.155,ivory)
    slab('Tote storage deck',x,0,.701,.687,.677,.081,.136,sage)
    for edge in (-1,1):
        box('Inlaid registration strip',(x+edge*.264,0,.747),(.046,.521,.019),apricot,.006)
    for side in (-1,1):
        edge = side*1.431
        slab('Isolated cast foot',edge,.60,.08,.26,.38,.159,.072,carbon)
        outline=[(.532,.132),(.683,.132),(.686,.60),(.608,1.19),(.430,1.52),(.258,1.53),(.467,1.11),(.532,.61)]
        kit.extrusion('Curved glazed gantry upright',outline,.164,sage,lambda y,z,d:(edge+d,y,z),.031)
        box('Chamfered rail mounting flange',(edge,.158,1.538),(.287,.378,.181),ivory,.044)
        for y in (.074,.257):
            disc('Exposed rail coupling fastener',(edge,y,1.637),.030,.024,metal)
    box('Porcelain cable beam',(0,.167,1.561),(2.822,.259,.168),ivory,.048)
    box('Replaceable steel guide channel',(0,.103,1.491),(2.67,.23,.081),carbon,.023)
    for y in (-.016,.195):
        box('Twin carriage guide extrusions',(0,y,1.481),(2.55,.029,.059),metal,.012)
    for ix in range(17):
        u=-1.222+ix*.147
        box('Milled rail datum',(u,-.034,1.543),(.055,.009,.014),sage,.003)
    box('Bolted display support arm',(1.367,.492,.718),(.334,.179,.094),metal,.022)
    box('Backlit freight display',(1.24,.399,.728),(.262,.140,.311),carbon,.047)
    for i in range(4):
        box('Freight display light',(1.24,.323,.663+i*.042),(.169,.025,.019),mint,.006)

    bridge=model.component('FreightBridge',(x,.02,1.438),bridge_detail)
    hoist=model.component('FreightHoist',(x,0,1.161),hoist_detail)
    model.keys(bridge,'location',[(1,(x,.02,1.438)),(25,(x,.02,1.438)),(66,(0,.02,1.438)),
                                 (92,(0,.02,1.438)),(124,(x,.02,1.438)),(145,(x,.02,1.438))])
    model.keys(hoist,'location',[(1,(x,0,1.161)),(12,(x,0,1.073)),(25,(x,0,1.377)),(66,(0,0,1.377)),
                                (83,(0,0,1.164)),(92,(0,0,1.377)),(124,(x,0,1.377)),(145,(x,0,1.161))])
    bridge.animation_data.action.name='Traversing transfer carriage'
    hoist.animation_data.action.name='Lowering cargo gripper'
    return bridge,hoist


def bridge_detail():
    slab('Inverted drive carriage',-1.025,.02,1.436,.386,.394,.119,.095,sage)
    box('Contoured service hatch',(-1.025,-.174,1.423),(.291,.059,.102),ivory,.031)
    box('Optical clearance strip',(-1.025,-.209,1.419),(.178,.015,.026),mint,.007)
    for x in (-.135,.135):
        for y in (-.09,.135):
            disc('Recessed carriage roller',(-1.025+x,y,1.492),.051,.038,metal,(pi/2,0,0))


def hoist_detail():
    for y in (-.111,.119):
        box('Twin miniature telescoping fork guides',(-1.025,y,1.264),(.058,.058,.226),metal,.016)
    slab('Chamfered cargo gripper head',-1.025,0,1.136,.259,.284,.093,.067,carbon)
    for x in (-.095,.095):
        box('Compliant ivory pickup shoe',(-1.025+x,0,1.087),(.071,.187,.027),ivory,.008)
    disc('Centred gripper status lens',(-1.025,-.143,1.143),.032,.019,mint,(pi/2,0,0))


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    ivory=rgb('Warm porcelain composite','EEEADB',.37,.08)
    sage=rgb('Sea-glass jade satin enamel','8AB5A0',.38,.16)
    carbon=rgb('Moulded dark dock isolator','344848',.58,.11)
    apricot=rgb('Apricot parcel enamel','DEA17A',.43,.12)
    metal=rgb('Satin champagne rail alloy','BFB8A2',.34,.57)
    mint=rgb('Warm mint lamp lens','D6F5DB',.35,.10,1.13)
    for name,value in {'ivory':ivory,'amber':apricot,'enamel':sage,'blue':rgb('Celadon anode coating','648F86',.4,.2),
                       'darkglass':rgb('Dark optical coating','36606C',.22,.34),'graphite':carbon,'shade':sage,
                       'lamp':mint,'alloy':metal,'metal':metal,'warning':apricot}.items():
        setattr(mobility,name,value)
    assemblies=[
        model.assembly('freight-rover',lambda: mobility.rover(cargo=False),(-2.45,-1.1,0)),
        model.assembly('freight-tote',tote,(-.60,-1.15,.04)),
        model.assembly('freight-lift',transfer_lift,(1.76,0,0)),
    ]
    scene=bpy.context.scene
    scene.render.fps=24
    scene.frame_end=145
    scene.name='Freight transfer cycle'
    surface_materials.lay_out_uvs(assemblies)
    dressed=surface_materials.dress(bpy.data.materials,packed=True)
    with bpy.data.libraries.load(str(SOURCE/'ground-mobility.blend'),link=False) as (_,target):
        target.collections=['service-rover-wheel']
    rover,rover_root,_=assemblies[0]
    wheel_instances=[]
    for pivot in list(rover.objects):
        if not pivot.name.startswith('RoverWheel'):
            continue
        wheel_instance=bpy.data.objects.new('Installed wheel cartridge',None)
        rover.objects.link(wheel_instance)
        wheel_instance.parent=rover_root
        wheel_instance.location=pivot.location
        wheel_instance.instance_type='COLLECTION'
        wheel_instance.instance_collection=target.collections[0]
        wheel_instances.append(wheel_instance)
    def stage(asset_index,name,position):
        collection,root,_=assemblies[asset_index]
        collection.instance_offset=root.location
        instance=bpy.data.objects.new(name,None)
        scene.collection.objects.link(instance)
        instance.instance_type='COLLECTION'
        instance.instance_collection=collection
        instance.location=position
        return instance
    bay_x=assemblies[2][1].location.x
    demo_rover=stage(0,'Rover seated under the loader',(bay_x+.145,0,.079))
    demo_rover.scale=(.82,)*3
    demo_rover.rotation_euler.z=pi/2
    demo_tote=stage(1,'Tote moving from cradle to cargo rollers',(bay_x-1.025,0,.757))
    model.keys(demo_tote,'location',[(1,(bay_x-1.025,0,.757)),(12,(bay_x-1.025,0,.757)),(25,(bay_x-1.025,0,1.005)),
                                     (66,(bay_x,0,1.005)),(83,(bay_x,0,.794)),(109,(bay_x,0,.794)),
                                     (124,(bay_x-1.025,0,1.005)),(145,(bay_x-1.025,0,.757))])
    demo_tote.animation_data.action.name='Tote transfer'
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view=area.spaces.active
        view.shading.type='MATERIAL'
        view.region_3d.view_location=(0,0,.65)
        view.region_3d.view_distance=9.1
        view.region_3d.view_rotation=Vector((-3,8,-4)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'campus-freight.blend'))
    surface_materials.disconnect(dressed)
    for wheel in wheel_instances:
        bpy.data.objects.remove(wheel,do_unlink=True)
    for collection,root,moving in assemblies:
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root,moving or (),animations=bool(moving))
        if collection.name=='freight-rover':
            file=kit.LIBRARY/'freight-rover.glb'
            mobility.annotate_rover(file,collection.objects)
