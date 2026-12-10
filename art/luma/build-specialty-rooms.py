"""Author three LUMA equipment families and their operating motions in Blender."""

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


def tube(name, points, radius, mat):
    curve = kit.cable(name, points, radius, mat).data
    curve.resolution_u, curve.bevel_resolution = 3, 1


def bead(name, center, size, mat, tilt=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, location=center, rotation=tilt)
    obj = kit.add(name, bpy.context.object, mat)
    obj.scale = size
    return obj


def anchor(name, location):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = location
    root.empty_display_type = 'SPHERE'
    root.empty_display_size = .05
    return root


def attach(root, objects):
    bpy.context.view_layer.update()
    for obj in objects:
        matrix = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = matrix


def component(name, pivot, build):
    root = anchor(name, pivot)
    before = set(bpy.context.collection.objects)
    build()
    attach(root, [obj for obj in bpy.context.collection.objects if obj not in before])
    return root


def keys(obj, channel, values):
    for frame, value in values:
        setattr(obj, channel, value)
        obj.keyframe_insert(data_path=channel, frame=frame)
    bpy.context.scene.frame_set(1)


def operator_desk(title, finish):
    slab('Damped isolation platform', 0, .238, .068, 2.37, 1.49, .133, .26, graphite)
    slab('Chamfered ceramic base', 0, .25, .160, 2.28, 1.40, .092, .236, ivory)
    for x in (-.78, .78):
        outline = [(-.25, .20), (.45, .20), (.62, .44), (.56, .88), (.33, 1.18),
                   (-.35, 1.23), (-.26, .93), (-.05, .65), (-.16, .41)]
        kit.extrusion('Swept equipment saddle', outline, .40, ivory, lambda u, v, d: (x+d,u,v), .072)
        outline = [(-.127, .27), (.40, .28), (.51, .52), (.31, .91), (.21, 1.04),
                   (-.165, 1.09), (.023, .68), (-.05, .43)]
        kit.extrusion('Inset enamel casting', outline, .315, finish, lambda u, v, d: (x+d,u,v), .035)
    slab('Enclosed mechanics case', .03, .29, .700, 1.59, .91, .92, .20, slate)
    slab('Dark joint under work surface', 0, .18, 1.159, 2.26, 1.35, .17, .24, graphite)
    slab('Porcelain worktop', 0, .152, 1.248, 2.34, 1.37, .13, .26, ivory)
    slab('Soft inset front control deck', 0, -.255, 1.319, 2.10, .47, .048, .15, finish)
    slab('Pressure-sensitive glass', .19, -.253, 1.348, 1.01, .333, .028, .115, screen)
    slab('Operator input key', -.265, -.328, 1.366, .276, .126, .016, .045, graphite)
    for i in range(5):
        box('Touch display diagnostics', (.042 + i * .124, -.277, 1.366), (.077, .033, .008),
            light if i < 3 else graphite, .003)
    disc('Textured instrument jog dial', (-.81, -.218, 1.371), .122, .066, alloy)
    disc('Silicone dial face', (-.81, -.218, 1.405), .104, .023, graphite)
    box('Dial index', (-.81, -.274, 1.42), (.018, .064, .011), light, .004)
    box('Enamel maker plate', (.02, -.541, 1.239), (.97, .07, .102), finish, .028)
    letters(title, .02, -.582, 1.239, .052, screen)
    for side in (-1, 1):
        for k in range(4):
            box('Protected equipment case ventilation', (side*.832, .027+k*.126,.842),
                (.037,.049,.186), graphite, .014)
        disc('Captive face fastener', (side*.868, -.541, 1.225), .026, .023, alloy, (pi/2,0,0))
    anchor('LumaWorkStance', (0, -.999, 0))
    anchor('LumaWorkTouch', (-.265, -.328, 1.394))


