"""Build the Tideglass survey skiff, sampling arm and timber service dock."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi, sin
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_skiff_modeling', SOURCE/'build-lantern-court.py')
work = module_from_spec(spec)
spec.loader.exec_module(work)
model, kit = work.model, work.kit
box, disc, slab, tube, letters = work.box, work.disc, work.slab, work.tube, work.letters

# y, half-width, relative height of the sheer line.
STATIONS = [(-1.665,.023,.177),(-1.591,.168,.149),(-1.478,.330,.121),(-1.321,.487,.089),
            (-1.110,.601,.063),(-.84,.695,.032),(-.51,.750,.012),(-.11,.761,0),
            (.39,.738,-.009),(.81,.700,-.026),(1.19,.651,-.038),(1.485,.594,-.046),
            (1.549,.562,-.057)]


def hull():
    contour=[(-1,.48),(-.976,.435),(-.951,.375),(-.916,.310),(-.819,.211),
             (-.724,.123),(-.502,.040),(0,0),(.502,.040),(.724,.123),(.819,.211),
             (.916,.310),(.951,.375),(.976,.435),(1,.48)]
    rows=[[(x*w,y,z+(z/.48)*rise) for x,z in contour] for y,w,rise in STATIONS]
    n=len(contour)
    points=[point for row in rows for point in row]
    faces=[tuple(reversed(range(n)))]
    for j in range(len(rows)-1):
        for i in range(n-1):
            a,b=j*n+i,j*n+i+1
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(len(points)-n,len(points))))
    faces.append(tuple([j*n for j in range(len(rows))]+[j*n+n-1 for j in reversed(range(len(rows)))]))
    shell=kit.mesh('Pressure-formed hard-chine shell and fine entry bow',points,faces,pearl)
    for color in (petrol,navy,honey,bronze):
        shell.data.materials.append(color)
    bands=[0,0,3,1,1,2,2,2,2,1,1,3,0,0]
    for j in range(len(rows)-1):
        for i,index in enumerate(bands):
            shell.data.polygons[j*(n-1)+i+1].material_index=index
    bm=bmesh.new()
    bm.from_mesh(shell.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(shell.data)
    bm.free()
    for side in (-1,1):
        tube('Continuous moulded gunwale guard',[(side*w*.995,y,.482+rise) for y,w,rise in STATIONS],.023,navy)
        tube('Champagne skeg seam along the shoulder',[(side*w*.921,y,.304+rise*.67) for y,w,rise in STATIONS],.011,bronze)
    box('Twin waterjet transom plate',(0,1.462,.191),(.925,.155,.226),navy,.053)
    for x in (-.286,.286):
        disc('Shrouded propulsion nozzle',(x,1.554,.190),.096,.121,bronze,(pi/2,0,0))
        disc('Dark recessed nozzle opening',(x,1.618,.190),.071,.032,graphite,(pi/2,0,0))
        disc('Central fin in the brass nozzle',(x,1.640,.190),.026,.020,navy,(pi/2,0,0))
    tube('Continuous champagne bow fender',[(side*w*.967,y,.515+rise) for side,points in
         ((-1,reversed(STATIONS[:8])),(1,STATIONS[:8])) for y,w,rise in points],.020,bronze)
    for side in (-1,1):
        for y,z in ((-.94,.526),(-.24,.480),(.99,.459),(1.37,.446)):
            disc('Flush gunwale fastener',(side*.566,y,z),.019,.017,bronze)


def deck():
    # The rear well and forward hatch have their own drainage and trim.
    slab('Raised ash cockpit sole',0,.435,.471,1.215,1.936,.103,.281,ash)
    for j in range(23):
        x=(j-11)*.051
        box('Routed drainage seam in the ash sole',(x,.645,.525),(.006,1.252,.009),graphite,.002)
    slab('Oyster deck under the moulded sample box',0,-.885,.558,.913,.531,.092,.222,pearl)
    slab('Celadon foredeck survey hatch',0,-.878,.606,.737,.381,.060,.160,celadon)
    tube('Raised herringbone latch on the foredeck',[(x,-.909,.645) for x in (-.186,.186)],.016,bronze)
    for x in (-.303,.303):
        disc('Foredeck cylinder retainer',(x,-.959,.645),.026,.018,opal)
    slab('Insulated stern equipment locker',0,1.039,.650,.955,.411,.282,.112,petrol)
    slab('Two-piece oyster lid with champagne hinge',0,1.042,.804,.989,.421,.054,.123,pearl)
    for x in (-.365,.365):
        box('Buckle on the insulated stern equipment locker',(x,.816,.723),(.095,.034,.102),bronze,.012)
    for x in (-.516,.516):
        tube('Bent bronze stern safety hoop',[(x,1.265,.495),(x,1.275,.665),(x*.84,1.262,.859),
                (x*.46,1.253,.886),(x*.21,1.245,.834)],.023,bronze)
        disc('Recessed stern boarding light',(x,1.375,.513),.028,.021,opal)
    slab('Low boarding step at the transom',0,1.386,.493,.596,.223,.051,.070,ash)


def cockpit():
    # Two wrapped rails carry the thin solar roof and curved observation glass.
    for side in (-1,1):
        x=side*.472
        tube('Double-swept cast canopy pillar',[(x,-.639,.545),(x,-.581,.723),(x*.91,-.468,1.153),
             (x*.89,-.371,1.271),(x*.97,.466,1.220),(x*1.02,.580,.591)],.035,pearl)
        tube('Elastomer windshield edge gasket',[(x*.97,-.637,.721),(x*.91,-.519,.986),(x*.89,-.447,1.218)],.013,navy)
        tube('Low brass deck rail',[(x*1.35,.701,.528),(x*1.35,.687,.755),(x*1.32,.510,.816),
              (x*1.28,.254,.817),(x*1.25,.106,.788),(x*1.29,.081,.528)],.020,bronze)
        side_glass=[(x*.98,-.640,.695),(x*.90,-.430,1.209),(x*.89,-.032,1.184),(x,.040,.766)]
        kit.mesh('Tinted side quarter glass',side_glass,[(0,1,2,3)],glass)
    for side in (-1,1):
        quad=[(0,-.734,.689),(side*.455,-.630,.708),(side*.423,-.459,1.213),(0,-.537,1.249)]
        kit.mesh('Tinted wraparound windshield',quad,[(0,1,2,3)],glass)
    tube('Bronze lower lip of the windscreen',[(-.463,-.631,.695),(0,-.737,.688),(.463,-.631,.695)],.025,bronze)
    tube('Narrow windscreen center mullion',[(0,-.739,.687),(0,-.648,.988),(0,-.533,1.252)],.013,bronze)
    slab('Rounded porcelain helm shelf',0,-.496,.710,.880,.340,.130,.108,pearl)
    slab('Inlaid dark marine instrument cluster',0,-.415,.783,.581,.191,.045,.076,navy)
    for x in (-.198,-.105,-.012,.081,.174):
        box('Opal course and depth indicators',(x,-.390,.808),(.034,.051,.009),cyan,.004)
    tube('Hand-polished helm wheel',[(.128+.099*sin(j*pi/16),-.283,.798+.099*sin(j*pi/16+pi/2))
        for j in range(33)],.012,bronze)
    disc('Column under the round skipper seat',(.135,.101,.589),.081,.253,petrol)
    slab('Overmolded sand-colored skipper seat',.135,.105,.731,.349,.363,.115,.109,sand)
    box('Integrated padded seat back',(.135,.267,.890),(.357,.090,.291),sand,.042)
    slab('Soft-edged solar canopy roof',0,.058,1.254,1.112,1.353,.142,.240,pearl)
    slab('Inset sea-glass roofing frame',0,.078,1.335,.975,1.112,.041,.187,celadon)
    for column in range(5):
        for row in range(7):
            x, y = (column-2)*.170,(row-3)*.138+.082
            box('Individually glazed photovoltaic cell',(x,y,1.365),(.153,.118,.020),navy if (row+column)%4 else petrol,.012)
            for offset in (-.028,.028):
                box('Silver busbar in the photovoltaic cell',(x+offset,y,1.377),(.005,.083,.004),bronze,.0015)
    tube('Folded instrument mast on the roof',[(.285,.452,1.359),(.294,.475,1.472),
         (.322,.501,1.621),(.340,.510,1.748)],.014,bronze)
    disc('Warm lens of the masthead marker',(.340,.510,1.748),.027,.067,opal)
    for side in (-1,1):
        slab('Inset starboard or port navigation lens',side*.505,-.368,1.257,.052,.202,.063,.024,cyan if side>0 else coral)
    box('Porcelain nameplate across the raked nose',(0,-.742,.632),(.512,.046,.090),pearl,.018)
    letters('TIDEGLASS',0,-.768,.629,.052,petrol)


def probe():
    tube('Damped bronze swing arm for the sampling head',[(-.653,-.640,.625),(-.847,-.640,.676),
         (-1.102,-.640,.634),(-1.184,-.640,.552)],.024,bronze)
    tube('Braided cyan optical conduit',[(x,-.640,z) for x,z in [(-.651,.634),(-.846,.699),
          (-1.117,.661),(-1.205,.549),(-1.178,.502)]],.013,petrol)
    slab('Soft blue optical housing on the hinged deployer',-1.185,-.635,.526,.131,.238,.136,.056,celadon)
    disc('Recessed concentric sonar lens',(-1.185,-.632,.463),.048,.029,navy)
    disc('Small center pupil inside the sonar lens',(-1.185,-.632,.447),.026,.016,cyan)
    model.anchor('SkiffProbeTip',(-1.185,-.632,.439))


def vessel():
    hull()
    deck()
    cockpit()
    for y in (-.739,-.541):
        disc('Heavy bearing on the hinged sampling arm',(-.632,y,.625),.042,.039,navy,(pi/2,0,0))
    hinge=model.component('SkiffSamplingHinge',(-.648,-.639,.623),probe)
    model.anchor('SkiffWaterline',(0,0,.179))
    model.keys(hinge,'rotation_euler',[(frame,(0,angle,0)) for frame,angle in
              ((1,0),(12,0),(34,-1.06),(74,-1.06),(95,0),(111,0))])


def dock():
    # The dock is six metres long from the shoreline threshold to the mooring cleat.
    slab('Grey mineral approach shoe cast into the bank',0,2.488,.922,2.237,1.108,.184,.258,stone)
    for x in (-.817,.817):
        for y in (-2.82,-.67,1.45,2.86):
            disc('Tapered mooring and support pile',(x,y,.475),.118,.952,bronze)
            disc('Thick elastomer sleeve at the tide line',(x,y,.535),.136,.172,graphite)
            disc('Brass support pile cap',(x,y,.957),.145,.056,bronze)
    slab('Rounded cellular subframe under the planks',0,0,.914,2.081,6.154,.239,.269,petrol)
    slab('Laminated honey ash pedestrian deck',0,.012,1.059,2.136,6.204,.069,.214,ash)
    for j in range(24):
        y=(j-11.5)*.249
        box('Dark lengthwise joint in the sea-washed planks',(0,y,1.095),(1.916,.008,.009),graphite,.003)
        for x in (-.826,.826):
            disc('Countersunk screw ending a weathered deck board',(x,y+.077,1.099),.009,.007,bronze)
    for y in (-2.42,-1.68,-.92,-.19,.57):
        slab('Recessed soft ribbed berth bumper',-1.053,y,.849,.153,.392,.426,.071,graphite)
        box('Rib in the cast rubber fender',(-1.141,y,.870),(.040,.253,.195),navy,.015)
    tube('Wide bent ash rail on the open side',[(.938,2.894,1.416),(.958,2.724,1.511),
        (.960,1.086,1.564),(.965,-1.345,1.564),(.914,-2.697,1.511),(.838,-2.827,1.431)],.047,ash)
    for y in (-2.67,-1.18,.40,1.92,2.71):
        tube('Bronze rail support with hand-swept bend',[(.88,y,1.100),(.949,y,1.264),(.956,y,1.515)],.026,bronze)
    for x,y in ((-.81,-2.56),(-.81,1.81),(.73,-2.60)):
        disc('Milled mooring cleat base',(x,y,1.135),.119,.082,bronze)
        tube('Rounded double horn on each mooring cleat',[(x-.108,y,1.269),(x-.033,y,1.237),(x,y,1.197),
                (x+.048,y,1.235),(x+.123,y,1.273)],.030,bronze)
    for x in (-.73,.73):
        slab('Gloss ceramic berth marker post',x,-2.887,1.244,.245,.260,.337,.082,petrol)
        slab('Warm opal cap at the outer berth',x,-2.889,1.398,.212,.227,.083,.073,opal)
    slab('Porcelain deck inset marking the sample berth',0,-2.954,1.104,.527,.149,.033,.054,pearl)
    letters('T-01',0,-2.96,1.124,.077,petrol)
    bpy.context.collection.objects['Wayfinding T-01'].rotation_euler.x=0


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    material=kit.material
    pearl=material('Marine porcelain composite','EEEAE1',.38,.11)
    petrol=material('Glazed peacock enamel','376E76',.34,.21)
    navy=material('Midnight blue marine powdercoat','243E4C',.39,.15)
    honey=material('Warm apricot enamel','DBA281',.37,.15)
    bronze=material('Brushed pale brass fittings','BAA279',.44,.50)
    graphite=material('Soft graphite berth elastomer','33404B',.63,.04)
    ash=material('Ash service joinery','B28558',.61,.02)
    sand=material('Apricot moulded canvas cushion','C69570',.75,.00)
    stone=material('Limestone composite in warm gray','C0B399',.74,.04)
    celadon=material('Sea-glass jade satin enamel','90BEB4',.36,.12)
    opal=material('Warm opal marker glass','FFF0BC',.32,.02,.76)
    cyan=material('Sea-glass signal lens','A2F1DF',.31,.04,.60)
    coral=material('Apricot signal lens','F4AC8B',.31,.04,.61)
    glass=material('Pale smoked marine glazing','6A919C',.18,.18)
    glass.diffuse_color=(*glass.diffuse_color[:3],.53)
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.53
    glass.surface_render_method='DITHERED'
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='Tideglass sampling arm',24,111
    assemblies=[model.assembly('saltglass-survey-skiff',vessel,(-1.18,.08,.727)),
                model.assembly('saltglass-service-dock',dock,(.75,.0,0))]
    work.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    water = next(obj for obj in bpy.context.collection.objects if obj.type=='MESH')
    water.location.z = .906
    water.data.materials[0] = material('Harbor blue studio water','77A9AB',.32,.12)
    scene.camera.location=(-8.1,-11.6,8.1)
    focus=Vector((-.26,.55,.97))
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=8.11
    scene.render.resolution_x,scene.render.resolution_y=1540,1100
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-skiff.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        work.surface_materials.dress(bpy.data.materials)
        scene.frame_set(50)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            assemblies[1][0].hide_render=True
            focus=Vector((-1.12,.04,1.47))
            scene.camera.location=(-6.31,-8.9,5.92)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=4.55
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
