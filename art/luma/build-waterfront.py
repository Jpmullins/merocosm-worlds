"""Build the LUMA canal, walkable footbridge, pier and floating field sampler."""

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
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_quay_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube
design = loads((ROOT/'src/shared/luma-waterfront.json').read_text())
waterline = design['waterLevel']
canal_floor = design['canalFloor']


def reed(x,y,z,phase):
    vertices, faces = [], []
    for blade in range(7):
        angle = phase + blade*2.39996
        dx,dy = cos(angle),sin(angle)
        spread = .34 + .10*cos(blade*1.49)
        height = .31 + .25*sin(blade*2.14+phase)**2
        start = len(vertices)
        for t in (0,.24,.46,.73,1):
            lean = spread*t*t
            xx,yy,zz = x+dx*lean,y+dy*lean,z+height*t
            w = .034*(.10 + .90*sin(t*pi)**.68)
            vertices.extend([(xx-dy*w,yy+dx*w,zz),(xx+dx*.014,yy+dy*.014,zz+.018),(xx+dy*w,yy-dx*w,zz)])
        for row in range(4):
            i = start+row*3
            faces.extend([(i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)])
    kit.mesh('Folded blades of tide meadow grass',vertices,faces,marram)
    for blade in range(3):
        dx,dy = .102*cos(blade*2.1+phase),.102*sin(blade*2.1+phase)
        h = .43 + .047*blade
        tube('Canted reed stem',[(x,y,z),(x+dx*.5,y+dy*.5,z+h*.61),(x+dx,y+dy,z+h)],.008,stems)
        seed = disc('Fine tawny reed seed spike',(x+dx,y+dy,z+h-.032),.015,.109,seedhead)
        seed.rotation_euler.y = dx


def chipped_stone(x,y,z,dims,index):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,z))
    obj = kit.add('Water-rounded exposed aggregate stone',bpy.context.object,stone if index%3 else shale)
    obj.scale = dims
    obj.rotation_euler.z = index*.618


def canal(length, cap=False):
    zone = 'canal-headwater' if cap else 'canal-reach'
    half = length/2
    bottom = waterline-.30
    # Terrain is cut to the inner water edge. A larger bed and continuous sidewalls overlap it cleanly.
    columns = [-3.23+i*6.46/20 for i in range(21)]
    def wall(x):
        return -1.212 + .38*(1-(x/3.3)**2)
    if cap:
        bed = [(x,half) for x in columns] + [(x,wall(x)+.04) for x in reversed(columns)]
        kit.extrusion('Lined basin follows the headwater wall',bed,.134,shale,lambda x,y,z:(x,y,bottom-.067+z),.012)
        back = [(x,-half) for x in columns] + [(x,wall(x)-.08) for x in reversed(columns)]
        kit.extrusion('Dry cap fill reconnects the planted terrain',back,1.025,cap_soil,
                      lambda x,y,z:(x,y,canal_floor+.5125+z),0)
    else:
        box('Concealed mineral bed',(0,0,bottom-.067),(6.84,length,.132),shale,.014)
    rows = 10 if cap else 24
    points = [(x,half+(wall(x)+.075-half)*row/rows if cap else half-row*length/rows,waterline)
              for row in range(rows+1) for x in columns]
    faces = [(r*21+c,(r+1)*21+c,(r+1)*21+c+1,r*21+c+1) for r in range(rows) for c in range(20)]
    kit.mesh('Continuous open canal surface',points,faces,water)
    for side in (-1,1):
        outline = [(3.058,canal_floor),(3.94,canal_floor),(3.94,.074),(3.69,.173),
                   (3.30,.173),(3.219,.111),(3.118,-.22),(3.058,-.63)]
        kit.profile('Stone revetment with a stepped waterline',[(side*x,z) for x,z in outline],0,length,stone,.018)
        box('Ash and limestone cap reveal',(side*3.61,0,.185),(.68,length,.102),ivory,.031)
        box('Dark submerged sandstone course',(side*3.175,0,-.495),(.11,length,.18),shale,.028)
        for i in range(3 if cap else 9):
            y = (i-(1 if cap else 4)) * (.81 if cap else .85)
            box('Staggered water-cut masonry joint',(side*3.18,y,-.138),(.027,.024,.496),shale,.005)
            x = side*(3.32+.069*cos(i*1.77+side))
            chipped_stone(x,y+.18,-.423,(.265,.13+.039*(i%3),.178),i+2*side)
            if not cap or i != 0:
                reed(side*3.691,y+.07,.197,1.27*i+side)
            if i%(2 if cap else 3) == 1:
                disc('Flush patinated survey rail cap',(side*3.648,y,.247),.082,.038,metal)
                disc('Mint quay marker cup',(side*3.648,y,.264),.052,.008,sea)
    if cap:
        for i in range(11):
            x = (i-5)*.566
            y = wall(x)
            block = box('Radial headwater coping stone',(x,y,-.132),(.605,.48,.633),stone,.053)
            block.rotation_euler.z = -.075*x
            box('Inset pale headwater edge',(x,y,.188),(.624,.51,.104),ivory,.023).rotation_euler.z = -.075*x
            if i%2 == 0:
                reed(x,y+.23,.204,i*.723)
    # Endpoint flanges keep the origin and authored module extent stable for snapping rectangular reaches.
    for x in (-3.88,3.88):
        for y in (-half+.045,half-.045):
            box(f'{zone} end aperture cap',(x,y,-.483),(.139,.09,.94),stone,.021)


