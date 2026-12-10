"""Assemble the Merocosm catalog into a portable Blender Asset Browser library."""

from collections import defaultdict
from json import dumps, loads
from math import pi
from pathlib import Path
from re import sub
import sys
from uuid import NAMESPACE_URL, uuid5

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
PUBLIC = ROOT/'public'
LIBRARY = 'Merocosm LUMA.blend'
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

# Use editable source collections when their rig or small manufactured parts
# carry information beyond the runtime mesh. Each origin is a Blender object.
MASTERS = {
    'luma/workstation': ('workstation', 'Collection', 'LUMA • habitat workstation'),
    'luma/campus-tram': ('campus-tram', 'campus-tram', 'campus-tram assembly'),
    'luma/weather-station': ('weather-station', 'Weather station', ''),
    'luma/field-beacon': ('field-outpost', 'field-beacon', 'field-beacon assembly'),
    'luma/survey-charge-pad': ('flight-yard', 'survey-charge-pad', '@ground'),
    'luma/survey-hub': ('survey-hub', 'survey-hub', ''),
    'luma/survey-hub-apron': ('survey-hub', 'survey-hub-apron', ''),
    'luma/wind-rotor': ('renewables', 'wind-rotor', 'wind-rotor assembly'),
    'luma/solar-canopy': ('renewables', 'solar-canopy', 'solar-canopy assembly'),
    'luma/promenade-gate': ('promenade-gate', 'promenade-gate', 'promenade-gate assembly'),
    'luma/aerial-survey-station': ('survey-range', 'aerial-survey-station', 'aerial-survey-station assembly'),
    'luma/meadow-butterfly': ('meadow-butterfly', 'meadow-butterfly', 'meadow-butterfly assembly'),
    'survey-drone': ('survey-drone', 'survey-drone', ''),
    'survey-scout': ('survey-scout', 'survey-scout', ''),
    'survey-relay': ('survey-relay', 'survey-relay', ''),
    'survey-kingfisher': ('survey-kingfisher', 'survey-kingfisher', ''),
    'survey-skylark': ('survey-skylark', 'survey-skylark', ''),
    'service-rover': ('ground-mobility', 'service-rover', 'Assembly service-rover'),
    'freight-rover': ('campus-freight','freight-rover','freight-rover assembly'),
    'luma/freight-lift': ('campus-freight','freight-lift','freight-lift assembly'),
    'luma/freight-tote': ('campus-freight','freight-tote','freight-tote assembly'),
}
for plant in ('silvergrass','daisies','fern','limestone','bank','birch'):
    stem = 'meadow-'+plant
    MASTERS['luma/'+stem] = ('meadow-kit',stem,stem+' assembly')
for furnishing in ('curved-banquette','reading-table','tea-bar','reed-screen','canopy-mobile','reading-rug'):
    MASTERS['luma/'+furnishing] = ('conservatory',furnishing,'')
ARCHITECTURE = {'modules': {}, 'buildings': {}}
for stem in ('architecture-kit','forum-kit','market-kit'):
    architecture = loads((ROOT/f'src/shared/luma-{stem}.json').read_text())
    for group in ARCHITECTURE:
        ARCHITECTURE[group].update(architecture[group])
        for key in architecture[group]:
            MASTERS[key] = (stem,key.removeprefix('luma/'),'')
for item in ('canal-reach','canal-headwater','quay-bridge','quay-pier','tide-sampler'):
    MASTERS['luma/'+item] = ('waterfront',item,item+' assembly')
PUBLISHED = loads((ROOT/'src/shared/luma-published-assets.json').read_text())
for group in PUBLISHED.values():
    for key, entry in group.items():
        source = entry['source']
        MASTERS[key] = (source['blend'].removesuffix('.blend'),source['collection'],'@ground')
MATERIALS = {
    'ash-timber': ('Ash timber', 'Natural bronze timber deck', (.46,.31,.16,1)),
    'limestone': ('Limestone', 'Limestone composite in warm gray', (.78,.74,.65,1)),
    'porcelain': ('Glazed porcelain', 'Warm porcelain composite', (.85,.89,.83,1)),
}


