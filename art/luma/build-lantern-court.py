"""Author the Lantern Court kiosk, street lamp, and Settee for the LUMA kit."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_lantern_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube


def practical(name, location, intensity, reach):
    light = bpy.data.lights.new(name, 'POINT')
    light.energy, light.color, light.shadow_soft_size = intensity, (1,.77,.50), .16
    light.use_custom_distance, light.cutoff_distance = True, reach
    source = bpy.data.objects.new(name, light)
    bpy.context.collection.objects.link(source)
    source.location = location


def cup(x,y,z):
    disc('Glazed porcelain espresso cup', (x,y,z+.066), .081,.135,pearl)
    disc('Recessed coffee surface', (x,y,z+.136), .059,.013,carbon)
    tube('Small copper cup handle',[(x+.069,y,z+.111),(x+.110,y,z+.122),(x+.127,y,z+.089),
         (x+.108,y,z+.057),(x+.071,y,z+.062)],.010,bronze)


def kiosk():
    slab('Honed limestone foot beneath the service hatch',0,0,.078,3.74,2.56,.156,.36,stone)
    slab('Round timber service deck',0,.018,.196,3.56,2.38,.110,.32,wood)
    for y in (-.943,-.644,-.345,-.046,.253,.552,.851):
        box('Routed floor drainage seam',(0,y,.253),(3.28,.008,.012),carbon,.003)
    slab('Inset graphite toe cap',0,.055,.287,3.32,2.09,.098,.31,carbon)
    slab('Enamel base under the service hatch',0,.071,.586,3.33,2.10,.545,.31,enamel)
    slab('Ash frontage kickboard',0,-.968,.485,2.91,.063,.328,.03,wood)
    for x in (-1.11,-.37,.37,1.11):
        box('Recessed seam in the frontage', (x,-1.003,.483), (.015,.013,.275), carbon,.004)
    slab('Silky porcelain service counter',0,-.350,.915,3.42,1.53,.171,.30,pearl)
    tube('Milled lip around the front of the counter',[(-1.55,-.956,.915),(-1.41,-1.134,.915),(0,-1.151,.915),
         (1.41,-1.134,.915),(1.55,-.956,.915)],.020,bronze)

    for x in (-1.465,1.465):
        panel = [(x-.102,.94),(x+.113,.94),(x+.113,2.26),(x+.246,2.432),(x+.198,2.56),
                 (x-.017,2.504),(x-.146,2.340),(x-.164,1.23)]
        kit.profile('Continuous glazed floor-to-ceiling pilaster',panel,-.737,.278,pearl,.061)
        slab('Damped gasket at pilaster foot',x,-.722,1.015,.241,.359,.096,.068,bronze)
    kit.profile('Rounded rear glazed service wall',kit.rounded_outline(3.10,1.605,.244,1.706),.946,.184,enamel,.057)
    for x in (-1.427,1.427):
        slab('Tinted side pane in the wraparound enclosure',x,.151,1.661,.083,1.43,1.302,.037,glass)
        for y in (-.41,.35,.81):
            box('Porcelain glazing mullion',(x,y,1.665),(.134,.067,1.42),pearl,.021)
    kit.profile('Dark glazed backsplash framed in bronze',kit.rounded_outline(2.17,.88,.149,1.516),.813,.065,carbon,.028)
    for z in (1.113,1.538):
        slab('Open ash utensil shelf',0,.684,z,1.87,.414,.056,.079,wood)
        tube('Gold shelf front retaining rail',[(-.89,.476,z+.028),(0,.465,z+.028),(.89,.476,z+.028)],.012,bronze)
    for x,y in ((-.704,.534),(-.431,.511),(-.203,.523),(.28,.533),(.488,.535)):
        cup(x,y,1.566)
    for x,scale in ((-.51,1),(-.268,.89),(.08,.82)):
        disc('Satin lidded tea caddy',(x,.55,1.230),.099*scale,.182,glass)
        disc('Pearl caddy cap',(x,.55,1.328),.098*scale,.036,pearl)
    for x,y in ((.567,-.727),(.815,-.756)):
        cup(x,y,1.004)
    slab('Amber recessed panel on service appliance',-.838,-.599,1.124,.526,.391,.254,.073,enamel)
    slab('Satin tray with cup grooves',-.836,-.642,1.259,.414,.319,.066,.087,bronze)
    for x in (-.934,-.819,-.705):
        box('Small inset stripe in the serving tray',(x,-.640,1.298),(.017,.223,.011),carbon,.004)

    slab('Rounded low watch roof with wrapped porcelain shell',0,.041,2.563,3.73,2.38,.383,.385,pearl)
    slab('Glazed enamel fascia wrapping the canopy edge',0,.041,2.563,3.77,2.412,.166,.389,enamel)
    slab('Soft lining underneath the canopy',0,.015,2.378,3.52,2.18,.096,.31,enamel)
    for x in (-1.338,-.864,-.387,.09,.564,1.031,1.327):
        box('Ash rain batten over the canopy', (x,.17,2.760),(.036,1.59,.023),wood,.008)
    lit_nameplate = kit.rounded_outline(1.643,.208,.076,2.544)
    kit.profile('Recessed dark nameplate at the lip of the kiosk',lit_nameplate,-1.13,.102,carbon,.022)
    letters('LANTERN  /  TEA',0,-1.192,2.540,.093,warm)
    for x in (-.685,.686):
        disc('Warm diffuse edge light in the nameplate',(x,-1.188,2.542),.034,.019,warm,(pi/2,0,0))
    for x in (-1.16,1.16):
        disc('Ceiling light with spun alloy bezel',(x,-.14,2.333),.133,.072,bronze)
        disc('Soft warm ceiling diffuser',(x,-.14,2.292),.106,.027,warm)
    practical('Service counter downlight',(0,-.63,2.06),6,4.8)

    # The three facing slats turn together on a small motor above the service opening.
    def louver_bank():
        for z in (2.142,2.207,2.272):
            box('Moving ash shade vane',(0,-.655,z),(2.37,.179,.038),wood,.017)
        for x in (-1.181,1.181):
            box('Bronze return rail holding the shade vanes',(x,-.660,2.207),(.062,.064,.226),bronze,.016)
    shade = model.component('LanternShadeDrive',(0,-.561,2.236),louver_bank)
    model.keys(shade,'rotation_euler',[(1,(.19,0,0)),(33,(-.19,0,0)),(65,(.26,0,0)),(97,(.19,0,0))])
    shade.animation_data.action.name = 'Awning adjustment'


def lantern():
    slab('Warm limestone lamp footing',-.11,.04,.052,1.00,.804,.104,.247,stone)
    slab('Milled alloy flange on the pier',-.27,.04,.120,.539,.513,.105,.168,bronze)
    arch = [(-.507,.135),(-.223,.135),(-.211,1.29),(-.145,2.176),(-.022,2.380),(.148,2.473),
            (.386,2.456),(.539,2.354),(.613,2.414),(.572,2.559),(.400,2.661),(.150,2.667),
            (-.106,2.550),(-.289,2.315),(-.411,1.825)]
    kit.profile('Swept one-piece street lamp shell',arch,.045,.233,enamel,.057)
    tube('Satin ceramic edge down the front of the mast',[(-.402,-.092,.188),(-.348,-.092,1.362),(-.277,-.099,2.082),
         (-.105,-.094,2.412),(.201,-.09,2.589),(.409,-.083,2.568)],.029,pearl)
    slab('Recessed porcelain hood over the luminous lens',.658,.040,2.383,.689,.608,.165,.221,pearl)
    slab('Dark bronze aperture under the lamp hood',.658,.040,2.286,.569,.493,.079,.196,bronze)
    slab('Glowing frosted opal lens',.658,.040,2.239,.512,.443,.104,.191,warm)
    practical('Promenade pool of light',(.658,.040,2.13),16,6.5)
    for x in (-.414,-.126):
        for y in (-.106,.197):
            disc('Countersunk base fastener',(x,y,.182),.030,.016,carbon)


def settee():
    slab('Rounded limestone bench footing',0,0,.053,2.33,1.03,.106,.262,stone)
    for side in (-1,1):
        x = side*.730
        arch = [(-.272,.124),(-.188,.124),(-.148,.318),(-.112,.456),(.105,.457),(.196,.263),(.205,.118),(.304,.118),
                (.299,.365),(.200,.534),(.022,.612),(-.174,.566),(-.286,.401)]
        kit.extrusion('Continuous molded bench end support',arch,.212,enamel,lambda y,z,d:(x+d,y,z),.036)
        tube('Bronze lower arm insert on the end support',[(x,-.213,.410),(x,-.138,.511),(x,.089,.514),(x,.176,.477)],.018,bronze)
    for row in range(5):
        y = -.278 + row*.117
        slab('Gently rounded independent ash seat slat',0,y,.510 + .017*sin(row*.66),2.139,.106,.093,.045,wood)
    for row in range(3):
        z = .690 + row*.108
        back = slab('Curved middle-back ash slat',0,.250+row*.025,z,2.07,.097,.101,.043,wood)
        back.rotation_euler.x = -.19
    for side in (-1,1):
        tube('Recurved ceramic back support',[(side*.739,.217,.423),(side*.738,.282,.621),(side*.738,.318,.857)],.047,pearl)
        for y in (-.188,.219):
            disc('Bench fixing pin',(side*.74,y,.568),.017,.011,bronze)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite','EFE7D7',.36,.10)
    enamel = rgb('LUMA colorway enamel','EDEAE2',.33,.20)
    stone = rgb('Limestone composite in warm gray','D1C5B1',.70,.06)
    wood = rgb('Ash service joinery','A87F58',.61)
    bronze = rgb('Milled champagne bronze','C6A682',.35,.63)
    carbon = rgb('Matte graphite service rubber','303D49',.60,.11)
    glass = rgb('Deep blue-gray optical glass','436068',.18,.32)
    warm = rgb('Warm opal glass diffuser','FFE6B6',.29,.04,1.18)
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA Lantern Court pieces',24,97
    assemblies = [model.assembly('lantern-kiosk',kiosk,(-.87,.31,0)),
                  model.assembly('lantern-court-lamp',lantern,(2.27,.38,0)),
                  model.assembly('lantern-settee',settee,(.96,-1.63,0))]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((.12,-.13,1.30))
    scene.camera.location = (6.4,-11.75,6.55)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 7.38
    scene.render.resolution_x,scene.render.resolution_y = 1500,1000
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'lantern-court.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        surface_materials.dress(bpy.data.materials)
        for (collection, _, _), color in zip(assemblies, ('86B6A5','9AAED3','E1A480'), strict=True):
            preview = rgb('Studio enamel ' + color,color,.33,.20)
            for obj in collection.all_objects:
                for slot in obj.material_slots:
                    if slot.material == enamel:
                        slot.material = preview
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
