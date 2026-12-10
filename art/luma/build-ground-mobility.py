"""Author the LUMA service rover, covered transfer bay and campus crossing."""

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
box, disc, slab, letters = kit.box, kit.disc, campus.slab, campus.letters


def empty(name, at):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location = at
    obj.empty_display_size = .10
    return obj


def side_shell(name, outline, x, width, mat, bevel):
    return kit.extrusion(name, outline, width, mat, lambda y,z,d: (x+d,y,z), bevel)


def rover(cargo=True):
    slab('Anodized suspension pan',0,.018,.295,1.02,1.57,.14,.26,alloy)
    slab('Molded gray rub rail',0,.018,.395,1.03,1.67,.103,.29,graphite)
    side_shell('Swept porcelain body',[
        (-.82,.421),(-.778,.585),(-.595,.773),(-.318,.869),(.270,.858),
        (.554,.735),(.803,.609),(.796,.476),(.658,.383),(-.62,.382)
    ],0,.987,ivory,.103)
    side_shell('Apricot chassis reveal',[
        (-.738,.438),(-.548,.534),(.430,.547),(.736,.507),(.653,.429)
    ],0,.995,amber,.048)
    side_shell('Primary sensor brow',[
        (-.824,.531),(-.742,.675),(-.624,.699),(-.592,.599),(-.676,.525)
    ],0,.714,darkglass,.057)
    for x in (-.165,.165):
        disc('Anodized camera housing',(x,-.784,.603),.077,.099,blue,(pi/2,0,0))
        disc('Stereo camera optic',(x,-.842,.603),.053,.036,lamp,(pi/2,0,0))
    letters('M 06',0,-.782,.692,.069,graphite)
    for side in (-1,1):
        box('Side chassis cooling intake',(side*.489,.033,.628),(.055,.318,.133),shade,.027)
        for i in range(4):
            box('Inset port cooling fin',(side*.522,-.065+i*.064,.635),(.018,.023,.098),metal,.006)
        for y in (-.549,.552):
            disc('Exposed wheel hub bushing',(side*.461,y,.223),.104,.17,metal,(0,pi/2,0))
            ySign = 1 if y > 0 else -1
            y0,y1 = y-.292,y+.292
            profile = [(y0,.311),(y0,.478),(y-.20,.565),(y+.20,.565),(y1,.466),(y1,.31),
                       (y+.208,.327),(y+.208,.412),(y+.138,.468),(y-.136,.468),(y-.210,.410),(y-.210,.327)]
            side_shell('Porcelain wheel fender',profile,side*.535,.200,ivory,.032)
            box('Soft fender toe guard',(side*.543,y+ySign*.259,.309),(.192,.093,.100),graphite,.024)
            empty('RoverWheel', (side*.614,y,.223))
        box('Amber forward running light',(side*.431,-.771,.501),(.114,.07,.048),lamp,.016)
        box('Apricot rear status lens',(side*.303,.799,.509),(.108,.056,.068),warning,.02)
    slab('Aqua cargo platform',0,.224,.813,.806,1.12,.098,.155,blue)
    if cargo:
        slab('Reusable payload crate',0,.177,1.011,.727,.801,.327,.111,amber)
        slab('Porcelain parcel lid',0,.177,1.184,.759,.841,.090,.127,ivory)
        for x in (-.266,.266):
            box('Tool cartridge lockdown strap',(x,.172,1.012),(.073,.815,.337),enamel,.018)
        box('Cargo pull handle', (0,.610,1.086),(.284,.063,.082),graphite,.023)
        box('Parcel inventory label',(0,-.244,.992),(.325,.036,.131),darkglass,.030)
        letters('FIELD KIT',0,-.267,.996,.055,ivory)
    else:
        for side in (-1,1):
            box('Lift-compatible cartridge tray side',(side*.374,.174,.870),(.045,.889,.050),metal,.014)
        for k in range(8):
            disc('Anodized transfer roller',(0,.172+.096*(k-3.5),.848),.024,.710,metal,(0,pi/2,0))
        for x in (-.338,.338):
            box('Satin alignment datum',(x,-.246,.870),(.068,.103,.015),warning,.004)
        empty('FreightCargoMount',(0,.177,.872))
    for y in (-.775,.818):
        box('Soft impact bumper',(0,y,.39),(.691,.131,.096),graphite,.034)