def grow_station():
    operator_desk('CULTIVATION', mint)
    axis = (.19, .215, 1.37)
    disc('Annular carousel receptacle', axis, .555, .095, graphite)
    disc('Condensate collector trough', (.19,.215,1.424), .51, .03, mint)
    box('Nutrient conduit manifold', (-.75,.555,1.55), (.32,.295,.45), ivory,.105)
    for i in range(3):
        x = -.822+.074*i
        tube('Flexible nutrient feed', [(x,.518,1.73),(x,.64,1.862),(-.28,.645,1.837),(-.161,.538,1.79)], .025,
             (mint, light, alloy)[i])
    support = [(x,.615,1.394) for x in (-.37,.75)]
    for x,y,z in support:
        box('Arched luminaire bracket', (x,y,z+.208), (.132,.146,.46), mint, .04)
    box('Grow head service cover', (.19,.614,1.877), (1.27,.26,.139), ivory, .055)
    box('Warm grow light diffuser', (.19,.567,1.806), (1.11,.139,.034), sun, .014)

    def tray():
        disc('Indexed porcelain seed carrier', (.19,.215,1.475), .485, .082, ivory)
        for i in range(6):
            a = i*pi/3
            x,y = .19+.327*cos(a),.215+.327*sin(a)
            disc('Numbered sample ferrule', (x,y,1.522), .117, .043, mint if i % 2 else alloy)
            disc('Growth plug support', (x,y,1.552), .088, .036, soil)
            height = .084+.016*(i%3)
            for side in (-1,1):
                bead('Tender paired leaf', (x+side*.043,y,1.572+height*.60), (.048,.057,height),
                     leaf if i % 2 else young, (0,side*.55,a))
    carousel = component('Indexed seed carousel', axis, tray)
    keys(carousel, 'rotation_euler', [(1,(0,0,0)),(12,(0,0,0)),(40,(0,0,pi/3)),(56,(0,0,pi/3)),(95,(0,0,0)),(109,(0,0,0))])


def seedling_rack():
    for x in (-1.39,1.39):
        slab('Powder-coated rack foot', x, .02, .097, .34, 1.07, .18, .10, mint)
        for y in (-.38,.40):
            box('Raised seed rack upright', (x,y,1.46), (.12,.13,2.77), ivory,.037)
    for tier in range(3):
        z = .45+tier*.78
        slab('Rounded growing rack shelf', 0, .01, z, 3.08, 1.18, .126, .16, ivory)
        box('Mint drip line housing', (0,.408,z+.14), (2.84,.116,.131), mint, .031)
        slab('Coconut-filled propagation tray', 0, -.039, z+.127, 2.80, .78, .17, .104, mint)
        slab('Seed mat', 0, -.041, z+.223, 2.68, .69, .045, .078, soil)
        for i in range(10):
            x = (i-4.5)*.254
            for y in (-.238,.142):
                height = .096+.043*sin(i*1.41+tier)
                for side in (-1,1):
                    bead('Green leaf crown', (x+side*.041,y,z+.25+height), (.048,.057,height+.026),
                         leaf if (i+tier)%2 else young, (side*.3,side*.58, .25*i))
        box('Shelf lighting strip', (0,-.02,z+.709), (2.82,.12,.066), sun,.027)
    slab('Top irrigation motor cover', 0, .011, 2.82, 3.09, 1.05, .12, .13, mint)
    tube('Vertical irrigator spool', [(1.201,.47,.25),(1.204,.47,2.65),(1.11,.47,2.85),(.486,.47,2.85)], .042, alloy)
    for z in (.568,1.35,2.13):
        tube('Shelf nutrient elbow', [(1.20,.47,z),(1.115,.455,z),(.356,.455,z)],.024, light)
    letters('PROPAGATION', 0, -.607, 2.866, .095, screen)


