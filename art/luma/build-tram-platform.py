"""Author the Celadon platform gate and four-face mechanical arrival sign."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_platform_modeling', SOURCE/'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, disc, tube, letters = base.box, base.slab, base.disc, base.tube, base.letters
form = json.loads((SOURCE/'../../src/shared/luma-tram-platform.json').read_text())


def gate():
    for side in (-1,1):
        y = side*1.185
        slab('Flush limestone support below the glazing pocket', 0,y,.040,.537,.927,.080,.115,stone)
        slab('Isolated apron under the brass leaf track', 0,y,.103,.397,.887,.065,.107,gasket)
        panel = [(.79,.125),(1.654,.125),(1.654,.804),(1.596,.911),(1.494,.954),(.84,.929),(.79,.82)]
        kit.extrusion('Porcelain pocket skin with a drawn end',panel,.119,porcelain,
                      lambda u,z,d:(.112+d,side*u,z),.039)
        rail = [
            (-.124,side*.794,.225),(-.128,side*.797,.864),(-.117,side*.883,.938),
            (-.117,side*1.490,.943),(-.116,side*1.580,.905),(-.113,side*1.623,.820),(-.113,side*1.625,.223)
        ]
        tube('Continuous champagne track-side guard',rail,.022,bronze)
        for x in (-.133,.156):
            box('Dark landing rail inside the sliding pocket',(x,y,.202),(.037,.795,.082),gasket,.015)
        box('Celadon folded service door',(.186,y,.560),(.046,.562,.291),celadon,.022)
        for n in range(7):
            box('Horizontal vent in the removable cassette',(.214,y-.155+n*.052,.532),(.011,.018,.107),gasket,.005)
        for dy in (-.25,.25):
            disc('Captive satin fastener in the service door',(.215,y+dy,.649),.021,.013,bronze,(0,pi/2,0))
        slab('Rounded end stanchion',0,side*1.609,.521,.383,.189,.842,.069,celadon)
        slab('Cast porcelain stanchion cap',0,side*1.61,.956,.397,.210,.107,.076,porcelain)
        box('Frosted amber platform-edge guide',(-.209,side*1.61,.964),(.040,.099,.026),amber,.009)
        for offset in (-.255,.255):
            disc('Countersunk bolt on the limestone shoe',(-.206,y+offset,.085),.019,.012,bronze)
        disc('Nylon keeper roller tucked into the gate pocket',(.065,side*.823,.139),.041,.026,gasket)

        def leaf(side=side):
            glass_outline=[(.041,.238),(.749,.238),(.754,.827),(.735,.874),(.674,.900),
                           (.106,.896),(.056,.859)]
            kit.extrusion('Rounded laminated celadon glass',glass_outline,.028,glass,
                          lambda u,z,d:(d,side*u,z),.009)
            outline=[(.050,.212),(.765,.215),(.765,.809),(.742,.873),(.674,.901),
                     (.108,.901),(.053,.865),(.045,.800),(.050,.212)]
            tube('Brushed surround on the moving gate',[(0,side*u,z) for u,z in outline],.024,bronze)
            tube('Rolled porcelain hand edge on the upper glass',[(0,side*u,z+.017) for u,z in outline[3:7]],.021,porcelain)
            box('Dark sliding foot within the bronze shoe',(0,side*.398,.207),(.081,.703,.071),gasket,.020)
            box('Soft meeting seal on the folding edge',(0,side*.041,.554),(.052,.019,.638),gasket,.008)
            for x in (-.025,.024):
                tube('Low set of ceramic visibility marks on the glass',[(x,side*u,z) for u,z in
                     ((.155,.502),(.318,.502),(.466,.502),(.582,.502))],.013,opal)
            for u in (.185,.598):
                box('Warm enclosure for the guide below the gate',(0,side*u,.174),(.103,.090,.053),celadon,.013)

        rest = Vector((0,side*.40,.226))
        joint = model.component('BoardingGateFront' if side<0 else 'BoardingGateRear',rest,leaf)
        opened = rest+Vector((0,side*form['gate']['slide'],0))
        model.keys(joint,'location',[(1,rest),(42,rest),(61,opened),(109,opened),(131,rest),(157,rest)])


def signal():
    slab('Layered limestone pad beneath the arrival sign',0,.025,.058,1.0,.617,.116,.164,stone)
    slab('Recessed ash plinth gasket',0,.024,.133,.872,.502,.040,.145,ash)
    for side in (-1,1):
        profile=[(.21,.143),(.40,.155),(.415,.357),(.358,.525),(.283,.834),(.310,1.209),
                 (.398,1.421),(.358,1.585),(.225,1.549),(.201,1.371),(.210,.946),(.166,.557)]
        kit.extrusion('Sculpted support sweeping up to the bearing', profile,.299,porcelain,
                      lambda u,z,d:(side*u,.041+d,z),.049)
        tube('Champagne band tracing the curve of the upright',[(side*u,-.136,z)
             for u,z in ((.345,.174),(.343,.405),(.285,.654),(.247,1.012),(.279,1.316))],.014,bronze)
    slab('Recessed celadon equipment spine',0,.163,.798,.489,.259,1.22,.135,celadon)
    box('Inset ash service panel on the rear', (0,.313,.952),(.310,.054,.512),ash,.023)
    for i in range(8):
        box('Rear equipment vent',(0,.346,.804+i*.047),(.188,.008,.011),gasket,.003)
    for x in (-.372,.372):
        disc('Round bronze bearing on either side of the sign',(x,.075,1.436),.246,.064,bronze,(0,pi/2,0))
        disc('Porcelain dust cover inside the bearing',(x*1.09,.075,1.436),.163,.032,celadon,(0,pi/2,0))
        disc('Polished bearing pin',(x*1.14,.075,1.436),.058,.027,bronze,(0,pi/2,0))
    for side in (-1,1):
        tube('Rolled corner fascia on the sign canopy',[(side*x,y,z) for x,y,z in
             ((.002,-.245,1.731),(.284,-.244,1.729),(.448,-.144,1.704),(.470,.052,1.654),(.371,.239,1.587))],.033,bronze)
    slab('Porcelain visor over the arrival sign',0,-.009,1.753,.986,.692,.116,.218,porcelain)
    slab('Celadon top insert beneath the warm opal light',0,-.011,1.817,.715,.465,.042,.126,celadon)
    trace = [(-.294,-.301,1.722),(-.206,-.343,1.717),(.206,-.343,1.717),(.294,-.301,1.722)]
    tube('Continuous illuminated rim at the front of the visor',trace,.017,opal)
    box('Engraved transit badge', (0,-.137,.595),(.392,.029,.110),celadon,.016)
    letters('CAMPUS LINE',0,-.157,.600,.041,porcelain)
    center=(0,.075,1.436)

    def drum():
        box('Machined four-sided ceramic indexing roller',center,(.729,.378,.378),gasket,.021)
        for index,(label,mat) in enumerate((('WAIT',slate),('ARRIVING',blue),('BOARD',jade),('CLOSING',amber_glaze))):
            def face(label=label,mat=mat):
                slab('Rounded enamel face of the rotating display',0,-.125,center[2],.681,.026,.337,.012,mat)
                letters(label,0,-.148,center[2]+.021,.090 if label=='WAIT' else .079,porcelain)
                tube('Fine contrasting edge under the display lettering',[(-.199,-.148,center[2]-.070),
                     (-.106,-.151,center[2]-.079),(.106,-.151,center[2]-.079),(.199,-.148,center[2]-.070)],.008,opal)
                for x in (-.290,.290):
                    disc('Fastener pressed into each end of the sign face',(x,-.147,center[2]),.017,.009,bronze,(pi/2,0,0))
            plate = model.component('Indexed ceramic face '+label,center,face)
            plate.rotation_euler.x = -index*pi/2

    index = model.component('BoardingSignalDrum',center,drum)
    model.keys(index,'rotation_euler',[(1,(0,0,0)),(18,(0,0,0)),(34,(pi/2,0,0)),(60,(pi/2,0,0)),
               (69,(pi,0,0)),(105,(pi,0,0)),(117,(1.5*pi,0,0)),(141,(2*pi,0,0)),(157,(2*pi,0,0))])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    stone = rgb('Honed pale limestone','CDC4AE',.74,.04)
    porcelain = rgb('Warm porcelain composite','F1E8D5',.32,.11)
    celadon = rgb('Kiln-glazed pale celadon','7FAEA0',.31,.22)
    bronze = rgb('Brushed champagne alloy','BB9B71',.32,.58)
    ash = rgb('Laminated golden ash','B08055',.63,.06)
    gasket = rgb('Graphite enclosure gasket','273B41',.55,.09)
    glass = rgb('Light laminated pane in teal','77B4AB',.18,.19)
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = .36
    glass.surface_render_method = 'DITHERED'
    opal = rgb('Satin opal wayfinding lens','FFE6BC',.28,.06,.71)
    amber = rgb('Honey amber peripheral guide','FDB568',.24,.08,.92)
    slate = rgb('Slate wait indicator','42676E',.43,.14)
    blue = rgb('Glacier arrival indicator','387B9B',.35,.18)
    jade = rgb('Deep jade boarding indicator','267967',.34,.19)
    amber_glaze = rgb('Warm terra-cotta closing indicator','AF603F',.33,.20)
    scene = bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Tram platforms',24,157
    gate_asset = model.assembly('tram-boarding-gate',gate,(0,0,0))
    signal_asset = model.assembly('tram-platform-signal',signal,(-1.06,-1.38,0))
    base.surface_materials.lay_out_uvs([gate_asset,signal_asset])
    model.studio()
    focus = Vector((-.32,0,.89))
    scene.camera.location=(-5.7,-3.55,3.14)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=4.7
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'tram-platform.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        signal_asset[1].rotation_euler.z = -pi/2
        base.surface_materials.dress(bpy.data.materials)
        scene.frame_set(49)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
