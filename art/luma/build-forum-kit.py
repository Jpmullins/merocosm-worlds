"""Author the interoperable LUMA Forum modules and their four composed buildings."""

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
spec = spec_from_file_location('luma_architecture_modeling',SOURCE/'build-architecture-kit.py')
arcade = module_from_spec(spec)
spec.loader.exec_module(arcade)
kit, model = arcade.kit, arcade.model
box, disc, slab, letters = arcade.box, arcade.disc, arcade.slab, arcade.letters
deck, profile, instance = arcade.deck, arcade.profile, arcade.instance
tube = model.equipment.tube
FORUM = loads((ROOT/'src/shared/luma-forum-kit.json').read_text())
DATA = {
    'modules': {**arcade.DATA['modules'],**FORUM['modules']},
    'buildings': FORUM['buildings'],
}


def trim(name,x,y,z,w,d,h,mat,detail,edge=.018):
    return box(name,(x,y,z),(w,d,h),mat,edge if detail else 0)


def canopy_arch():
    angles = [i*pi/16 for i in range(17)]
    outer = [(cos(a)*1.60,.88+sin(a)*1.52) for a in angles]
    inner = [(cos(a)*1.298,.87+sin(a)*1.18) for a in reversed(angles)]
    return [(1.60,.135),*outer,(-1.60,.146),(-1.298,.146),*inner,(1.298,.144)]


def colonnade(detail):
    deck('Honed limestone threshold and room floor',.09,3.54,3.54,.18,stone,detail,.19)
    deck('Apricot gasket below the crown',2.410,3.51,3.52,.112,clay,detail,.18)
    deck('Porcelain architectural upper belt',2.510,3.56,3.56,.140,porcelain,detail,.18)
    shape = canopy_arch()
    for y in (-1.61,1.63):
        profile('Sculpted cast arch around open plaza threshold',shape,y,.248,porcelain,detail,.047)
    for x in (-1.48,1.48):
        trim('Foam-isolated ceramic pillar return',x,0,1.05,.264,3.10,1.78,sage,detail,.055)
        trim('Low oak lobby bench',x*.78,.39,.553,.394,1.96,.124,ash,detail,.055)
        for y in (-.30,1.08):
            trim('Pale limestone seat foot',x*.81,y,.337,.304,.170,.36,porcelain,detail,.043)
    trim('Glazed rear wind screen',0,1.58,1.138,2.57,.054,1.39,glass,detail,.025)
    if detail:
        for a in (pi*.17,pi*.34,pi*.50,pi*.67,pi*.84):
            x,z=1.457*cos(a),.87+1.34*sin(a)
            block=trim('Bronze joint at cut arch segment',x,-1.744,z,.018,.024,.173,bronze,detail,.005)
            block.rotation_euler.y=pi/2-a
        trim('Recessed low-glare welcome light',0,-1.749,2.108,.706,.018,.021,milk,detail,.007)
        for x in (-.62,.62):
            trim('Inset threshold guidance line',x,-1.239,.188,.039,.831,.016,clay,detail,.004)
            trim('Welcome totem glass',x*1.94,-1.704,1.298,.097,.032,.215,opal,detail,.019)


def lattice(detail):
    deck('Layered ceramic waist plinth',.23,3.54,3.54,.46,stone,detail,.19)
    deck('Solid upper eave cassette',2.457,3.56,3.56,.246,porcelain,detail,.19)
    trim('Tinted wall within louver cavity',0,.086,1.379,3.35,3.32,1.95,glass,detail,.15)
    for side in (-1,1):
        for x in (-1.568,1.568):
            trim('Bay perimeter corner jamb',x,side*1.659,1.388,.223,.233,1.99,clay,detail,.049)
        trim('Upper fired-clay sunshade sill',0,side*1.733,2.227,3.32,.131,.166,clay,detail,.034)
        trim('Lower clay rain ledge',0,side*1.733,.591,3.32,.132,.165,clay,detail,.035)
        count=11 if detail else 5
        for index in range(count):
            x=(index-(count-1)/2)*(2.80/(count-1))
            width=.115 if detail else .231
            angle=(1 if side>0 else -1)*(.25+.035*sin(index*.71))
            louver=trim('Ceramic folded screen louver',x,side*1.704,1.394,width,.125,1.565,salmon,detail,.037)
            louver.rotation_euler.z = angle
            if detail:
                trim('Satin edge return on setting fin',x+.051,side*1.773,1.398,.024,.024,1.488,bronze,detail,.006)
                for z in (.604,2.178):
                    disc('Flush louver pin',(x,side*1.718,z),.028,.016,bronze)
        trim('Side inspection glazing',side*1.740,-.075,1.384,.080,1.83,1.345,glass,detail,.045)
        if detail:
            for y in (-.715,-.37,0,.37,.715):
                trim('Satin side window mullion',side*1.784,y,1.389,.026,.045,1.29,opal,detail,.009)
            trim('Ceramic reveal for night lighting',side*1.772,-.03,2.191,.050,1.958,.044,milk,detail,.011)