def bridge():
    deck = [(item['x'],item['y']) for item in design['bridge']]
    for label,top,bottom,width,mat in [
        ('Cast glass-fibre structural rib',-.099,-.233,3.04,sea),
        ('Glazed deck perimeter band',-.049,-.113,3.16,ivory),
        ('Slatted slip-resistant ash path',0,-.064,2.93,ash),
    ]:
        outline = [(x,z+top) for x,z in deck]+[(x,max(0,z+bottom)) for x,z in reversed(deck)]
        kit.profile(label,outline,0,width,mat,.016)
    def deck_y(x):
        for (a,ya),(b,yb) in zip(deck,deck[1:]):
            if x <= b:
                return ya+(yb-ya)*(x-a)/(b-a)
        return deck[-1][1]
    arch_x = [-4.26 + i*8.52/32 for i in range(33)]
    arch = [(x,.62 + 2.82*(1-(x/4.26)**2)) for x in arch_x]
    for side in (-1,1):
        y = side*1.485
        tube('Continuous champagne handrail',[(x,y,z+.945) for x,z in deck],.043,metal)
        tube('Apricot lower anti-splash rail',[(x,y,z+.343) for x,z in deck],.028,peach)
        outline = [(x,z) for x,z in arch]+[(x,z-.153) for x,z in reversed(arch)]
        kit.profile('Swept glazed arch girder',outline,y,.257,ivory,.036)
        tube('Inner backing band for the laminated arch',[(x,y-side*.119,z-.11) for x,z in arch],.026,sea)
        for x in (-5.18,-4.30,-3.26,-2.20,-1.10,0,1.10,2.20,3.26,4.30,5.18):
            decktop = deck_y(x)
            tube('Tapering satin rail post',[(x,y,decktop+.021),(x,y,decktop+.58),(x,y,decktop+.945)],.035,sea)
            box('Protected white deck marker',(x,y-side*.045,decktop+.144),(.145,.044,.039),lamp,.009)
            if abs(x) < 3.8:
                top = .50+2.82*(1-(x/4.26)**2)
                tube('Pinned diagonal arch hanger',[(x,y,decktop+.49),(x+.115,y,top)],.019,metal)
                disc('Captive hanger pin',(x,y,decktop+.51),.041,.085,seal,(pi/2,0,0))
        for x in (-4.88,4.88):
            box('Splayed porcelain abutment',(x,y,.118),(.55,.24,.236),stone,.053)
    for x in (-3.28,-2.19,-1.10,0,1.10,2.19,3.28):
        top = .62+2.82*(1-(x/4.26)**2)
        tube('Bolted transverse canopy link',[(x,-1.48,top-.06),(x,0,top+.015),(x,1.48,top-.06)],.035,metal)
        if abs(x) < 2.5:
            box('Slim ceramic light insert',(x,0,top-.014),(.065,1.83,.031),lamp,.008)
    for i in range(29):
        x = -5.05+i*10.1/28
        top = deck_y(x)
        joint = box('Shallow transverse deck board seam',(x,0,top+.002),(.021,2.87,.009),seal,.002)
        joint.rotation_euler.y = (deck_y(x-.035)-deck_y(x+.035))/.07
    for side in (-1,1):
        for x in (-5.1,5.1):
            box('Flush amber approach stripe',(x,side*.88,deck_y(x)+.005),(.214,.089,.012),peach,.005)


