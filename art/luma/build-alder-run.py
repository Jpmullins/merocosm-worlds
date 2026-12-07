"""Build a modular spring-fed creek, foaming falls and walkable ash crossing."""

from importlib.util import module_from_spec, spec_from_file_location
from array import array
from json import loads
from math import atan2, cos, pi, sin
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector
from mathutils.noise import noise


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_creek_modeling', SOURCE/'build-lantern-court.py')
source = module_from_spec(spec)
spec.loader.exec_module(source)
model, kit = source.model, source.kit
box, slab, disc, tube = source.box, source.slab, source.disc, source.tube
design = loads((SOURCE.parents[1]/'src/shared/luma-alder-run.json').read_text())
BED, WATER, DECK = design['bed'], design['waterLevel'], design['bridge']


def grid(name, rows, material):
    stride = len(rows[0])
    quads = [(r*stride+c,(r+1)*stride+c,(r+1)*stride+c+1,r*stride+c+1)
             for r in range(len(rows)-1) for c in range(stride-1)]
    return kit.mesh(name,[point for row in rows for point in row],quads,material)


def boulder(name, at, spread, seed, grow_moss=False):
    """Chip strata out of a tapered asymmetric stone and lay a second material on its crest."""
    rng = Random(seed)
    edges = 11
    phase = rng.uniform(0,2*pi)
    angles = [phase+2*pi*i/edges+rng.uniform(-.10,.10) for i in range(edges)]
    radii = [rng.uniform(.78,1.16) for _ in angles]
    rings = [(-.48,.73),(-.28,.94),(-.12,1.0),(.15,.93),(.34,.77),(.49,.53),(.55,.25)]
    points = []
    for row,(h,profile) in enumerate(rings):
        for angle,radius in zip(angles,radii):
            u = cos(angle)*radius*profile + .14*h
            v = sin(angle)*radius*profile + .18*h
            z = h + .091*cos(angle*2+phase) + rng.uniform(-.065,.065)
            points.append((at[0]+u*spread[0],at[1]+v*spread[1],at[2]+z*spread[2]))
    faces = [tuple(reversed(range(edges)))]
    for ring in range(len(rings)-1):
        for i in range(edges):
            a,b = ring*edges+i, ring*edges+(i+1)%edges
            faces.append((a,b,b+edges,a+edges))
    faces.append(tuple(range((len(rings)-1)*edges,len(points))))
    shape = kit.mesh(name,points,faces,basalt if seed%3 else shale)
    shape.data.materials.append(seam)
    shape.data.materials.append(moss)
    uv = shape.data.uv_layers.new(name='Stone UV')
    for i,polygon in enumerate(shape.data.polygons):
        if grow_moss and (i>=edges*6-2 or edges*4<i and (i+seed)%4 != 0):
            polygon.material_index = 2
        elif edges*2<i<=edges*3 and (i+seed)%3 != 0:
            polygon.material_index = 1
        for loop in polygon.loop_indices:
            px,py,pz = points[shape.data.loops[loop].vertex_index]
            uv.data[loop].uv = (px/.46+pz*.24+seed*.031,py/.46+pz*.67)


def rush(x,y,z,seed):
    """Ribbon blades taper and bend as a tussock, sharing a wind material with meadow grass."""
    rng = Random(seed)
    points, faces = [], []
    for i in range(14):
        angle = i*2.39996
        height = rng.uniform(.21,.53)
        reach = rng.uniform(.13,.37)
        width = rng.uniform(.017,.043)
        base = len(points)
        for step in range(5):
            t = step/4
            cx,cy = x+cos(angle)*reach*t*t,y+sin(angle)*reach*t*t
            w = width*(1-t*.96)
            points.extend([(cx-sin(angle)*w,cy+cos(angle)*w,z+height*(1.38*t-.38*t*t)),
                           (cx+sin(angle)*w,cy-cos(angle)*w,z+height*(1.38*t-.38*t*t))])
        faces.extend(tuple(base+i for i in (s,s+2,s+3,s+1)) for s in range(0,8,2))
    kit.mesh('Tapered water sedge',points,faces,reed)