def crate(position, width, depth, height, color, label):
    x,y,z = position
    slab('Stackable parcel body', x,y,z+height*.48,width,depth,height*.96,.084,color)
    for side in (-1,1):
        box('Recessed structural strap', (x+side*width*.34,y,z+height*.505),
            (.089,depth*1.023,height*.971), ivory,.02)
    slab('Welded reusable lid', x,y,z+height*.92,width*1.028,depth*1.047,height*.13,.082,color)
    box('Inset label window', (x,y-depth*.513,z+height*.55), (.31,.042,height*.33), graphite,.018)
    letters(label, x,y-depth*.555,z+height*.56,min(.073,height*.226),ivory)


def dispatch_station():
    operator_desk('PARCEL CHECK', apricot)
    slab('Conveyor base in worktop well',0,.343,1.346,2.11,.66,.060,.107, graphite)
    for y in (.011,.673):
        box('Isolation conveyor rail',(0,y,1.42),(2.083,.082,.139), apricot,.033)
    for i in range(15):
        disc('Visible conveyor roller',(.912-i*.130,.343,1.428),.044,.596,alloy,(pi/2,0,0))
    for y in (.070,.628):
        box('Machined scanner arch column',(.216,y,1.628),(.234,.144,.472),ivory,.049)
        box('Inset scanner status rail',(.093,y,1.583),(.025,.081,.247),light,.012)
    box('Sealed optic scanning gantry',(.217,.348,1.865),(.356,.755,.176),ivory,.071)
    box('Scanner glass underside',(.217,.348,1.769),(.198,.561,.021),screen,.008)
    box('Diffused inspection line',(.203,.349,1.753),(.034,.48,.013),sun,.005)
    slug = (-.653,.346,1.483)
    load = component('Sample parcel carrier', slug, lambda: crate(slug,.449,.436,.239,mint,'L 07'))
    keys(load, 'location', [(1,slug),(16,slug),(44,(.212,slug[1],slug[2])),(66,(.212,slug[1],slug[2])),
                            (82,(.643,slug[1],slug[2])),(91,(.643,slug[1],slug[2])),(109,slug)])


def dispatch_rack():
    for x in (-1.47,1.47):
        slab('Rubber rack base plate',x,0,.066,.33,1.09,.125,.11,graphite)
        for y in (-.457,.462):
            box('Cargo rack extruded upright',(x,y,1.152),(.132,.13,2.28),ivory,.035)
            for k in range(12):
                box('Rack height indexing hole',(x,y-.071,.24+k*.161),(.056,.019,.029),graphite,.006)
    for level,z in enumerate((.20,.876,1.55)):
        slab('Wide package shelf',0,0,z,3.10,1.19,.146,.142,slate)
        box('Apricot impact rail',(0,-.597,z+.011),(2.94,.071,.091),apricot,.025)
        for i in range(3 if level != 1 else 2):
            x = (-.96 + i*.96) if level != 1 else -.79+i*1.57
            crate((x,.058,z+.08),(.79,.996,.752)[i],.756,.396+(i%2)*.092,
                  (ivory,apricot,mint)[(i+level)%3],f'S {level+1}{i+1}')
    slab('Rack header cover',0,0,2.26,3.13,1.18,.164,.17,ivory)
    box('Shelf locator plaque',(0,-.597,2.26),(1.24,.07,.13),apricot,.028)
    letters('READY FOR DISPATCH',0,-.638,2.26,.072,screen)


def glass_tube(name, radius, length, center, mat):
    return disc(name, center, radius, length, mat, (pi/2,0,0))