def small_plant(x,y,z,index,detail):
    if not detail:
        arcade.foliage('Overview glasshouse foliage',x,y,z+.245,(.44,.43,.35),leaf_green,index*.21)
        return
    for j in range(8):
        a=index*.72+j*2.39996
        r=.16+.020*(j%4)
        tip=(x+r*cos(a),y+r*sin(a),z+.288+.082*(j%3))
        tube('Fine plant petiole',[(x,y,z),(x+(tip[0]-x)*.5,y+(tip[1]-y)*.5,tip[2]-.12),tip],.012,leaf_green)
        points=[tip,
                (tip[0]+.23*cos(a)-.112*sin(a),tip[1]+.23*sin(a)+.112*cos(a),tip[2]+.028),
                (tip[0]+.43*cos(a),tip[1]+.43*sin(a),tip[2]-.035),
                (tip[0]+.21*cos(a)+.105*sin(a),tip[1]+.21*sin(a)-.105*cos(a),tip[2]+.027),
                (tip[0]+.24*cos(a),tip[1]+.24*sin(a),tip[2]+.058)]
        kit.mesh('Ridged conservatory leaf',points,[(4,i,(i+1)%4) for i in range(4)],leaf_light if j%3==0 else leaf_green)


def atrium(detail):
    deck('Thin thermal break below glasshouse',.136,3.56,3.56,.272,stone,detail,.17)
    deck('Ceramic crown of the planted atrium',2.483,3.56,3.56,.193,sage,detail,.17)
    for side in (-1,1):
        y=side*1.681
        trim('Wide glazed glasshouse wall',0,y,1.319,3.37,.035,2.062,clear if detail else glass,detail,.022)
        trim('Side glazed glasshouse wall',y,0,1.319,.035,3.37,2.062,clear if detail else glass,detail,.022)
        for x in (-1.565,1.565):
            trim('Narrow ribbed atrium corner mullion',x,y,1.308,.133,.112,2.104,porcelain,detail,.038)
        if detail:
            for x in (-.99,0,.99):
                trim('Chamfered front atrium mullion',x,y,1.318,.042,.045,2.055,bronze,detail,.011)
                trim('Narrow side atrium mullion',y,x,1.318,.048,.042,2.055,bronze,detail,.011)
            for z in (.59,1.94):
                trim('Continuous edge to sealed insulating pane',0,y,z,3.40,.082,.048,sage,detail,.014)
                trim('Continuous side glazing condensate bar',y,0,z,.082,3.40,.048,sage,detail,.014)
        for y in (-.85,.86):
            x=side*.978
            trim('Porcelain propagation trough',x,y,.66,.725,1.04,.325,sage,detail,.076)
            trim('Inlaid damp seed bed',x,y,.841,.623,.909,.064,soil,detail,.025)
            small_plant(x,y,.868,side+y,detail)
        trim('Ash vertical end of planting stand',side*.972,0,.516,.531,2.74,.18,ash,detail,.066)
    trim('Soft overhead light down the glasshouse aisle',0,0,2.397,.129,2.94,.043,milk,detail,.016)


def overlook(detail):
    deck('Ceramic isolation plate beneath gallery sill',.122,3.55,3.56,.244,porcelain,detail,.17)
    deck('Deep canopy slab for the public loggia',2.451,3.56,3.56,.258,porcelain,detail,.19)
    trim('Apricot casework rear enclosure',0,.602,1.371,3.45,2.17,2.16,clay,detail,.17)
    trim('Backlit glass studio entry inside the shade',0,-.509,1.362,2.59,.066,1.867,glass,detail,.064)
    for side in (-1,1):
        trim('Soft support mullion under canopy',side*1.542,-1.44,1.418,.184,.173,2.08,sage,detail,.055)
        if detail:
            for i in range(8):
                y=-1.433+i*.155
                trim('Porcelain planted shade fin',side*1.565,y,1.56,.104,.068,1.62,porcelain,detail,.027)
    trim('Honey-ash inset balcony deck',0,-1.067,.254,3.25,1.266,.113,ash,detail,.089)
    trim('Anodized overlook glass guard',0,-1.694,.676,3.05,.055,.680,clear if detail else glass,detail,.042)
    trim('Wooden public guard cap',0,-1.713,1.027,3.03,.093,.064,ash,detail,.028)
    if detail:
        for i in range(9):
            x=-1.249+i*.311
            trim('Bronze open wood roof slat',x,-1.079,2.268,.104,1.213,.066,bronze,detail,.016)
            trim('Ash floor drainage seam',x,-1.096,.314,.009,1.025,.004,seal,detail,.001)
        for x in (-1.13,-.58,.58,1.13):
            trim('Bolted overlook guard foot',x,-1.685,.657,.045,.068,.692,bronze,detail,.009)
        for x in (-.504,.504):
            trim('Sheltered front planter end',x,-1.14,.628,.445,.455,.208,sage,detail,.066)
            small_plant(x,-1.14,.737,x,True)
    else:
        for x in (-.504,.504):
            arcade.foliage('Overview overlook planter',x,-1.14,.69,(.23,.25,.23),leaf_green,x)