def catalog_uuid(path):
    return str(uuid5(NAMESPACE_URL, 'merocosm://blender-assets/' + path))


def set_asset(block, identifier, path, description, tags, thumbnail):
    block.asset_mark()
    block['merocosm_asset_id'] = identifier
    info = block.asset_data
    info.author = 'Merocosm LUMA'
    info.description = description
    info.catalog_id = catalog_uuid(path)
    for tag in dict.fromkeys(tags):
        info.tags.new(tag)
    with bpy.context.temp_override(id=block):
        result = bpy.ops.ed.lib_id_load_custom_preview(filepath=str(PUBLIC/thumbnail))
    if result != {'FINISHED'} or not all(block.preview.image_size):
        raise ValueError(f'Could not attach a preview to {identifier}.')


def source_collections(entries):
    grouped = defaultdict(dict)
    for entry in entries:
        key = entry['id']
        if key in MASTERS:
            file,name,origin = MASTERS[key]
            grouped[file][key] = name,origin
        elif entry['group'] == 'prop':
            stem = Path(entry['path']).stem
            grouped['site-kit'][key] = stem, stem+' assembly'
    models = {}
    for file, parts in grouped.items():
        with bpy.data.libraries.load(str(SOURCE/(file+'.blend')), link=False) as (source, target):
            target.collections = [name for name,_ in parts.values()]
            absent = set(target.collections) - set(source.collections)
            if absent:
                raise ValueError(f'{file} lacks these authoring collections: {sorted(absent)}')
        for (key,(_name,origin)),collection in zip(parts.items(),target.collections,strict=True):
            if collection is None:
                raise ValueError(f'Could not append {key} from {file}.blend')
            models[key] = collection,origin,file+'.blend'
    return models


def share_architecture_modules(masters):
    # A second source file can include its own editable copy of a shared bay.
    # Relink the library facades to the canonical collection before naming the entries.
    for key in ARCHITECTURE['buildings']:
        building,_,_ = masters[key]
        for piece in building.objects:
            source = piece.instance_collection
            if source:
                asset = 'luma/'+source.name.split('.',1)[0]
                if asset in ARCHITECTURE['modules']:
                    piece.instance_collection = masters[asset][0]


def import_export(entry):
    scene = bpy.context.scene
    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(PUBLIC/entry['path']))
    objects = set(scene.objects)-before
    controls = {bone.custom_shape for obj in objects if obj.type == 'ARMATURE'
                for bone in obj.pose.bones if bone.custom_shape}
    for obj in controls:
        obj.hide_render = True
        for owner in tuple(obj.users_collection):
            owner.objects.unlink(obj)
    objects -= controls
    if not any(obj.type == 'MESH' for obj in objects):
        raise ValueError(f"{entry['id']} glTF has no meshes")
    collection = bpy.data.collections.new(entry['name'])
    for obj in objects:
        for owner in tuple(obj.users_collection):
            owner.objects.unlink(obj)
        collection.objects.link(obj)
    return collection


def normalize_source(collection, origin):
    if not origin:
        return
    if origin == '@ground':
        # This collection has no assembly root and is staged away from the yard.
        floor = [obj.matrix_world @ Vector(point) for obj in collection.all_objects
                 if obj.type in {'MESH','CURVE','FONT'} for point in obj.bound_box]
        if not floor:
            raise ValueError(f'{collection.name} has no geometry to place')
        collection.instance_offset = (0,0,0)
        low,high = [Vector(choose(p[index] for p in floor) for index in range(3)) for choose in (min,max)]
        collection.instance_offset = ((low.x+high.x)/2,(low.y+high.y)/2,low.z)
    else:
        def matches(obj):
            return obj and (obj.name == origin or obj.name.startswith(origin+'.'))
        root = next((obj for obj in collection.all_objects if matches(obj)),None)
        if root is None:
            # The workstation's assembly empty lives at the source scene root.
            root = next((obj.parent for obj in collection.all_objects if matches(obj.parent)),None)
            if root:
                collection.objects.link(root)
                bpy.context.view_layer.update()
        if root is None:
            raise ValueError(f'{collection.name} has no assembly origin named {origin}')
        collection.instance_offset = root.matrix_world.translation