def banks(seed, end=None, clear_at=None):
    r = Random(seed)
    slab('Buried mineral bed',0,0,BED+.107,5.10,5,.214,.01,shale)
    for side in (-1,1):
        c = [1.32 + r.uniform(-.11,.21) for _ in range(17)]
        rows = []
        for i,inner in enumerate(c):
            y = 2.5-i*5/16
            rows.append([(side*x,y,z) for x,z in [(inner-.24,-.481),(inner,WATER-.061),
                         (inner+.15,WATER+.090),(1.78,.075),(2.16,.117),(2.38,-.019)]])
        if side < 0:
            rows = [list(reversed(row)) for row in rows]
        grid('Undulating turf and shale creek edge',rows,silt)
        for i in range(10):
            y = -2.04+i*.452+r.uniform(-.066,.066)
            x = side*r.uniform(1.35,1.78)
            boulder('Water-worn bank stone',(x,y,r.uniform(-.091,.029)),
                    (r.uniform(.243,.476),min(r.uniform(.26,.43),(2.49-abs(y))/1.26),r.uniform(.296,.491)),
                    seed+100+i+side*10,i%3!=1)
        for i in range(7):
            y = -1.95 + i*.65 + r.uniform(-.10,.10)
            x = side*r.uniform(1.83,2.12)
            if clear_at is None or abs(y-clear_at)>1.25:
                rush(x,y,.08,seed+200+i+side*12)
    if end is None:
        return
    # The raised end sill closes the cut at the outside edge of a head or tail piece.
    box('Soil seal under the planted end',(0,end*2.16,(BED+.02)/2),(4.02,.67,.02-BED),silt,.034)
    for i in range(8):
        x = -1.70+i*.486
        boulder('Interlocking cap stones',(x,end*(1.955-.19*cos(x)),.002),(.441,.40,.527),seed+i*10,True)


def water_surface(limit_front=2.5, limit_back=-2.5, width=1.81):
    rows = []
    for i in range(37):
        y = limit_front+(limit_back-limit_front)*i/36
        rows.append([(width*(-1+j/12),y,WATER+.003*sin(i*.91+j*.51)*sin(i*pi/36)) for j in range(25)])
    grid('Continuous shallow stream surface',rows,water)


def reach():
    banks(162,clear_at=-1)
    water_surface()
    for i in range(7):
        t = i*.613
        boulder('Partly submerged riffle stone',(.99*cos(t),-1.8+i*.58,WATER-.05),
                (.185,.274,.197),248+i)


def eddy():
    banks(49,-1)
    water_surface(limit_back=-2.03)
    for i in range(15):
        t = i*2.39996
        boulder('Smooth pebble on the eddy shelf',(1.28+.28*cos(t),-1.40+.192*i,WATER-.074),
                (.106+.012*(i%5),.147,.185),94+i,i%5==1)