def swept_roof(detail):
    deck('Rounded slate skylight curb',.110,3.58,3.58,.220,sage,detail,.17)
    shell = [(-1.705,.312),(-1.53,.466),(-.98,.609),(-.48,.760),(.14,.881),(.83,.940),(1.64,.954),
             (1.66,.836),(.89,.805),(.15,.747),(-.53,.658),(-1.02,.532),(-1.56,.390),(-1.718,.266)]
    profile('Asymmetric folded porcelain roof lip',shell,0,3.374,porcelain,detail,.027)
    outline=[(-1.655,.219),(-1.574,.346),(-.946,.526),(-.36,.632),(.31,.751),(1.588,.823),(1.588,.223)]
    profile('Continuous blue-grey insulated clerestory',outline,.007,3.176,glass,detail,.026)
    if detail:
        for side in (-1,1):
            for i in range(10):
                x=-1.443+i*.306
                trim('Angled join between daylight panels',x,side*1.608,.398+i*.017,.030,.039,.273+i*.022,bronze,detail,.006)
            trim('Terrain-facing bronze drip edge',0,side*1.722,.244,3.37,.046,.055,bronze,detail,.018)
        for y in (-1.13,-.76,-.39,-.02,.35,.72,1.10):
            tube('Rain ribs along shaped porcelain roof',[(-1.61,y,.342),(-.85,y,.681),(0,y,.874),(.98,y,.969),(1.55,y,.971)],.010,sage)
        trim('Mint soffit light rail',.808,-1.695,.749,1.36,.031,.028,milk,detail,.009)


def meridian_dome(detail):
    deck('Glazed ceramic curb for roof instrument',.11,3.58,3.58,.22,porcelain,detail,.197)
    disc('Generous gasket underneath roof cupola',(0,0,.285),1.446,.152,seal)
    disc('Circular cast ash wind plenum',(0,0,.418),1.370,.196,sage)
    levels=10 if detail else 3
    sides=42 if detail else 16
    vertices=[]
    for i in range(levels+1):
        phi=pi*.5*(i/(levels+.16))
        height=.502+1.076*sin(phi)
        radius=1.309*cos(phi)
        vertices.extend((radius*cos(j*tau/sides),radius*sin(j*tau/sides),height) for j in range(sides))
    faces=[(row*sides+j,row*sides+(j+1)%sides,(row+1)*sides+(j+1)%sides,(row+1)*sides+j)
           for row in range(levels) for j in range(sides)]
    faces.append(tuple(levels*sides+j for j in range(sides)))
    kit.mesh('Segmented softly tinted observation dome',vertices,faces,dome_blue)
    disc('Brushed instrument cupola crown',(0,0,1.584),.326,.163,bronze)
    disc('White optical beacon lens',(0,0,1.691),.276,.070,milk)
    if detail:
        for j in range(12):
            a=j*tau/12
            coords=[(1.322*cos(k*pi/20)*cos(a),1.322*cos(k*pi/20)*sin(a),.508+1.087*sin(k*pi/20))
                    for k in range(11)]
            tube('Champagne meridian joint on the glazed dome',coords,.021,bronze)
            trim('Dark field of vent through base ring',1.367*cos(a),1.367*sin(a),.396,.103,.111,.071,seal,detail,.016)
        for j in range(5):
            a=-pi*.34+j*.151
            trim('Mint optical calibration return',1.323*cos(a),1.323*sin(a),.513,.074,.061,.039,milk,detail,.010)