def wheel():
    rotation = (0,pi/2,0)
    disc('Wide soft tread tire',(0,0,0),.223,.191,graphite,rotation)
    for x in (-.091,.091):
        disc('Satin machined rim',(x,0,0),.153,.031,alloy,rotation)
        disc('Inset aluminum web',(x*1.15,0,0),.113,.019,enamel,rotation)
        for i in range(5):
            a = i*2*pi/5
            disc('Captive hub fastener',(x*1.239,.077*cos(a),.077*sin(a)),.012,.015,graphite,rotation)
        disc('Sealed axle cap',(x*1.302,0,0),.039,.022,metal,rotation)
    for i in range(18):
        a = i*2*pi/18
        lug = box('Directional tire shoulder',(0,.208*cos(a),.208*sin(a)),(.113,.029,.044),shade,.008)
        lug.rotation_euler.x = a


def transfer_bay():
    slab('Cast-in transfer deck',0,0,.029,3.18,2.65,.058,.21,stone)
    slab('Dark landing mat',0,-.04,.062,2.81,2.21,.036,.17,shade)
    for side in (-1,1):
        box('Oriented carrier guide rail',(0,side*.618,.076),(2.56,.073,.040),metal,.013)
    for x in (-1.25,1.25):
        box('Apricot curb warning',(x,-1.14,.069),(.19,.120,.029),warning,.008)
    for x in (-1.02,.94):
        side_shell('Recurved solar canopy support',[
            (.717,.059),(1.115,.059),(1.043,.563),(.881,1.32),(.518,1.717),
            (-.048,1.824),(-.063,1.654),(.406,1.539),(.670,1.260),(.773,.542)
        ],x,.214,ivory,.067)
    slab('Pale enamel canopy liner',-.04,.042,1.735,3.06,2.07,.143,.28,ivory)
    slab('Ocean glass daylight roof',-.04,.055,1.835,2.91,1.91,.080,.25,blue)
    for x in (-1.32,-.46,.46,1.32):
        box('Standing roof compression seam',(x,.055,1.864),(.022,1.64,.028),metal,.007)
    for y in (-.55,-.107):
        box('Diffuse sheltered inspection light',(-.043,y,1.647),(2.31,.104,.047),lamp,.014)
    box('Operations queue fascia',(-.05,-.991,1.755),(1.874,.105,.146),enamel,.04)
    letters('SERVICE TRANSFER',-.05,-1.055,1.755,.100,graphite)
    slab('Side diagnostic station foot',-1.248,.743,.137,.433,.447,.152,.10,graphite)
    box('Oyster ceramic diagnostic column',(-1.248,.743,.532),(.398,.385,.749),ivory,.082)
    box('Flush coastal diagnostic glass',(-1.248,.525,.622),(.304,.093,.306),darkglass,.041)
    for x in (-1.33,-1.25,-1.17):
        box('Diagnostic status segment',(x,.471,.677),(.045,.022,.061),lamp,.01)
    for x in (-1.08,1.04):
        box('Pad registration marker',(x,.016,.067),(.084,.32,.021),warning,.005)


def crossing():
    for x in (-1.457,1.457):
        slab('Permeable pedestrian curb inset',x,0,.029,1.014,1.70,.058,.17,stone)
        slab('Sea-glass tactile apron',x,0,.070,.670,1.427,.034,.084,warning)
        for i in range(4):
            for j in range(6):
                disc('Cast tactile warning stud',(x+(i-1.5)*.116,(j-2.5)*.191,.092),.031,.016,warning)
        for y in (-.71,.71):
            slab('Embedded bollard plinth',x,y,.037,.221,.223,.069,.075,graphite)
            disc('Soft bollard diffuser base',(x,y,.232),.082,.405,enamel)
            disc('Glazed pedestrian beacon',(x,y,.436),.085,.106,ivory)
            disc('Warm signal light',(x,y,.448),.087,.046,lamp)
    for i in range(5):
        box('Painted pedestrian crossing stripe',((i-2)*.381,0,.022),(.216,1.30,.014),ivory,.004)