def animation_names(collection):
    actions = set()
    for obj in collection.all_objects:
        animation = obj.animation_data
        if not animation:
            continue
        if animation.action:
            actions.add(animation.action.name)
        actions.update(strip.action.name for track in animation.nla_tracks for strip in track.strips if strip.action)
    return sorted(actions)


def instance(parent, model, name, where=(0,0,0), turn=0):
    item = bpy.data.objects.new(name, None)
    parent.objects.link(item)
    item.instance_type, item.instance_collection = 'COLLECTION',model
    item.empty_display_size = .19
    item.location, item.rotation_euler.z = where,turn
    return item


def colorway(source, slot_name, option):
    model = bpy.data.collections.new(source.name + ' · ' + option['name'])
    model.instance_offset = source.instance_offset
    objects = {original:original.copy() for original in source.all_objects}
    tinted = {}
    for original,obj in objects.items():
        model.objects.link(obj)
        if original.parent in objects:
            obj.parent = objects[original.parent]
        for slot in obj.material_slots:
            material = slot.material
            if not material or sub(r'\.\d{3}$','',material.name) != slot_name:
                continue
            if material not in tinted:
                surface_materials.dress([material],packed=True)
                tinted[material] = surface_materials.tint_copy(material,option)
            slot.link = 'OBJECT'
            slot.material = tinted[material]
    return model


def make_layout(entry, assets, colorways):
    model = bpy.data.collections.new(entry['name'])
    for piece in entry['items']:
        source = assets[piece['asset']]
        finish = surface_materials.site_finish(PUBLISHED['outdoor'].get(piece['asset'],{}),piece.get('finish'))
        if finish:
            slot,option = finish
            key = piece['asset'],option['id']
            if key not in colorways:
                colorways[key] = colorway(source,slot,option)
            source = colorways[key]
        instance(model,source,source.name,(piece['x'],-piece['z'],piece.get('elevation',0)),piece['rotation']*pi/2)
    return model


def make_finishes():
    for finish,(name,binding,color) in MATERIALS.items():
        # Give the authoring material its bound source name while building the nodes.
        material = bpy.data.materials.new(binding)
        material.use_nodes = True
        material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = color
        surface_materials.dress([material],packed=True)
        material.name = name
        path = 'Merocosm LUMA/Materials'
        set_asset(material,'material/'+finish,path,
            f'LUMA {name.lower()} with packed color, roughness and normal maps.',
            ['Materials','Surface',name],f'luma-materials/{finish}-color.png')
        yield material,path


