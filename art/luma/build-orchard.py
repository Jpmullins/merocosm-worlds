"""Author the LUMA orchard trees, irrigation module, and articulated canopy scanner."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_orchard_modeling', SOURCE/'build-meadow-kit.py')
garden = module_from_spec(spec)
spec.loader.exec_module(garden)
model, kit = garden.model, garden.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
MeshParts, leaf, tube = garden.MeshParts, garden.leaf, garden.tube
UP = garden.UP


def ray(angle):
    return Vector((cos(angle), sin(angle), 0))


def globes(mesh, center, radius, phase, finish, shape=1):
    sides = 9
    vertices = [center - UP * radius * shape]
    for height, width in ((-.76,.65),(-.35,.93),(.1,1),(.57,.85),(.87,.48)):
        for index in range(sides):
            angle = index*tau/sides + phase
            size = 1 + .051*cos(3*angle+phase) + .026*sin(angle+5*height)
            vertices.append(center + ray(angle)*radius*width*size + UP*radius*height*shape)
    vertices.append(center + UP * radius * shape)
    faces = [(0, 1+(i+1)%sides, i+1) for i in range(sides)]
    for layer in range(4):
        start = 1 + layer*sides
        for index in range(sides):
            next_index = (index+1)%sides
            faces.append((start+index,start+next_index,start+sides+next_index,start+sides+index))
    faces.extend((len(vertices)-1,1+4*sides+i,1+4*sides+(i+1)%sides) for i in range(sides))
    mesh.add(vertices,faces,finish)


def blossom(mesh, center, direction, radius, phase):
    normal = direction.normalized()
    right = normal.cross(Vector((.96,.24,.08))).normalized()
    across = normal.cross(right).normalized()
    for i in range(5):
        theta = i*tau/5 + phase
        spread = right*cos(theta)+across*sin(theta)
        lateral = normal.cross(spread)
        mesh.add([center, center+spread*.52*radius+lateral*.29*radius,
                  center+spread*.92*radius+lateral*.22*radius+normal*.16*radius,
                  center+spread*radius+normal*.26*radius,
                  center+spread*.92*radius-lateral*.24*radius+normal*.16*radius,
                  center+spread*.48*radius-lateral*.28*radius],
                 [(0,1,2),(0,2,3),(0,3,4),(0,4,5)], (i+int(phase))%3)
    tube(mesh,[center,center+normal*radius*.18],[radius*.14,radius*.10],5,3)


def orchard_tree(flowering):
    rng = Random(481 if flowering else 3137)
    bark = MeshParts([trunk,twig_bark])
    canopy = MeshParts(blossom_leaves if flowering else orchard_leaves)
    crop = MeshParts(petal_colors if flowering else fruit_colors)
    trunk_path = [Vector(point) for point in [(0,0,.04),(-.085,.025,.32),(-.104,.077,.78),
                  (-.02,.109,1.20),(.10,.044,1.56),(.15,-.035,2.09),(.25,-.03,2.43)]]
    tube(bark,trunk_path,[.129,.101,.084,.069,.051,.025,.006],10)
    for index in range(6):
        radial = ray(index*tau/6+.17)
        tube(bark,[trunk_path[1],radial*.178+UP*.124,radial*.31+UP*.07],[.063,.043,.009],6,1)
    for branch_index in range(11):
        low = branch_index < 7
        angle = branch_index*2.399963 + rng.uniform(-.26,.26)
        radial = ray(angle)
        side = ray(angle+pi/2)
        start = trunk_path[2+branch_index//4] + radial*.038
        length = rng.uniform(.99,1.50) * (1 if low else .76)
        height = rng.uniform(.62,1.14)
        def branch(t):
            return start + radial*(length*t**.90) + UP*(height*t**.83) + side*(.12*sin(t*3.4))
        tube(bark,[branch(t) for t in (0,.21,.46,.70,1)],[.054,.044,.031,.018,.004],7)
        for child in range(6):
            t = .32+.125*child
            root = branch(t)
            twig_direction = (radial*.54 + side*(-1 if child%2 else 1)*.77).normalized()
            span = rng.uniform(.32,.55) * (1 if low else .92)
            rise = rng.uniform(.21,.53)
            turn = ray(angle+(-.86 if child%2 else .90))
            def twig(t):
                return root + twig_direction*span*t + UP*rise*sin(t*1.46) + turn*(.098*t*t)
            tube(bark,[twig(t) for t in (0,.34,.66,1)],[.015,.010,.006,.002],5,1)
            for k in range(rng.randint(10,14) if flowering else rng.randint(19,27)):
                anchor = twig(rng.uniform(.34,1))
                a = k*2.399963+rng.uniform(-.70,.70)
                anchor += ray(a)*rng.uniform(.015,.19) + UP*rng.uniform(-.065,.11)
                length = rng.uniform(.092,.18) * (1 if flowering else 1.26)
                width = rng.uniform(.031,.062) * (1 if flowering else 1.14)
                blade = ray(a)*length + UP*rng.uniform(-.058,.073)
                leaf(canopy,anchor,blade,width,rng.randrange(4),rng.uniform(.018,.043))
            if flowering:
                for k in range(6):
                    a = angle+k*2.399963+child
                    origin = twig(rng.uniform(.43,1)) + ray(a)*rng.uniform(.028,.137) + UP*rng.uniform(-.06,.095)
                    blossom(crop,origin,ray(a)*.45 + UP*.89,rng.uniform(.038,.064),a)
            elif (child+branch_index)%4 != 0:
                for k in range(1+int(child%3==0)):
                    a = angle+k*2.49
                    branch_tip = twig(.62 + .16*k)
                    center = branch_tip + ray(a)*rng.uniform(.032,.096) - UP*rng.uniform(.075,.13)
                    tube(bark,[branch_tip,center+UP*.036],[.003,.002],4,1)
                    globes(crop,center,rng.uniform(.039,.064),a,rng.randrange(3),1.10)
    bark.finish('Apricot trunk, scaffold branches and fine wood')
    canopy.finish('Individual folded apricot leaves')
    crop.finish('Five-petaled apricot flowers' if flowering else 'Sun-ripened apricots')
    slab('Low oval bed of loam',0,0,.055,1.50,1.30,.11,.535,loam)
    for i in range(31):
        a = rng.uniform(0,tau)
        radius = rng.uniform(.29,.62)
        turn = ray(a) * radius
        stem = box('Orchard mulch', (turn.x,turn.y,.106),
                   (rng.uniform(.027,.097),rng.uniform(.014,.040),rng.uniform(.012,.037)), mulch[i%3],.005)
        stem.rotation_euler.z = a
    for side in (-1,1):
        for y in (-.50,.50):
            disc('Protection post',(.54*side,y,.183),.031,.36,wood)
        box('Irrigation drip line',(.52*side,0,.139),(.023,1.1,.025),ink,.01)
    disc('Watering junction',(.51,-.394,.157),.060,.042,sage)


def rill():
    slab('Cast sandstone irrigation foundation',0,0,.082,1.24,4.86,.164,.195,stone)
    slab('Continuous celadon channel bed',0,0,.175,.91,4.81,.12,.135,sage)
    for x in (-.44,.44):
        slab('Glazed curved flume lip',x,0,.287,.222,4.742,.249,.091,sage)
        slab('Capillary cut along return edge',x*.805,0,.283,.031,4.70,.039,.015,ink)
        for y in (-1.76,0,1.76):
            slab('Rounded sandstone buttress',x*1.106,y,.153,.384,.229,.225,.078,stone)
            box('Recessed ceramic field mark',(x,y,.415),(.116,.027,.007),white,.002)
    mesh = MeshParts([water])
    vertices = [(x,-2.315+4.63*i/50,.272+.003*sin(i*.74)*cos(x*7))
                for i in range(51) for x in (-.338,-.227,-.114,0,.114,.227,.338)]
    faces = [(a,a+1,a+8,a+7) for k in range(50) for j in range(6) for a in [7*k+j]]
    mesh.add(vertices,faces)
    mesh.finish('Shallow moving water inside the flume')
    for end in (-1,1):
        slab('Baked terracotta connection seal',0,end*2.347,.219,.804,.129,.139,.059,apricot)
        for x in (-.216,0,.216):
            box('Stainless mesh overflow grille',(x,end*2.266,.280),(.128,.079,.025),bronze,.006)
    for y in (-1.34,.27,1.25):
        disc('Calibrated dripper brass collar',(.371,y,.291),.042,.024,bronze)
        disc('Glazed dripper center',(.371,y,.305),.019,.010,ink)


def scanner():
    slab('Grounded cast limestone scanner foot',0,0,.083,1.55,1.40,.166,.235,stone)
    slab('Ventilated isolation ring',0,0,.188,1.18,1.13,.135,.294,ink)
    disc('Radiused glazed instrument skirt',(0,0,.365),.567,.298,white)
    disc('Celadon compression collar',(0,0,.529),.518,.109,sage)
    box('Recessed scanner dataplate',(0,-.531,.373),(.632,.070,.129),ink,.026)
    letters('CANOPY LAB',0,-.572,.369,.075,white)
    for x in (-.42,.42):
        disc('Recessed anchor washer',(x,-.398,.17),.034,.034,bronze)
        for y in (-.21,.03,.27):
            box('Shaded cabinet intake',(x*1.14,y,.393),(.029,.085,.052),ink,.012)
    disc('Telescoping brushed alloy column',(0,0,.882),.133,.75,bronze)
    for height in (.64,.79,.96,1.11):
        disc('Sage acoustic damping ring',(0,0,height),.162,.042,sage)
    for side in (-1,1):
        outline = [(0,.538),(.381,.518),(.389,.638),(.24,.83),(.194,1.142),(.247,1.26),(.106,1.36),
                   (.01,1.29),(.073,1.12),(.091,.80),(.15,.65)]
        kit.extrusion('Forked ivory spindle brace', [(x*side,z) for x,z in outline],.216,
                      white,lambda x,z,d:(x,d,z),.026)
    disc('Under-head bearing seal',(0,0,1.277),.236,.096,ink)
    model.component('SurveyLamp',(0,0,0),lambda: disc('Diffused frost survey status halo',(0,0,1.335),.256,.047,white))
    def rotor():
        slab('Counterweighted optical crossbar',0,.02,1.440,1.277,.338,.148,.12,white)
        slab('Celadon crossbar upper shell',0,.032,1.525,1.19,.303,.070,.099,sage)
        slab('Top etched scanner mark',0,.026,1.565,.478,.202,.014,.069,apricot)
        for side in (-1,1):
            x = side*.429
            disc('Indexed port collar',(x,-.183,1.465),.110,.074,bronze,(pi/2,0,0))
            disc('Dark elastomer lens seal',(x,-.226,1.465),.092,.036,ink,(pi/2,0,0))
            disc('Turquoise coated front lens',(x,-.249,1.465),.073,.020,optics,(pi/2,0,0))
            disc('Soft reflection inside the lens',(x-.029,-.262,1.486),.019,.008,mint,(pi/2,0,0))
            slab('Cooled rectangular optical pod',x,.164,1.456,.281,.310,.161,.077,white)
            box('Rear cable strain relief',(x,.331,1.447),(.155,.083,.097),ink,.024)
        disc('Wide-field receptor base',(0,.035,1.615),.148,.093,bronze)
        disc('Dark polarized hemispherical receptor',(0,.035,1.673),.124,.040,optics)
    head = model.component('SurveyRotor',(0,0,1.373),rotor)
    model.keys(head,'rotation_euler',[(1,(0,0,0)),(19,(0,0,.53)),(52,(0,0,pi)),
                                     (79,(0,0,5.36)),(97,(0,0,tau))])
    head.animation_data.action.name = 'Canopy sweep'


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    trunk = rgb('Apricot bark with raised cordon','6E5341',.80)
    twig_bark = rgb('Sunlit reddish new apricot wood','926B4D',.75)
    orchard_leaves = [rgb('LUMA orchard foliage '+str(i),color,.59) for i,color in enumerate(('3A6948','64834F','4F793D','8BA45A'))]
    blossom_leaves = [rgb('LUMA orchard foliage early growth '+str(i),color,.59) for i,color in enumerate(('4E7645','72915B','89A468','687F47'))]
    petal_colors = [rgb('LUMA orchard blossom '+str(i),color,.52) for i,color in enumerate(('F8E0D7','F3C3BA','F8E7DC','D8AD6D'))]
    fruit_colors = [rgb('LUMA orchard fruit '+str(i),color,.48) for i,color in enumerate(('EDB456','EA9350','D87F57'))]
    loam = rgb('Warm damp orchard loam','6B5D49',.92)
    mulch = [rgb('Orchard mineral mulch '+str(i),color,.85) for i,color in enumerate(('927459','AA8B6B','584E42'))]
    wood = rgb('Low ash fence sill','AA9069',.64)
    apricot = rgb('Baked clay irrigation details','D89B74',.41,.10)
    white = rgb('Warm white glazed porcelain','EFE9D9',.30,.11)
    stone = rgb('Fine-grained sandstone composite','D2CBBB',.76)
    sage = rgb('Garden celadon enamel','87B4A0',.34,.14)
    ink = rgb('Slate green rubber seal','2B4445',.53,.04)
    bronze = rgb('Machined champagne fittings','C4AB89',.31,.53)
    water = rgb('LUMA flowing water','337B86',.19,.35)
    optics = rgb('Turquoise optical glass coating','376470',.23,.48)
    mint = rgb('Reflection on optical element','B7E6D4',.32,.21)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA orchard',97,24
    model.assembly('orchard-apricot',lambda: orchard_tree(False),(-2.76,.92,0))
    model.assembly('orchard-blossom',lambda: orchard_tree(True),(2.75,1.15,0))
    model.assembly('orchard-rill',rill,(.05,1.10,0))
    model.assembly('orchard-scanner',scanner,(1.70,-1.59,0))
    model.studio()
    stage = bpy.data.collections['Daylit transit product studio']
    stage.name = 'Orchard daylight studio'
    scene.camera.location = (6.4,-12.3,6.1)
    focus = Vector((.03,.90,1.16))
    scene.camera.data.ortho_scale = 10.63
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'orchard.blend'),compress=True)