def optics_station():
    operator_desk('OPTICS ALIGNMENT', glacier)
    pivot = (.19,.282,1.397)
    disc('Wide azimuth track', pivot, .527,.092, graphite)
    disc('Stationary graduated azimuth band',(.19,.282,1.452),.498,.04,glacier)
    for i in range(28):
        a = 2*pi*i/28
        x,y = .19+sin(a)*.474,.282+cos(a)*.474
        index = box('Azimuth calibration tick',(x,y,1.474),(.013,.043 if i%7 == 0 else .025,.008),ivory,.003)
        index.rotation_euler.z = -a

    def fork():
        disc('Bearing assembly plate',(.19,.282,1.489),.401,.054,ivory)
        for x in (-.137,.517):
            box('Anodized optic fork',(x,.322,1.694),(.128,.26,.405),glacier,.048)
            disc('Protective azimuth seal',(x,.322,1.803),.122,.14,graphite,(0,pi/2,0))
    azimuth = component('Azimuth gimbal', pivot, fork)

    def barrel():
        glass_tube('Ivory optic barrel',.220,.744,(.19,.281,1.806),ivory)
        for y in (-.116,.443,.624):
            glass_tube('Blue knurled focus collar',.245,.083,(.19,y,1.806),glacier)
        glass_tube('Black objective cage',.221,.043,(.19,-.171,1.806),graphite)
        glass_tube('Coated objective lens',.177,.029,(.19,-.198,1.806),lens)
        glass_tube('Recessed inner optical reflection',.118,.009,(.19,-.214,1.806),sky)
        box('Rear fibre port',(.19,.696,1.811),(.299,.086,.254),slate,.042)
        box('Tracking sensor',(0,.396,1.958),(.143,.262,.114),glacier,.037)
    elevation = component('Elevation cradle', (.19,.322,1.803), barrel)
    attach(azimuth, [elevation])
    keys(azimuth,'rotation_euler',[(1,(0,0,0)),(14,(0,0,0)),(49,(0,0,.49)),(71,(0,0,.49)),(109,(0,0,0))])
    keys(elevation,'rotation_euler',[(1,(0,0,0)),(22,(0,0,0)),(53,(-.26,0,0)),(71,(-.26,0,0)),(109,(0,0,0))])


def optical_archive():
    slab('Padded optics archive footing',0,.015,.13,2.87,1.07,.20,.20,slate)
    slab('Sealed porcelain instrument case',0,.017,1.16,2.882,1.102,1.96,.21,ivory)
    for i,x in enumerate((-.9,0,.9)):
        box('Deep optical tray lining',(x,-.517,1.28),(.793,.31,1.57),graphite,.112)
        box('Glacier cartridge support',(x,-.688,1.28),(.688,.253,1.425),glacier,.083)
        for j in range(3):
            z = .850+j*.421
            glass_tube('Removable achromatic optic',.170,.162,(x,-.779,z),ivory)
            glass_tube('Optic grip ring',.143,.077,(x,-.881,z),graphite)
            glass_tube('Safely recessed lens',.111,.033,(x,-.912,z),lens if (i+j)%3 else sky)
        box('Labels beneath each optical tray',(x,-.819,.528),(.46,.042,.13),slate,.042)
        letters(f'FILTER 0{i+1}',x,-.854,.528,.061,light)
    slab('Ventilated filter cabinet crown',0,.016,2.176,2.920,1.135,.16,.18,glacier)
    box('Brushed calibration plaque',(0,-.54,2.186),(1.52,.073,.14),screen,.036)
    letters('LENS ARCHIVE',0,-.584,2.186,.081,light)