def showcase(assets):
    scene = bpy.context.scene
    scene.name = 'Survey promenade showcase'
    arrangement = bpy.data.collections.new('Showcase | collection instances')
    scene.collection.children.link(arrangement)
    for key,where,turn in [
        ('canopied-promenade',(-2,-.1,0),0), ('biodiversity-plot',(-8.7,6.75,0),0),
        ('pollinator-garden',(2.7,7.3,0),0), ('luma/field-operations',(11.5,1.8,0),0),
        ('luma/serviceberry-tree',(-12.1,-1.5,0),0), ('luma/serviceberry-tree',(12.8,5.9,0),.60),
        ('survey-scout',(-8.5,5.15,2.63),.36), ('survey-relay',(-4.9,7.0,3.4),-.38),
        ('service-rover',(4.7,-7.7,.01),.55), ('luma-studio',(-2,-7,.24),-.4),
        ('luma-field',(12,-2,.04),.33), ('luma/meadow-butterfly',(3,5.7,1.86),.61),
    ]:
        model = assets[key]
        instance(arrangement,model,model.name,where,turn)
    bpy.ops.mesh.primitive_plane_add(size=169,location=(0,0,-.028))
    base = bpy.context.object
    base.name = 'Showcase daylight sweep'
    matte = bpy.data.materials.new('Soft sage floor finish')
    matte.use_nodes = True
    shader = matte.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = (.33,.43,.38,1)
    shader.inputs['Roughness'].default_value = .86
    base.data.materials.append(matte)
    scene.world = bpy.data.worlds.new('Coastal daylight')
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes['Background']
    sky.inputs[0].default_value = (.66,.78,.86,1)
    sky.inputs[1].default_value = .57
    center = Vector((-.4,-.3,1.0))
    for position,power,size,color in [((-18,-14,27),4300,17,(1,.90,.76)),((15,13,22),3300,15,(.72,.87,1)),((1,-4,20),1150,16,(.77,1,.91))]:
        bpy.ops.object.light_add(type='AREA',location=position)
        light = bpy.context.object
        light.data.energy,light.data.size,light.data.color = power,size,color
        light.rotation_euler = (center-light.location).to_track_quat('-Z','Y').to_euler()
        light.hide_set(True)
    bpy.ops.object.camera_add(location=(24,-32,29))
    camera = bpy.context.object
    camera.data.type,camera.data.ortho_scale = 'ORTHO',34.3
    view = (center-camera.location).to_track_quat('-Z','Y')
    camera.rotation_euler = view.to_euler()
    scene.camera = camera
    scene.render.engine = 'CYCLES'
    scene.cycles.samples,scene.cycles.use_denoising = 26,True
    scene.render.resolution_x,scene.render.resolution_y = 1500,1040
    scene.render.resolution_percentage = 100
    scene.render.fps,scene.frame_end = 24,151
    scene.view_settings.view_transform = 'AgX'
    bpy.ops.object.select_all(action='DESELECT')
    browser = bpy.data.workspaces['Animation']
    browser.name = 'LUMA Assets'
    browser_screen = browser.screens[0]
    browser_area = next(area for area in browser_screen.areas if area.type=='DOPESHEET_EDITOR')
    with bpy.context.temp_override(window=bpy.context.window,screen=browser_screen,area=browser_area):
        browser_area.type = 'FILE_BROWSER'
        browser_area.ui_type = 'ASSETS'
    for area in (*bpy.context.screen.areas,*browser_screen.areas):
        if area.type != 'VIEW_3D':
            continue
        space = area.spaces.active
        space.shading.type = 'MATERIAL'
        space.overlay.show_overlays = False
        space.region_3d.view_distance = 33
        space.region_3d.view_location = center
        space.region_3d.view_rotation = view
        space.region_3d.view_perspective = 'ORTHO'
    return scene