def pier():
    base = design['pierBottom']
    for x in (-1.42,1.47):
        for y in (-.99,.99):
            slab('Tapered bronze screw-pile anchor',x,y,.5*(base+.05),.255,.284,.05-base,.056,seal)
            disc('Pale stainless pile collar',(x,y,-.304),.17,.134,metal)
            box('Waterline impact bumper',(x,y,-.521),(.362,.353,.247),sea,.051)
    slab('Lithium enamel support frame',0,0,.073,4.74,2.74,.146,.215,sea)
    slab('Slatted ash quay walk surface',0,0,.188,4.78,2.76,.116,.213,ash)
    for i in range(16):
        x = -2.12+i*.282
        box('Replaceable ash board expansion joint',(x,0,.248),(.019,2.51,.010),seal,.003)
        for side in (-1,1):
            disc('Countersunk bronze ash board fixing',(x+.021,side*1.13,.25),.012,.010,metal)
    for side in (-1,1):
        y = side*1.31
        tube('Chamfered semi-gloss pier railing',[(x,y,z) for x,z in [(-2.26,.369),(-2.11,1.13),(0,1.14),(2.16,1.13)]],.041,metal)
        for x in (-1.76,-.49,.76,2.11):
            tube('Glazed pier railing stanchion',[(x,y,.243),(x,y,1.14)],.038,sea)
            box('Foot-level quay lamp',(x,y-side*.024,.421),(.138,.062,.078),lamp,.014)
        slab('Soft terrace-edge anti-roll stop',0,y,.264,4.46,.098,.039,.034,peach)
    box('Rounded back of pier chart cabinet',(-1.25,.78,.57),(.407,.632,.604),ivory,.060)
    glass = box('Recessed marine water level display',(-1.22,.63,.871),(.372,.297,.054),dark_glass,.026)
    glass.rotation_euler.x = .24
    for x in (-1.32,-1.23,-1.14):
        box('Vertical instrument indicator',(x,.525,.896),(.052,.022,.017),lamp,.006)
    for x in (1.83,2.14):
        box('Slip-resistant mineral pier toe cap',(x,0,.252),(.101,2.20,.014),peach,.006)


