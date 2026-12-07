"""Author the textile wind indicators and analog dial for LUMA survey airfields."""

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

spec = spec_from_file_location('luma_airfield_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube


def ring(name, center, radius, thickness, material, upright=False):
    x,y,z = center
    points = [(x+radius*cos(a),y if upright else y+radius*sin(a),z+radius*sin(a) if upright else z)
              for a in (tau*i/48 for i in range(49))]
    tube(name,points,thickness,material)


def floor_mount(width, depth, title):
    slab('Limestone anti-slip loading plate',0,-.05,.063,width,depth,.126,.175,stone)
    slab('Sea-glass perimeter gasket',0,-.05,.123,width-.055,depth-.055,.041,.155,celadon)
    for x in (-width*.37,width*.37):
        for y in (-.05-depth*.35,-.05+depth*.35):
            disc('Recessed stainless floor anchor',(x,y,.146),.037,.013,bronze)
            disc('Dark hex socket in the anchor',(x,y,.154),.016,.008,graphite)
    if title:
        slab('Inset airfield service plate',0,-depth*.40,.151,width*.45,.134,.042,.041,graphite)
        inscription = letters(title,0,-depth*.432,.174,.060,pearl)
        inscription.rotation_euler = (0,0,0)


def control_keys(block, frames):
    for frame,value in frames:
        block.value = value
        block.keyframe_insert(data_path='value',frame=frame)
    bpy.context.scene.frame_set(1)


def flex_cloth(name, layout, faces, indices, points):
    cloth = kit.mesh(name,[points(*sample,0,0) for sample in layout],faces,coral)
    for material in (cream,seam,thread):
        cloth.data.materials.append(material)
    for polygon, index in zip(cloth.data.polygons, indices):
        polygon.material_index = index
        polygon.use_smooth = True
    uv = cloth.data.uv_layers.new(name='Woven textile coordinates')
    for loop in cloth.data.loops:
        t,v,layer = layout[loop.vertex_index]
        uv.data[loop.index].uv = (v*8,t*18)
    cloth.shape_key_add(name='Basis')
    for name,collapse,sweep,keys in (
        ('Drape',1,0,[(1,0),(24,.40),(49,.96),(70,.08),(93,.24),(121,0)]),
        ('Billow',0,1,[(1,0),(19,.56),(43,0),(72,.69),(93,0),(121,0)]),
        ('Tuck',0,-1,[(1,0),(26,0),(47,.62),(70,0),(103,.58),(121,0)]),
    ):
        shape = cloth.shape_key_add(name=name)
        for vertex, point in zip(shape.data,layout):
            vertex.co = points(*point,collapse,sweep)
        control_keys(shape,keys)
    cloth.data.shape_keys.animation_data.action.name = cloth.name+' textile loop'
    return cloth


def sock_fabric(pivot_height):
    # An open mouth, tapered outlet, turned hems, and two rows of French seams.
    rows = [0,.012,.028,.061,.095,.143,.192,.225,.259,.318,.370,.412,.459,.503,.556,.608,
            .650,.686,.721,.764,.811,.836,.870,.913,.954,.977,.989,1]
    turns = 40
    layout = [(t,i/turns,layer) for layer in (0,1) for t in rows for i in range(turns)]
    shell = len(rows)*turns
    faces, indices = [], []
    for layer in (0,1):
        offset = layer*shell
        for row,t in enumerate(rows[:-1]):
            stripe = 0 if t<.225 or .412<=t<.608 or .764<=t else 1
            for i in range(turns):
                a=offset+row*turns+i
                b=offset+row*turns+(i+1)%turns
                face = (a,b,b+turns,a+turns)
                faces.append(tuple(reversed(face)) if layer else face)
                indices.append(2 if row in (0,1,len(rows)-2) else 3 if i in (9,29) else stripe)
    for row in (0,len(rows)-1):
        for i in range(turns):
            a = row*turns+i
            b = row*turns+(i+1)%turns
            face = (a,a+shell,b+shell,b)
            faces.append(face if row else tuple(reversed(face)))
            indices.append(2)

    def point(t,v,layer,drape,sweep):
        angle = tau*v
        radius = (.318*(1-t)**1.21 + .072 - .004*layer)*(1+.016*sin(angle*6)*sin(pi*t))
        droop = drape*(t*t)*(1.04-.13*t)
        spread = 1-drape*.39*t*t
        tail = sweep*(sin(t*7.3-.49)*.129*t+t*t*.053)
        return (tail+cos(angle)*radius*spread,-.219-(1.78-.81*drape)*t,
                pivot_height+sin(angle)*radius*(1-drape*.33*t)-.179*t*t-droop+.092*sweep*sin(t*10.1)*t*t)
    return flex_cloth('Open tapered windsock with reinforced hems',layout,faces,indices,point)


def mast():
    floor_mount(1.32,1.30,'WIND')
    slab('Porcelain mast pedestal',0,0,.233,.79,.70,.223,.141,pearl)
    disc('Damped celadon collar under the steel mast',(0,0,.365),.230,.193,celadon)
    disc('Tapered lower sleeve on the mast',(0,0,1.17),.080,1.70,pearl)
    disc('Exposed darker steel core',(0,0,2.266),.054,1.25,bronze)
    for z in (.51,1.89,2.57,2.745):
        disc('Clamping ferrule',(0,0,z),.096,.050,graphite)
    for side in (-1,1):
        path = [(side*.261,0,.286),(side*.173,0,.508),(side*.136,0,1.065),(side*.059,0,1.408)]
        tube('Taper braces from the porcelain foot',path,.047,celadon)
        box('Flush end cap on the brace',(side*.255,0,.304),(.134,.155,.082),bronze,.023)
    for band in range(7):
        box('Laser-filled height marker',(0,-.082,.683+band*.062),(.069 if band%2 else .105,.013,.017),glacier,.004)
    height = 2.955
    def top():
        disc('Swivel bearing with a hidden cable path',(0,0,2.828),.109,.165,celadon)
        tube('Curved stainless hoop carrier',[(0,0,2.818),(0,0,3.074),(0,-.073,3.211),(0,-.219,3.298)],.053,bronze)
        ring('Recessed spring hoop inside the cloth mouth',(0,-.219,height),.389,.014,bronze,True)
        for direction in (-1,1):
            tube('Split hoop brace',[(0,0,2.913),(direction*.249,-.084,2.928),(direction*.375,-.219,2.950)],.020,graphite)
        sock_fabric(height)
    swivel = model.component('WindSockSwivel',(0,0,height),top)
    model.keys(swivel,'rotation_euler',[(1,(0,0,0)),(30,(0,0,-.40)),(57,(0,0,.40)),
                                      (87,(0,0,.73)),(121,(0,0,0))])
    swivel.animation_data.action.name = 'Windsock swivels through a breeze'


def ribbon_fabric(x, height, length, width, phase):
    rows, columns = 28, 8
    layout = [(i/rows,j/columns,0) for i in range(rows+1) for j in range(columns+1)]
    stride = columns+1
    faces, indices = [], []
    for i in range(rows):
        for j in range(columns):
            a=i*stride+j
            faces.append((a,a+stride,a+stride+1,a+1))
            indices.append(2 if i in (0,rows-1) or j in (0,columns-1) else 1 if 15<=i<21 else 0)

    def point(t,v,layer,drape,sweep):
        fold = max(0,(t-.78)/.22)*(.5-abs(v-.5))
        y = -.157-length*(t-.175*fold-drape*.49*t*t)
        xdrift = sweep*.12*t*t+sin(phase+t*8)*.039*t
        z = height-.208*t*t-drape*length*.68*t*t+.081*sweep*sin(t*10+phase)*t
        return (x+(v-.5)*width*(1-.37*t)+xdrift,y,z-.061*cos(v*tau)*t*(.5+.5*drape))
    return flex_cloth('Swallowtail woven approach ribbon',layout,faces,indices,point)


def streamers():
    floor_mount(1.14,.896,None)
    slab('Edge-light service riser',0,0,.230,.662,.583,.221,.192,celadon)
    disc('Cap on the ceramic approach marker',(0,0,.365),.238,.102,pearl)
    disc('Tapered telescoping stanchion',(0,0,.609),.068,.481,bronze)
    for z in (.45,.66,.79):
        disc('Nylon telescoping band',(0,0,z),.084,.038,graphite)
    for direction in (-1,1):
        slab('Opal edge marker lens',direction*.290,-.165,.273,.096,.278,.127,.047,glacier)
        box('Bronze rotation lock',(direction*.112,-.164,.368),(.066,.115,.038),bronze,.009)
    def frame():
        slab('Rounded swivel head',0,0,.870,.532,.234,.119,.072,celadon)
        for direction,height,width,length in ((-1,1.03,.236,.91),(1,.865,.168,.72)):
            x=direction*.265
            tube('Tapered spring clip for the ribbon',[(0,-.005,.896),(x,-.021,.913),(x,-.096,height),
                 (x-width/2,-.157,height),(x+width/2,-.157,height)],.022,bronze)
            ribbon_fabric(x,height,length,width,0 if direction<0 else .79)
    swivel = model.component('WindRibbonSwivel',(0,0,.850),frame)
    model.keys(swivel,'rotation_euler',[(1,(0,0,0)),(24,(0,0,-.57)),(54,(0,0,.35)),
                                      (85,(0,0,.68)),(121,(0,0,0))])
    swivel.animation_data.action.name = 'Streamers follow the wind'


def dial():
    floor_mount(1.19,1.10,None)
    slab('Flared ceramic pedestal foot',0,0,.214,.710,.632,.203,.173,pearl)
    for x in (-.23,.23):
        outline = [(-.263,.26),(.228,.26),(.234,.54),(.163,1.025),(-.132,1.117),(-.230,.907)]
        kit.extrusion('Shaped load-bearing pillar',outline,.154,celadon,lambda u,z,d:(x+d,u,z),.046)
        for i in range(3):
            box('Vertical split in the glazed support',(x,-.206,.348+i*.079),(.098,.052,.018),bronze,.006)
    slab('Powder coated console body',0,0,1.275,1.026,.608,.753,.202,pearl)
    box('Rounded enamel face panel',(0,-.299,1.253),(.894,.083,.677),celadon,.034)
    for x in (-.347,.347):
        tube('Apricot overhead grab bar',[(x,.227,1.379),(x,.349,1.420),(x,.370,1.546),(x,.224,1.588)],
             .023,coral)
    dial_z = 1.284
    ring('Champagne bezel around the analog dial',(0,-.370,dial_z),.267,.034,bronze,True)
    backing = disc('Deep graphite enamel dial face',(0,-.344,dial_z),.260,.063,graphite)
    backing.rotation_euler.x = pi/2
    for n in range(25):
        a = pi*(.75+1.5*n/24)
        r = .222 if n%4 else .205
        x,z = r*cos(a),dial_z+r*sin(a)
        mark = box('Laser-filled gauge graduation',(x,-.384,z),(.027 if n%4 else .044,.012,.009),glacier if n<16 else coral,.004)
        mark.rotation_euler.y = -a
    letters('WIND',0,-.393,1.182,.084,pearl)
    letters('m/s',0,-.398,1.111,.061,glacier)
    for label,n in [('0',0),('3',6),('6',12),('9',18),('12',24)]:
        a = pi*(.75+1.5*n/24)
        letters(label,.166*cos(a),-.396,dial_z+.170*sin(a),.066,pearl)
    for x in (-.375,.375):
        for z in (1.096,1.416):
            bolt = disc('Quarter-turn front service screw',(x,-.349,z),.032,.026,bronze)
            bolt.rotation_euler.x = pi/2
    def needle():
        # At rest the pointer lines up with the zero graduation.
        a = pi*.75
        point = Vector((cos(a),0,sin(a)))
        wing = Vector((-sin(a),0,cos(a)))
        center = Vector((0,-.403,dial_z))
        outline=[center+point*t+wing*w for t,w in ((-.073,-.021),(.126,-.015),(.204,0),(.126,.015),(-.073,.021))]
        obj = kit.mesh('Chamfered signal-apricot needle',outline,[(0,1,2,3,4)],coral)
        obj.modifiers.new('Cast needle thickness','SOLIDIFY').thickness=.020
        cap = disc('Final drive collet at the needle pivot',(0,-.414,dial_z),.047,.024,bronze)
        cap.rotation_euler.x = pi/2
    pivot = model.component('WindDialNeedle',(0,-.403,dial_z),needle)
    model.keys(pivot,'rotation_euler',[(1,(0,0,0)),(30,(0,-1.257,0)),(62,(0,-4.18,0)),
                                     (91,(0,-1.885,0)),(121,(0,0,0))])
    pivot.animation_data.action.name = 'Calm to twelve metre-per-second gauge demonstration'


def materials():
    rgb = kit.material
    global pearl, celadon, graphite, bronze, glacier, stone, coral, cream, seam, thread
    pearl = rgb('Warm porcelain composite','F1ECDF',.32,.10)
    celadon = rgb('Milled celadon ceramic','7EB0A0',.34,.16)
    graphite = rgb('Airfield instrument graphite','2C4344',.56,.16)
    bronze = rgb('Brushed airfield champagne','CEB18B',.35,.64)
    glacier = rgb('Opal airfield markings','C1E4D8',.29,.12)
    stone = rgb('Limestone composite in warm gray','CDC0AD',.75,.06)
    coral = rgb('Airfield woven coral fabric','E58468',.70)
    cream = rgb('Airfield woven warm-white fabric','F8EDCF',.75)
    seam = rgb('Airfield reinforced binding','B66D55',.76)
    thread = rgb('Airfield alternating seam stitch','E0B59D',.72)
    for material in (coral,cream,seam,thread):
        tree = material.node_tree
        shader = tree.nodes.get('Principled BSDF')
        shader.inputs['Sheen Weight'].default_value=.19
        weave = tree.nodes.new('ShaderNodeTexNoise')
        weave.inputs['Scale'].default_value=195
        weave.inputs['Detail'].default_value=2
        bump = tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.14
        bump.inputs['Distance'].default_value=.019
        tree.links.new(weave.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'],shader.inputs['Normal'])


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    scene = bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps = 'LUMA Airfield Wind',121,24
    pieces=[('windsock',mast,(-1.77,.21,0)),('streamers',streamers,(.62,-.42,0)),('wind-dial',dial,(2.32,.06,0))]
    assemblies=[model.assembly('airfield-'+name,build,location) for name,build,location in pieces]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((.11,-.04,1.51))
    scene.camera.location=(6.2,-12.8,8.1)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=8.35
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'airfield-wind.blend'),compress=True)
