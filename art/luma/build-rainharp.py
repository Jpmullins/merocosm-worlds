"""Author the LUMA Rainharp collection canopy, drop motion, and cascade basin."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_rainharp_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube


def petal(angle, inlay):
    vertices = []
    for t in (0,.105,.23,.37,.52,.66,.80,.91,1):
        radius = .27 + 1.81*t
        width = .012 + .439*sin(pi*t)**.71
        sweep = .31*t*t
        height = 2.95 + .60*t*t + .052*sin(pi*t)
        for u in (-1,-.56,0,.56,1):
            x,y = radius + .08*u*sin(pi*t),sweep + u*width
            vertices.append((x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle),
                             height+.173*abs(u)**1.65*sin(pi*t)+.062*u*t))
    faces = [(row*5+i,row*5+i+1,(row+1)*5+i+1,(row+1)*5+i) for row in range(8) for i in range(4)]
    shell = kit.mesh('Hand-shaped glazed rain petal',vertices,faces,inlay)
    for face in shell.data.polygons:
        face.use_smooth = True
    smooth = shell.modifiers.new('Curved porcelain edge','SUBSURF')
    smooth.levels = 1
    thickness = shell.modifiers.new('Cast ceramic shell','SOLIDIFY')
    thickness.thickness = .078
    for edge in (0,4):
        tube('Warm alloy rolled rain lip',[vertices[row*5+edge] for row in range(9)],.022,bronze)
    tube('Recessed spine supporting the collector petal',[(x,y,z-.057) for x,y,z in vertices[2::5]],.034,jade)
    for row in (2,4,6):
        a = Vector(vertices[row*5+1])
        b = Vector(vertices[row*5+3])
        offset = Vector((0,0,.013))
        tube('Fine glazing seam at a panel division',[a+offset,a.lerp(b,.5)+offset,b+offset],.006,tint)


def bead(name, at):
    obj = model.equipment.bead(name,at,(.041,.041,.110),waterglass)
    for face in obj.data.polygons:
        face.use_smooth = True


def droplet(pivot, offset, index):
    x,y,z = pivot
    joint = model.component(f'RainharpDrop{index}',pivot,lambda: bead('Drawn runoff drop',pivot))
    rise, start, end, settled = offset + 4,offset + 7,offset + 23,offset + 28
    model.keys(joint,'scale',[(1,(.01,)*3),(rise,(.01,)*3),(start,(1,)*3),
                             (end,(1,)*3),(settled,(.01,)*3),(73,(.01,)*3)])
    model.keys(joint,'location',[(1,(x,y,z)),(start,(x,y,z)),(end,(x,y,.72)),
                                (settled,(x,y,.64)),(73,(x,y,.64))])
    joint.animation_data.action.name = f'Rainharp runoff drop {index}'


def collector():
    slab('Honed limestone collector apron',0,0,.067,3.79,3.66,.134,.41,stone)
    slab('Ash roundhouse floor grille',0,0,.166,3.46,3.31,.087,.36,wood)
    for x in (-1.36,-1.08,-.8,-.52,-.24,.04,.32,.60,.88,1.16,1.44):
        box('Permeable floorboard joint',(x,-.010,.212),(.010,2.81 if abs(x)<1.25 else 2.40,.012),carbon,.003)
    for x in (-.91,.91):
        slab('Integrated visitor seat',x,.623,.529,.857,.489,.137,.15,wood)
        slab('Porcelain seat pedestal',x,.637,.344,.345,.302,.301,.098,pearl)
        tube('Milled grip along front of visitor seat',[(x-.29,.395,.510),(x,.393,.510),(x+.29,.395,.510)],.016,bronze)
    disc('Porcelain catch collar at the foot', (0,.076,.348),.624,.264,pearl)
    disc('Jade grate housing above the catch collar',(0,.076,.482),.565,.104,jade)
    disc('Visible rippled inlet water',(0,.076,.542),.494,.028,water)
    for angle in range(8):
        a = angle*tau/8
        strip = box('Flush bronze intake slat',(.331*cos(a),.076+.331*sin(a),.568),(.179,.038,.052),bronze,.009)
        strip.rotation_euler.z = a
    for a in (.17,2.19,4.30):
        outline = [(.26,.470),(.465,.474),(.471,.613),(.285,.993),(.194,1.361),(.209,1.882),(.371,2.343),
                   (.520,2.543),(.468,2.660),(.335,2.607),(.187,2.429),(.107,2.121),(.080,1.698),(.098,1.197),(.153,.767)]
        kit.extrusion('Curved porcelain spine supporting the rain bowl',outline,.176,pearl,
                      lambda r,z,d:(r*cos(a)-d*sin(a),.076+r*sin(a)+d*cos(a),z),.043)
        tube('Sea glass route embedded in cast spine',[(r*cos(a),.076+r*sin(a),z) for r,z in
             ((.439,.562),(.308,.874),(.240,1.165),(.220,1.554),(.253,1.935),(.388,2.334),(.516,2.573))],.027,jade)
    disc('Glazed inspection drum below the petals',(0,0,2.688),.297,.331,pearl)
    disc('Brushed collar around the gutter return',(0,0,2.870),.375,.141,bronze)
    disc('Shallow sapphire gutter pan',(0,0,2.987),.371,.123,jade)
    for index in range(8):
        petal(index*tau/8+.05,pearl if index % 3 == 0 else jade)
    for dx,dy in ((-.238,-.071),(.235,-.092)):
        tube('Curved bronze outlet into the intake well',[(dx*.42,dy,2.806),(dx,dy,2.650),(dx,dy-.019,2.528)],.059,bronze)
        disc('Clear view into the outlet',(dx,dy-.019,2.497),.042,.015,waterglass)
    for index in range(6):
        x,y = ((-.238,-.090),(.235,-.111))[index%2]
        droplet((x,y,2.456),index*7,index)

    slab('Inset interpretation sign in the ash apron',0,-1.366,.267,.956,.228,.048,.086,carbon)
    letters('RAINHARP',0,-1.485,.254,.066,pearl)
    for x in (-.352,.352):
        disc('Satin sign mounting pin',(x,-1.378,.298),.020,.014,bronze)


def rim_shell(cx,cy,z,w,d):
    outer = kit.rounded_outline(w,d,.287,0)
    inside = kit.rounded_outline(w-.31,d-.31,.225,0)
    vectors = [(cx+x,cy+y,z+dz) for ring,dz in ((outer,-.085),(outer,.05),(inside,.05),(inside,-.085)) for x,y in ring]
    steps = len(outer)
    faces = [(row*steps+i,row*steps+(i+1)%steps,((row+1)%4)*steps+(i+1)%steps,((row+1)%4)*steps+i)
             for row in range(4) for i in range(steps)]
    return kit.mesh('Glazed drain surround with continuous internal wall',vectors,faces,jade,.019)


def basin():
    slab('Warm limestone foundation for three basins',0,0,.074,3.48,2.29,.148,.356,stone)
    slab('Porcelain liner plate under the water compartments',0,0,.215,3.22,2.02,.162,.313,pearl)
    rim_shell(0,0,.527,3.14,1.93)
    for y,w,h in ((-.607,2.80,.492),(.02,2.80,.446),(.612,2.80,.392)):
        slab('Shallow rain-filled chamber',0,y,h,w,.577,.027,.122,water)
    for y,h in ((-.31,.456),(.303,.408)):
        slab('Rounded terracotta spillway between compartments',0,y,h,2.78,.155,.190,.067,apricot)
        for x in (-.360,-.18,0,.18,.36):
            guide = box('Bronze abrasion strip along a spillway',(x,y-.062,h+.101),(.091,.262,.016),bronze,.007)
            guide.rotation_euler.x = -.13
    for x in (-1.41,1.41):
        for y in (-.50,.02,.54):
            disc('Satin clean-out fastener in the glazed rail',(x,y,.586),.031,.016,bronze)
        slab('Ash plant pocket beside the shallow chamber',x,.458,.341,.346,.716,.291,.112,wood)
        for i in range(7):
            a = i*tau/7
            loc = (x+.082*cos(a),.472+.192*sin(a),.488)
            heights = .20+.16*(.5+.5*sin(2*i+.5))
            tip = (loc[0]+.10*cos(a),loc[1]+.13*sin(a),loc[2]+heights)
            leaf = kit.mesh('Rain garden reed blade',[loc,(loc[0]+.014,loc[1],loc[2]+.073),
                 ((loc[0]+tip[0])/2+.025,(loc[1]+tip[1])/2,(loc[2]+tip[2])/2),tip,
                 ((loc[0]+tip[0])/2-.021,(loc[1]+tip[1])/2,(loc[2]+tip[2])/2)],[(0,1,2,3,4)],leaf_green)
            leaf.modifiers.new('Soft reed thickness','SOLIDIFY').thickness = .010
    slab('Charcoal nomenclature plate for the spill basin',0,-1.014,.315,.901,.096,.122,.041,carbon)
    letters('CASCADE',0,-1.070,.313,.081,pearl)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    pearl = rgb('Warm porcelain composite','EFE9D9',.30,.17)
    jade = rgb('Milled celadon ceramic','8EB7A7',.32,.20)
    apricot = rgb('Apricot enamel set into the weir','D69A80',.42,.17)
    stone = rgb('Limestone composite in warm gray','CFC4B0',.74,.04)
    wood = rgb('Ash service joinery','A98563',.62)
    carbon = rgb('Deep graphite glide rails','304448',.66,.10)
    bronze = rgb('Brushed champagne alloy','CAB19B',.37,.61)
    tint = rgb('Sea glass edge piping','AEDBD3',.22,.24,.29)
    water = rgb('LUMA rain basin water','6DABA7',.20,.19)
    waterglass = rgb('Clear turquoise runoff','83C6C8',.15,.16,.21)
    leaf_green = rgb('Rain garden reed deep jade','487963',.71)
    scene = bpy.context.scene
    scene.name, scene.frame_end, scene.render.fps = 'LUMA Rainharp courtyard',73,24
    assemblies = [model.assembly('rainharp-collector',collector,(-1.91,0,0)),
                  model.assembly('rainharp-basin',basin,(2.48,.18,0))]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((.11,.08,1.51))
    scene.camera.location = (6.8,-13.2,7.2)
    scene.camera.data.ortho_scale = 9.54
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.render.resolution_x, scene.render.resolution_y = 1500,1034
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'rainharp.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        surface_materials.dress(bpy.data.materials)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