def annotate(path, markers):
    raw = path.read_bytes()
    size = unpack_from('<I', raw, 12)[0]
    document = loads(raw[20:20+size])
    animations = document.get('animations', [])
    if not animations:
        raise ValueError(f'{path.name} must contain authored motion')
    operation = {'name': 'Operate', 'samplers': [], 'channels': []}
    for animation in animations:
        offset = len(operation['samplers'])
        operation['samplers'].extend(animation['samplers'])
        operation['channels'].extend({**channel, 'sampler': channel['sampler'] + offset}
                                     for channel in animation['channels'])
    document['animations'] = [operation]
    document['scenes'][document.get('scene', 0)].setdefault('extras', {})['lumaWork'] = markers
    chunk = dumps(document, separators=(',', ':')).encode()
    chunk += b' ' * (-len(chunk) % 4)
    binary = raw[20+size:]
    path.write_bytes(pack('<4sIIII', b'glTF', 2, 20+len(chunk)+len(binary), len(chunk), 0x4E4F534A) + chunk + binary)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('LUMA porcelain shell', 'EEEADD', .34, .09)
    mint = rgb('Cultivation sea glass enamel', '87BAA1', .37, .13)
    apricot = rgb('Safety apricot enamel', 'E4A379', .40, .12)
    glacier = rgb('Glacier optical enamel', '92B4CA', .33, .17)
    graphite = rgb('Marine polymer seals', '304345', .59, .11)
    screen = rgb('Dark optical panel glass', '203B45', .28, .25)
    slate = rgb('Powder-coated support castings', '627C75', .54, .22)
    alloy = rgb('Champagne machined aluminum', 'C4B49E', .31, .57)
    sun = rgb('Diffuse warm lamp', 'FFE7BE', .40, emission=1.4)
    light = rgb('Mint ready light', 'B7EED1', .42, emission=1.2)
    leaf, young = rgb('Living foliage', '507B4F', .59), rgb('Tender seedlings', '91AF60', .57)
    soil = rgb('Coconut grow mats', '48533A', .96)
    lens = rgb('Objective green coating', '56AFA2', .22, .52)
    sky = rgb('Lens blue interference coating', '90CCDC', .23, .53)
    scene = bpy.context.scene
    scene.name = 'LUMA workrooms'
    scene.frame_start, scene.frame_end, scene.render.fps = 1, 109, 24
    models = [('cultivation-station', grow_station, True), ('seedling-rack', seedling_rack, False),
              ('dispatch-station', dispatch_station, True), ('dispatch-rack', dispatch_rack, False),
              ('optics-station', optics_station, True), ('optical-archive', optical_archive, False)]
    with TemporaryDirectory(prefix='merocosm-luma-workrooms-') as temporary:
        output = Path(temporary)
        finished_dir = output / 'finished'
        finished_dir.mkdir()
        layer = bpy.context.view_layer
        for i,(name,build,animated) in enumerate(models):
            collection = bpy.data.collections.new(name)
            scene.collection.children.link(collection)
            layer.active_layer_collection = layer.layer_collection.children[name]
            build()
            bpy.ops.object.select_all(action='DESELECT')
            objects = list(collection.objects)
            for obj in objects:
                obj.select_set(True)
            markers = {obj.name.split('.')[0]:(obj.location.x,obj.location.z,-obj.location.y)
                       for obj in objects if obj.name.startswith('LumaWork')}
            raw, finished = output / (name+'.glb'), finished_dir / (name+'.glb')
            bpy.ops.export_scene.gltf(filepath=str(raw),use_selection=True,export_apply=True,
                                      export_animations=animated,export_animation_mode='SCENE')
            run(['npx','--yes','@gltf-transform/cli@4.2.1','optimize',str(raw),str(finished),
                 '--compress','false','--instance','false','--simplify','false',
                 '--texture-compress','false','--palette','false'],check=True)
            if animated:
                annotate(finished,markers)
            root = anchor('Assembly '+name, (0,0,0))
            attach(root, [obj for obj in objects if not obj.parent])
            root.location = ((i//2-1)*6.6, (i%2)*3.9, 0)
        scene.frame_set(1)
        bpy.ops.object.select_all(action='DESELECT')
        for screen_area in (area for screen in bpy.data.screens for area in screen.areas if area.type == 'VIEW_3D'):
            view = screen_area.spaces.active
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = (0,1.5,1.2)
            view.region_3d.view_distance = 19
            view.region_3d.view_rotation = Vector((-6,12,-9)).to_track_quat('-Z','Y')
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'specialty-rooms.blend'))
        for asset in finished_dir.glob('*.glb'):
            (kit.LIBRARY / asset.name).write_bytes(asset.read_bytes())
