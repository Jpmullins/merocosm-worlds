"""Author a sheltered Skylark service lane, power-pack locker and module caddy."""

from importlib.util import module_from_spec, spec_from_file_location
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_turnaround_modeling', SOURCE/'build-lantern-court.py')
source = module_from_spec(spec)
spec.loader.exec_module(source)
model, kit = source.model, source.kit
box, disc, slab, tube, letters = source.box, source.disc, source.slab, source.tube, source.letters


def shelter():
    slab('Beveled cast mineral foundation',0,0,.015,5.76,3.16,.030,.231,stone)
    slab('Inset resilient service deck',0,.116,.030,5.43,2.84,.017,.145,rubber)
    slab('Low brushed approach sill',0,-1.374,.024,4.91,.248,.032,.111,bronze)
    for x in (-2.32,2.32):
        for i in range(8):
            box('Enamel safety marker flush with the service deck',(x,-1.07+i*.294,.042),(.093,.146,.011),mint,.005)

        box('Foundry foot under the structural ribs',(x,.760,.166),(.589,.945,.260),bronze,.079)
        ribs = [(.309,.181),(.962,.181),(1.025,1.184),(1.121,2.350),(.912,2.687),(.531,2.933),
                (.049,3.051),(-.923,3.083),(-1.413,2.987),(-1.385,2.790),(-.939,2.874),
                (-.010,2.819),(.422,2.634),(.682,2.337),(.739,1.284),(.506,.597)]
        kit.extrusion('Cantilevered porcelain side rib',ribs,.304,pearl,lambda y,z,d:(x+d,y,z),.067)
        tube('Brushed metal gasket tracing the rib',[(x-.163,.551,.276),(x-.163,.642,1.238),
             (x-.163,.513,2.273),(x-.163,.237,2.671),(x-.163,-.221,2.886),(x-.163,-.932,2.952)],.025,bronze)
        for y in (.429,1.052):
            disc('Cap screw through the foot plate',(x,y,.303),.039,.020,rubber)

    # The transverse canopy is made from a single bent section, with a rolled gutter at the rear.
    roof = [(-1.523,2.875),(-1.343,2.843),(-.844,2.942),(-.129,2.911),(.435,2.806),
            (.991,2.522),(1.331,2.309),(1.513,2.313),(1.450,2.474),(1.039,2.740),
            (.474,3.002),(-.115,3.109),(-.853,3.137),(-1.356,3.019),(-1.560,2.986)]
    kit.extrusion('One-piece molded rain canopy',roof,5.40,pearl,lambda y,z,d:(d,y,z),.045)
    tube('Continuous celadon front lip',[(-2.65,-1.500,2.946),(0,-1.536,2.949),(2.65,-1.500,2.946)],.048,enamel)
    tube('Rear rainwater return rail',[(-2.62,1.395,2.358),(0,1.418,2.343),(2.62,1.395,2.358)],.049,enamel)
    for x in (-1.75,-.875,0,.875,1.75):
        tube('Pressed rooftop drainage seam',[(x,-1.294,3.034),(x,-.847,3.145),(x,-.123,3.117),
             (x,.471,3.012),(x,1.032,2.744)],.017,bronze)
    for z in (.683,.803,.923,1.043,1.163,1.283,1.403,1.523,1.643,1.763,1.883,2.003):
        slat = box('Ash rain screen louver',(0,1.06,z),(4.26,.122,.079),wood,.018)
        slat.rotation_euler.x = -.29
    for x in (-1.52,0,1.52):
        box('Satin upright supporting the back screen',(x,1.15,1.20),(.069,.098,2.33),bronze,.014)
    for x in (-1.61,1.61):
        slab('Recessed lamp channel under the rain canopy',x,-.55,2.907,.956,.136,.066,.041,bronze)
        slab('Opal canopy strip diffuser',x,-.55,2.873,.893,.099,.029,.038,opal)
    source.practical('Warm service deck light',(0,-.35,2.70),11,5.9)


def cassette(x,y,z,tint):
    slab('Removable rounded power cassette',x,y,z,.553,.501,.147,.085,tint)
    slab('Overmolded grip band on the power cassette',x,y-.143,z+.013,.561,.110,.122,.054,rubber)
    tube('U-shaped lifting handle on the cassette',[(x-.132,y-.070,z+.073),
         (x-.112,y-.070,z+.133),(x+.112,y-.070,z+.133),(x+.132,y-.070,z+.073)],.022,bronze)
    for offset in (-.079,-.027,.025,.077):
        box('Cassette capacity witness strip',(x+offset,y-.202,z+.084),(.032,.021,.011),mint,.004)