def sampler():
    def hull():
        for side in (-1,1):
            x=side*.529
            slab('Glazed tapered pontoon bumper',x,0,.108,.516,1.261,.215,.234,seal)
            slab('Sea-glass foam flotation shell',x,0,.231,.493,1.227,.209,.220,sea)
            slab('Ivory removable flotation cover',x,0,.356,.459,1.113,.094,.192,ivory)
            for y in (-.332,.346):
                box('Stainless inset float hold-down',(x,y,.405),(.130,.102,.022),metal,.011)
                box('Apricot floating hull index line',(x+side*.233,y,.23),(.019,.158,.061),peach,.007)
        slab('Open marine bridge frame',0,.015,.303,.882,.679,.182,.157,metal)
        slab('Apricot instrument housing',0,.013,.516,.747,.702,.283,.196,peach)
        slab('Ivory roof of floating sampler',0,.013,.674,.797,.772,.075,.185,ivory)
        box('Front coated optics access glass',(0,-.353,.552),(.384,.037,.211),dark_glass,.046)
        letters('TIDE',0,-.379,.574,.086,ivory)
        for x in (-.125,0,.125):
            box('Protected mint sampling lamp',(x,-.383,.507),(.061,.020,.022),lamp,.008)
        for side in (-1,1):
            panel = box('Marine photovoltaic cell wing',(side*.246,.121,.745),(.267,.43,.045),dark_glass,.018)
            panel.rotation_euler.y = side*.19
            for i in range(3):
                box('Satin photovoltaic dividing line',(side*.246,.022+i*.112,.771),(.235,.009,.009),metal,.003)
        disc('Soft weather gland for wet sensors',(0,.029,.742),.124,.090,sea)
        disc('Satin telescopic survey mast',(0,.029,1.014),.064,.473,metal)
        for z in (.828,1.173):
            disc('Marine mast gasket ring',(0,.029,z),.088,.041,seal)
        slab('Centered miniature survey head',0,.031,1.302,.442,.339,.170,.117,ivory)
        disc('Weather cap and sky sensor',(0,.030,1.422),.122,.097,sea)
        disc('Aqua upper sky lens',(0,.030,1.482),.095,.041,dark_glass)
        for x in (-.101,.108):
            disc('Stepped tide gauge lens',(x,-.136,1.307),.075,.062,seal,(pi/2,0,0))
            disc('Mint-coated tide gauge glass',(x,-.176,1.307),.055,.032,dark_glass,(pi/2,0,0))
    float_root = model.component('BuoyFloat',(0,0,0),hull)
    times = (1,25,49,73,97,121)
    model.keys(float_root,'location',[(t,(0,0,bob)) for t,bob in zip(times,(0,.054,-.016,-.048,.031,0),strict=True)])
    model.keys(float_root,'rotation_euler',[(t,(a,b,0)) for t,(a,b) in zip(times,((0,0),(.035,.04),(.015,-.027),(-.045,-.039),(-.015,.038),(0,0)),strict=True)])
    float_root.animation_data.action.name = 'Floating tide sampler drift'
    return (float_root,)


