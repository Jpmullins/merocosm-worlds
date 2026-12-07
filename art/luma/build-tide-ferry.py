"""Build a double-ended garden catamaran and its two accessible ferry landings."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bmesh
import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_ferry_modeling', SOURCE / 'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
kit, model = base.kit, base.model
slab, tube, letters = base.slab, base.tube, base.letters
design = loads((SOURCE.parents[1] / 'src/shared/luma-tide-ferry.json').read_text())
port, berth, deck, bottom, water_y = (design[key] for key in ('portZ','berthZ','deckY','basinBottom','waterY'))
half_width, half_depth = (design[key] / 2 for key in ('waterWidth','waterDepth'))
last_frame = 385


def box(name, location, size, material, edge=.014, segments=2):
    obj = base.box(name, location, size, material, edge)
    if edge:
        obj.modifiers['Soft edge'].segments = segments
    return obj


def disc(name, position, radius, depth, material, turn=(0,0,0), sides=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides,radius=radius,depth=depth,location=position,rotation=turn)
    obj = kit.add(name,bpy.context.object,material,min(depth*.22,.011))
    obj.modifiers['Soft edge'].segments = 1
    return obj


def loft(name, rows, surfaces, shade):
    columns = len(rows[0])
    faces = [tuple(reversed(range(columns)))]
    for j in range(len(rows)-1):
        for i in range(columns):
            a = j*columns+i
            b = j*columns+(i+1)%columns
            faces.append((a,b,b+columns,a+columns))
    faces.append(tuple(range((len(rows)-1)*columns,len(rows)*columns)))
    mesh = kit.mesh(name,[point for row in rows for point in row],faces,surfaces[0])
    for material in surfaces[1:]:
        mesh.data.materials.append(material)
    for polygon in mesh.data.polygons[1:-1]:
        polygon.material_index = shade[(polygon.index-1)%columns]
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh.data)
    bm.free()
    return mesh


def hull(side):
    x = side*.788
    stations = [(-2.263,.039,.093),(-2.221,.177,.078),(-2.090,.283,.052),(-1.875,.371,.023),
                (-1.52,.412,.007),(-.84,.453,0),(0,.446,0),(.84,.453,0),(1.52,.412,.007),
                (1.875,.371,.023),(2.090,.283,.052),(2.221,.177,.078),(2.263,.039,.093)]
    ribs = [(-.93,-.17),(-.99,-.26),(-.93,-.36),(-.85,-.51),(-.67,-.66),(-.43,-.72),
            (0,-.75),(.43,-.72),(.67,-.66),(.85,-.51),(.93,-.36),(.99,-.26),(.93,-.17)]
    rows=[[(x+u*width,y,z+lift+(y/2.263)**6*(-z)*.57) for u,z in ribs] for y,width,lift in stations]
    loft('Molded double ended catamaran hull shell',rows,[cream,celadon,dark,marine],[0,0,1,1,3,3,3,3,1,1,0,0,0])
    for s in (-1,1):
        tube('Continuous charcoal fender following the waterline',
             [(x+s*width*.994,y,-.238+lift*2) for y,width,lift in stations],.040,dark)
        tube('Champagne anodized seam above the hull chine',
             [(x+s*width*.951,y,-.179+lift) for y,width,lift in stations],.013,bronze)
        for y in (-1.58,1.58):
            disc('Shrouded electric drive inspection cap',(x+s*.398,y,-.337),.086,.029,marine,(0,pi/2,0))
    for end in (-1,1):
        disc('Warm navigation lamp at each outboard stem',(x,end*2.143,-.042),.055,.043,mint)
    slab('Recessed fender seat above the catamaran pod',x,0,-.088,.765,3.907,.165,.252,celadon)


def cabin():
    slab('Porcelain deck tray with rounded end caps',0,0,.022,2.56,4.35,.225,.362,cream)
    slab('Dark elastomer break at the edge of the deck',0,0,.153,2.50,4.30,.079,.304,dark)
    slab('Oiled ash passenger deck',0,0,deck-.029,2.427,4.30,.058,.293,wood)
    for i in range(17):
        x=(i-8)*.135
        box('Shadow between ash deck planks',(x,0,deck+.001),(.008,3.727 if abs(x)>1 else 4.136,.005),dark,.001)
    for side in (-1,1):
        x=side*1.01
        box('Low storage plinth under the seats',(x,0,.369),(.365,2.37,.262),celadon,.071)
        for y in (-.73,0,.73):
            slab('Oyster fabric seat with shaped foam edges',side*.925,y,.535,.478,.674,.127,.122,oyster)
            box('Celadon ribs on the outer back of the seat',(side*1.147,y,.694),(.106,.628,.463),cream,.054)
            box('Slate blue fabric backrest',(side*1.092,y,.714),(.097,.572,.332),blue,.041)
        for y in (-1.697,1.697):
            edge = 1 if y>0 else -1
            tube('Curved aluminum canopy support with porcelain cladding',[(side*1.117,y,.233),(side*1.140,y,.702),
                (side*1.109,y-edge*.028,1.244),(side*1.009,y-edge*.138,2.054),(side*.901,y-edge*.208,2.288)],.059,cream)
            disc('Captive foundation fitting for the roof post',(side*1.115,y,.263),.097,.054,bronze)
        for y in (-1.17,1.17):
            box('Laminated safety glazing above the rub rail',(side*1.194,y,1.128),(.019,.861,.454),glass,.007)
        tube('Continuous brushed passenger side handrail',[(side*1.110,-2.105,1.26),(side*1.216,-1.776,1.38),
             (side*1.216,0,1.38),(side*1.216,1.776,1.38),(side*1.110,2.105,1.26)],.032,bronze)
        tube('Molded water shield along the base of the glazing',[(side*1.19,-1.705,.899),(side*1.202,0,.907),
             (side*1.19,1.705,.899)],.030,marine)
        for y in (-2.006,2.006):
            x=side*.97
            tube('Low boarding rail loops above the ash decking',[(x,y,.265),(x,y,.874),(side*.862,y,1.087),
                 (side*.743,y,1.052)],.026,bronze)
            disc('Glowing threshold guide along the deck edge',(side*.789,y,deck+.021),.046,.022,opal)
        box('Inlaid acrylic side route insignia',(side*1.256,0,.099),(.025,.742,.091),celadon,.010)
    roof_slices = [(-1.955,.82,2.26),(-1.828,1.021,2.29),(-1.565,1.159,2.316),
                   (-1.1,1.222,2.356),(0,1.258,2.395),(1.1,1.222,2.356),
                   (1.565,1.159,2.316),(1.828,1.021,2.29),(1.955,.82,2.26)]
    roof_profile = [(-1,-.034),(-.925,.034),(-.740,.103),(-.45,.148),(0,.16),(.45,.148),(.740,.103),
                    (.925,.034),(1,-.034),(.83,-.068),(0,-.049),(-.83,-.068)]
    loft('Swept ceramic canopy with a varnished light underside',
         [[(u*width,y,z+rise) for u,rise in roof_profile] for y,width,z in roof_slices],
         [cream,celadon,lightwood],[1,0,0,0,0,0,0,1,2,2,2,2])
    for side in (-1,1):
        tube('Thin bronze drip rail at the canopy crown',[(side*width*.974,y,z+.008) for y,width,z in roof_slices],.018,bronze)
        for n in range(6):
            y=(n-2.5)*.485
            h=2.588-.041*abs(y)
            block=box('Glazed blue solar shingle',(side*.455,y,h),(.769,.441,.034),solar,.016)
            block.rotation_euler.y=side*.094
            for dx in (-.256,0,.256):
                trace=box('Fine copper trace printed into the blue solar cell',(side*.455+dx,y,h+.017-side*.094*dx),
                    (.008,.351,.006),bronze,.001,1)
                trace.rotation_euler.y=side*.094
        box('Opal ceiling reading strip',(side*.50,0,2.318),(.050,2.44,.034),opal,.013)
    for y in (-.87,.87):
        tube('Radiused timber brace spanning the roof',[(x,y,2.274+.085*(1-(x/1.07)**2)) for x in (-1.05,-.69,0,.69,1.05)],.031,wood)
    for y in (-1.94,1.94):
        box('Ceramic lightbox fascia',(0,y,2.252),(1.212,.080,.132),marine,.021)
        if y < 0:
            letters('LUMA  /  TIDE FERRY',0,y-.045,2.253,.091,cream)
        else:
            letters('LUMA  /  TIDE FERRY',0,y+.045,2.253,.091,cream).rotation_euler.z=pi


def extendable_ramp(bank):
    y = -bank*1.919
    slab('Ash and porcelain retractable boarding plate',0,y,deck-.030,1.414,.630,.058,.110,wood)
    for x in (-.653,.653):
        box('Marine bronze side-edge strip',(x,y,deck+.010),(.060,.482,.022),bronze,.008)
    for i in range(2):
        box('Protective non-slip traction insert',(0,y+(i-.5)*.143,deck+.006),(1.229,.026,.010),dark,.003)


def wake(bank):
    direction=-bank
    for strand in range(7):
        d=.096*strand
        center=(2.18+.272*strand)*direction
        half=.59+.14*strand
        points=[]
        for j in range(19):
            x=(j-9)*half/9
            y=center+direction*(.292*(x/half)**2+.020*sin(1.8*j+strand))
            points.extend([(x,y-.021,water_y+.025+d*.001),(x,y+.021,water_y+.025+d*.001)])
        indices=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(18)]
        kit.mesh('Thin arcs of mint water displaced by the stern',points,indices,foam)


def board_gate(bank):
    shade=cream if bank>0 else celadon
    y=-bank*8.229
    for side in (-1,1):
        x=.444*side
        for offset in (-.354,.354):
            box('Rounded stile on the glazed boarding gate',(x+offset,y,.761),(.077,.105,1.047),shade,.020)
        for h in (.271,1.238):
            box('Glazed gate rail',(x,y,h),(.785,.105,.099),marine,.020)
        box('Transparent laminated boarding gate pane',(x,y,.759),(.664,.022,.855),glass,.012)
        box('Ceramic kick plate at the lower gate edge',(x,y-.038*bank,.425),(.684,.039,.170),celadon,.024)
        disc('Captive release on the gate lock',(side*.129,y-.067*bank,1.155),.031,.032,bronze,(pi/2,0,0))


def dock(bank):
    y=-bank*(8.26+port)/2
    length=port-8.26
    width=3.34
    slab('Fine terrazzo boarding slab',0,y,.115,width,length,.182,.10,cream)
    box('Ash deck flooring with routed drainage seams',(0,y,deck-.030),(3.02,length,.060),lightwood,.023)
    for i in range(14):
        yy=y+(i-6.5)*.154
        box('Routed line between dock floorboards',(0,yy,deck+.002),(2.96,.009,.006),dark,.001)
    edge=-8.29*bank
    box('Fluted rubber shock absorber below the landing deck',(0,edge,-.124),(3.024,.141,.377),dark,.038)
    for i in range(13):
        box('Deep marine rubber fluting in the bumper',(i*.210-1.26,edge+bank*.073,-.110),(.061,.025,.281),marine,.006)
    box('Flush brass boarding threshold',(0,edge,deck+.013),(1.613,.098,.027),bronze,.018)
    for x in (-1.385,1.385):
        for end in (-1,1):
            pier_y=y+end*.994
            disc('Marine pile under the limestone dock', (x,pier_y,(bottom+deck)/2),.111,deck-bottom,dark)
            slab('Chamfered pile socket',(x),pier_y,.190,.363,.347,.102,.073,celadon)
        rail_x=x*1.035
        for dy in (-.957,0,.957):
            box('A porcelain dock stanchion',(rail_x,y+dy,.760),(.092,.099,1.050),cream,.028)
        box('Full-length glazed quay rail',(rail_x,y,.779),(.034,1.887,.663),glass,.009)
        box('Bent-ash top railing along the quay deck',(rail_x,y,1.307),(.127,2.118,.072),wood,.022)
        slab('Curved bronze cleat base',x*.93,edge,.255,.253,.212,.044,.061,bronze)
        tube('Doubled-over bronze mooring cleat',[(x*.93+u,edge,.290+h) for u,h in ((-.097,0),(-.054,.071),(.054,.071),(.097,0))],.022,marine)
    for x in (-.950,.950):
        box('Coved sea-glass gate track enclosure',(x,-bank*8.237,1.318),(.217,.196,.215),celadon,.045)
    root=model.component('FerryDockSouth' if bank>0 else 'FerryDockNorth',(0,-bank*8.229,deck),lambda:board_gate(bank))
    # The two sides of each barrier slide sideways into the dock railing pockets.
    pieces = [p for p in root.children]
    leaves = []
    for side in (-1,1):
        tag=('South' if bank>0 else 'North')+('Left' if side<0 else 'Right')
        joint=model.anchor('FerryGate'+tag,(side*.444,-bank*8.229,deck))
        model.attach(joint,[obj for obj in pieces if (obj.location.x>0)==(side>0)])
        leaves.append((joint,side))
    bpy.data.objects.remove(root,do_unlink=True)
    marks=[(1,1),(39,1),(53,0),(306,0),(323,1),(last_frame,1)] if bank>0 else [
        (1,0),(165,0),(181,1),(226,1),(240,0),(last_frame,0)]
    for joint,side in leaves:
        x,yy,z=joint.location
        model.keys(joint,'location',[(frame,(x+side*design['gateTravel']*open,yy,z)) for frame,open in marks])


def planted_bank(side):
    x=side*(half_width-.29)
    slab('Reclaimed-mineral reed shelf along the water margin',x,0,-.393,.734,16.74,.158,.354,stone)
    rng=Random(107 if side>0 else 182)
    for bunch in range(13):
        y=(bunch-6)*1.225+rng.uniform(-.25,.25)
        for i in range(17):
            xx=x+rng.uniform(-.247,.217)
            yy=y+rng.uniform(-.382,.382)
            angle = rng.random()*tau
            length = rng.uniform(.267,.777)
            much = rng.uniform(.078,.174)
            sx,sy=cos(angle),sin(angle)
            width=rng.uniform(.009,.030)
            points=[(xx+sx*much*t+sy*width*(1-t)*d,yy+sy*much*t-sx*width*(1-t)*d,-.34+length*(2*t-t*t))
                    for t in (0,.29,.68,1) for d in (-1,1)]
            kit.mesh('Bending ribbon leaf in the live edge',points,[(i,i+1,i+3,i+2) for i in (0,2,4)],rng.choice((green,sage,reed)))
            if i%6==0:
                disc('Copper brown seed head above the sedge',points[-1],.020,.112,pollen,sides=9)


def basin():
    slab('Stone bed beneath the outdoor ferry basin',0,0,bottom+.058,19.454,18.0,.116,.284,stone)
    for x in (-1,1):
        wall=[(half_width-.034,bottom+.06),(half_width+.357,bottom+.06),(half_width+.384,-.018),
              (half_width+.241,.108),(half_width-.010,.116),(half_width-.060,-.27)]
        kit.extrusion('Inclined cut-stone revetment on the long water edge',wall,17.90,stone,
                      lambda u,z,d:(x*u,d,z),.028)
        for i in range(19):
            y=(i-9)*.937
            box('Pale limestone coping blocks at the length of the basin',(x*(half_width+.138),y,.141),
                (.484,.915,.177),cream,.047)
        planted_bank(x)
    for side in (-1,1):
        y=side*(half_depth+.206)
        box('Short stone retaining wall of the basin',(0,y,(bottom+.159)/2),(19.342,.488,.159-bottom),stone,.054)
        for i in range(21):
            x=(i-10)*.913
            if abs(x)<1.65:
                continue
            box('Hand-set limestone coping across each bank',(x,y,.143),(.896,.519,.180),cream,.041)
        for x in (-5.8,5.8):
            slab('Set-back circular ash light pedestal',x,y,.212,.304,.267,.049,.104,wood)
            disc('Capped opal quay marker',(x,y,.297),.092,.142,opal)
    nx,ny=48,44
    points=[((-half_width+.007)+2*(half_width-.007)*i/nx,(-half_depth+.008)+2*(half_depth-.008)*j/ny,water_y)
            for j in range(ny+1) for i in range(nx+1)]
    faces=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i)
            for j in range(ny) for i in range(nx)]
    kit.mesh('Continuous shoal-green basin water',points,faces,water)


def crossing():
    basin()
    for bank in (-1,1):
        dock(bank)

    def vessel():
        for side in (-1,1):
            hull(side)
        cabin()

    body=model.component('TideFerryBoat',(0,0,0),vessel)
    children=[]
    for bank,name in ((1,'South'),(-1,'North')):
        ramp=model.component('TideFerryRamp'+name,(0,0,0),lambda:extendable_ramp(bank))
        trail=model.component('TideFerryWake'+name,(0,-bank*2.26,water_y),lambda:wake(bank))
        children.extend((ramp,trail))
        ramp_keys=[(1,1),(41,1),(53,0),(307,0),(323,1),(last_frame,1)] if bank>0 else [
            (1,0),(165,0),(181,1),(227,1),(240,0),(last_frame,0)]
        model.keys(ramp,'location',[(frame,(0,-bank*design['rampTravel']*open,(open-1)*design['rampRise']))
                                    for frame,open in ramp_keys])
        wake_keys=[(1,0),(53,0),(71,.98),(137,1.04),(162,0),(last_frame,0)] if bank>0 else [
            (1,0),(245,0),(265,.98),(287,1.04),(305,0),(last_frame,0)]
        model.keys(trail,'scale',[(frame,((size or .012),)*3) for frame,size in wake_keys])
    model.attach(body,children)
    model.keys(body,'location',[(1,(0,-berth,0)),(54,(0,-berth,0)),(164,(0,berth,0)),(242,(0,berth,0)),
                                (309,(0,-berth,0)),(last_frame,(0,-berth,0))])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    cream=rgb('Soft ivory marine porcelain','EEE7D5',.42,.04)
    celadon=rgb('Soft woven sea foam enamel','80B1A2',.38,.11)
    marine=rgb('Petrol porcelain water line','326D70',.45,.12)
    bronze=rgb('Milled soft champagne bronze','B9A273',.35,.55)
    blue=rgb('Blue linen upholstery','71959F',.68,.04)
    oyster=rgb('Pale oat performance wool','D6D3BD',.72,.03)
    dark=rgb('Dark slate rubber and seal','35454C',.63,.04)
    wood=rgb('Oiled golden ash','C39570',.56,.04)
    lightwood=rgb('Bleached clear ash','D7B290',.6,.04)
    solar=rgb('Ink blue shingled solar panel','254F68',.235,.29)
    stone=rgb('Crema limestone aggregate','BEB5A0',.76,.05)
    green=rgb('LUMA shore grass blade fern','819867',.65,.03)
    sage=rgb('LUMA shore grass blade sage','A7B383',.66,.03)
    reed=rgb('LUMA shore grass blade spring','709C6A',.69,.03)
    pollen=rgb('Oat seed head','BF9F65',.68,.02)
    mint=rgb('Soft mint nautical lens','D5F8CF',.38,.03,.42)
    opal=rgb('Warm opal nautical lamp','FDE5A8',.37,.03,.43)
    foam=rgb('Green-white ferry wake','B8E6D7',.41,.01,.09)
    water=rgb('LUMA canal water','3D9093',.23,.09)
    glass=rgb('Pale clear splash protection','AAD2CE',.24,.02)
    glass.diffuse_color=(*glass.diffuse_color[:3],.22)
    glass.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.22
    glass.surface_render_method='DITHERED'
    nodes=water.node_tree.nodes
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=36
    noise.inputs['Detail'].default_value=2.5
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.11
    bump.inputs['Strength'].default_value=.38
    water.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    water.node_tree.links.new(bump.outputs['Normal'],nodes['Principled BSDF'].inputs['Normal'])
    scene=bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps='LUMA Tide Ferry',last_frame,24
    assemblies=[model.assembly('tide-ferry-crossing',crossing,(0,0,0))]
    base.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    for obj in bpy.data.collections['Daylit transit product studio'].objects:
        if obj.type=='MESH':
            obj.location.z=bottom-.026
    focus=Vector((0,0,-.09))
    camera=scene.camera
    camera.location=(23.8,-27.5,24.9)
    camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=28.6
    for lamp in (light for light in scene.objects if light.type=='LIGHT'):
        lamp.location *=2.45
        lamp.rotation_euler=(focus-lamp.location).to_track_quat('-Z','Y').to_euler()
        lamp.data.energy *= 4.4
        lamp.data.size *= 1.75
    scene.render.resolution_x,scene.render.resolution_y=1660,1370
    scene.cycles.samples=32
    scene.frame_set(1)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.shading.color_type='MATERIAL'
                view.region_3d.view_location=focus
                view.region_3d.view_distance=26
                view.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'tide-ferry.blend'),compress=True)
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if args:
        output=Path(args[0]).resolve()
        output.mkdir(parents=True,exist_ok=True)
        base.surface_materials.dress(bpy.data.materials,packed=True)
        scene.frame_set(106)
        bpy.ops.wm.save_as_mainfile(filepath=str(output/'LUMA Tide Ferry.blend'),compress=True)
        scene.render.filepath=str(output/'LUMA Tide Ferry.png')
        bpy.ops.render.render(write_still=True)
        scene.render.resolution_x,scene.render.resolution_y=1460,1100
        camera.location=(9,-10.6,7.2)
        camera.rotation_euler=(Vector((0,0,.57))-camera.location).to_track_quat('-Z','Y').to_euler()
        camera.data.ortho_scale=7.4
        scene.render.filepath=str(output/'LUMA Tide Ferry Deck.png')
        bpy.ops.render.render(write_still=True)