def locker():
    slab('Sealed base for the exchange locker',0,0,.091,1.989,.940,.181,.171,stone)
    slab('Dark toe recess around the power bay',0,.030,.231,1.783,.734,.157,.118,rubber)
    kit.profile('Single porcelain cabinet shell',kit.rounded_outline(1.894,.41,.13,1.837),-.037,.714,pearl,.057)
    slab('Sealed rear enclosure',0,.231,1.020,1.777,.407,1.615,.131,enamel)
    slab('Service access plate with rounded lip',0,-.104,.486,1.750,.511,.499,.112,pearl)
    for x in (-.846,.846):
        box('Dark structural guide inside the equipment case',(x,-.124,1.106),(.157,.568,1.542),pearl,.043)
    for z in (.833,1.128,1.442):
        box('Roller shelf edge with bump protection',(0,-.072,z),(1.535,.625,.073),rubber,.024)
    for x in (-.395,.395):
        cassette(x,-.120,.948,tint=jade)
        cassette(x,-.120,1.575,tint=pearl)
    for x in (-.571,-.473,.469,.568):
        box('Debossed seam on the lower locker vent',(x,-.373,.490),(.032,.017,.226),bronze,.008)

    # The entire carriage, guide fingers and removable pack translate together.
    def tray():
        slab('Telescoping service tray on bronze runners',0,-.194,1.202,1.476,.527,.072,.078,bronze)
        for x in (-.645,.645):
            slab('Flanged telescoping guide',x,-.106,1.197,.109,.635,.092,.047,rubber)
        cassette(-.395,-.209,1.310,tint=apricot)
        cassette(.395,-.209,1.310,tint=jade)
        slab('Apricot drawer-front edge shield',0,-.473,1.211,1.40,.058,.118,.041,apricot)

    drawer = model.component('PowerPackExchangeTray',(0,0,1.204),tray)
    model.keys(drawer,'location',[(1,(0,0,1.204)),(22,(0,0,1.204)),(55,(0,-.43,1.204)),
              (115,(0,-.43,1.204)),(148,(0,0,1.204)),(169,(0,0,1.204))])
    drawer.animation_data.action.name = 'Pack exchange'

    panel = kit.rounded_outline(1.629,.268,.055,1.836)
    kit.profile('Recessed optical panel for the lane status',panel,-.395,.057,rubber,.025)
    for x, label, marker, lamp in ((-.50,'READY','Ready',mint),(0,'FLIGHT','Flight',blue),(.50,'CHARGE','Charge',amber)):
        letters(label,x,-.428,1.869,.057,opal)
        box('Clear lens frame around the '+label+' indicator',(x,-.428,1.780),(.274,.040,.055),bronze,.020)
        def lens():
            box('Status lens '+label,(x,-.453,1.780),(.240,.021,.033),lamp,.013)
        model.component('Turnaround'+marker+'Signal',(x,-.453,1.780),lens)


def caddy():
    slab('Bumper around the low mobile caddy base',0,0,.218,1.247,.796,.148,.165,rubber)
    slab('Soft-edged powder-coated caddy bed',0,0,.291,1.205,.760,.080,.154,enamel)
    for x in (-.424,.424):
        for y in (-.284,.284):
            disc('Swivel bearing for the wheel fork',(x,y,.174),.064,.096,bronze)
            box('Pressed steel caster fork',(x,y+.02,.119),(.122,.089,.131),bronze,.018)
            disc('Black elastomer caster wheel',(x,y,.089),.089,.075,rubber,(0,pi/2,0))
        tube('Bent champagne bronze caddy frame',[(x,-.233,.265),(x,-.233,.678),(x,-.171,.839),
             (x,.238,.839),(x,.328,.696),(x,.328,.265)],.027,bronze)
    tube('Overmolded push handle',[(-.424,.311,.73),(-.424,.40,.89),(-.320,.424,.92),
         (.320,.424,.92),(.424,.40,.89),(.424,.311,.73)],.032,rubber)
    for z in (.463,.708):
        slab('Removable rounded tool case',0,-.039,z,1.071,.601,.223,.106,apricot if z < .5 else pearl)
        slab('Protective seam around the case opening',0,-.039,z+.027,1.078,.607,.036,.113,rubber)
        for x in (-.323,.323):
            slab('Over-center catch on the tool case',x,-.353,z+.013,.096,.051,.108,.021,bronze)
    kit.profile('Caddy enamel label plate',kit.rounded_outline(.376,.102,.035,.716),-.349,.037,jade,.013)
    letters('FIELD  KIT',0,-.372,.715,.054,opal)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite','EFE9DA',.34,.08)
    enamel = rgb('LUMA colorway enamel','EDEAE2',.33,.20)
    stone = rgb('Limestone composite in warm gray','C4B8A6',.74,.06)
    wood = rgb('Ash service joinery','AD855D',.63)
    bronze = rgb('Milled champagne bronze','C4A580',.39,.61)
    rubber = rgb('Matte graphite service rubber','34444B',.58,.08)
    jade = rgb('Glazed celadon enamel','7FAE9D',.34,.13)
    apricot = rgb('Warm apricot powder coat','D98D62',.43,.09)
    opal = rgb('Warm opal glass diffuser','FFF0D0',.32,.04,.78)
    mint = rgb('Mint operating lens','ACF2CF',.31,.08,.68)
    blue = rgb('Blue sequence lens','87C7ED',.30,.08,.68)
    amber = rgb('Amber charge lens','FFC884',.31,.08,.68)
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA Skylark Turnaround',24,169
    assemblies = [model.assembly('turnaround-shelter',shelter,(0,0,0)),
                  model.assembly('power-pack-locker',locker,(-1.04,.23,.038)),
                  model.assembly('turnaround-caddy',caddy,(1.29,-.391,.038))]
    source.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((0,0,1.493))
    scene.camera.location = (5.81,-10.36,4.40)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 7.16
    scene.render.resolution_x,scene.render.resolution_y = 1520,1120
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'skylark-turnaround.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        source.surface_materials.dress(bpy.data.materials)
        enamel.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.291,.506,.449,1)
        scene.frame_set(69)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
