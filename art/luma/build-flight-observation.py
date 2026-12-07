"""Author the LUMA Flight observation station and its binocular azimuth sweep."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_observation_modeling',SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube


def panel_text(name, x, y, z, size):
    letters(name,x,y,z,size,pearl)


def station():
    slab('Honed low limestone step',0,0,.065,2.94,2.21,.130,.34,stone)
    slab('Pale ash observation deck',0,.02,.159,2.73,1.99,.083,.28,wood)
    for y in (-.74,-.45,-.16,.13,.42,.71):
        box('Routed ash drainage seam',(0,y,.204),(2.62,.009,.010),ink,.003)
    for x in (-1.07,-.95,-.83,.83,.95,1.07):
        box('Chamfered bronze threshold grip',(x,-.884,.212),(.058,.113,.017),bronze,.012)
    slab('Floating graphite equipment seal',.474,.322,.229,1.32,1.00,.081,.223,ink)
    support = [(0,.238),(-.61,.245),(-.594,.403),(-.464,.686),(-.342,1.03),(-.33,1.392),(-.234,1.53),
               (.249,1.578),(.395,1.418),(.390,.955),(.496,.619),(.583,.296),(.455,.238)]
    kit.profile('Drawn porcelain observation leg',[(x+.474,z) for x,z in support],.348,.647,pearl,.052)
    slab('Dark rear service panel in the cast leg',.497,.653,.765,.588,.058,.671,.025,ink)
    slab('Celadon removable rear service cover',.492,.684,.765,.490,.045,.554,.021,jade)
    for x in (.325,.660):
        for z in (.581,.949):
            disc('Service fastener set in celadon',(x,.715,z),.020,.018,bronze,(pi/2,0,0))
    for z in (.666,.723,.780,.837):
        box('Recessed rear cooling slot',(.493,.714,z),(.218,.024,.022),ink,.010)
    for side in (-1,1):
        local = [(.18,.211),(.486,.211),(.472,.358),(.350,.616),(.244,1.006),(.202,1.252),
                 (.116,1.311),(.127,.971),(.137,.613)]
        k = .467
        kit.extrusion('Rounded ceramic foot cable guard',local,.105,jade,
                      lambda r,z,d:(k+side*r,.345+d,z),.021)

    # The low public console sits to the left of the instrument so its map remains readable.
    slab('Ash insert around the visitor pedestal',-.811,.296,.578,.26,.245,.753,.095,wood)
    slab('Porcelain knee under the information panel',-.790,.293,.810,.386,.422,.239,.138,pearl)
    box('Bronze shear pin at pedestal base',(-.815,.30,.28),(.361,.313,.137),bronze,.052)
    def console():
        outline = [(x-.781,z) for x,z in kit.rounded_outline(1.104,.498,.09,1.038)]
        kit.profile('Rounded glazed public flight map',outline,.105,.271,jade,.032)
        face = [(x-.781,z) for x,z in kit.rounded_outline(.925,.337,.059,1.085)]
        kit.profile('Smoked pinboard set into the map console',face,-.048,.045,ink,.016)
        panel_text('FLIGHT WATCH',-.782,-.085,1.183,.086)
        for x,z in ((-1.080,1.033),(-.852,1.069),(-.619,1.031),(-.443,1.085)):
            disc('Inset map point in diffuse sea glass',(x,-.079,z),.024,.016,tint,(pi/2,0,0))
        tube('Bronze flight diagram route',[(-1.080,-.084,1.033),(-.985,-.084,1.025),(-.852,-.084,1.069),
             (-.758,-.084,1.073),(-.619,-.084,1.031),(-.443,-.084,1.085)],.009,bronze)
        for x in (-1.03,-.804,-.558):
            disc('Raised enamel touch pad',(x,-.027,.878),.046,.033,apricot,(pi/2,0,0))
    display = model.component('Flight map console',(-.781,.24,1.0),console)
    display.rotation_euler.x = -.385

    # A fixed vertical stanchion and a separate keyed optical head use the same centerline.
    cx,cy = .469,.343
    disc('Rotary table fixed ceramic collar',(cx,cy,1.489),.348,.164,pearl)
    disc('Satin bronze azimuth bearing',(cx,cy,1.584),.306,.087,bronze)
    disc('Slender dark gasket below the optical head',(cx,cy,1.642),.308,.047,ink)
    for i in range(12):
        a = i*pi/6
        tick = box('Engraved azimuth tick in the fixed index ring',(cx+.313*cos(a),cy+.313*sin(a),1.628),
                   (.040,.012,.015),pearl,.006)
        tick.rotation_euler.z = a

    def optics():
        slab('Recessed levelling platter',cx,cy,1.693,.797,.735,.152,.284,jade)
        slab('Satin isolation band around the moving head',cx,cy,1.777,1.031,.742,.146,.19,ink)
        slab('Broad swept porcelain binocular casting',cx,cy-.017,1.974,1.147,.817,.447,.288,pearl)
        slab('Apricot sun visor with rolled edge',cx,cy-.083,2.191,1.18,.830,.160,.297,apricot)
        for dx, radius in ((-.252,.153),(.253,.142)):
            x = cx+dx
            disc('Black diffused lens shroud',(x,-.044,1.969),radius+.052,.151,ink,(pi/2,0,0))
            disc('Satin anodised lens collar',(x,-.132,1.969),radius+.022,.063,bronze,(pi/2,0,0))
            disc('Smoked sapphire optics',(x,-.172,1.969),radius,.029,glass,(pi/2,0,0))
            disc('Pale polarized lens reflection',(x-.039,-.189,2.003),radius*.28,.012,tint,(pi/2,0,0))
        box('Peaked center bridge within the twin lens hood',(cx,-.079,2.034),(.113,.118,.167),pearl,.038)
        slab('Celadon rear focus panel',cx,.697,1.993,.534,.139,.183,.063,jade)
        for dx in (-.122,0,.122):
            disc('Frosted optics status lens',(cx+dx,.784,1.985),.037,.022,tint,(pi/2,0,0))
        for dx in (-.323,.323):
            disc('Captive visor pivot',(cx+dx,cy+.100,2.269),.031,.019,bronze)
        slab('Crown optics relay inset',cx,cy+.198,2.263,.461,.271,.075,.072,jade)
        for dx in (-.123,0,.123):
            box('Casting vent on the crown inset',(cx+dx,cy+.202,2.303),(.052,.124,.013),ink,.007)

    rotor = model.component('FlightWatchAzimuth',(cx,cy,1.661),optics)
    model.keys(rotor,'rotation_euler',[(1,(0,0,0)),(37,(0,0,-.76)),(73,(0,0,0)),
                                      (109,(0,0,.76)),(145,(0,0,0))])
    rotor.animation_data.action.name = 'Azimuth sweep'


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite','EFE8D7',.34,.12)
    jade = rgb('Kiln-glazed sea-glass enamel','6E9D91',.29,.24)
    apricot = rgb('Gentle terracotta glaze','D79575',.35,.18)
    glass = rgb('Twilight optical glass','294B5D',.16,.42)
    tint = rgb('Diffused opaline optic','AFE2D7',.25,.08,.62)
    ink = rgb('Deep marine rubber','263C46',.64,.08)
    bronze = rgb('Milled champagne alloy','CDB093',.35,.62)
    wood = rgb('Ash service joinery','AC8B65',.62)
    stone = rgb('Limestone composite in warm gray','D2C7B2',.70)
    scene = bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps = 'LUMA Flight observation station',145,24
    assembly = model.assembly('flight-observation-station',station,(0,0,0))
    surface_materials.lay_out_uvs([assembly])
    model.studio()
    focus = Vector((0,.055,1.13))
    scene.camera.location = (3.93,-6.82,4.14)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 4.77
    scene.render.resolution_x,scene.render.resolution_y = 1500,1050
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'flight-observation.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        surface_materials.dress(bpy.data.materials)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
