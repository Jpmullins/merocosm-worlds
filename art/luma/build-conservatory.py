"""Author the LUMA conservatory lounge and its individual furnishings."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, radians, sin
from pathlib import Path
import re
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_conservatory_tools', SOURCE/'build-drone-workshop.py')
tools = module_from_spec(spec)
spec.loader.exec_module(tools)
kit = tools.kit
box, disc, slab, letters = tools.box, tools.disc, tools.slab, tools.letters
attach, component, keys, tube = tools.attach, tools.component, tools.keys, tools.tube
spec = spec_from_file_location('luma_conservatory_studio', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)


def arc_point(radius, angle):
    t = radians(angle)
    return radius*sin(t), radius*cos(t) - 1.37


def curved_panel(name, inner, outer, start, end, low, high, material, edge=.025):
    angles = [start + (end-start)*i/20 for i in range(21)]
    outline = [arc_point(outer,a) for a in angles] + [arc_point(inner,a) for a in reversed(angles)]
    return kit.extrusion(name, outline, high-low, material, lambda x,y,d:(x,y,(low+high)/2+d), edge)


def curved_banquette():
    curved_panel('Continuous curved ash plinth', 1.02, 1.84, -61, 61, 0, .204, ash)
    curved_panel('Soft bronze shadow under the seat', .991, 1.864, -62, 62, .204, .282, bronze)
    curved_panel('Silky porcelain seat support', .976, 1.871, -62, 62, .282, .404, ivory)
    curved_panel('Steam-bent ash back shell', 1.663, 1.874, -62, 62, .388, .931, ash, .042)
    for index in range(5):
        a = -61 + index*24.4
        b = a + 24.4
        cloth = moss if index in (0,4) else flax
        curved_panel('Tailored seat cushion', 1.011, 1.653, a+.46,b-.46,.397,.546,cloth,.058)
        curved_panel('Tailored back cushion', 1.591,1.748,a+.55,b-.55,.52,.928,cloth,.061)
        tube('Sewn cushion piping', [(*arc_point(1.605,a+1+i*(b-a-2)/8),.878) for i in range(9)], .008, stitch)
    for side in (-1,1):
        x,y = arc_point(1.565, side*58)
        pillow = box('Removable apricot bolster', (x,y,.661), (.27,.43,.265), apricot_cloth,.10)
        pillow.rotation_euler.z = side*.76
        tube('Brushed brass arm grip', [(*arc_point(r,side*60),z) for r,z in ((1.77,.53),(1.66,.71),(1.30,.73),(1.11,.62))], .022, bronze)
    for angle in (-50,-25,0,25,50):
        x,y = arc_point(1.84,angle)
        disc('Hidden shell fastener', (x,y,.256), .016,.028,bronze)


def pebble(name, x, y, height, rx, ry, thickness, material, edge):
    outline = []
    for i in range(48):
        a = i*pi/24
        d = 1 + .067*sin(3*a+.5) + .027*cos(4*a)
        outline.append((x+rx*d*cos(a),y+ry*d*sin(a)))
    return kit.extrusion(name,outline,thickness,material,lambda x,y,z:(x,y,height+z),edge)


def reading_table():
    pebble('Recessed table floor glides', 0, .04, .033,.63,.36,.066,carbon,.025)
    for x in (-.43,.47):
        outline = [(x-.13,.056),(x+.078,.056),(x+.176,.507),(x+.043,.562),(x-.129,.536),(x-.192,.35)]
        kit.profile('Slanted ash table support',outline,.03,.286,ash,.039)
    pebble('Floating magazine shelf',0,.053,.30,.748,.416,.073,ash,.033)
    pebble('Fine-grain limestone top',0,0,.589,1.146,.633,.122,stone,.045)
    folio = box('Reading guide linen cover',(-.30,.08,.688),(.53,.33,.057),moss,.018)
    folio.rotation_euler.z = .18
    pages = box('Recessed cream paper stack',(-.296,.08,.659),(.497,.306,.043),ivory,.009)
    pages.rotation_euler.z = .18
    for i in range(3):
        line = box('Debossed reading guide rules',(-.34,.093-i*.040,.719),(.235-i*.032,.012,.006),brass,.002)
        line.rotation_euler.z = .18
    disc('Low porcelain saucer',(.48,-.116,.668),.154,.032,ivory)
    cup(.48,-.115,.686,sea)


def reading_rug():
    pebble('Soft sewn felt backing',0,0,.010,1.971,1.563,.020,rug_edge,.008)
    pebble('Woven rug pile',0,0,.021,1.928,1.518,.012,rug_field,.004)
    for row, (radius, material) in enumerate(((.76,rug_oat),(.72,rug_oat),(.55,rug_sage),(.39,rug_sage),(.32,apricot_cloth))):
        start = .33 + row*.097
        angles = [start+i*4.64/42 for i in range(43)]
        line = [(1.91*radius*cos(a),1.51*radius*sin(a),.027) for a in angles]
        tube('Hand-tufted offset arc',line,.014 if row in (2,4) else .009,material)
    for side in (-1,1):
        for index in range(25):
            y = (index-12)*.067
            x = side*(1.66-.135*(y/.81)**2)
            box('Pressed diagonal weave dash',(x,y,.026),(.113,.014,.007),rug_oat,.002).rotation_euler.z = side*.58


def lathe(name, x, y, rings, mat):
    sides = 32
    verts = [(x+r*cos(2*pi*i/sides),y+r*sin(2*pi*i/sides),z) for r,z in rings for i in range(sides)]
    faces = [(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
             for j in range(len(rings)-1) for i in range(sides)]
    obj = kit.mesh(name,verts,faces,mat,.003)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def cup(x,y,z,finish):
    lathe('Hand-glazed spun porcelain cup',x,y,[(.0001,z),(.055,z),(.066,z+.014),(.077,z+.111),
          (.073,z+.119),(.064,z+.115),(.056,z+.025),(.0001,z+.023)],finish)
    tube('Oval glazed handle',[(x+.066+.038*sin(i*pi/10),y,z+.017+.085*i/10) for i in range(11)],.012,finish)


def tea_bar():
    slab('Recessed dark service toe-kick',0,0,.095,3.254,1.04,.19,.285,carbon)
    slab('Radiused ash bar cabinet',0,0,.517,3.36,1.13,.752,.293,ash)
    slab('Limestone counter with polished edge',0,0,.941,3.45,1.22,.111,.31,stone)
    for x, width in ((-1.05,.65),(-.36,.65),(.41,.80),(1.17,.61)):
        box('Inset cabinet reveal',(x,-.558,.531),(width,.041,.592),carbon,.023)
        box('Enamel access door',(x,-.58,.530),(width-.028,.040,.548),sea if x < .5 else ivory,.029)
        box('Flush hand pull',(x,-.607,.731),(.251,.028,.036),bronze,.011)
    for x in (-1.58,1.58):
        for y in (-.27,-.14,0,.14,.27):
            box('Half-round ash endgrain reed',(x,y,.527),(.142,.050,.674),ash,.023)
    slab('Removable ceramic tea tray',-.754,-.031,1.025,1.44,.765,.052,.13,ivory)
    for k in range(5):
        box('Tray drainage stave',(-1.25+k*.136,.105,1.056),(.072,.389,.012),bronze,.004)
    for x,y,finish in ((-1.14,-.18,sea),(-.89,-.173,ivory),(-.617,-.187,apricot),(-.32,-.169,sea)):
        cup(x,y,1.057,finish)
    x,y = .721,.054
    lathe('Glazed tea kettle shell',x,y,[(.0001,.996),(.144,1.005),(.177,1.049),(.189,1.129),(.164,1.220),(.09,1.260),(.061,1.262)],sea)
    disc('Seated kettledrum lid',(x,y,1.265),.100,.029,ivory)
    disc('Turned stand-off knob',(x,y,1.296),.034,.039,bronze)
    tube('Gently swept pouring spout',[(x-.141,y,1.105),(x-.225,y,1.132),(x-.271,y,1.199),(x-.296,y,1.239)],.026,sea)
    tube('Insulated open kettle handle',[(x+.144,y,1.078),(x+.241,y,1.096),(x+.274,y,1.197),(x+.18,y,1.236)],.026,bronze)
    box('Glazed tea service display',(-.84,.345,1.215),(.956,.129,.325),carbon,.054)
    box('Warm white service display insert',(-.84,.272,1.221),(.805,.028,.228),ivory,.036)
    letters('TEA & WATER',-.84,.252,1.219,.089,carbon)
    for z in (1.024,1.055,1.086):
        disc('Stacked pearl porcelain saucer',(1.30,.08,z),.178,.030,ivory)


def reed_screen():
    slab('Radiused floor stand',0,0,.087,2.74,.629,.174,.16,stone)
    for x in (-1.256,1.256):
        box('Cast porcelain upright',(x,0,1.285),(.162,.173,2.26),ivory,.051)
        box('Ash floor stand sleeve',(x,0,.274),(.198,.233,.31),ash,.044)
    for z in (.459,2.369):
        slab('Laminated ash screen frame',0,0,z,2.54,.209,.139,.099,ash)
    for index in range(15):
        x = (index-7)*.152
        y = .051*cos(index*pi/5)
        vane = box('Twisted narrow ash louver',(x,y,1.412),(.081,.139,1.852),ash,.031)
        vane.rotation_euler.z = (index-7)*.074
        if index in (1,2,6,7,11,12):
            box('Inlaid celadon reed on the near face',(x,y-.074,1.483),(.030,.016,1.336),sea,.006)
        disc('Adjustable louver seat pin',(x,y,.511),.033,.061,bronze)
    for x in (-1.253,1.253):
        for y in (-.157,.157):
            disc('Recessed floor fixing',(x,y,.179),.028,.014,bronze)


def hanging_leaf(x, y, z, length, width, finish):
    def build():
        tube('Leaf suspension wire',[(x,y,z),(x,y,z-.285)],.007,bronze)
        vertices = [(x,y,z-.288)]
        for index in range(1,12):
            t = index/12
            span = width*sin(pi*t)**.76
            center = z-.288-length*t
            bend = y+.12*t*t
            vertices.extend([(x-span,bend+.048,center),(x,bend-.048,center),(x+span,bend+.035,center)])
        vertices.append((x,y+.12,z-.288-length))
        faces = [(0,1,2),(0,2,3)]
        for node in range(1,31,3):
            faces.extend([(node,node+3,node+4,node+1),(node+1,node+4,node+5,node+2)])
        faces.extend([(31,34,32),(32,34,33)])
        shell = kit.mesh('Folded enamel leaf vane',vertices,faces,finish)
        shell.modifiers.new('Folded edge thickness','SOLIDIFY').thickness = .013
        tube('Etched center rib',[(x,y+.12*t*t-.054,z-.288-length*t) for t in (.13,.29,.48,.68,.86)],.006,bronze)
        disc('Leaf suspension ferrule',(x,y,z-.26),.021,.06,bronze)
    return component('Leaf suspension', (x,y,z), build)


def canopy_mobile():
    slab('Weighted limestone foot',-.82,.162,.064,.854,.935,.128,.297,stone)
    slab('Hidden cabinet foot plate',-.82,.162,.147,.633,.743,.068,.25,carbon)
    mast = [(-.82,.162,.17),(-.82,.162,1.81),(-.82,.162,2.54),(-.67,.162,2.91),(-.38,.162,3.06),(.066,.162,3.12),(.49,.162,3.12)]
    tube('Floor arch in polished ash',mast,.066,ash)
    tube('Inlaid bronze suspension stem',[(x,y-.060,z) for x,y,z in mast],.014,bronze)
    disc('Recessed keeper above the mobile',(.493,.162,3.085),.115,.081,ivory)
    disc('Silent yaw bearing',(.493,.162,3.011),.078,.071,bronze)
    def balance():
        tube('Suspended mobile balance wire',[(.493,.162,2.992),(.493,.162,2.810)],.013,bronze)
        tube('Bent asymmetric balance stem',[(-.079,.162,2.754),(.283,.162,2.787),(.49,.162,2.810),(.78,.162,2.808),(.998,.162,2.863)],.016,bronze)
    arm = component('Mobile balance arm',(.493,.162,2.992),balance)
    leaves = [hanging_leaf(x,.162,z,length,width,finish) for x,z,length,width,finish in
              [(-.07,2.758,.54,.151,sea),(.284,2.787,.79,.182,ivory),(.681,2.810,.59,.14,apricot),(.992,2.860,.71,.179,sea)]]
    attach(arm,leaves)
    keys(arm,'rotation_euler',[(1,(0,0,0)),(64,(0,0,.65)),(121,(0,0,.12)),(188,(0,0,-.55)),(241,(0,0,0))])
    arm.animation_data.action.name = 'Canopy balance drift'
    for i, leaf in enumerate(leaves):
        lean = (-.18 if i%2 else .23)
        keys(leaf,'rotation_euler',[(1,(0,0,0)),(48+i*7,(lean,.13,-.41)),(125+i*3,(-lean,-.08,.30)),
                                   (191+i*2,(lean*.5,.08,-.16)),(241,(0,0,0))])
        leaf.animation_data.action.name = f'Leaf {i+1} drift'
    return (arm,*leaves)


def import_furnishing(name):
    roots = tools.import_asset(name)
    collection = bpy.data.collections.new(name)
    drawn = [obj for root in roots for obj in [root,*root.children_recursive]]
    low, high = mesh_bounds(drawn)
    for obj in drawn:
        for old in tuple(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    collection.instance_offset = ((low.x+high.x)/2,(low.y+high.y)/2,low.z)
    return collection, high-low


def mesh_bounds(objects):
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    evaluated = [obj.evaluated_get(graph) for obj in objects if obj.type in ('MESH','CURVE','FONT')]
    points = [obj.matrix_world @ Vector(corner) for obj in evaluated for corner in obj.bound_box]
    return [Vector(choose(p[i] for p in points) for i in range(3)) for choose in (min,max)]


def dress_room(scene, masters, dimensions):
    layout = loads((ROOT/'src/shared/luma-conservatory-room.json').read_text())
    imported = {}
    for name, x, z, width, height, elevation in [('floor-deck',0,0,10,.19,0),('panoramic-wall',0,-4.6,9.4,3.05,.19)]:
        layout.insert(0, {'asset':'luma/'+name,'x':x,'z':z,'width':width,'height':height,'y':elevation,'rotation':0})
    for item in layout:
        name = item['asset'].removeprefix('luma/')
        if name in masters:
            collection = masters[name]
            scale = (1,1,1)
        else:
            if name not in imported:
                imported[name] = import_furnishing(name)
            collection,size = imported[name]
            width,height = (item['width'],item['height']) if 'width' in item else dimensions[name]
            size_factor = item.get('scale',1)
            factor = width/max(size.x,size.y)*size_factor
            scale = (factor,factor,height/size.z*size_factor)
        instance = bpy.data.objects.new(name, None)
        scene.collection.objects.link(instance)
        instance.instance_type = 'COLLECTION'
        instance.instance_collection = collection
        instance.location = (item['x'],-item['z'],item.get('y',.19))
        instance.rotation_euler.z = item['rotation']*pi/2
        instance.scale = scale


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ash = rgb('Natural bronze timber deck','AF8E68',.58,.07)
    ivory = rgb('Warm porcelain composite','F3EDDE',.39,.08)
    sea = rgb('Sea-glass jade satin enamel','8DAE9C',.38,.16)
    apricot = rgb('Apricot ceramic','DE9977',.39,.13)
    stone = rgb('Limestone composite in warm gray','CDCBBB',.72,.04)
    bronze = rgb('Champagne brushed trim','BCAB84',.39,.57)
    brass = rgb('Faded guide embossing','CBAB7E',.58,.17)
    carbon = rgb('Dark sea green elastomer','34494A',.60,.08)
    flax = rgb('Woven cream upholstery','DCD2AA',.87,.02)
    moss = rgb('Woven sage upholstery','809F91',.88,.02)
    apricot_cloth = rgb('Tailored terracotta upholstery','D99072',.86,.02)
    stitch = rgb('Double thread saddle stitching','C7B995',.90,.02)
    rug_edge = rgb('Woven carpet binding','8C7F65',.92,.01)
    rug_field = rgb('Wool carpet undyed oat','A7A090',.91,.01)
    rug_oat = rgb('Raised cream wool tuft','CABF9D',.92,.01)
    rug_sage = rgb('Raised blue sage wool tuft','74919B',.91,.01)
    for mat in (flax,moss,apricot_cloth,rug_edge,rug_field,rug_oat,rug_sage):
        mat.node_tree.nodes.get('Principled BSDF').inputs['Sheen Weight'].default_value = .22
    recipes = [('curved-banquette',curved_banquette,(-4.0,0,0)),('reading-table',reading_table,(-4,-3.6,0)),
               ('tea-bar',tea_bar,(0,0,0)),('reed-screen',reed_screen,(4,-2.45,0)),('canopy-mobile',canopy_mobile,(4.3,.75,0)),
               ('reading-rug',reading_rug,(0,-4.5,0))]
    assemblies = [model.assembly(name,recipe,position) for name,recipe,position in recipes]
    scene = bpy.context.scene
    scene.name = 'LUMA Conservatory'
    scene.frame_end = 241
    scene.render.fps = 24
    masters = bpy.data.scenes.new('Furnishing masters')
    masters.frame_end = scene.frame_end
    for collection,_,_ in assemblies:
        masters.collection.children.link(collection)
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    for collection,_,_ in assemblies:
        low, high = mesh_bounds(collection.objects)
        collection.instance_offset = ((low.x+high.x)/2,(low.y+high.y)/2,low.z)
        scene.collection.children.unlink(collection)
    catalog = (ROOT/'src/shared/room-furnishing-catalog.ts').read_text()
    dimensions = {name:(float(w),float(h)) for name,w,h in
                  re.findall(r"'luma/([a-z-]+)': \{[^\n]+width: ([\d.]+), height: ([\d.]+)",catalog)}
    dress_room(scene,{collection.name:collection for collection,_,_ in assemblies},dimensions)
    dressed = surface_materials.dress(bpy.data.materials,packed=True)
    camera = scene.camera
    camera.location = (-8.5,-12.7,10.3)
    focus = Vector((0,0,1.05))
    camera.data.ortho_scale = 14.7
    camera.rotation_euler = (focus-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(1)
    masters.frame_set(1)
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.type = 'MATERIAL'
        view.region_3d.view_location = focus
        view.region_3d.view_distance = 14.6
        view.region_3d.view_rotation = (focus-camera.location).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'conservatory.blend'))
    surface_materials.disconnect(dressed)
    scene.name = 'Canopy drift'
    for collection,root,moving in assemblies:
        scene.collection.children.link(collection)
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root,moving or (),animations=bool(moving))
        scene.collection.children.unlink(collection)