def build(entries, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 24
    masters = source_collections(entries)
    share_architecture_modules(masters)
    assets,reports,colorways = {},[],{}
    catalog_paths = {'Merocosm LUMA'}
    for entry in sorted(entries,key=lambda item:item['group']=='layout'):
        key,group = entry['id'],entry['groupLabel']
        if key in masters:
            model,origin,authored = masters[key]
            scene.collection.children.link(model)
            model.hide_viewport = model.hide_render = False
            scene.frame_set(1)
            bpy.context.view_layer.update()
            normalize_source(model,origin)
            scene.collection.children.unlink(model)
            source = 'Blender master · '+authored
        elif entry['group'] == 'layout':
            model = make_layout(entry,assets,colorways)
            source = 'Worlds layout'
        else:
            model = import_export(entry)
            source = 'Merocosm GLB'
        model.name = entry['name']
        actions = animation_names(model)
        path = 'Merocosm LUMA/'+group
        if entry.get('category'):
            catalog_paths.add(path)
            path += '/'+entry['category']
        catalog_paths.add(path)
        tags = [group,entry.get('category',group),*key.removeprefix('luma/').replace('-',' ').split()]
        if actions:
            tags.append('Animated')
        description = f"{entry['name']}. {source}. Merocosm ID {key}."
        set_asset(model,key,path,description,tags,entry['thumbnail'])
        assets[key] = model
        reports.append({'id':key,'name':model.name,'catalog':path,'source':source,'actions':actions,
                        'pieces':len(entry.get('items',[])),'type':'collection'})
    # Source collections can arrive with asset-marked copies of the shared materials.
    # Publish three named finishes once while retaining the other materials on meshes.
    surface_materials.dress(bpy.data.materials,packed=True)
    for material in bpy.data.materials:
        if material.asset_data:
            material.asset_clear()
    for material,path in make_finishes():
        catalog_paths.add(path)
        reports.append({'id':material['merocosm_asset_id'],'name':material.name,'catalog':path,'type':'material'})
    scene = showcase(assets)
    bpy.ops.file.pack_all()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output/LIBRARY),compress=True)
    (output/'blender_assets.cats.txt').write_text('VERSION 1\n\n'+''.join(
        f'{catalog_uuid(path)}:{path}:{path.rsplit("/",1)[-1]}\n' for path in sorted(catalog_paths)),encoding='utf-8')
    (output/'asset-index.json').write_text(dumps({'library':LIBRARY,'assets':reports},indent=2)+'\n',encoding='utf-8')
    (output/'Start here.txt').write_text(
        'MEROCOSM LUMA BLENDER ASSETS\n\n'
        'Open Merocosm LUMA.blend to explore the survey promenade showcase. The LUMA Assets workspace opens the Asset Browser.\n'
        'In any Blender project, add this folder under Preferences > File Paths > Asset Libraries.\n'
        'In the Asset Browser, pick the library and drag a model into your scene. Use Append (Reuse Data) to edit local copies.\n'
        'Keep blender_assets.cats.txt next to the library so the categories show up.\n\n'
        'The catalog uses Blender collections for models and layouts. Use Make Instances Real to edit placed objects.\n'
        'Animation comes from the recorded source keyframes or imported clips. The Worlds app supplies its own simulation states.\n'
        'asset-index.json lists the catalog ID, source and available actions. Textures are packed inside the Blender file.\n',encoding='utf-8')
    scene.render.filepath = str(output/'survey-promenade-blender.png')
    bpy.ops.render.render(write_still=True)


