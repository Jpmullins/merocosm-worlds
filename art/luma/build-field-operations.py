"""Build the covered field operations pavilion and its campus overview."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_tram_modeling', SOURCE / 'build-campus-tram.py')
tram = module_from_spec(spec)
spec.loader.exec_module(tram)
kit = tram.kit
box, slab, disc, letters = tram.box, tram.slab, tram.disc, tram.letters


def roof(x):
    return 3.08 + .58 * ((x + .25) / 4.55)**2 + .08 * x / 4.30


def formed_panel(name, start, end, front, back, height, mat, sections, offset=0):
    xs = [start + (end-start) * i / sections for i in range(sections+1)]
    shell = [(x,roof(x)+offset) for x in xs] + [(x,roof(x)+offset-height) for x in reversed(xs)]
    kit.profile(name, shell, (front+back)/2, back-front, mat, min(.036,height*.3))


def pavilion(detail):
    slab('Tumbled slate foundation',0,0,.081,9,6.50,.162,.52,deep)
    slab('Seamless mineral terrace',0,0,.205,8.87,6.38,.137,.49,stone)
    slab('Honey laminate operations floor',-.03,.39,.295,8.18,4.67,.055,.255,timber)
    for x in (-3.89,3.85):
        for y in (-1.95,1.96):
            top = roof(x) - .19
            box('Sea-glass structural pilaster',(x,y,(.32+top)/2),(.22,.26,top-.32),sage,.05)
            box('Bolted threshold shoe',(x,y,.356),(.34,.38,.091),deep,.026)
            box('Ceramic capital to curved beam',(x,y,top-.02),(.31,.34,.14),cream,.048)
    for y in (-1.96,1.96):
        formed_panel('Deep rolled roof beam',-4.11,4.11,y-.109,y+.109,.135,sage,14 if detail else 6,-.105)
    formed_panel('Continuous ivory butterfly roof',-4.34,4.34,-2.89,2.63,.123,cream,26 if detail else 8)
    for y in (-2.81,2.54):
        formed_panel('Glazed terracotta roof edge',-4.31,4.31,y-.075,y+.075,.072,apricot,26 if detail else 8,.024)
    for x in (-4.18,4.18):
        box('Rounded ceramic rainwater channel',(x,-.02,roof(x)-.11),(.148,5.38,.106),sage,.038)

    # Open southeast porch looks into the staffed desk. Opaque panels guard its equipment recesses.
    slab('Recessed field data wall',-1.89,1.83,1.45,4.02,.22,2.06,.085,cream)
    slab('Return wall below panoramic pane',-3.78,.32,.86,.16,2.93,1.07,.058,sage)
    box('Rear-glazed archive band',(-1.72,1.689,2.38),(3.35,.051,.54),glass,.035)
    box('Raised desk skirt',(-2.29,.84,.69),(2.61,.76,.66),sage,.096)
    slab('Chamfered observation counter',-2.20,.75,1.048,3.0,1.06,.137,.22,timber)
    slab('Dark instrument writing surface',-2.28,.75,1.122,2.465,.76,.024,.11,deep)
    box('Instrument screen pedestal',(-2.24,.85,1.30),(.31,.24,.34),cream,.057)
    monitor = box('Panoramic survey display',(-2.24,.808,1.55),(1.32,.11,.54),deep,.071)
    monitor.rotation_euler.x = .12
    panel = box('Blue display pane',(-2.24,.744,1.553),(1.183,.033,.415),glass,.041)
    panel.rotation_euler.x = .12
    box('Bright survey trace',(-2.25,.72,1.58),(.86,.026,.063),lamp,.014)
    box('Field communications receiver',(-1.25,.91,1.227),(.45,.41,.181),cream,.037)
    disc('Receiver jog wheel',(-1.12,.824,1.327),.059,.029,apricot)

    for x in (1.42,2.93):
        slab('Outdoor operations seat',x,-1.04,.827,1.11,.67,.135,.17,timber)
        box('Seat back in sea-glass enamel',(x,-.78,1.13),(1.04,.146,.43),sage,.058)
        for dx in (-.37,.37):
            box('Bushed bench anchorage',(x+dx,-1.02,.516),(.103,.387,.410),deep,.027)
    slab('Porch utility counter',2.05,1.36,1.146,2.89,.64,.145,.13,cream)
    for x in (1.14,2.97):
        box('Flush utility storage',(x,1.39,.706),(.791,.493,.767),sage,.085)
        box('Apricot utility latch',(x+.21,1.128,.741),(.102,.037,.22),apricot,.024)
    box('Plan-view wayfinding panel',(.33,-1.975,1.361),(.57,.185,.83),cream,.069)
    slab('Inset wayfinding foot',.33,-1.975,.355,.48,.37,.072,.068,deep)
    box('Inset wayfinding post',(.33,-1.975,.727),(.16,.163,.74),sage,.042)
    box('Dark map glass',(.33,-2.078,1.418),(.457,.044,.578),deep,.028)
    box('Seek-and-return map route',(.33,-2.104,1.477),(.316,.016,.072),lamp,.015)
    if not detail:
        return
    for x in (-3.44,-2.86,-2.28,-1.70,-1.12,-.54):
        box('Aperture acoustic fin',(x,1.692,2.38),(.041,.147,.59),cream,.013)
    for x in (-3.31,-2.21,-1.11,-.01,1.09,2.19,3.29):
        for y in (-1.09,.29,1.77):
            box('Roof transverse seam, anodized',(x,y,roof(x)+.007),(.053,1.344,.026),sage,.009)
    for x in (-2.91,2.53):
        for y in (-1.53,.05,1.50):
            box('Recessed under-canopy light',(x,y,roof(x)-.132),(.116,.71,.040),lamp,.013)
    for x in (-3.55,-3.28,3.29,3.57):
        box('Front deck alignment strip',(x,-2.92,.278),(.123,.281,.013),apricot,.004)
    for x in (-3.18,3.18):
        for y in (-2.54,2.64):
            disc('Recessed terrace fastener',(x,y,.276),.037,.012,metal)
    for x in (-.17,-.10,.02):
        box('Charge route signal pip',(x+.23,-2.109,1.305),(.026,.014,.027),apricot,.007)
    for x in (1.42,2.93):
        for j in range(4):
            box('Routed seat tread seam',(x,-1.231+j*.116,.895),(.92,.017,.010),deep,.004)
    for y in (-1.03,-.63,-.23,.17):
        box('Finned skirt service intake',(-3.875,y,.761),(.047,.134,.557),deep,.015)
    for x in (-2.48,-.92):
        box('Wayfinding suspension plate',(x,-2.827,2.938),(.093,.098,.33),deep,.015)
    box('Wayfinding plaque',(-1.70,-2.858,2.786),(2.47,.167,.252),apricot,.055)
    letters('FIELD OPERATIONS',-1.70,-2.954,2.779,.132,deep)
    letters('CHECK IN',.33,-2.107,1.642,.061,cream)
    slab('Rain-garden window box',-2.67,-2.342,.463,1.49,.43,.34,.105,sage)
    slab('Sealed topsoil tray',-2.67,-2.342,.642,1.44,.386,.054,.092,soil)
    for i in range(5):
        x = -3.205 + i*.264
        for leaf in range(6):
            a = leaf*2*pi/6 + .24*i
            length = .135 + .039 * ((i + leaf) % 4)
            dx, dy = cos(a), sin(a)
            blade = kit.mesh('Folded native sedge leaf',[(x,-2.342,.655),
                (x+.088*dx-.034*dy,-2.342+.088*dy+.034*dx,.825),
                (x+length*dx,-2.342+length*dy,.85+length*.32),
                (x+.088*dx+.034*dy,-2.342+.088*dy-.034*dx,.835),
                (x+.10*dx,-2.342+.10*dy,.856)],
                [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],foliage[i%2])
            blade.modifiers.new('Two-sided leaf surface','SOLIDIFY').thickness = .005


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    cream = rgb('Warm enamel ceramic','F1EEE1',.34,.09)
    stone = rgb('Speckled mineral terrace','CED1BD',.79,.03)
    deep = rgb('Marine hardware and seals','365153',.51,.17)
    timber = rgb('Warm honey laminated timber','D8BA92',.48,.03)
    sage = rgb('Glazed eucalyptus enamel','85B4A6',.32,.14)
    apricot = rgb('Terracotta signage enamel','E9AD89',.40,.10)
    glass = rgb('Teal display and architectural glass','3E7383',.26,.40)
    lamp = rgb('Soft cool white optical lens','C4F0E0',.29,.12,1.1)
    metal = rgb('Brushed champagne fixing','B9ADA0',.43,.51)
    soil = rgb('Mineral topsoil','707861',.87,.02)
    foliage = [rgb('Sedge leaf green','718D59',.75),rgb('Sedge young growth','95AF70',.64)]
    exterior, root, _ = tram.assembly('field-operations',lambda: pavilion(True),(0,0,0))
    overview, overview_root, _ = tram.assembly('field-operations-overview',lambda: pavilion(False),(0,0,0))
    for part in overview.objects:
        for modifier in part.modifiers:
            if modifier.type == 'BEVEL':
                modifier.segments = 1
    overview.hide_viewport = True
    overview.hide_render = True
    tram.studio()
    scene = bpy.context.scene
    scene.name = 'LUMA Field Operations pavilion'
    view_center = Vector((0,-.12,1.38))
    scene.camera.location = (9.2,-15.3,7.2)
    scene.camera.rotation_euler = (view_center-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 13.08
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[exterior.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type == 'VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location, view.region_3d.view_distance = view_center, 13.5
        view.region_3d.view_rotation = (view_center-scene.camera.location).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'field-operations.blend'))
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
    tram.publish(exterior,root)
    overview.hide_viewport = False
    tram.publish(overview,overview_root)