def annotate_rover(path, objects):
    points = [(obj.location.x,obj.location.z,-obj.location.y) for obj in objects if obj.name.startswith('RoverWheel')]
    raw = path.read_bytes()
    size = unpack_from('<I',raw,12)[0]
    document = loads(raw[20:20+size])
    document['scenes'][document.get('scene',0)].setdefault('extras',{})['lumaWheelPivots'] = points
    chunk = dumps(document,separators=(',',':')).encode()
    chunk += b' ' * (-len(chunk) % 4)
    payload = raw[20+size:]
    path.write_bytes(pack('<4sIIII',b'glTF',2,20+len(chunk)+len(payload),len(chunk),0x4E4F534A)+chunk+payload)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm satin body ceramic','F1ECDF',.34,.10)
    amber = rgb('Baked apricot payload polymer','E7AC83',.39,.14)
    enamel = rgb('Sea-glass maintenance enamel','89BAAA',.32,.14)
    blue = rgb('Deep teal anodized support','588883',.39,.17)
    darkglass = rgb('Blue-black optical glass','213F48',.22,.42)
    graphite = rgb('Resilient graphite rubber','2D4144',.58)
    shade = rgb('Green cast composite','627D73',.68,.08)
    stone = rgb('Permeable base stone','B5BDB0',.86)
    lamp = rgb('Warm mint lens','DAF8DB',.35,.14,1.11)
    alloy = rgb('Champagne anodized hub','BFAE97',.36,.57)
    metal = rgb('Satin brushed joints','B8C2B8',.41,.61)
    warning = rgb('Warm amber tactile ceramic','EBAD71',.47,.09)
    scene = bpy.context.scene
    scene.name = 'LUMA ground mobility'
    layer = bpy.context.view_layer
    models = {'service-rover': rover, 'service-rover-wheel': wheel, 'rover-transfer-bay': transfer_bay, 'campus-crossing': crossing}
    with TemporaryDirectory(prefix='merocosm-luma-mobility-') as temporary:
        kit.OUTPUT = Path(temporary)
        finished = kit.OUTPUT/'finished'
        finished.mkdir()
        for name, build in models.items():
            collection = bpy.data.collections.new(name)
            scene.collection.children.link(collection)
            layer.active_layer_collection = layer.layer_collection.children[name]
            build()
            objects = list(collection.objects)
            kit.export(name,objects)
            model = finished/f'{name}.glb'
            run(['npx','--yes','@gltf-transform/cli@4.2.1','optimize',str(kit.OUTPUT/f'{name}.glb'),str(model),
                 '--instance','false','--compress','false','--simplify','false',
                 '--texture-compress','false','--palette','false'],check=True)
            if name=='service-rover':
                annotate_rover(model,objects)
        body = bpy.data.collections['service-rover']
        wheel_ref = bpy.data.collections['service-rover-wheel']
        for marker in [obj for obj in body.objects if obj.name.startswith('RoverWheel')]:
            marker.instance_type = 'COLLECTION'
            marker.instance_collection = wheel_ref
        layer.active_layer_collection = layer.layer_collection.children['service-rover']
        scene.collection.children.unlink(wheel_ref)
        for name, offset in [('service-rover',(0,-1.09,.065)),('rover-transfer-bay',(-2.45,1.37,0)),('campus-crossing',(3.2,0,0))]:
            group = bpy.data.collections[name]
            root = bpy.data.objects.new('Assembly '+name,None)
            group.objects.link(root)
            for obj in list(group.objects):
                if obj != root:
                    obj.parent = root
            root.location = offset
        bpy.ops.object.select_all(action='DESELECT')
        for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
            view=area.spaces.active
            view.shading.color_type='MATERIAL'
            view.region_3d.view_location=(0,0,.64)
            view.region_3d.view_distance=11
            view.region_3d.view_rotation=Vector((-4,7,-5)).to_track_quat('-Z','Y')
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'ground-mobility.blend'))
        for artifact in finished.glob('*.glb'):
            (kit.LIBRARY/artifact.name).write_bytes(artifact.read_bytes())