def verify(entries, output):
    bpy.ops.wm.open_mainfile(filepath=str(output/LIBRARY),load_ui=True)
    workspace = bpy.data.workspaces['LUMA Assets']
    assert any(area.ui_type=='ASSETS' for screen in workspace.screens for area in screen.areas)
    physical = [collection for collection in bpy.data.collections if collection.asset_data]
    materials = [material for material in bpy.data.materials if material.asset_data]
    expected = {entry['id'] for entry in entries}
    assert len(physical) == len(expected)
    assert {asset['merocosm_asset_id'] for asset in physical} == expected
    assert len(materials)==len(MATERIALS)
    paths = (output/'blender_assets.cats.txt').read_text().splitlines()
    catalogs = {line.split(':',1)[0] for line in paths if ':' in line}
    assert all(str(asset.asset_data.catalog_id) in catalogs for asset in physical+materials)
    assert all(asset.preview and all(asset.preview.image_size) for asset in physical+materials)
    assert all(image.packed_file for image in bpy.data.images if image.source=='FILE' and image.users)
    assert not bpy.data.libraries
    indexed = {collection['merocosm_asset_id']:collection for collection in physical}
    assert 'Canopy sweep' in {name.split('.')[0] for name in animation_names(indexed['survey-skylark'])}
    for key,building in ARCHITECTURE['buildings'].items():
        expected_parts = sum(len(column['bays'])+2 for column in building['columns']) + len(building['links'])
        parts = list(indexed[key].objects)
        assert len(parts) == expected_parts
        for part in parts:
            assert part.instance_collection, f'{key} is missing a module instance'
            asset = part.instance_collection['merocosm_asset_id']
            assert asset in ARCHITECTURE['modules'] and part.instance_collection == indexed[asset]
    for key in ('luma/workstation','survey-kingfisher','luma/waterline-profiler','survey-scout','luma/campus-tram','luma/sampling-station','luma/aerial-survey-station','luma-studio','luma/meadow-butterfly','luma/canopy-mobile','luma/tide-sampler'):
        assert animation_names(indexed[key]), f'{key} is missing its actions'
    for key in ('luma-field','luma-studio','luma-review'):
        crew = indexed[key]
        assert {'Idle','Walk','Operate'} <= {action.split('.')[0] for action in animation_names(crew)}
        crew_objects = set(crew.all_objects)
        for rig in (obj for obj in crew_objects if obj.type=='ARMATURE'):
            for pose in rig.pose.bones:
                control = pose.custom_shape
                assert control is None or control not in crew_objects
    for entry in entries:
        if entry['group']=='layout':
            assert len(indexed[entry['id']].objects)==len(entry['items'])
    kiosks = indexed['luma/lantern-kiosk']
    source_meshes = {obj.data for obj in kiosks.all_objects if obj.type == 'MESH'}
    variants = [part.instance_collection for part in indexed['lantern-promenade'].objects
                if part.instance_collection.name.startswith(kiosks.name + ' · ')]
    assert len(set(variants)) == 3
    for variant in variants:
        assert len(source_meshes) > 0 and {obj.data for obj in variant.all_objects if obj.type == 'MESH'} == source_meshes
        assert 'Awning adjustment' in {action.split('.')[0] for action in animation_names(variant)}
    # Append into another scene from the disk file, as the Asset Browser does.
    names = [indexed[key].name for key in ('canopied-promenade','survey-scout','luma/workstation',
                                           'luma/sampling-station','luma/wind-rotor','luma/solar-canopy','luma/canopy-mobile','luma/tide-sampler','survey-skylark')]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(output/LIBRARY),link=False) as (_source,target):
        target.collections = names
    placement = bpy.context.scene.collection
    for model in target.collections:
        instance(placement,model,model.name)
    scene = bpy.context.scene
    scene.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    assert sum(1 for obj in graph.object_instances if obj.is_instance and obj.object.type=='MESH')>60
    drone = target.collections[1]
    rotor = next(obj for obj in drone.all_objects if obj.name.startswith('Scout rotor'))
    before = rotor.rotation_euler.copy()
    sampling = next(obj for obj in target.collections[3].all_objects if obj.name.startswith('SurveyRotor'))
    rest = sampling.rotation_euler.copy()
    wind_joint = next(obj for obj in target.collections[4].all_objects if obj.name.startswith('WindRotor'))
    solar_joint = next(obj for obj in target.collections[5].all_objects if obj.name.startswith('SolarHinge'))
    mobile_joint = next(obj for obj in target.collections[6].all_objects if obj.name.startswith('Mobile balance arm'))
    buoy = next(obj for obj in target.collections[7].all_objects if obj.name.startswith('BuoyFloat'))
    optics = next(obj for obj in target.collections[8].all_objects if obj.name.startswith('Canopy gimbal'))
    wind_rest = wind_joint.rotation_euler.z
    solar_rest = solar_joint.rotation_euler.x
    mobile_rest = mobile_joint.rotation_euler.z
    buoy_rest = buoy.location.z
    optics_rest = optics.rotation_euler.y
    scene.frame_set(7)
    assert max(abs(a-b) for a,b in zip(before,rotor.rotation_euler))>.1
    scene.frame_set(60)
    assert max(abs(a-b) for a,b in zip(rest,sampling.rotation_euler))>1
    assert abs(wind_joint.rotation_euler.z-wind_rest)>1
    assert abs(solar_joint.rotation_euler.x-solar_rest)>.3
    assert abs(mobile_joint.rotation_euler.z-mobile_rest)>.4
    scene.frame_set(25)
    assert buoy.location.z-buoy_rest>.04
    assert optics.instance_collection and abs(optics.rotation_euler.y-optics_rest)>.5
    print(f'Verified {len(physical)} collections, {len(materials)} materials, and moving appended assets.')


mode,request = sys.argv[sys.argv.index('--')+1:]
input_file = Path(request).resolve()
entries = loads(input_file.read_text())
if mode == 'build':
    build(entries,input_file.parent)
elif mode == 'verify':
    verify(entries,input_file.parent)
else:
    raise ValueError(f'Unknown export step {mode}')
