"""Model the reusable arcade bays and preview their assembled buildings."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_arcade_modeling',SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
DATA = loads((ROOT/'src/shared/luma-architecture-kit.json').read_text())


def profile(name, outline, y, depth, material, detail, radius=.04):
    return kit.profile(name,outline,y,depth,material,radius if detail else 0)


def deck(name, z, width, depth, height, material, detail, radius=.16):
    if detail:
        return slab(name,0,0,z,width,depth,height,radius,material)
    return box(name,(0,0,z),(width,depth,height),material,0)


def plinth(detail):
    deck('Rounded limestone structural foundation',.077,3.60,3.60,.154,stone,detail,.179)
    deck('Recessed neoprene wall isolation gasket',.169,3.46,3.46,.055,seal,detail)
    deck('Brushed inset foundation return',.209,3.44,3.44,.022,bronze,detail)
    if detail:
        for x in (-1.31,1.31):
            for y in (-1.754,1.754):
                box('Glazed perimeter alignment inlay',(x,y,.155),(.337,.052,.015),peach,.006)
        for side in (-1,1):
            for index in range(5):
                box('Shadow breaks in limestone casting',(index*.572-1.144,side*1.796,.078),(.017,.014,.049),bronze,.003)


def glass_bay(detail):
    deck('Warm cast ceramic lower enclosure',.32,3.50,3.50,.64,ivory,detail)
    deck('Marine compression seam',.667,3.49,3.49,.054,seal,detail)
    deck('Continuous insulated rounded corner glazing',1.425,3.46,3.46,1.47,glass,detail,.19)
    deck('Jade upper glazing cap',2.199,3.52,3.52,.187,sage,detail)
    deck('Flush continuous porcelain parapet',2.439,3.56,3.56,.282,ivory,detail)
    if detail:
        for side in (-1,1):
            for j in range(5):
                x = (j-2)*.61
                box('Brushed front glazing mullion',(x,side*1.741,1.427),(.042,.034,1.51),bronze,.009)
                box('Matching side glazing mullion',(side*1.741,x,1.427),(.034,.042,1.51),bronze,.009)
                if j % 2 == 0:
                    box('Privacy frit on glazing',(x,side*1.759,.802),(.51,.012,.158),opal,.018)
            box('Recessed under-eave task strip',(0,side*1.762,2.153),(2.97,.019,.027),milk,.008)
            box('Low turf facing drip rail',(side*1.758,0,.665),(.038,3.10,.030),bronze,.008)


def entry_bay(detail):
    deck('Radiused porcelain entry shell',1.265,3.56,3.56,2.53,ivory,detail,.19)
    for side in (-1,1):
        box('Recessed sides of vestibule',(side*1.773,.22,1.418),(.014,2.31,1.23),glass,.028 if detail else 0)
    outline = [(-1.51,.30), (1.51,.30),(1.47,1.85),(1.30,2.19),(.94,2.31),(-.94,2.31),(-1.30,2.19),(-1.47,1.85)]
    profile('Deep shaped celadon door frame',outline,-1.755,.039,sage,detail)
    outline = [(-1.31,.32),(1.31,.32),(1.28,1.86),(1.11,2.09),(.85,2.17),(-.85,2.17),(-1.11,2.09),(-1.28,1.86)]
    profile('Tinted glass envelope inside door portal',outline,-1.782,.021,glass,detail)
    for side in (-1,1):
        box('Ceramic sliding door stanchion',(side*.59,-1.799,1.224),(.058,.028,1.742),opal,.009 if detail else 0)
        box('Narrow warm portal sidelight',(side*.80,-1.800,1.227),(.032,.021,1.33),milk,.006 if detail else 0)
    deck('Upper terracotta shade band',2.493,3.56,3.56,.174,peach,detail,.20)
    if detail:
        box('Glass sliding door center join',(0,-1.804,1.198),(.033,.022,1.741),seal,.007)
        for dx in (-.095,.095):
            box('Vertical brushed finger bar',(dx,-1.824,1.171),(.055,.051,.270),bronze,.015)
        box('Mint direction inlay',(0,-1.819,.719),(1.20,.018,.104),sage,.020)
        for dx in (-1.49,1.49):
            box('Flush service access card', (dx,-1.807,.93),(.120,.025,.198),ink,.018)
            disc('Round door indicator',(dx,-1.832,.974),.028,.020,milk,(pi/2,0,0))
        letters('LUMA   ENTRY',0,-1.799,2.493,.106,ink)
    # The glass protrudes just beyond the face. Keep the back datum at the same depth.
    box('Back facade seal',(0,1.827,1.180),(2.03,.055,.08),sage,.015 if detail else 0)


def service_bay(detail):
    deck('Fired clay service base',.223,3.56,3.56,.446,stone,detail,.17)
    deck('Porcelain acoustic wall sleeve',1.377,3.52,3.52,2.064,ivory,detail,.22)
    deck('Service bay upper slate drip trim',2.484,3.55,3.55,.192,sage,detail)
    box('Deep sea-green portal reveal',(0,-1.777,1.386),(2.43,.078,1.903),seal,.081 if detail else 0)
    box('Laminated ash roll-up door',(0,-1.821,1.312),(2.31,.064,1.703),ash,.057 if detail else 0)
    box('Top glazed weather transom',(0,-1.825,2.154),(2.13,.042,.24),glass,.026 if detail else 0)
    box('Protective rear examination glazing',(0,1.788,1.559),(2.16,.049,.87),glass,.067 if detail else 0)
    if detail:
        for row in range(10):
            box('Fold line in ash shutter',(0,-1.860,.525+row*.167),(2.26,.021,.021),bronze,.005)
        for side in (-1,1):
            box('Deep apricot portal edge',(side*1.31,-1.777,1.289),(.115,.144,1.641),peach,.035)
            for index in range(8):
                y = (index-3.5)*.307
                box('Raised porcelain acoustic rib',(side*1.771,y,1.491),(.068,.077,1.503),ivory,.022)
            for offset in (-.79,-.43,-.07,.29,.65):
                box('Cabinet ventilation slit',(side*1.807,offset,.567),(.022,.190,.056),seal,.009)
            box('Dry-deck amber edge inlay',(side*.78,-1.883,.381),(.215,.080,.031),peach,.009)
        letters('LUMA   SERVICE',0,-1.789,2.469,.098,ink)
        box('Muted white strip over workshop',(0,-1.829,2.153),(2.14,.026,.027),milk,.008)
    box('Back wall window hood',(0,1.878,2.045),(2.40,.080,.132),sage,.026 if detail else 0)


def foliage(name, x, y, z, scale, material, angle):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(x,y,z))
    obj = kit.add(name,bpy.context.object,material)
    obj.scale = scale
    obj.rotation_euler.z = angle
    return obj


def tuft(x, y, z, height, phase, finish):
    points, faces = [], []
    for blade in range(7):
        angle = phase + blade*2.39996
        u,v = cos(angle),sin(angle)
        scale = .72 + .26*sin(.43 + blade*1.79)**2
        width = .045 if blade%3 else .058
        offset = len(points)
        for t in (0,.22,.49,.75,1):
            lean = (.12+blade*.015)*t*t
            xx,yy,zz = x+u*lean,y+v*lean,z+height*scale*t
            spread = width * (.11+.89*sin(pi*t)**.76)
            points.extend([(xx-v*spread,yy+u*spread,zz),(xx+u*.012,yy+v*.012,zz+.013),(xx+v*spread,yy-u*spread,zz)])
        for step in range(4):
            a = offset+step*3
            faces.extend([(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)])
    kit.mesh('Folded upright meadow blades',points,faces,finish)


def terrace(detail):
    deck('Rimmed ash roof platform',.105,3.58,3.58,.210,ash,detail,.21)
    for side in (-1,1):
        box('Cast terrace guard rim',(side*1.698,0,.425),(.134,3.36,.505),ivory,.055 if detail else 0)
        box('Sage end-cap edge',(0,side*1.711,.306),(3.35,.111,.291),sage,.048 if detail else 0)
    for x in (-.98,.98):
        box('Raised powder-coated planting trough',(x,.21,.275),(.845,2.63,.209),sage,.068 if detail else 0)
        box('Dark soil bed behind terrace trim',(x,.21,.383),(.722,2.44,.034),soil,.028 if detail else 0)
        if detail:
            for index in range(7):
                for side in (-1,1):
                    y = -1.12 + index*.39 + side*.059
                    tuft(x+side*.145,y,.401,.35+(index%3)*.046,side+index*.53,plant if index%3 else young)
                if index in (1,4,6):
                    y = -1.12+index*.39
                    for side in (-1,1):
                        r = .041*side
                        h = .748+.051*side
                        box('Upright green meadow flower stem',(x+r,y,(.403+h)/2),(.018,.018,h-.403),plant,.003)
                        disc('Cream wildflower crown',(x+r,y,h),.072,.031,gold)
                        disc('Shallow flower center',(x+r,y,h+.022),.030,.020,young)
        else:
            for y in (-.67,.28,1.10):
                foliage('Simplified roof meadow tuft',x,y,.56,(.37,.48,.27),plant,0)


def lantern(detail):
    deck('Porcelain curb for serviceable roof lantern',.105,3.58,3.58,.210,ivory,detail,.18)
    outline = [(-1.62,.20),(-1.62,.41),(-.94,.98),(.76,.98),(1.56,.43),(1.56,.20)]
    profile('Swept insulated glazed roof monitor',outline,.09,2.81,glass,detail,.063)
    for side in (-1,1):
        hood = [(-1.73,.411),(-.98,1.02),(.82,1.02),(1.69,.464),(1.69,.374),(.81,.934),(-.96,.934),(-1.73,.302)]
        profile('Folded apron of ceramic roof monitor',hood,.09+side*.11,2.88,ivory,detail,.023)
        box('Rounded front enclosure band',(0,side*1.51,.53),(1.75,.089,.095),sage,.026 if detail else 0)
        if detail:
            for index in range(5):
                x = (index-2)*.33
                box('Optical roof glazing drip retainer',(x,side*1.513,.724),(.036,.069,.391),bronze,.011)
            for x in (-1.64,1.64):
                box('Bronze outer weathering bead',(x,side*1.143,.37),(.107,.32,.060),bronze,.017)
    if detail:
        for pos in (-1.07,-.69,-.31,.07,.45,.83,1.21):
            box('Glazed roof crown seam',(0,pos,1.013),(1.79,.023,.014),sage,.004)


def solar_roof(detail):
    deck('Porcelain drip grid',.087,3.58,3.58,.174,ivory,detail,.19)
    for x in (-1.15,1.14):
        profile('Tapered folded roof support',[(x-.093,.16),(x+.093,.16),(x+.125,.55),(x-.04,.566)],.68,.193,sage,detail)
    # Two thin folds set the direction of the glass and shed water toward the overhang.
    for side in (-1,1):
        y = side*.72
        spine = box('Folded ash-backed solar canopy',(0,y,.628),(3.40,1.52,.137),sage,.068 if detail else 0)
        spine.rotation_euler.x = side*.26
        panel = box('Set-in solar glass surface',(0,y,.702),(3.21,1.38,.053),solar,.048 if detail else 0)
        panel.rotation_euler.x = side*.26
        if detail:
            for x in (-1.57,-1.05,-.52,0,.52,1.05,1.57):
                rib = box('Brushed thin photovoltaic separator',(x,y,.741),(.023,1.39,.016),bronze,.006)
                rib.rotation_euler.x = side*.26
            for j in (-.41,0,.41):
                bar = box('Visible split in solar cell grid',(0,y+j,.738+side*j*.26),(3.13,.015,.009),opal,.003)
                bar.rotation_euler.x = side*.26
    box('Continuous pale roof saddle',(0,0,.468),(3.39,.18,.083),ivory,.022 if detail else 0)


def gallery_link(detail):
    deck('Rounded gallery transfer floor',.107,3.68,1.60,.214,ash,detail,.167)
    deck('Pale compression beam below glazing',.249,3.68,1.57,.071,sage,detail,.14)
    deck('Smoked blue gallery side glazing',1.033,3.66,1.52,1.566,glass,detail,.16)
    deck('Tapered porcelain gallery roof',1.805,3.68,1.60,.170,ivory,detail,.18)
    for side in (-1,1):
        box('Warm threshold wall trim',(0,side*.779,.376),(3.45,.043,.196),sage,.025 if detail else 0)
        if detail:
            for x in (-1.55,-1.02,-.51,0,.51,1.02,1.55):
                box('Thin bronze gallery mullion',(x,side*.772,1.079),(.052,.048,1.40),bronze,.013)
            box('Continuous frosted white gallery edge',(0,side*.803,.497),(3.40,.014,.102),opal,.012)


def bounds(collection):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    shapes = [obj.evaluated_get(graph) for obj in collection.objects if obj.type in ('MESH','CURVE','FONT')]
    points = [obj.matrix_world @ Vector(corner) for obj in shapes for corner in obj.bound_box]
    return [Vector(choose(p[i] for p in points) for i in range(3)) for choose in (min,max)]


def instance(owner, collection, name, position, scale=(1,1,1), turn=0):
    item = bpy.data.objects.new(name,None)
    owner.objects.link(item)
    item.instance_type = 'COLLECTION'
    item.instance_collection = collection
    item.location, item.scale = position,scale
    item.rotation_euler.z = turn*pi/2
    return item


def assembled_building(id, modules, scene, data=DATA):
    recipe = data['buildings'][id]
    assembly = bpy.data.collections.new(id.removeprefix('luma/'))
    scene.collection.children.link(assembly)
    def add(asset, x, y, z, turn=0):
        source, bounds = modules[asset]
        dimensions = data['modules'][asset]
        scale = (dimensions['width']/bounds.x,dimensions['depth']/bounds.y,dimensions['height']/bounds.z)
        instance(assembly,source,source.name,(x,-z,y),scale,turn)
        return dimensions['height']
    for column in recipe['columns']:
        y = 0
        for asset in ['luma/arcade-plinth',*column['bays'],column['roof']]:
            y += add(asset,column['x'],y,column['z'],column.get('turn',0))
    for link in recipe['links']:
        add(link['asset'],link['x'],link['y'],link['z'],link['turn'])
    scene.collection.children.unlink(assembly)
    return assembly


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm porcelain composite','F1E8D8',.40,.10)
    sage = rgb('Sea-glass jade satin enamel','84AE9E',.40,.20)
    peach = rgb('Apricot ceramic','DD9D78',.39,.14)
    glass = rgb('Petrol-blue insulating facade glass','38666A',.24,.44)
    solar = rgb('Deep teal photovoltaic glass','305660',.28,.45)
    seal = rgb('Marine neoprene isolator','344648',.59,.08)
    ink = rgb('Dark olive letters','35474A',.45,.11)
    opal = rgb('Wash-resistant pale blue ceramic','B9CECA',.43,.12)
    milk = rgb('Diffused cream task lenses','FFF1D3',.34,.11,.85)
    bronze = rgb('Champagne anodized trim','CAA889',.40,.47)
    ash = rgb('Ash service joinery','B58D65',.61,.03)
    stone = rgb('Fine mineral aggregate','BEC1B0',.74,.08)
    soil = rgb('Dark meadow soil','54594C',.92,.01)
    plant = rgb('Blue sage roof meadow','6C9A77',.71,.04)
    young = rgb('Lemon jade roof meadow','9EB987',.68,.04)
    gold = rgb('Warm ivory flower heads','E2BC7F',.65,.03)

    recipes = [plinth, glass_bay, entry_bay, service_bay, terrace, lantern, solar_roof, gallery_link]
    scene = bpy.context.scene
    scene.name = 'LUMA Arcade buildings'
    source_scene = bpy.data.scenes.new('Editable arcade modules')
    assemblies, modules = [], {}
    for index, (id, recipe) in enumerate(zip(DATA['modules'],recipes,strict=True)):
        name = id.removeprefix('luma/')
        for detail in (True,False):
            suffix = '' if detail else '-overview'
            position = ((index%4-1.5)*5,(index//4)*5 + (0 if detail else 12),0)
            assembled = model.assembly(name+suffix,lambda: recipe(detail),position)
            collection,_,_ = assembled
            source_scene.collection.children.link(collection)
            low, high = bounds(collection)
            collection.instance_offset = ((low.x+high.x)/2,(low.y+high.y)/2,low.z)
            if detail: modules[id] = collection,high-low
            assemblies.append(assembled)
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    for collection,_,_ in assemblies:
        scene.collection.children.unlink(collection)
    buildings = {id:assembled_building(id,modules,scene) for id in DATA['buildings']}
    exhibits = {}
    for (id, building), (x,y) in zip(buildings.items(),[(-6.6,-4.7),(6.7,-4.7),(-5.9,5.9),(6.7,5.9)],strict=True):
        exhibits[id] = instance(scene.collection,building,DATA['buildings'][id]['name'],(x,y,0))
    dressed = surface_materials.dress(bpy.data.materials,packed=True)
    focus = Vector((0,.6,1.55))
    camera = scene.camera
    camera.location = (13,-25,20)
    camera.data.ortho_scale = 31.7
    camera.rotation_euler = (focus-camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.type = 'MATERIAL'
        view.region_3d.view_location = focus
        view.region_3d.view_distance = 29
        view.region_3d.view_rotation = (focus-camera.location).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'architecture-kit.blend'))
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--thumbnails' in args:
        scene.render.resolution_x,scene.render.resolution_y = 360,248
        scene.render.image_settings.file_format = 'WEBP'
        scene.render.image_settings.quality = 88
        scene.cycles.samples = 12
        for id,exhibit in exhibits.items():
            for other in exhibits.values():
                other.hide_render = other != exhibit
            exhibit.location = (0,0,0)
            camera.location = (9,-12,9)
            camera.data.ortho_scale = 13
            camera.rotation_euler = (Vector((0,0,1.5))-camera.location).to_track_quat('-Z','Y').to_euler()
            scene.render.filepath = str(ROOT/'public'/'luma-thumbnails'/(id.removeprefix('luma/')+'.webp'))
            bpy.ops.render.render(write_still=True)
    surface_materials.disconnect(dressed)
    for collection,root,_ in assemblies:
        scene.collection.children.link(collection)
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root)
        scene.collection.children.unlink(collection)