def garden_roof(detail):
    deck('Powdered limestone planter roof pan',.123,3.58,3.58,.246,porcelain,detail,.20)
    for level,(x,w,top) in enumerate([(-1.042,.825,.519),(-.09,1.0,.596),(1.011,1.045,.485)]):
        trim('Stepped sculpted glazed trough',x,.06,(top+.21)/2,w,3.12,top-.21,sage if level!=1 else clay,detail,.087)
        trim('Dark earth in the raised roof garden',x,.06,top+.018,w-.14,2.92,.061,soil,detail,.040)
        for i in range(7 if detail else 3):
            y=(-1.21+.412*i) if detail else (-.88+.90*i)
            if detail:
                arcade.tuft(x-.093,y,top+.037,.187+.041*(i%3),i*.63+level,leaf_green)
                arcade.tuft(x+.10,y+.072,top+.052,.173+.052*(i%4),i*.24+level,leaf_light)
                if i%3!=level:
                    disc('Pale pinwheel blossom',(x+.055,y-.113,top+.217),.064,.017,petal)
            else:
                arcade.foliage('Overview planted roof texture',x,y,top+.124,(w*.36,.42,.14),leaf_green,i*.33)
    for side in (-1,1):
        trim('Roof garden continuous ceramic perimeter',0,side*1.714,.306,3.51,.126,.172,porcelain,detail,.052)
        trim('Slender canopy-side tool rail',side*1.688,0,.46,.124,3.21,.083,bronze,detail,.023)


def breeze_canopy(detail):
    deck('Rounded clay rainwater catchment curb',.102,3.58,3.58,.204,clay,detail,.196)
    deck('Raised maintenance deck in pale stone',.256,3.49,3.49,.104,stone,detail,.177)
    arch = [(-1.693,.558),(-1.46,.55),(-1.22,.579),(-.90,.716),(-.55,.929),(-.26,1.075),
            (0,1.118),(.26,1.075),(.55,.929),(.90,.716),(1.22,.579),(1.46,.55),(1.693,.558)]
    crown = [(x,z+.038) for x,z in arch] + [(x,z-.057) for x,z in reversed(arch)]
    for beam in (-1.565,1.565):
        profile('Cast porcelain gull wing roof beam',crown,beam,.223,porcelain,detail,.025)
        for post in (-1,1):
            x=post*1.53
            trim('Rounded structural column with terracotta footing',x,beam,.425,.168,.184,.317,sage,detail,.030)
            if detail:
                trim('Frosted orientation lamp under exposed eave',x,beam*1.045,.495,.095,.025,.023,milk,detail,.006)
                for z in (.50,.566):
                    disc('Flush fastener at canopy beam return',(x,beam*.921,z),.032,.026,bronze)
    for x,z in arch[1:-1:1 if detail else 2]:
        trim('Anodized roof blade carrier',x,0,z-.073,.096,3.33,.083,bronze,detail,.021)
    for index in range(11 if detail else 5):
        y=(index-5)*.280 if detail else (index-2)*.622
        slat = [(x,z+.065) for x,z in arch] + [(x,z-.005) for x,z in reversed(arch)]
        profile('Ventilating teal ceramic louver with daylight reveal',slat,y,.210 if detail else .42,
                dome_blue if index%3!=1 else sage,detail,.013)
        if detail:
            tube('Glazed highlight along folded louver edge',[(x,y-.101,z+.043) for x,z in arch],.012,opal)
    for x in (-1.71,1.71):
        trim('Brushed side drainage lip',x,0,.326,.093,3.26,.091,bronze,detail,.025)
        if detail:
            for y in (-1.16,-.58,0,.58,1.16):
                trim('Rainwater return grille',x,y,.379,.058,.141,.014,seal,detail,.004)


