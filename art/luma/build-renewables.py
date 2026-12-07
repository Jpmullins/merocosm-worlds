"""Build the original LUMA wind rotor and single-axis solar canopy."""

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

spec = spec_from_file_location('luma_campus_mechanics',SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters


def blend_key(pivot, name, channel, frames):
    model.keys(pivot,channel,frames)
    action = pivot.animation_data.action
    action.name = name
    slot = pivot.animation_data.action_slot
    for curve in action.layers[0].strips[0].channelbag(slot).fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'
        curve.modifiers.new('CYCLES')


def turbine():
    slab('Quartz rotor courtyard island',0,0,.08,3.24,3.24,.16,.45,stone)
    slab('Dark inset generator mounting pad',0,0,.167,2.57,2.57,.058,.40,deep)
    for side in (-1,1):
        box('Replaceable island apron guard',(side*1.399,0,.166),(.104,2.29,.083),sage,.023)
        for y in (-.81,.81):
            disc('Sunken plinth anchor',(side*1.43,y,.211),.073,.030,metal)
    disc('Grounded generator flange',(0,0,.24),.620,.114,metal)
    disc('Chamfered lower generator foot',(0,0,.396),.506,.305,deep)
    slab('Porcelain bell generator housing',0,0,.73,1.06,1.01,.69,.49,ivory)
    disc('Anodized generator seam',(0,0,1.087),.483,.072,sage)
    disc('Sealed lower bearing cover',(0,0,1.160),.410,.109,metal)
    for i in range(9):
        angle = 2*pi*i/9
        disc('Recessed housing bolt',(.419*cos(angle),.419*sin(angle),1.129),.035,.026,deep)
    box('Recessed maintenance display',(0,-.493,.729),(.621,.086,.325),deep,.061)
    box('Operating state light guide',(0,-.545,.792),(.281,.020,.021),light,.006)
    letters('WIND  01',0,-.543,.694,.087,ivory)
    for i in range(8):
        box('Under-bell generator vent',((i-3.5)*.082,-.453,.452),(.041,.056,.027),deep,.006)
    box('Appliance disconnect key',(.431,-.255,.717),(.091,.084,.126),apricot,.025)
    disc('Weather-sealed static spindle',(0,0,3.005),.107,3.74,metal)
    disc('Upper spindle crown',(0,0,4.899),.206,.14,sage)
    disc('Rotor overspeed indicator lens',(0,0,5.006),.079,.078,light)

    def rotating():
        for z in (1.39,4.64):
            disc('Machined rotating spindle hub',(0,0,z),.245,.151,sage)
            disc('Overmoulded rotating hub shoulder',(0,0,z+.085),.209,.058,deep)
        for phase in (0,2*pi/3,4*pi/3):
            blade(phase)
            for z, twist in [(1.51,-.65),(4.53,.65)]:
                a = phase+twist
                strut = box('Taper-fitted blade spoke',(.657*cos(a),.657*sin(a),z),(1.11,.093,.088),metal,.029)
                strut.rotation_euler.z = a
                disc('Rotor attachment shoe',(1.23*cos(a),1.23*sin(a),z),.136,.093,sage)
    rotor = model.component('WindRotor',(0,0,1.39),rotating)
    blend_key(rotor,'Wind rotation','rotation_euler',[(1,(0,0,0)),(145,(0,0,2*pi))])
    return (rotor,)


def blade(phase):
    # The foil sweeps around the central shaft. A tapered section and cambers carry the highlight.
    chord, segments = 10, 30
    vertices = []
    for j in range(segments+1):
        u = j/segments
        a = phase+1.41*(u-.5)
        width = .20 + .30*sin(pi*u)**.88
        radius = 1.112+.161*sin(pi*u)
        for k in range(chord):
            t = 2*pi*k/chord
            lead = .5*width*cos(t)
            thickness = (radius + .059*sin(t)*(1+.25*cos(t)))
            vertices.append((thickness*cos(a)-lead*sin(a),thickness*sin(a)+lead*cos(a),
                             1.39+3.28*u))
    faces = [(j*chord+k, j*chord+(k+1)%chord, (j+1)*chord+(k+1)%chord,(j+1)*chord+k)
             for j in range(segments) for k in range(chord)]
    faces += [tuple(reversed(range(chord))),tuple(range(segments*chord,(segments+1)*chord))]
    foil = kit.mesh('Moulded helical ceramic airfoil',vertices,faces,ivory)
    foil.data.materials.append(apricot)
    foil.data.materials.append(sage)
    for j in range(segments):
        for k in range(chord):
            foil.data.polygons[j*chord+k].material_index = 1 if j < 4 or j >= 26 else 2 if k in (4,5) else 0


def solar_canopy():
    slab('Rounded limestone public canopy deck',0,0,.061,5.8,3.56,.122,.34,stone)
    for x in (-2.50,2.50):
        slab('Aluminium hinge bearing plinth',x,0,.20,.49,1.15,.17,.12,deep)
        full_post = [(-.35,.27),(.35,.27),(.25,1.38),(.174,2.58),(.04,2.80),(-.17,2.77),(-.20,1.35)]
        kit.extrusion('Swept sea-glass bearing pylon',full_post,.244,sage,
                      lambda y,z,d:(x+d,y,z),.041)
        box('Split porcelain hinge saddle',(x,0,2.716),(.348,.39,.321),ivory,.072)
        axis = (0,pi/2,0)
        disc('Flanged encoder casing',(x,0,2.798),.200,.183,deep,axis)
        disc('Satin fixed hinge bearing cap',(x+(.144 if x>0 else -.144),0,2.798),.132,.064,metal,axis)
        box('Ceramic pylon plinth marker',(x,-.444,.31),(.236,.075,.091),apricot,.023)
    for x in (-1.71,1.71):
        box('Bench cast end frame',(x,.84,.365),(.153,.52,.407),sage,.054)
    for y in (.64,.76,.88,1.0,1.12):
        box('Rounded ash seat slat',(0,y,.560),(3.58,.099,.075),timber,.029)
    for z in (.78,.925,1.07):
        box('Ash backrest slat',(0,1.14,z),(3.58,.084,.121),timber,.033)
    for x in (-1.66,1.66):
        box('Backrest post',(x,1.15,.820),(.073,.069,.574),metal,.026)
    box('Enamel charging pedestal',(-2.06,-.76,.716),(.36,.44,1.174),ivory,.102)
    box('Status strip reset panel',(-2.06,-.999,.915),(.244,.032,.416),deep,.043)
    for i in range(4):
        box('Solar status lens',(-2.06,-1.021,.825+i*.072),(.159,.021,.028),light,.010)
    letters('SOLAR',-2.06,-1.023,1.054,.057,ivory)
    for y in (-1.385,1.385):
        for x in (-2.17,2.17):
            box('Brass deck joinery mark',(x,y,.124),(.766,.031,.017),metal,.005)

    def moving():
        slab('Hinged perimeter extrusion',0,0,2.818,5.11,2.86,.151,.15,ivory)
        slab('Blue-green photovoltaic glazing seat',0,0,2.898,4.96,2.70,.055,.096,deep)
        box('Stainless torsion beam along hinge',(0,0,2.743),(5.30,.212,.099),metal,.036)
        for x in (-1.96,-.98,0,.98,1.96):
            box('Splayed underside rib',(x,0,2.727),(.061,2.62,.102),sage,.022)
            for y in (-.653,.653):
                slab('Ceramic framed PV laminate',x,y,2.936,.951,1.265,.038,.046,solar)
                for i in (-2,-1,0,1,2):
                    box('Thin photovoltaic bus line',(x+i*.164,y,2.956),(.007,1.145,.003),trace,.001)
                for j in (-2,-1,0,1,2):
                    box('Scribed cell interconnect',(x,y+j*.191,2.956),(.869,.005,.003),trace,.001)
        for y in (-1.32,1.32):
            box('Apricot rain channel edge',(0,y,2.772),(4.91,.043,.023),apricot,.008)
            for x in (-1.83,0,1.83):
                box('Sheltered walkway LED',(x,y,2.728),(1.42,.030,.026),light,.006)
    deck = model.component('SolarHinge',(0,0,2.798),moving)
    blend_key(deck,'Solar tracking','rotation_euler',[(1,(0,0,0)),(73,(.63,0,0)),(217,(-.63,0,0)),(289,(0,0,0))])
    return (deck,)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Warm porcelain composite','F2EDDE',.39,.09)
    stone = rgb('Light mineral pre-cast material','ABAFA0',.72,.04)
    timber = rgb('Natural bronze timber deck','BC9C78',.55,.03)
    sage = rgb('Sea-glass jade satin enamel','81BAAA',.38,.14)
    deep = rgb('Weatherproof deep spruce enclosure','305355',.51,.12)
    apricot = rgb('Soft apricot safety end-cap','DFA37E',.42,.09)
    metal = rgb('Satin bronze steel alloy','C4BCA6',.33,.60)
    light = rgb('Opal green indicator','CDF8DC',.36,.14,1.12)
    solar = rgb('Layered deep blue-black PV glass','315B69',.26,.62)
    trace = rgb('Thin PV conductive inlay','637D84',.43,.32)
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.frame_end = 289
    assemblies = [
        model.assembly('wind-rotor',turbine,(-4.9,0,0)),
        model.assembly('solar-canopy',solar_canopy,(1.6,0,0)),
    ]
    surface_materials.lay_out_uvs(assemblies)
    dress = surface_materials.dress(bpy.data.materials,packed=True)
    scene.name = 'LUMA renewables'
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location = (-.90,0,1.65)
        view.region_3d.view_distance = 16.5
        view.region_3d.view_rotation = Vector((-5,9,-5)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'renewables.blend'))
    surface_materials.disconnect(dress)
    for collection,root,moving in assemblies:
        bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
        model.publish(collection,root,moving,animations=True,animation_mode='ACTIONS')