def cascade():
    banks(91,1)
    water_surface(limit_front=1.70)
    for row,(y,z) in enumerate(((1.69,.007),(1.16,.226),(.69,-.138))):
        for i in range(7):
            x = -1.58+i*.522
            boulder('Fractured spring ledge',(x,y+.102*cos(i*1.59+row),z),
                    (.412,.45 if row!=1 else .52,.664 if row!=1 else .704),41+row*51+i,i<2 or i>4)
    crest = [(1.66,.622,.353),(1.43,.591,.386),(1.16,.555,.398),(.92,.465,.430),
             (.76,.290,.478),(.63,.11,.513),(.48,-.055,.560),(.34,-.206,.596),(.16,WATER-.01,.665),(-.18,WATER-.058,.701)]
    rows = [[(.052*cos(i*.22)+span*(-1+j/8),y+.024*sin(j*.8),z+.024*sin(j*.68+i*.49))
             for j in range(17)] for i,(y,z,span) in enumerate(crest)]
    grid('Curtain of water bending over the spring lip',rows,fall)
    for i in range(7):
        x = -.33+i*.11
        tube('Opal veining in the wet fall',[(x,1.294,.593),(x+.028,1.021,.537),(x+.048,.794,.341),
             (x+.055,.653,.142),(x+.073,.492,-.030),(x+.081,.356,-.168)],.011 if i%2 else .017,vein)
    for i in range(3):
        x = (i-1)*.275
        pivot = (x,.235,WATER+.046)
        def foam_ribbon():
            points = [(x-.126,.18,WATER+.045),(x-.094,.26,WATER+.047),(x+.035,.202,WATER+.050),
                      (x+.132,.101,WATER+.040),(x+.097,.049,WATER+.041),(x-.011,.105,WATER+.050)]
            kit.extrusion('Irregular thin foam crescent',[(p[0],p[1]) for p in points],.014,foam,
                          lambda u,v,h:(u,v,WATER+.046+h),.006)
        drift = model.component('CreekFoam'+str(i+1),pivot,foam_ribbon)
        model.keys(drift,'location',[(1,pivot),(11+i*8,pivot),(84+i*8,(x*1.85,-.97-i*.13,WATER+.028)),
                   (95+i*8,(x*1.85,-.97-i*.13,WATER-.038)),(121,pivot)])
        model.keys(drift,'scale',[(1,(.03,.03,.03)),(11+i*8,(.03,.03,.03)),(25+i*8,(1,1,1)),
                   (62+i*8,(1.32,.69,.88)),(91+i*8,(.035,.035,.035)),(121,(.03,.03,.03))])
        drift.animation_data.action.name = 'Spring foam drift '+str(i+1)


def moss_texture(material):
    size = 192
    pixels = array('f')
    for y in range(size):
        for x in range(size):
            u,v = x/size*2*pi,y/size*2*pi
            broad = noise(Vector((cos(u)*1.17+cos(v)*.74,sin(u)*1.17+sin(v)*.74,20.3)))
            fine = noise(Vector((cos(u)*11.33+cos(v)*7.15,sin(u)*11.33+sin(v)*7.15,10.7)))
            t = .53 + broad*.34 + fine*.23
            pixels.extend((.098+.175*t,.123+.226*t,.031+.096*t,1))
    image = bpy.data.images.new('Tiled alder bank moss',width=size,height=size,alpha=False)
    image.pixels.foreach_set(pixels)
    image.update()
    image.pack()
    nodes,links = material.node_tree.nodes,material.node_tree.links
    texture = nodes.new('ShaderNodeTexImage')
    texture.image = image
    links.new(texture.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])


def water_microfacet(material, speed):
    nodes, links = material.node_tree.nodes, material.node_tree.links
    point = nodes.new('ShaderNodeTexCoord')
    stretch = nodes.new('ShaderNodeVectorMath')
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (6.7,14.0,7.4)
    links.new(point.outputs['Object'],stretch.inputs[0])
    noise_node = nodes.new('ShaderNodeTexNoise')
    noise_node.noise_dimensions = '4D'
    noise_node.inputs['Scale'].default_value = 1.0
    noise_node.inputs['Detail'].default_value = 3.4
    links.new(stretch.outputs['Vector'],noise_node.inputs['Vector'])
    phase = noise_node.inputs['W'].driver_add('default_value').driver
    phase.expression = 'frame*'+str(speed)
    bump = nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .23
    bump.inputs['Distance'].default_value = .026
    links.new(noise_node.outputs['Fac'],bump.inputs['Height'])
    links.new(bump.outputs['Normal'],nodes['Principled BSDF'].inputs['Normal'])


def deck_height(x):
    for a,b in zip(DECK,DECK[1:]):
        if a['x'] <= x <= b['x']:
            return a['y'] + (b['y']-a['y'])*(x-a['x'])/(b['x']-a['x'])
    return DECK[0]['y']