def build():
    global porcelain,sage,clay,salmon,opal,glass,clear,seal,milk,bronze,ash,stone,soil,leaf_green,leaf_light,petal,dome_blue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    porcelain=rgb('Warm porcelain composite','ECE7D7',.36,.12)
    sage=rgb('Sea-glass jade satin enamel','7EAFA2',.34,.17)
    clay=rgb('Apricot ceramic','C88E72',.46,.07)
    salmon=rgb('Matte fired-clay lattice','C69481',.43,.09)
    opal=rgb('Glazed ivory enamel','D2D9CD',.42,.14)
    glass=rgb('Cool tide facade glass','38585D',.28,.32)
    clear=rgb('Clear blue-green insulated glass','88AFA9',.19,.09)
    clear.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.25
    clear.surface_render_method='BLENDED'
    seal=rgb('Marine neoprene isolator','394848',.56,.09)
    milk=rgb('Soft ivory maintenance luminaires','FFF0C2',.37,.05,.88)
    bronze=rgb('Champagne anodized trim','C3AA8C',.37,.52)
    ash=rgb('Ash service joinery','AF8B64',.61,.05)
    stone=rgb('Fine mineral aggregate','C6C4AE',.75,.05)
    soil=rgb('Warm dark packed roof soil','464D3B',.91)
    leaf_green=rgb('Blue sage roof meadow','527F59',.74)
    leaf_light=rgb('New growth yellow-green','8EAA68',.65)
    petal=rgb('Pale field blossom','E1C5A2',.59)
    dome_blue=rgb('Petrol-blue insulating facade glass','537F86',.22,.41)

    scene=bpy.context.scene
    scene.name='LUMA Forum buildings'
    editable=bpy.data.scenes.new('Editable Forum modules')
    assemblies,modules=[],{}
    for index,(id,build_piece) in enumerate(zip(FORUM['modules'],[
        colonnade,lattice,atrium,overlook,swept_roof,meridian_dome,garden_roof,breeze_canopy
    ],strict=True)):
        for detail in (True,False):
            suffix='' if detail else '-overview'
            name=id.removeprefix('luma/')+suffix
            assembled=model.assembly(name,lambda: build_piece(detail),
                                     ((index%4-1.5)*5,(index//4)*5 + (0 if detail else 12),0))
            collection,_,_=assembled
            editable.collection.children.link(collection)
            low,high=arcade.bounds(collection)
            collection.instance_offset=((low.x+high.x)/2,(low.y+high.y)/2,low.z)
            if detail:
                modules[id]=collection,high-low
            assemblies.append(assembled)
    arcade.surface_materials.lay_out_uvs(assemblies)

    reusable=('arcade-plinth','arcade-gallery-link')
    with bpy.data.libraries.load(str(SOURCE/'architecture-kit.blend'),link=False) as (source,target):
        target.collections=list(reusable)
    for name,collection in zip(reusable,target.collections,strict=True):
        scene.collection.children.link(collection)
        low,high=arcade.bounds(collection)
        modules['luma/'+name]=collection,high-low
        scene.collection.children.unlink(collection)

    model.studio()
    for collection,_,_ in assemblies:
        scene.collection.children.unlink(collection)
    exhibits={}
    offsets=[(-7.3,-6.1),(6.7,-5.7),(-6.8,5.3),(7.4,6.9)]
    for (id,description),(x,y) in zip(FORUM['buildings'].items(),offsets,strict=True):
        assembly=arcade.assembled_building(id,modules,scene,DATA)
        exhibits[id]=instance(scene.collection,assembly,description['name'],(x,y,0))
    dressed=arcade.surface_materials.dress(bpy.data.materials,packed=True)
    camera=scene.camera
    focus=Vector((0,.38,2.15))
    camera.location=(13,-28,21)
    camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=32.9
    scene.render.resolution_y=1050
    bpy.ops.object.select_all(action='DESELECT')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.region_3d.view_location=focus
                view.region_3d.view_distance=33
                view.region_3d.view_rotation=(focus-camera.location).to_track_quat('-Z','Y')
                view.shading.color_type='MATERIAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'forum-kit.blend'),compress=True)
    if '--thumbnails' in sys.argv:
        scene.render.resolution_x,scene.render.resolution_y=360,248
        scene.render.image_settings.file_format='WEBP'
        scene.render.image_settings.quality=90
        scene.cycles.samples=12
        for id,exhibit in exhibits.items():
            for other in exhibits.values():
                other.hide_render=other!=exhibit
            exhibit.location=(0,0,0)
            camera.location=(8,-12,9)
            focus=Vector((0,0,2.65))
            camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
            camera.data.ortho_scale=13.7
            scene.render.filepath=str(ROOT/'public/luma-thumbnails'/(id.removeprefix('luma/')+'.webp'))
            bpy.ops.render.render(write_still=True)
    arcade.surface_materials.disconnect(dressed)
    for collection,root,_ in assemblies:
        scene.collection.children.link(collection)
        bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root)
        scene.collection.children.unlink(collection)

    if '--thumbnails' in sys.argv:
        thumbnail_spec=spec_from_file_location('luma_forum_thumbnails',SOURCE/'render-furnishing-thumbnails.py')
        thumbnails=module_from_spec(thumbnail_spec)
        thumbnail_spec.loader.exec_module(thumbnails)
        for id in FORUM['modules']:
            name=id.removeprefix('luma/')
            thumbnails.render([(name+'.glb',0,0,0)],ROOT/'public/luma-thumbnails'/(name+'.webp'))


if __name__=='__main__':
    build()