def exhibit(scene, collection, root, name, position, turn=0):
    collection.instance_offset = root.location
    obj = bpy.data.objects.new(name,None)
    scene.collection.objects.link(obj)
    obj.instance_type = 'COLLECTION'
    obj.instance_collection = collection
    obj.location = position
    obj.rotation_euler.z = turn*pi/2


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm porcelain composite','F0E5D1',.38,.09)
    stone = rgb('Fine mineral aggregate','B3B9A5',.74,.05)
    shale = rgb('Water-washed dark bronze limestone','82928C',.66,.06)
    sea = rgb('Sea-glass jade satin enamel','75AA9E',.39,.18)
    seal = rgb('Charcoal marine elastomer','314A4F',.62,.06)
    peach = rgb('Apricot ceramic','DB9575',.40,.12)
    metal = rgb('Brushed champagne architectural fittings','C7B49B',.35,.51)
    ash = rgb('Natural bronze timber deck','BA9872',.60,.04)
    dark_glass = rgb('Blue-black optical coating','355B66',.23,.41)
    lamp = rgb('Frosted warm lunar lamp','F6E1AC',.39,.04,.84)
    marram = rgb('LUMA meadow grass estuary blade','8C9C65',.68,.02)
    stems = rgb('LUMA meadow grass estuary stem','738350',.68,.02)
    seedhead = rgb('Honey reed seeds','D1B477',.69,.01)
    cap_soil = rgb('Consolidated green headwater soil','829971',.87,.02)
    water = rgb('LUMA canal water','4E9091',.23,.19)
    nodes = water.node_tree.nodes
    tex = nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value = 24
    tex.inputs['Detail'].default_value = 2
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .27
    bump.inputs['Distance'].default_value = .13
    water.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height'])
    water.node_tree.links.new(bump.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])

    entries = [('canal-reach',lambda: canal(8),(-6,0,0)),('canal-headwater',lambda: canal(3,True),(5,-4,0)),
               ('quay-bridge',bridge,(4,5,0)),('quay-pier',pier,(4,0,0)),('tide-sampler',sampler,(-2,-4,0))]
    pieces = [model.assembly(name,build,position) for name,build,position in entries]
    scene = bpy.context.scene
    scene.name = 'LUMA Waterfront'
    scene.frame_end = 121
    scene.render.fps = 24
    masters = bpy.data.scenes.new('Editable waterfront modules')
    masters.frame_end = scene.frame_end
    for collection,_,_ in pieces:
        masters.collection.children.link(collection)
    surface_materials.lay_out_uvs(pieces)
    model.studio()
    studio = bpy.context.collection
    for obj in studio.objects:
        if obj.type == 'MESH': obj.location.z = -1.13
    quay_ground = rgb('Coastal planted turf','8CA480',.91,.01)
    for side in (-1,1):
        slab('Quayside raised turf mass',side*5.68,0,-.591,5.02,18.98,1.022,.327,quay_ground)
        slab('Paved bridge approach',side*6.44,0,.061,2.20,3.15,.122,.148,stone)
        for x,y in [(4.6,3.4),(6.9,-3.3),(4.8,-6.2),(7.7,4.2),(5.2,7.4)]:
            chipped_stone(x*side,y,-.05,(.30,.40,.225),round(x))
            reed(x*side,y+.44,-.058,x+y)
    for collection,_,_ in pieces:
        scene.collection.children.unlink(collection)
    models = {collection.name:(collection,root) for collection,root,_ in pieces}
    for key,name,position,turn in [
        ('canal-reach','Upstream reach',(0,4,0),0),('canal-reach','Downstream reach',(0,-4,0),0),
        ('canal-headwater','Headwater',[0,9.5,0],2),('canal-headwater','Downstream stone apron',[0,-9.5,0],0),
        ('quay-bridge','Quay footbridge',(0,0,.03),0),('quay-pier','Sample pier',(3.55,-5.45,0),0),
        ('tide-sampler','Upstream tide optics',(-.87,5.67,waterline-design['buoyDraft']),1),
        ('tide-sampler','Apricot tide sampler',(.54,-5.02,waterline-design['buoyDraft']),0),
    ]:
        exhibit(scene,*models[key],name,position,turn)
    dressed = surface_materials.dress(bpy.data.materials,packed=True)
    camera = scene.camera
    camera.location = (12.3,-19.2,14.0)
    focus = Vector((0,.16,.47))
    camera.data.ortho_scale = 24.7
    camera.rotation_euler = (focus-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type == 'VIEW_3D'):
        view = area.spaces.active
        view.shading.type = 'MATERIAL'
        view.region_3d.view_location = focus
        view.region_3d.view_distance = 21
        view.region_3d.view_rotation = (focus-camera.location).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'waterfront.blend'))
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if '--thumbnail' in args:
        scene.render.resolution_x,scene.render.resolution_y = 360,248
        scene.render.image_settings.file_format = 'WEBP'
        scene.render.image_settings.quality = 88
        scene.cycles.samples = 14
        scene.render.filepath = str(ROOT/'public'/'luma-thumbnails'/'layout-quay-crossing.webp')
        bpy.ops.render.render(write_still=True)
    surface_materials.disconnect(dressed)
    scene.name = 'Harbor drift'
    for collection,root,moving in pieces:
        scene.collection.children.link(collection)
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[collection.name]
        # The authored scene embeds foundations below the quay. Runtime GLBs sit at their lowest datum.
        lower = {'canal-reach': canal_floor, 'canal-headwater': canal_floor, 'quay-pier': design['pierBottom']}.get(collection.name,0)
        if lower:
            for obj in root.children:
                obj.location.z -= lower
        model.publish(collection,root,moving or (),animations=bool(moving))
        scene.collection.children.unlink(collection)
