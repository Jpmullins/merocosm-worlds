"""Author the Moonwatch refractor, its chart console and a public observing deck."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, sqrt
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_meridian_modeling', SOURCE/'build-lantern-court.py')
source = module_from_spec(spec)
spec.loader.exec_module(source)
model, kit = source.model, source.kit
box, disc, slab, tube, letters = source.box, source.disc, source.slab, source.tube, source.letters


def joint(name, pivot, draw):
    root = model.anchor(name,pivot)
    before = set(bpy.context.collection.objects)
    draw()
    model.attach(root,[obj for obj in bpy.context.collection.objects if obj not in before and obj.parent is None])
    return root


def ring(name, center, outer, inner, depth, material, axis='front', sides=64):
    cx,cy,cz = center
    points = []
    for d in (-depth/2,depth/2):
        for radius in (outer,inner):
            for i in range(sides):
                angle = i*2*pi/sides
                u,v = radius*cos(angle),radius*sin(angle)
                points.append((cx+u,cy+d,cz+v) if axis=='front' else (cx+u,cy+v,cz+d))
    faces = []
    for i in range(sides):
        a,b = i,(i+1)%sides
        faces += [(a,b,b+sides,a+sides),(a+2*sides,a+3*sides,b+3*sides,b+2*sides),
                  (a,a+2*sides,b+2*sides,b),(a+sides,b+sides,b+3*sides,a+3*sides)]
    shape = kit.mesh(name,points,faces,material,min(depth*.22,.018))
    bpy.context.view_layer.objects.active = shape
    bpy.ops.object.select_all(action='DESELECT')
    shape.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    return shape


def optics_surface():
    # The exposed objective has actual curvature and three separate recessed lens zones.
    z = 1.832
    points = [(0,-1.455,z)]
    rings = 8
    spokes = 64
    for r in range(1,rings+1):
        radius = .512*r/rings
        distance = -1.455+.097*(1-sqrt(1-(radius/.574)**2))
        for i in range(spokes):
            angle = i*2*pi/spokes
            points.append((radius*cos(angle),distance,z+radius*sin(angle)))
    faces = [(0,1+i,1+(i+1)%spokes) for i in range(spokes)]
    for r in range(rings-1):
        for i in range(spokes):
            a = 1+r*spokes+i
            b = 1+r*spokes+(i+1)%spokes
            faces.append((a,a+spokes,b+spokes,b))
    kit.mesh('Convex indigo objective with polished surface',points,faces,blue_glass)
    ring('Brushed inner lens retainer',(0,-1.439,z),.563,.515,.059,bronze)
    ring('Deep navy seal around the objective',(0,-1.425,z),.614,.553,.091,grip)


def aperture_door(side):
    r,z = .592,1.832
    if side<0:
        a,b = pi*.5,pi*1.5
    else:
        a,b = -pi*.5,pi*.5
    surface = [(r*cos(a+(b-a)*i/26),z+r*sin(a+(b-a)*i/26)) for i in range(27)]
    panel = [(x+side*.008,height) for x,height in surface]
    kit.profile('Split porcelain objective cover',panel,-1.525,.088,porcelain,.021)
    inner = [(x*.911+side*.021,z+(height-z)*.915) for x,height in surface]
    kit.profile('Celadon inset on the outer cover',inner,-1.578,.024,enamel,.009)
    box('Narrow rubber gasket along the cover seam',(side*.019,-1.563,z),(.021,.032,1.136),grip,.007)
    tube('Folded bronze cover pull',[(side*.205,-1.598,z-.108),(side*.223,-1.642,z-.073),
         (side*.223,-1.642,z+.073),(side*.205,-1.598,z+.108)],.026,bronze)
    for height in (-.32,.32):
        disc('Pin inside the upper cover hinge',(side*.592,-1.524,z+height),.046,.161,bronze)


def refractor():
    slab('Honed limestone foundation with rounded corners',0,0,.105,1.858,1.634,.210,.283,stone)
    disc('Grounded graphite seal below the turntable',(0,0,.254),.653,.104,grip)
    ring('Stationary bronze bearing race',(0,0,.325),.710,.582,.091,bronze,'up')
    for i in range(12):
        angle = i*pi/6
        disc('Recessed foundation bolt',(.754*cos(angle),.638*sin(angle),.215),.031,.024,bronze)

    def yoke():
        slab('Rotating porcelain carriage',0,0,.439,1.394,1.19,.218,.334,porcelain)
        kit.profile('Inset enamel nameplate',kit.rounded_outline(.955,.154,.050,.488),-.590,.134,enamel,.018)
        letters('MOONWATCH',0,-.662,.492,.077,grip)
        for side in (-1,1):
            # The cast sides sweep from the low bearing to the barrel trunnions.
            panel = [(.420,.496),(.742,.498),(.819,.805),(.925,1.227),(.999,1.702),(.936,1.957),
                     (.798,2.036),(.670,1.938),(.622,1.713),(.594,1.320),(.482,.961),(.400,.742)]
            kit.profile('Cast porcelain yoke cuff',[(x*side,z) for x,z in panel],.057,.356,porcelain,.064)
            reveal = [(.544,.663),(.698,.657),(.793,1.129),(.877,1.691),(.817,1.827),(.756,1.765),(.69,1.244)]
            kit.profile('Recessed enamel on the yoke shoulders',[(x*side,z) for x,z in reveal],-.134,.040,enamel,.024)
            disc('Hollow titanium axle casing',(side*.805,.057,1.832),.244,.263,bronze,(0,pi/2,0))
            disc('Inset enamel axle hub',(side*.937,.057,1.832),.181,.071,enamel,(0,pi/2,0))
            disc('Circular ceramic axle cap',(side*.977,.057,1.832),.103,.036,porcelain,(0,pi/2,0))
            for gain in (-.107,.107):
                disc('Countersunk axle cap screw',(side*.981,.057+gain,1.832),.020,.015,grip,(0,pi/2,0))
            for x,height in ((.551,.745),(.672,1.167)):
                disc('Bronze handle socket',(side*x,.222,height),.067,.068,bronze,(pi/2,0,0))
            tube('Warm grip over the service handles',[(side*.551,.243,.745),(side*.554,.366,.811),
                 (side*.608,.407,1.074),(side*.672,.246,1.167)],.037,grip)

        def barrel():
            center = 1.832
            disc('Long porcelain refractor body',(0,-.295,center),.532,1.960,porcelain,(pi/2,0,0))
            disc('Cool dark optical chamber',(0,-1.006,center),.558,.542,deep,(pi/2,0,0))
            ring('Wide glazed hood around the primary lens',(0,-1.253,center),.633,.556,.320,enamel)
            ring('Fine champagne trim at the front lip',(0,-1.413,center),.625,.562,.057,bronze)
            disc('Navy axial service pod at the back',(0,.830,center),.428,.356,grip,(pi/2,0,0))
            disc('Machined backplane with ceramic cooling ribs',(0,1.010,center),.384,.084,enamel,(pi/2,0,0))
            for x in (-.24,-.12,0,.12,.24):
                box('Bronze rear cooling vane',(x,1.062,center),(.037,.053,.571),bronze,.018)
            for y in (-1.026,-.428,.202,.635):
                ring('Continuous satin barrel collar',(0,y,center),.561,.509,.076,bronze)
            for side in (-1,1):
                box('Longitudinal saddle plate',(side*.489,-.064,center),(.091,.947,.245),grip,.030)
                box('Slim amber guide stripe on the saddle',(side*.543,-.169,center+.024),(.016,.622,.053),opal,.008)
                for y in (-.66,.37):
                    disc('Flush screw on the optical saddle',(side*.546,y,center),.036,.022,bronze,(0,pi/2,0))
                for height in (-.321,.321):
                    box('Fixed hinge keeper on the optical ring',(side*.594,-1.375,center+height),(.102,.325,.119),grip,.033)
            optics_surface()

            for side,name in ((-1,'AperturePort'),(1,'ApertureStarboard')):
                shutter = joint(name,(side*.596,-1.534,center),lambda:aperture_door(side))
                model.keys(shutter,'rotation_euler',[(1,(0,0,0)),(20,(0,0,0)),(56,(0,0,side*1.71)),
                           (178,(0,0,side*1.71)),(215,(0,0,0)),(241,(0,0,0))])

        elevation = joint('OpticsElevation',(0,.057,1.832),barrel)
        model.keys(elevation,'rotation_euler',[(1,(0,0,0)),(55,(0,0,0)),(107,(-.455,0,0)),
                    (153,(-.385,0,0)),(197,(0,0,0)),(241,(0,0,0))])

    azimuth = joint('OpticsAzimuth',(0,0,.425),yoke)
    model.keys(azimuth,'rotation_euler',[(1,(0,0,0)),(53,(0,0,0)),(112,(0,0,-.41)),(165,(0,0,.25)),(224,(0,0,0)),(241,(0,0,0))])


def console():
    slab('Low mineral sill beneath the chart console',0,0,.076,1.347,.712,.152,.164,stone)
    slab('Soft graphite gasket at the centered pedestal',0,.031,.173,1.009,.514,.095,.103,grip)
    profile = [(-.438,.214),(.438,.214),(.371,.577),(.279,.945),(.435,1.276),(.409,1.403),
               (-.410,1.403),(-.434,1.263),(-.285,.945),(-.379,.577)]
    kit.profile('Glazed porcelain console leg',profile,.065,.485,porcelain,.064)
    kit.profile('Recessed celadon service panel in the pedestal',kit.rounded_outline(.461,.552,.107,.693),-.194,.051,enamel,.024)
    for x in (-.166,-.108,-.054,.054,.108,.166):
        box('Milled slot in the leg access panel',(x,-.224,.580),(.019,.015,.143),bronze,.006)
    slab('Thin shell of the tilted chart head',0,-.043,1.395,1.213,.601,.230,.136,porcelain)
    # The dial, glazing and markers are angled towards a standing viewer.
    def face():
        slab('Deep blue polarized chart glass',0,-.139,1.522,1.05,.494,.043,.105,deep)
        ring('Fine graduated bezel inset in the glass',(-.157,-.104,1.551),.161,.150,.009,bronze,'up',48)
        for i in range(24):
            angle = i*pi/12
            ray = Vector((cos(angle),sin(angle),0))
            mark = box('Enamel ruled horizon tick',(-.157+ray.x*.134,-.104+ray.y*.134,1.551),(.021,.011,.009),opal,.003)
            mark.rotation_euler.z = angle
        for x,y in ((-.157,-.104),(-.216,-.051),(-.095,-.154),(-.083,-.076)):
            disc('Polished observation point on the map',(x,y,1.554),.014,.007,opal)
        for i,count in enumerate((4,7,5,3)):
            for col in range(count):
                box('Celadon line segment in the status readout',(.122+col*.033,-.018-i*.044,1.549),(.024,.015,.009),chart,.004)
        box('Trim beneath the chart header',(.208,.078,1.552),(.299,.019,.009),opal,.004)
        for x in (-.409,-.298,.349,.446):
            disc('Bronze manual key inset in the chart face',(x,-.295,1.552),.028,.015,bronze)

        def pointer():
            box('Slim illuminated chart sweep arm',(-.090,-.104,1.570),(.156,.012,.012),chart,.004)
            disc('Brushed retainer at the chart needle pivot',(-.157,-.104,1.571),.026,.011,bronze)
        arm = joint('ChartSweepArm',(-.157,-.104,1.565),pointer)
        model.keys(arm,'rotation_euler',[(1,(0,0,0)),(43,(0,0,1.65)),(89,(0,0,-1.32)),(133,(0,0,0))])
    faceplate = joint('InclinedChartFace',(0,-.061,1.459),face)
    faceplate.rotation_euler.x = .17
    source.practical('Soft warm task light over the console',(.366,-.304,1.47),3.0,2.4)


def deck():
    slab('Low speckled terrace wings',0,0,.028,8.06,6.37,.056,1.180,stone)
    for x in (-2.37,2.37):
        slab('Dark bronze inlaid boundary around each wing',x,0,.058,2.646,4.692,.014,.361,bronze)
        slab('Honed pale aggregate inside the wing',x,0,.066,2.594,4.640,.010,.344,stone)
        for y in (-1.31,1.31):
            for j in range(4):
                box('Small radial traction strip on the viewing terrace',(x-.442+j*.29,y,.079),(.153,.018,.009),porcelain,.004)
    slab('Raised ash walkway through the terrace',0,0,.123,2.049,6.40,.224,.049,wood)
    for j in range(27):
        y = -3.074+j*.23646
        box('Recessed hairline joint in the ash deck',(0,y,.236),(1.936,.012,.008),grip,.003)
    for side in (-1,1):
        tube('Rounded champagne edge on the crossing',[(side*1.006,-3.199,.222),(side*1.006,0,.222),
             (side*1.006,3.199,.222)],.024,bronze)
        for y in (-2.61,2.61):
            x = side*2.66
            slab('Porcelain shroud on the low deck lantern',x,y,.211,.439,.401,.352,.133,porcelain)
            slab('Amber opal midband for the edge lantern',x,y,.239,.455,.422,.078,.154,opal)
            slab('Deep enamel drain cap over the opal band',x,y,.322,.487,.449,.092,.164,enamel)
            source.practical('Warm guide light onto the terrace',(x,y*.92,.217),5.2,3.75)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    porcelain = rgb('Warm porcelain composite','EEE9DC',.32,.09)
    enamel = rgb('Sea-glass jade satin enamel','83B9AA',.31,.15)
    bronze = rgb('Milled champagne bronze','C1A480',.37,.63)
    grip = rgb('Matte graphite service rubber','36434A',.67,.02)
    deep = rgb('Midnight polarized glass','294650',.24,.32)
    blue_glass = rgb('Indigo coated objective glass','315B83',.099,.46)
    stone = rgb('Limestone composite in warm gray','C8BCA7',.71,.05)
    wood = rgb('Ash service joinery','A97E54',.56)
    opal = rgb('Warm opal locator light','FFE2AA',.35,.04,.74)
    chart = rgb('Celadon illuminated chart display','8BEDCF',.32,.02,1.02)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Meridian Night Deck',241,24
    assemblies = [model.assembly('meridian-deck',deck,(0,0,0)),
                  model.assembly('moonwatch-refractor',refractor,(2.07,.74,.071)),
                  model.assembly('meridian-chart-console',console,(-2.06,-.49,.071))]
    source.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    scene.camera.location = (6.5,-12.7,7.55)
    focus = Vector((0,.19,.98))
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 10.42
    scene.render.resolution_x,scene.render.resolution_y = 1550,1130
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'meridian-deck.blend'),compress=True)
    if '--' in sys.argv and (outputs := sys.argv[sys.argv.index('--')+1:]):
        source.surface_materials.dress(bpy.data.materials)
        scene.frame_set(119)
        scene.render.filepath = outputs[0]
        bpy.ops.render.render(write_still=True)
        if len(outputs)>1:
            scene.camera.location = (4.1,-8.93,4.60)
            focus = Vector((1.91,.40,1.48))
            scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale = 4.16
            scene.render.resolution_x,scene.render.resolution_y = 1280,1150
            scene.render.filepath = outputs[1]
            bpy.ops.render.render(write_still=True)