def bridge():
    line = [(p['x'],p['y']) for p in DECK]
    for side in (-1,1):
        outline = [(x,z-.080) for x,z in line] + [(x,z-.233) for x,z in reversed(line)]
        kit.profile('Steam-laminated ash bridge beam',outline,side*.704,.194,wood,.029)
        tube('Satin bronze beam edge reveal',[(x,side*.808,z-.124) for x,z in line],.020,bronze)
        for x in (-2.65,-1.77,-.89,0,.89,1.77,2.65):
            z = deck_height(x)
            box('Recessed fastener in the beam bracket',(x,side*.817,z-.177),(.089,.038,.086),bronze,.018)
            slab('Porcelain railing pedestal',x,side*.90,z+.457,.139,.166,.896,.040,pearl)
            box('Fine bronze post shoe',(x,side*.90,z+.066),(.183,.206,.137),bronze,.028)
            for height in (.32,.57):
                disc('Bolt head on railing stay',(x,side*.994,z+height),.029,.027,bronze,(pi/2,0,0))
        for height,width,material in ((.32,.016,bronze),(.57,.016,bronze),(.912,.057,wood)):
            tube('Continuous arched satin handrail' if height>.8 else 'Tensioned bronze balustrade rod',
                 [(x,side*.907,z+height) for x,z in line],width,material)
    for x in (-2.681,2.681):
        slab('Honed mineral abutment',x,0,.110,.777,2.053,.220,.117,stone)
    for i in range(33):
        x1,x2 = -3.1 + i*6.2/33,-3.1+(i+1)*6.2/33
        x = (x1+x2)/2
        z = deck_height(x)
        block = box('Individually cut ash deck plank',(x,0,z-.032),(x2-x1-.012,1.792,.064),wood if i%5 else pale_wood,.012)
        block.rotation_euler.y = -atan2(deck_height(x2)-deck_height(x1),x2-x1)
        if i%3 == 1:
            for y in (-.77,.77):
                disc('Flush plank bolt',(x,y,z+.001),.019,.013,bronze)
    for x in (-2.974,2.974):
        for y in (-.52,-.27,0,.27,.52):
            slab('Porcelain tread marker',x,y,deck_height(x)+.006,.108,.154,.012,.024,pearl)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    basalt = rgb('Limestone composite in warm gray','6C7571',.78,.05)
    shale = rgb('Bedded green shale','526664',.86,.02)
    seam = rgb('Pale mineral bedding on shale','7C8B83',.79,.04)
    moss = rgb('Woodland moss crest','758351',.93,.01)
    moss_texture(moss)
    silt = rgb('Mossy bank soil','70825D',.96,.01)
    reed = rgb('LUMA meadow grass alder sedge','89A866',.87,.01)
    stone = rgb('Honed warm mineral composite','C3B7A0',.74,.04)
    pearl = rgb('Warm porcelain composite','EFE8DB',.39,.06)
    bronze = rgb('Milled champagne bronze','B99C76',.41,.56)
    wood = rgb('Ash service joinery','A97648',.58)
    pale_wood = rgb('Matte caramel ash','BE9870',.60)
    water = rgb('LUMA alder stream','3A786E',.17,.17)
    fall = rgb('LUMA alder cascade','5D9F91',.24,.10)
    vein = rgb('Mist green vein in the falls','C8E1D2',.30,.08)
    foam = rgb('Aerated foam on the spring','F4EBD5',.35,.03,.14)
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'LUMA Alder Run',24,121
    assemblies = [model.assembly('alder-cascade',cascade,(0,5,0)),model.assembly('alder-reach',reach,(0,0,0)),
                  model.assembly('alder-eddy',eddy,(0,-5,0)),model.assembly('alder-footbridge',bridge,(0,-.23,.030))]
    source.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    stage = bpy.data.collections['Daylit transit product studio']
    sweep = next(obj for obj in stage.objects if obj.type == 'MESH')
    sweep.location.z = BED-.012
    scene.camera.location = (10.9,-10.3,12.84)
    focus = Vector((0,.89,-.06))
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 15.5
    scene.render.resolution_x,scene.render.resolution_y = 1560,1240
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-run.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        source.surface_materials.dress(bpy.data.materials)
        water_microfacet(water,.043)
        water_microfacet(fall,.092)
        scene.frame_set(58)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
