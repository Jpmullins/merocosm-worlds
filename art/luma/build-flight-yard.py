"""Build the LUMA flight hangar, its apron and reusable survey charging equipment."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin
from pathlib import Path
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
dock_lights = loads((SOURCE.parents[1] / 'src' / 'shared' / 'luma-dock-lights.json').read_text())


def arch(name, x, y, radius, thickness, rise, mat, detail):
    count = 24 if detail else 10
    point = lambda r, a: (x + r*cos(a), rise + r*.68*sin(a))
    angles = [pi*i/count for i in range(count+1)]
    outline = [point(radius,a) for a in angles] + [point(radius-thickness,a) for a in reversed(angles)]
    return kit.profile(name, outline, y, .185 if detail else .11, mat, .018)


def hangar(detail):
    slab('Cast quartz service hangar base',0,0,.086,9,6.51,.172,.38,stone)
    slab('Inner workshops wash deck',.56,.39,.204,7.58,4.98,.094,.57,shell)
    x0, spring, roof_radius = .93, 1.55, 3.32
    angles = [pi*i/(34 if detail else 20) for i in range((34 if detail else 20)+1)]
    points = [(x0+roof_radius*cos(a), y, spring+.68*roof_radius*sin(a))
              for y in (-2.53,2.64) for a in angles]
    length = len(angles)
    faces = [(i,i+length,i+1+length,i+1) for i in range(length-1)]
    roof = kit.mesh('Continuous porcelain hangar roof',points,faces,shell)
    roof.modifiers.new('Formed roof sheet', 'SOLIDIFY').thickness = .10
    for y in ([-2.52,-1.13,.15,1.42,2.63] if detail else [-2.52,2.63]):
        arch('Segmented roof portal',x0,y,3.37,.256,spring,enamel if y < -2.5 else shell,detail)
        for x in (x0-3.21,x0+3.21):
            box('Ceramic portal column',(x,y,.895),(.262,.32,1.48),shell,.062)
    if detail:
        for a in (pi/6,pi/2,5*pi/6):
            x,z = x0+3.359*cos(a),spring+3.359*.68*sin(a)
            ridge = box('Integral roof standing seam',(x,.05,z),(.034,5.21,.057),enamel,.012)
            ridge.rotation_euler.y = pi/2-a
    box('Rear maintenance wall',(.93,2.46,.97),(6.29,.24,1.47),frame,.061)
    for x in (x0-3.21,x0+3.21):
        box('Sandwich workshop side wall',(x,.81,.896),(.192,3.81,1.40),enamel,.045)
    # Keep the two front bays open so their equipment and the curved roof lining remain visible.
    for x in (-.51,2.43):
        slab('Cast-in workshop strip',x,-.61,.274,2.54,3.87,.086,.14,shade)
        for dx in (-.99,.99):
            box('Satin repositioning rail',(x+dx,-.62,.332),(.082,3.67,.058),metal,.017)
        box('Recessed laydown block',(x,1.23,.648),(1.69,1.31,.67),shell,.148)
        box('Soft pad laid on the service block',(x,1.256,1.011),(1.55,1.181,.064),enamel,.092)
        if detail:
            for k in range(8):
                box('Inset dock charging fingers',(x+(k-3.5)*.153,.602,.802),(.087,.072,.18),warning,.014)
            for dx in (-1.01,1.01):
                box('Charge rail safety marker',(x+dx,-2.39,.362),(.125,.27,.028),warning,.009)
    for x in (-1.86,3.76):
        box('Luminous covered work rail',(x,-1.71,1.568),(.065,1.36,.034),lamp,.012)
    box('Central glulam service portal',(.943,-2.59,.833),(.191,.295,1.40),ivory,.043)
    box('Entry lintel with two bay names',(x0,-2.602,1.526),(6.04,.293,.294),shell,.062)
    if detail:
        letters('SERVICE  01',-.572,-2.761,1.537,.112,frame)
        letters('SERVICE  02',2.415,-2.761,1.537,.112,frame)
        for x in (-2.13,.93,4):
            box('Hangar downlighting',(x,-2.639,1.356),(.267,.148,.047),lamp,.015)

    # The pedestrian entrance occupies the tower on the far side of the apron.
    slab('Rounded ground operations office',-3.478,.43,1.46,1.84,5.0,2.49,.27,ivory)
    slab('Office roof cap',-3.478,.43,2.743,1.89,5.09,.141,.27,enamel)
    box('Recessed office curtain wall',(-3.478,-2.103,1.592),(1.469,.142,1.730),glass,.084)
    box('Clay entrance hood',(-3.478,-2.40,2.236),(1.612,.621,.196),warning,.071)
    slab('Pedestrian entry threshold',-3.478,-2.744,.225,1.65,.815,.126,.104,shell)
    if detail:
        letters('FLIGHT YARD',-3.478,-2.724,2.25,.129,ivory)
        box('Sliding entry mullion',(-3.478,-2.206,1.557),(.077,.072,1.60),frame,.015)
        for x in (-3.60,-3.35):
            box('Door pull',(x,-2.245,1.478),(.042,.042,.249),metal,.014)
        for y in (-1.26,-.48,.3,1.08,1.86,2.64):
            box('Brushed sunshade louver',(-4.437,y,1.60),(.087,.119,1.608),enamel,.033)
        for x in (-.08,.62,1.32,2.02):
            panel = box('Roof service monitor glazing',(x,.515,3.829),(.634,1.31,.113),glass,.037)
            panel.rotation_euler.y = -.072
        x = -3.53
        disc('Roof weather mast socket',(x,1.72,2.86),.195,.112,frame)
        box('Roof anemometer stem',(x,1.72,3.08),(.059,.059,.452),metal,.019)
        box('Compact weather instrumentation',(x,1.72,3.31),(.422,.102,.087),enamel,.024)


def flight_apron():
    slab('Quartz apron foundation',0,0,.041,11.20,8.24,.082,.28,stone)
    for row in range(3):
        for column in range(4):
            x,z = (column-1.5)*2.74, (row-1)*2.74
            slab('Raised aggregate apron panel',x,z,.109,2.63,2.62,.054,.09,shade)
            for side in (-1,1):
                if 0 <= column + side < 4:
                    box('Inlaid apron tie-down',(x+side*1.37,z+.99,.11),(.059,.124,.058),metal,.007)
    for x in (-5.498,5.498):
        box('Warm edge safety stripe',(x,0,.113),(.074,7.84,.062),warning,.007)
    for y in (-4.086,4.086):
        box('Inlaid apron alignment stripe',(0,y,.113),(10.29,.061,.062),ivory,.008)


def dock_lens():
    return box('Sealed translucent status lens',(0,0,0),(.071,.178,.019),lamp,.008)


def charger(with_lights=True):
    outline = kit.rounded_outline(2.38,2.38,.38,0)
    for name, scale, z, height, mat in [
        ('Buffered island isolation edge',1,.068,.136,frame),
        ('Porcelain dock tray',.974,.152,.103,shell),
        ('Dark removable contact mat',.879,.210,.063,shade),
    ]:
        kit.extrusion(name,[(x*scale,y*scale) for x,y in outline],height,mat,lambda x,y,d:(x,y,z+d),.028)
    for side in (-1,1):
        box('Recess for the aircraft skid',(side*.244,0,.242),(.195,1.574,.047),enamel,.032)
        for k in range(7):
            box('Machined charge contact',(side*.245,(k-3)*.167,.26),(.127,.089,.026),metal,.008)
    for light in dock_lights['guides']:
        xyz = (light['x'], -light['z'], .239)
        housing = box('Replaceable ceramic guide carrier',xyz,(.19,.34,.056),enamel,.027)
        housing.rotation_euler.z = light['rotation']
        gasket = box('Black guide lens gasket',(*xyz[:2],.259),(.115,.222,.019),frame,.008)
        gasket.rotation_euler.z = light['rotation']
    box('Satin rear alignment marker',(0,1.098,.212),(.420,.101,.037),warning,.012)
    slab('Embedded charge meter bezel',0,-1.03,.239,.84,.212,.055,.07,frame)
    for side in (-1,1):
        disc('Flush charge meter retaining screw',(side*.345,-1.031,.266),.026,.011,metal)
        box('Apricot ceramic pickup guide',(side*.485,-1.015,.244),(.092,.233,.031),warning,.012)
        for slot in range(3):
            box('Recessed anti-skid drain',(.17*slot*side+side*.553,0,.241),(.084,.55,.009),frame,.004)
    letters('CHARGE',0,-1.181,.145,.079,ivory)
    if with_lights:
        charger_lights()


def charger_lights():
    for light in dock_lights['guides']:
        lens = dock_lens()
        lens.location = (light['x'],-light['z'],dock_lights['height'])
        lens.rotation_euler.z = light['rotation']
    gauge = dock_lights['gauge']
    for segment in range(gauge['count']):
        lens = dock_lens()
        lens.name = 'Charge gauge segment'
        lens.location = ((segment-(gauge['count']-1)/2)*gauge['spacing'],-gauge['z'],dock_lights['height'])
        lens.scale.y = gauge['lengthScale']


def controller():
    slab('Anchored yard controller sole',0,0,.073,.53,.48,.139,.085,frame)
    slab('Porcelain charge tower',0,0,.52,.387,.481,.85,.079,shell)
    slab('Apricot controller top',0,0,.982,.453,.545,.115,.094,warning)
    box('Optical status panel',(0,-.236,.706),(.274,.044,.319),glass,.028)
    for i in range(4):
        box('Active dock status segment',(-.088+i*.061,-.264,.784),(.042,.02,.099),lamp,.005)
    box('Yard controller bypass lock',(0,-.263,.475),(.131,.051,.06),metal,.023)
    disc('Beacon glazed crown',(0,0,1.062),.116,.101,lamp)
    disc('Beacon protection rim',(0,0,1.113),.121,.032,metal)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    shell = rgb('Satin warm hangar ceramic','ECECDD',.32,.07)
    ivory = rgb('Chalk enamel office door surround','F6EFDB',.38,.11)
    enamel = rgb('Sea-glass covering','86B4A4',.35,.18)
    shade = rgb('Dark service deck finish','687E78',.68,.07)
    stone = rgb('Quartz apron block','B8BCAC',.80,.07)
    frame = rgb('Marine rubber frame','30494A',.57,.11)
    metal = rgb('Champagne coated charge fingers','BBAF96',.33,.50)
    glass = rgb('Coated office green glass','416D75',.23,.49)
    warning = rgb('Apricot traffic ceramic','E3A077',.45,.09)
    lamp = rgb('Warm mint dock lens','CEF5D9',.33,.12,1.16)
    models = {
        'flight-hangar': lambda: hangar(True), 'flight-hangar-overview': lambda: hangar(False),
        'flight-apron': flight_apron, 'survey-charge-pad': lambda: charger(False),
        'survey-dock-lens': dock_lens, 'flight-controller': controller,
    }
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    unknown = set(args) - models.keys()
    if unknown:
        raise ValueError(f'Unknown asset names: {sorted(unknown)}')
    scene = bpy.context.scene
    scene.name = 'LUMA flight yard'
    layer = bpy.context.view_layer
    with TemporaryDirectory(prefix='merocosm-luma-flight-yard-') as temporary:
        kit.OUTPUT = Path(temporary)
        finished = kit.OUTPUT / 'finished'
        finished.mkdir()
        for name, build in models.items():
            collection = bpy.data.collections.new(name)
            scene.collection.children.link(collection)
            layer.active_layer_collection = layer.layer_collection.children[name]
            build()
            for obj in collection.objects:
                if name.endswith('-overview'):
                    for modifier in obj.modifiers:
                        if modifier.type == 'BEVEL':
                            modifier.segments = 1
            if args and name not in args:
                continue
            kit.export(name,list(collection.objects))
            run(['npx','--yes','@gltf-transform/cli@4.2.1','optimize',
                 str(kit.OUTPUT/f'{name}.glb'),str(finished/f'{name}.glb'),
                 '--instance','false','--compress','false','--simplify','false',
                 '--texture-compress','false','--palette','false'],check=True)

        bpy.data.collections['flight-hangar-overview'].hide_viewport = True
        bpy.data.collections['flight-hangar-overview'].hide_render = True
        bpy.data.collections['survey-dock-lens'].hide_viewport = True
        bpy.data.collections['survey-dock-lens'].hide_render = True
        layer.active_layer_collection = layer.layer_collection.children['survey-charge-pad']
        charger_lights()
        for name, offset in [('flight-apron',(3.39,-8.6,.03)),('survey-charge-pad',(-.72,-5.86,.166)),('flight-controller',(8.66,-5.16,.166))]:
            group = bpy.data.collections[name]
            root = bpy.data.objects.new(name,None)
            group.objects.link(root)
            for obj in list(group.objects):
                if obj != root:
                    obj.parent = root
            root.location = offset
            if name == 'survey-charge-pad':
                pad_objects = list(root.children)
                for row in range(3):
                    for column in range(4):
                        if row == 0 and column == 0:
                            continue
                        for obj in pad_objects:
                            copy = obj.copy()
                            group.objects.link(copy)
                            copy.location += Vector((column*2.74,-row*2.74,0))
        bpy.ops.object.select_all(action='DESELECT')
        for area in (area for screen in bpy.data.screens for area in screen.areas if area.type == 'VIEW_3D'):
            view = area.spaces.active
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = (2,-5.7,.8)
            view.region_3d.view_distance = 21
            view.region_3d.view_rotation = Vector((-7,16,-13)).to_track_quat('-Z','Y')
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'flight-yard.blend'))
        for asset in finished.glob('*.glb'):
            (kit.LIBRARY/asset.name).write_bytes(asset.read_bytes())
