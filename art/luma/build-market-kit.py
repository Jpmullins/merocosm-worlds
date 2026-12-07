"""Build the LUMA Market Quarter modules, assembled examples, and kinetic court sculpture."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_market_modeling', SOURCE/'build-architecture-kit.py')
arcade = module_from_spec(spec)
spec.loader.exec_module(arcade)
kit, model = arcade.kit, arcade.model
box, disc, slab, letters = arcade.box, arcade.disc, arcade.slab, arcade.letters
deck, profile, instance = arcade.deck, arcade.profile, arcade.instance
tube = model.equipment.tube
MARKET = loads((ROOT/'src/shared/luma-market-kit.json').read_text())
DATA = {'modules': {**arcade.DATA['modules'], **MARKET['modules']}, 'buildings': MARKET['buildings']}
front = (pi/2, 0, 0)


def block(name, location, dimensions, material, detail, edge=.024):
    return box(name, location, dimensions, material, edge if detail else 0)


def arch_span(outer, inner, detail):
    steps = 24 if detail else 7
    angles = [i*pi/steps for i in range(steps+1)]
    def top(shape, values):
        width, spring, height, _bottom = shape
        return [(width*cos(a), spring+height*sin(a)) for a in values]
    w1, _, _, base1 = outer
    w2, _, _, base2 = inner
    return [(w1,base1),*top(outer,angles),(-w1,base1),(-w2,base2),*top(inner,reversed(angles)),(w2,base2)]


def ribbon_entry(detail):
    deck('Honed terrazzo threshold across the market arch',.094,3.56,3.56,.188,stone,detail,.14)
    deck('Pale ceramic structure above the entry',2.516,3.56,3.56,.128,cream,detail,.15)
    arch = arch_span((1.73,1.47,.97,.16),(1.40,1.40,.80,.17),detail)
    ribbon = arch_span((1.659,1.45,.91,.175),(1.539,1.428,.89,.173),detail)
    oak = arch_span((1.429,1.41,.82,.17),(1.371,1.39,.789,.17),detail)
    for y in (-1.593,1.585):
        profile('Rolled ivory casting around the walk-through',arch,y,.304,cream,detail,.047)
        profile('Apricot ribbon following the arched vestibule',ribbon,y+(-.158 if y<0 else .158),.046,clay,detail,.017)
        profile('Inset ash fillet facing the arched passage',oak,y,.33,wood,detail,.018)
    for side in (-1,1):
        block('Recessed ceramic wall of the covered passage',(1.565*side,.025,.880),(.298,2.91,1.46),mint,detail,.065)
        block('Glazed upper panel beside the passage',(1.573*side,0,1.817),(.054,2.97,.604),aqua,detail,.021)
        block('Cantilevered pale ash waiting perch',(1.311*side,.51,.623),(.47,.94,.104),wood,detail,.040)
    if detail:
        for y in [-1.30,-.91,-.52,-.13,.26,.65,1.04,1.43]:
            profile('Shaped ash slat spanning the vaulted roof',oak,y,.064,wood,True,.008)
        for side in (-1,1):
            block('Warm guide light below the plaza sign',(side*.964,-1.730,1.971),(.115,.036,.036),opal,True,.011)
            for i in range(9):
                disc('Brushed crossing stud set into the threshold',(side*(.234+i*.087),-1.42,.191),.017,.010,bronze)
        block('Continuous opal light across the ceiling',(0,0,2.245),(.133,2.98,.065),opal,True,.024)


def window_frame(name,x,y,z,width,height,depth,material,detail,radius=.18):
    points = [(x+u,v) for u,v in kit.rounded_outline(width,height,radius,z)]
    return profile(name,points,y,depth,material,detail,.023)


def window_surround(name, y, z, outer, inner, depth, material, detail):
    loops = [kit.rounded_outline(*shape,z)[::1 if detail else 2] for shape in (outer,inner)]
    count = len(loops[0])
    vertices = [(x,y+offset,height) for offset in (-depth/2,depth/2) for loop in loops for x,height in loop]
    faces = []
    for a in range(count):
        b = (a+1)%count
        faces.extend([
            (a,b,b+count,a+count), (a+2*count,a+3*count,b+3*count,b+2*count),
            (a,a+2*count,b+2*count,b), (a+count,b+count,b+3*count,a+3*count),
        ])
    return kit.mesh(name,vertices,faces,material,.012 if detail else 0)


def display_bay(detail):
    deck('Raised pale stone under the shop recess',.272,3.56,3.56,.544,stone,detail,.15)
    deck('Gently rounded porcelain top to the display bay',2.486,3.56,3.56,.188,cream,detail,.155)
    for side in (-1,1):
        y=side*1.663
        block('Apricot sides to the recessed display window',(side*1.652,0,1.463),(.21,3.35,1.817),clay,detail,.067)
        window_surround('Curved terracotta shop-window surround',y,1.465,(3.38,1.96,.29),(2.87,1.55,.185),.168,clay,detail)
        window_surround('Sea-glass thermal framing within the ceramic surround',y+side*.092,1.465,
                        (3.062,1.66,.21),(2.791,1.47,.160),.060,mint,detail)
        window_frame('Beveled glass flanked by three display pockets',0,y+side*.125,1.465,2.824,1.502,.028,
                     translucent if detail and side < 0 else aqua,detail,.173)
        block('Satin bronze joinery below the glazing',(0,y+side*.115,.672),(3.239,.10,.060),bronze,detail,.018)
    if detail:
        block('Ash backdrop behind the public display',(0,-.876,1.400),(2.95,.119,1.592),ash_pale,True,.066)
        for y,z in ((-1.363,.909),(-1.346,1.36),(-1.356,1.785)):
            block('Recessed shop shelf in chamfered ash',(0,y,z),(2.773,.681,.065),wood,True,.025)
            block('Warm glass task light along the shelf',(0,y-.10,z+.047),(2.59,.040,.026),opal,True,.008)
        for index,x in enumerate((-1.151,-.791,-.423,.0,.445,.798,1.172)):
            y=-1.35
            tray = block('Angled porcelain trade case',(x,y,.982),(.271,.298,.102),mint if index%2 else clay,True,.033)
            tray.rotation_euler.z=.14*sin(index*1.82)
            r=.086+.012*(index%3)
            rise=.163+.059*(index%2)
            disc('Slip-cast pottery jars in the display',(x,y,1.397+rise/2),r,rise,cream if index%2 else mint)
            disc('Champagne ring on the display jar mouth',(x,y,1.397+rise),r*.845,.036,bronze)
            if index%3!=2:
                disc('Low handmade drinking bowls',(x,y,1.853),.089,.070,clay if index%3 else cream)
                disc('Brushed inner glaze in a drinking bowl',(x,y,1.890),.057,.011,mint)
        for x in (-.45,.45):
            block('Fine mullion between panes of the shop window',(x,-1.791,1.469),(.022,.021,1.476),bronze,True,.004)
        for side in (-1,1):
            for index in range(8):
                block('Hand-thrown ceramic sidewall rib',(side*1.776,-1.35+index*.379,1.407),(.042,.054,1.654),cream,True,.013)
        tube('Warm opal soffit stripe above the shop window',
             [(-1.36,-1.776,2.237),(-1.12,-1.799,2.298),(1.12,-1.799,2.298),(1.36,-1.776,2.237)],.021,opal)


def cultivated_plant(x,y,z,seed,detail):
    if not detail:
        arcade.foliage('Low reading nook foliage',x,y,z+.12,(.28,.26,.25),green,seed*.62)
        return
    for leaf in range(6):
        a=seed+leaf*2.39996
        p=Vector((x,y,z))
        bend=Vector((x+.10*cos(a),y+.10*sin(a),z+.131+.030*(leaf%3)))
        tip=Vector((x+.25*cos(a),y+.25*sin(a),z+.31+.041*(leaf%2)))
        normal=Vector((-.077*sin(a),.077*cos(a),0))
        arc=bend.lerp(tip,.52)
        raised=arc+Vector((0,0,.056))
        tube('Plant stem tucked into the planter',[p,bend],.010,green)
        kit.mesh('Folded broad green leaf',[bend,arc+normal,tip,arc-normal,raised],
                 [(4,i,(i+1)%4) for i in range(4)],leaf_glaze if leaf%2 else green)


def reading_bay(detail):
    deck('Cast ceramic walking deck under the reading alcove',.156,3.56,3.56,.312,cream,detail,.204)
    deck('Porcelain top above the sheltered balcony',2.487,3.56,3.56,.186,cream,detail,.181)
    block('Sea-glass rear enclosure for the gallery bookcase',(0,.759,1.354),(3.49,1.968,2.184),mint,detail,.174)
    window_frame('Warm tinted doors leading to the reading room',0,-.251,1.369,2.86,1.83,.074,aqua,detail,.222)
    for side in (-1,1):
        block('Shaped outer pillar bracing the balcony',(1.558*side,-1.54,1.383),(.265,.271,2.07),cream,detail,.074)
        block('Apricot planter casting at the recessed balcony',(side*.937,-.995,.587),(.623,.503,.333),clay,detail,.123)
        block('Moist planter bed in the balcony trough',(side*.937,-.995,.764),(.506,.397,.033),soil,detail,.078)
        for i in range(2 if detail else 1):
            cultivated_plant(side*.94+(i-.5)*.245,-.991,.77,side+i,detail)
    block('Ash reading bench at the central alcove',(0,-.91,.533),(1.134,.684,.146),wood,detail,.094)
    block('Ash floor inset across the sheltered loggia',(0,-1.044,.329),(3.174,1.274,.061),wood,detail,.102)
    block('Clear insulating glass across the balcony',(0,-1.701,.654),(3.073,.053,.614),translucent if detail else aqua,detail,.045)
    block('Champagne line across the rounded balcony cap',(0,-1.728,.970),(3.14,.103,.083),bronze,detail,.036)
    if detail:
        for x in (-1.033,-.520,0,.520,1.033):
            block('Bronze support behind the clear balcony glass',(x,-1.668,.670),(.044,.061,.591),bronze,True,.010)
        for y in (-1.48,-1.26,-1.04,-.82,-.60):
            block('Routed drainage break along the ash loggia',(0,y,.360),(3.05,.012,.007),seal,True,.003)
        for x in (-1.44,-.97,-.49,0,.49,.97,1.44):
            block('Shaped ash daylight slat below the roof',(x,-.992,2.343),(.111,1.429,.097),wood,True,.020)


def daylight_roof(detail):
    deck('Radiused ivory curb beneath the skylight',.124,3.58,3.58,.248,cream,detail,.205)
    deck('Dark thermal seam at the base of the roof petals',.273,3.52,3.52,.073,seal,detail,.165)
    steps=18 if detail else 5
    for side in (-1,1):
        def profile_at(t):
            return side*(1.721-1.573*t), .383+.63*t+.13*sin(pi*t) + (.055*t if side == -1 else 0)
        arch=[profile_at(i/steps) for i in range(steps+1)]
        skin=arch+[(x,z-.062) for x,z in reversed(arch)]
        for y in (-1.12,0,1.12) if detail else (0,):
            profile('Curved blue-glazed roof petal',skin,y,.993 if detail else 3.30,aqua if not detail else translucent,detail,.018)
        for y in (-1.642,-.553,.553,1.642) if detail else (-1.57,1.57):
            rib=[(x,z+.028) for x,z in arch]+[(x,z-.087) for x,z in reversed(arch)]
            profile('Champagne seam between the optical roof petals',rib,y,.105 if detail else .23,bronze,detail,.022)
        block('Continuous ceramic eave beneath the petal edge',(side*1.699,0,.370),(.156,3.454,.189),mint,detail,.053)
        if detail:
            tube('Glazed caustic trim above the eaves',
                 [(side*1.756,y,.409) for y in (-1.58,-1.02,-.50,0,.50,1.02,1.58)],.015,opal)
    block('Opal light running along the raised axial roof seam',(0,0,1.070),(.253,3.37,.131),opal,detail,.044)
    for y in (-1.637,1.637):
        block('Smoked end glazing underneath the raised roof crease',(0,y,.515),(1.58,.072,.448),aqua,detail,.058)
        if detail:
            for x in (-.398,0,.398):
                block('Bronze end mullion at the skylight',(x,y-.041,.536),(.035,.054,.486),bronze,True,.010)


def petal_mobile():
    slab('Rounded limestone plinth of the court sculpture',0,0,.081,3.25,3.25,.162,.512,stone)
    slab('Floating alternating ash and ceramic plinth',0,0,.209,3.05,3.05,.129,.493,wood)
    for side in (-1,1):
        slab('Side ash bench inviting visitors into the court',side*1.068,0,.522,.566,2.105,.115,.204,wood)
        for y in (-.675,.675):
            slab('Mint ceramic bench support',side*1.070,y,.373,.464,.308,.306,.121,mint)
    disc('Low glazed mechanical pedestal',(0,0,.421),.491,.427,mint)
    disc('Brass bearing collar under the rotating sculpture',(0,0,.681),.237,.199,bronze)
    tube('Central maritime bronze mast',[(0,0,.681),(0,0,1.39),(0,0,2.32),(0,0,3.30),(0,0,4.04)],.060,bronze)
    disc('Stellate opaline cap on the sculpture mast',(0,0,4.023),.115,.121,opal)
    for z, diameter, lift, count, name, turns in [
        (1.75,1.164,.30,5,'MarketLowerCrown',1),
        (2.63,1.276,.36,6,'MarketMiddleCrown',-2),
        (3.45,.988,.237,5,'MarketUpperCrown',3),
    ]:
        def crown():
            disc('Glazed hub at the centre of the spinning petals',(0,0,z),.211,.171,mint)
            disc('Satin bearing face on the rotating hub',(0,0,z+.091),.137,.036,bronze)
            for j in range(count):
                a=j*tau/count+(z*.823)
                def leaf_point(t, v):
                    r=diameter*(.29+.71*t)
                    angle=a+.88*t + (v-.5)*.63*sin(pi*t)**.84
                    height=z+lift*(sin(t*pi*.866)+(v-.5)*.726*sin(t*pi))
                    return (r*cos(angle),r*sin(angle),height)
                vertices=[leaf_point(i/15,j/5) for i in range(1,15) for j in range(6)]
                base, tip = len(vertices), len(vertices)+1
                vertices.extend([leaf_point(0,.5),leaf_point(1,.5)])
                faces=[(row*6+i,(row+1)*6+i,(row+1)*6+i+1,row*6+i+1) for row in range(13) for i in range(5)]
                faces.extend((base,j,j+1) for j in range(5))
                faces.extend((j+78,tip,j+79) for j in range(5))
                finishes=(clay,cream,mint,fog,ash_pale,aqua)
                vane=kit.mesh('Folded enamel petal swept around the central mast',vertices,faces,finishes[j%len(finishes)])
                for face in vane.data.polygons:
                    face.use_smooth=True
                vane.modifiers.new('Cast ceramic thickness','SOLIDIFY').thickness=.029
                tube('Fine bronze spine reinforcing the curved petal',
                     [leaf_point(i/19,.52) for i in range(20)],.017,bronze)
                tube('Bent bronze radial carrier',[(0,0,z),leaf_point(0,.5),leaf_point(.19,.58)],.038,bronze)
        anchor=model.component(name,(0,0,z),crown)
        model.keys(anchor,'rotation_euler',[(1,(0,0,0)),(289,(0,0,tau*turns))])
        animation=anchor.animation_data
        for channel in animation.action.layers[0].strips[0].channelbag(animation.action_slot).fcurves:
            for key in channel.keyframe_points:
                key.interpolation='LINEAR'


def materials():
    global cream, clay, mint, aqua, translucent, fog, seal, opal, bronze, wood, ash_pale, stone, soil, green, leaf_glaze
    rgb=kit.material
    cream=rgb('Warm porcelain composite','F1EADC',.36,.13)
    clay=rgb('Apricot ceramic','CF8C66',.39,.17)
    mint=rgb('Sea-glass jade satin enamel','82AB97',.35,.23)
    aqua=rgb('Cool lagoon gallery glass','436772',.24,.43)
    translucent=rgb('Clear sea-glass shop window','86AFAE',.21,.17)
    translucent.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.28
    translucent.surface_render_method='DITHERED'
    fog=rgb('Pale blue-ivory porcelain','D5E2D2',.36,.11)
    seal=rgb('Charcoal marine seams','354F4E',.53,.11)
    opal=rgb('Opal cream glass guide lens','F2E6C1',.33,.07,.82)
    bronze=rgb('Brushed champagne structural alloy','BD9B72',.38,.56)
    wood=rgb('Ash service joinery','B59669',.64,.08)
    ash_pale=rgb('Satin cream ash panels','C1A07C',.59,.11)
    stone=rgb('Fine mineral aggregate','CEC5AC',.71,.06)
    soil=rgb('Warm dark planting loam','4C4C38',.89,.03)
    green=rgb('Soft climbing green foliage','567F55',.61,.03)
    leaf_glaze=rgb('Plant leaf in spring green','81A464',.56,.03)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Market Quarter',24,289
    editable=bpy.data.scenes.new('Editable Market modules')
    recipes=(ribbon_entry,display_bay,reading_bay,daylight_roof)
    assemblies,modules=[],{}
    for i,(asset,build_piece) in enumerate(zip(MARKET['modules'],recipes,strict=True)):
        for detail in (True,False):
            name=asset.removeprefix('luma/')+('' if detail else '-overview')
            built=model.assembly(name,lambda: build_piece(detail),((i-1.5)*4.8,0 if detail else 6,0))
            collection,_,_=built
            editable.collection.children.link(collection)
            low,high=arcade.bounds(collection)
            collection.instance_offset=((low.x+high.x)/2,(low.y+high.y)/2,low.z)
            if detail:
                modules[asset]=collection,high-low
            assemblies.append(built)
    sculpture=model.assembly('market-petal-mobile',petal_mobile,(0,-3.7,0))
    editable.collection.children.link(sculpture[0])
    arcade.surface_materials.lay_out_uvs([*assemblies,sculpture])
    shared={id.removeprefix('luma/') for id in ('luma/arcade-plinth','luma/arcade-gallery-link','luma/arcade-terrace','luma/arcade-service-bay')}
    with bpy.data.libraries.load(str(SOURCE/'architecture-kit.blend'),link=False) as (source,target):
        target.collections=sorted(shared)
    for collection in target.collections:
        scene.collection.children.link(collection)
        low,high=arcade.bounds(collection)
        modules['luma/'+collection.name]=collection,high-low
        scene.collection.children.unlink(collection)
    model.studio()
    for collection,_,_ in assemblies:
        scene.collection.children.unlink(collection)
    exhibits={}
    for (id,description),(x,y,angle) in zip(MARKET['buildings'].items(),[
        (0,8.2,0),(-10.9,.4,.48),(11.2,-.3,-.31),
    ],strict=True):
        assembly=arcade.assembled_building(id,modules,scene,DATA)
        exhibits[id]=instance(scene.collection,assembly,description['name'],(x,y,0))
        exhibits[id].rotation_euler.z=angle
    camera=scene.camera
    focus=Vector((0,1.60,1.95))
    camera.location=(11.7,-27.1,18.6)
    camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=34.1
    scene.render.resolution_x,scene.render.resolution_y=1600,1080
    scene.cycles.samples=44
    scene.frame_set(38)
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.region_3d.view_location=focus
                view.region_3d.view_distance=31
                view.region_3d.view_rotation=(focus-camera.location).to_track_quat('-Z','Y')
                view.shading.color_type='MATERIAL'
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'market-kit.blend'),compress=True)
    dressed=arcade.surface_materials.dress(bpy.data.materials,packed=True)
    if args and not args[0].startswith('--'):
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
    if '--studio-blend' in args:
        bpy.ops.wm.save_as_mainfile(filepath=args[args.index('--studio-blend')+1],compress=True)
    if '--thumbnails' in args:
        scene.render.resolution_x,scene.render.resolution_y=360,248
        scene.render.image_settings.file_format='WEBP'
        scene.render.image_settings.quality=89
        scene.cycles.samples=12
        scene.collection.children.unlink(sculpture[0])
        for id,exhibit in exhibits.items():
            for other in exhibits.values():
                other.hide_render=other!=exhibit
            exhibit.location=(0,0,0)
            exhibit.rotation_euler.z=0
            camera.location=(8,-13,8.9)
            focus=Vector((0,0,2.3))
            camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
            camera.data.ortho_scale=13.6
            scene.render.filepath=str(ROOT/'public/luma-thumbnails'/(id.removeprefix('luma/')+'.webp'))
            bpy.ops.render.render(write_still=True)
    arcade.surface_materials.disconnect(dressed)
    for collection,root,_ in assemblies:
        scene.collection.children.link(collection)
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root)
        scene.collection.children.unlink(collection)
    if '--thumbnails' in args:
        preview_spec=spec_from_file_location('luma_market_thumbnails',SOURCE/'render-furnishing-thumbnails.py')
        preview=module_from_spec(preview_spec)
        preview_spec.loader.exec_module(preview)
        for id in MARKET['modules']:
            name=id.removeprefix('luma/')
            preview.render([(name+'.glb',0,0,0)],ROOT/'public/luma-thumbnails'/(name+'.webp'))


if __name__=='__main__':
    build()
