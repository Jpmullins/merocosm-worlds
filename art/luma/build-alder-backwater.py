"""Build planted Alder banks and a pair of articulated creek damselflies."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_backwater_modeling', SOURCE/'build-meadow-kit.py')
meadow = module_from_spec(spec)
spec.loader.exec_module(meadow)
model, kit = meadow.model, meadow.kit
MeshParts, UP, tube, leaf, grass_tuft = meadow.MeshParts, meadow.UP, meadow.tube, meadow.leaf, meadow.grass_tuft


def stone(parts, center, spread, seed, wet=False):
    rng = Random(seed)
    count = 18
    angle = [tau*i/count+rng.uniform(-.07,.07) for i in range(count)]
    radii = [1+.10*cos(a*3+seed)+rng.uniform(-.08,.075) for a in angle]
    points, faces, finishes = [], [tuple(reversed(range(count)))], [0]
    for ring, (height, radius) in enumerate(((0,.70),(.22,1),(.49,.98),(.75,.86),(.96,.56),(1,.27))):
        for a,r in zip(angle,radii):
            points.append((center[0]+spread[0]*(cos(a)*r*radius+.10*height),
                           center[1]+spread[1]*(sin(a)*r*radius-.11*height),
                           center[2]+spread[2]*(height+rng.uniform(-.083,.083)*(ring>0))))
        if ring:
            prev = (ring-1)*count
            for i in range(count):
                j = (i+1)%count
                faces.append((prev+i,prev+j,prev+j+count,prev+i+count))
                covered = ring>=4 and (.18+.6*cos(angle[i]*2+seed)+.4*sin(angle[i]*4) > (.4 if wet else .16))
                finishes.append(2 if covered else int(ring==2 and i%4!=1 or i%7==0))
    faces.append(tuple(range(len(points)-count,len(points))))
    finishes.append(1 if wet else 2)
    parts.add(points,faces,finishes)


def moss(parts, center, width, depth, density, seed):
    rng = Random(seed)
    at = Vector(center)
    for i in range(density):
        base = at + meadow.oval(rng,width,depth)
        a = rng.uniform(0,tau)
        length = rng.uniform(.037,.099)
        leaf(parts,base,(cos(a)*length,sin(a)*length,rng.uniform(.019,.056)),length*.25,i%3,.014)


def blades(parts, center, size, seed):
    rng = Random(seed)
    center = Vector(center)
    for i in range(13):
        angle = i*2.399963+rng.uniform(-.27,.27)
        side = Vector((-sin(angle),cos(angle),0))
        run = Vector((cos(angle),sin(angle),0))
        root = center+meadow.oval(rng,.13,.091)
        tip = rng.uniform(.29,.65)*size
        height = rng.uniform(.49,1.03)*size
        width = rng.uniform(.029,.057)*size
        points, quads = [], []
        for j in range(7):
            t = j/6
            spine = root+run*tip*t*t+UP*height*(1.41*t-.41*t**3)
            band = width*(.58+.64*sin(pi*t))*(1-t**2.8)
            points.extend(spine+side*k*band-run*abs(k)*band*.22 for k in (-1,0,1))
            if j:
                row = (j-1)*3
                quads.extend(((row,row+3,row+4,row+1),(row+1,row+4,row+5,row+2)))
        parts.add(points,quads,[i%3 if j%2 else (i+1)%3 for j in range(len(quads))])


def iris(flower, stalk, point, size, twist):
    origin = Vector(point)
    tube(stalk,[origin-UP*.81*size,origin-UP*.4*size+Vector((-.06,.035,0)),origin],
         [.018*size,.013*size,.009*size],7)
    for i in range(3):
        a = twist+tau*i/3
        ray = Vector((cos(a),sin(a),0))
        side = ray.cross(UP)
        rows = [(0,.005,.019),(.12,.077,.054),(.32,.089,.080),(.49,.057,.005),(.59,-.048,.020)]
        for rise in (False,True):
            vertices = []
            for j,(length,height,span) in enumerate(rows):
                sockets = .66 if rise else 1
                level = (.015+.055*j+.009*cos(j*.75)) if rise else height
                center = origin+(ray if not rise else ray.lerp(side,.38))*length*sockets*size+UP*level*size
                vertices.extend(center+side*span*size*t+UP*(.009 if j<3 else -.009)*abs(t)*size
                                for t in (-1,-.36,0,.36,1))
            faces = [(a*5+b,(a+1)*5+b,(a+1)*5+b+1,a*5+b+1) for a in range(4) for b in range(4)]
            finishes = [1 if rise else 2 if a<=1 and b in (1,2) else 0 if a<3 else 3
                        for a in range(4) for b in range(4)]
            flower.add(vertices,faces,finishes)
            if not rise:
                for j,tint in ((1,0),(2,1),(3,0)):
                    tube(stalk,[vertices[k*5+j]+UP*.0025 for k in range(1,4)],
                         [.0035*size,.0029*size,.00085*size],4,2+tint)


def iris_bank():
    shelf = MeshParts(stones)
    growth = MeshParts(mosses)
    foliage = MeshParts(greens)
    stems = MeshParts([greens[0],greens[1],amber,ochre])
    petals = MeshParts(flowers)
    for i,(x,y,sx,sy,h) in enumerate(((-.87,-.26,.58,.40,.16),(-.17,-.32,.72,.46,.25),
                                     (.65,-.23,.42,.33,.29),(1.19,.07,.34,.29,.13),(-1.40,.08,.32,.28,.18),
                                     (.10,.35,.67,.33,.17),(-.93,.36,.42,.33,.17),(.62,.26,.35,.40,.12))):
        stone(shelf,(x,y,0),(sx,sy,h),560+i,i%3==0)
        moss(growth,(x+.04,y,h*.97),sx*.48,sy*.58,23,240+i)
    for i,(x,y,h) in enumerate(((-1.26,.20,.88),(-.74,.29,1.11),(-.36,.18,.88),(.18,.30,1.06),
                                (.54,.06,.82),(1.12,.20,.76),(.59,-.35,.72),(-.38,-.48,.63))):
        blades(foliage,(x,y,.03),h,182+i)
        iris(petals,stems,(x+.04,y+.08,h),.46+.08*cos(i),i*.96)
        if i in (1,3,5):
            iris(petals,stems,(x-.18,y+.017,h-.16),.44,i*1.96)
    shelf.finish('Water-smoothed shale with dark capillary seams')
    growth.finish('Individual moss shoots spilling across wet slate')
    foliage.finish('Folded and tapering sword leaves around gold irises')
    stems.finish('Iris flower stems and raised nectar guides')
    petals.finish('Gold marsh iris with recurved falls and saffron throats')


def exposed_wood(outer, grain, points, radii, seed, mossed=False):
    points = [Vector(point) for point in points]
    rng = Random(seed)
    count = 32
    angles = [tau*i/count for i in range(count)]
    ridges = [rng.uniform(.89,1.11)-.04*(i%3==0) for i in range(count)]
    vertices, faces, colors = [], [], []
    for i,(point,radius) in enumerate(zip(points,radii)):
        tangent = (points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        side = tangent.cross(UP).normalized()
        up = side.cross(tangent).normalized()
        for j,angle in enumerate(angles):
            a = angle+i*.111
            roughness = ridges[j]+.064*cos(i*.91+j*1.3)
            vertices.append(point+(side*cos(a)+up*sin(a))*radius*roughness+tangent*rng.uniform(-.042,.042))
        if i:
            row = (i-1)*count
            for j in range(count):
                k = (j+1)%count
                faces.append((row+j,row+k,row+k+count,row+j+count))
                colors.append(2 if mossed and .55<sin(angles[j]+i*.111) and rng.random()>.37 else int(j%5==0))
    outer.add(vertices,faces,colors)
    for end in (0,len(points)-1):
        perimeter = vertices[end*count:(end+1)*count]
        center = points[end]
        rows = []
        for ring in (.13,.26,.37,.49,.57,.71,.79,.91,1):
            rows.extend(center+((p-center)*ring)+UP*.008*cos(j*.78)*ring for j,p in enumerate(perimeter))
        faces = [tuple(range(count))]
        for ring in range(8):
            row = ring*count
            faces.extend((row+j,row+(j+1)%count,row+(j+1)%count+count,row+j+count) for j in range(count))
        if end:
            faces = [tuple(reversed(face)) for face in faces]
        grain.add(rows,faces,[1]+[finish for finish in (2,0,1,0,2,0,1,2) for _ in range(count)])


def polypore(parts, root, direction, spread, height):
    center = Vector(root)
    ray = Vector((cos(direction),sin(direction),0))
    side = ray.cross(UP)
    angles = [-1.42+i*2.84/15 for i in range(16)]
    vertices = []
    for r in (.08,.40,.56,.70,.86,1):
        for i,a in enumerate(angles):
            shape = r*(1+.061*cos(6*a)+.027*sin(17*a))
            vertices.append(center+(ray*cos(a)*spread+side*sin(a)*spread*1.15)*shape+
                            UP*(height*(1-r*r)-.016*r*cos(i*.81)))
    faces = [(i*16+j,(i+1)*16+j,(i+1)*16+j+1,i*16+j+1) for i in range(5) for j in range(15)]
    finish = [band for band in (0,1,0,1,2) for _ in range(15)]
    underside = len(vertices)
    for j in range(16):
        vertices.append(vertices[80+j]-UP*.024)
        if j:
            faces.append((80+j,80+j-1,underside+j-1,underside+j))
            finish.append(2)
    vertices.append(center-UP*.017)
    faces.extend((underside+16,underside+j,underside+j+1) for j in range(15))
    finish.extend([3]*15)
    parts.add(vertices,faces,finish)


def driftwood_bank():
    roots = MeshParts([bark,deep_bark,mosses[1]])
    grain = MeshParts(pith)
    fungi = MeshParts(shelves)
    ground = MeshParts(stones)
    mosses_mesh = MeshParts(mosses)
    grasses = MeshParts(greens)
    fern = MeshParts([fern_green,fern_tip])
    trunk = [(-1.66,.31,.188),(-1.36,.21,.249),(-.91,.18,.328),(-.45,.036,.399),
             (.09,-.059,.383),(.61,-.021,.338),(1.075,.08,.271),(1.35,.29,.213)]
    exposed_wood(roots,grain,trunk,[.15,.188,.24,.275,.253,.187,.136,.111],1324,True)
    branches = [([(-.69,.091,.38),(-.43,-.33,.30),(-.58,-.61,.22),(-.88,-.86,.098)],[.15,.112,.083,.033]),
                ([(-.48,.12,.385),(-.11,.39,.41),(.14,.67,.43),(.43,.89,.57)],[.158,.105,.062,.039]),
                ([(.45,-.043,.36),(.53,-.38,.43),(.78,-.60,.63)],[.112,.077,.044]),
                ([(-1.25,.237,.27),(-1.34,.59,.19),(-1.47,.76,.112)],[.089,.059,.018])]
    for index,(path,radii) in enumerate(branches):
        exposed_wood(roots,grain,path,radii,612+index,index!=2)
    for i,(x,y,h,w) in enumerate(((-1.18,-.055,.364,.12),(-.95,-.065,.312,.151),(-.83,-.070,.449,.13),
                                 (-.26,-.228,.365,.214),(-.15,-.222,.243,.114),(.04,-.247,.299,.173),
                                 (.17,-.246,.42,.10),(.73,-.214,.259,.11),(.86,-.11,.306,.151))):
        polypore(fungi,(x,y,h),-pi/2+cos(i)*.49,w,.053+(i%3)*.018)
    for i,(x,y,sx,sy,h) in enumerate(((-1.29,.52,.56,.32,.18),(-.63,.27,.66,.45,.14),
                                     (.07,-.28,.55,.46,.14),(.90,.28,.49,.46,.20),(1.27,-.19,.43,.37,.10))):
        stone(ground,(x,y,0),(sx,sy,h),190+i,True)
        moss(mosses_mesh,(x,y,h*.93),sx*.63,sy*.58,29,321+i)
        grass_tuft(grasses,106+i,Vector((x+.29,y+.16,0)),.35+i*.05,9,i%3)
    for j,(base,size) in enumerate(((Vector((-1.17,-.55,.083)),.69),(Vector((.95,.35,.12)),.58),
                                    (Vector((.30,.57,.12)),.47))):
        for i in range(7):
            a = i*2.399963+j*.7
            ray = Vector((cos(a),sin(a),0))
            side = ray.cross(UP)
            reach = size*(.43+.053*i)
            tips = [base+ray*reach*(t/8)**1.35+UP*size*(1.33*t/8-.68*(t/8)**2) for t in range(9)]
            tube(fern,tips,[.014-.0014*t for t in range(9)],5,0)
            for k,p in enumerate(tips[1:-1],1):
                spread = size*.28*sin(pi*k/8)
                for s in (-1,1):
                    leaf(fern,p,(side*s+ray*.42-UP*.13)*spread,spread*.24,(i+k)%2,.015)
    roots.finish('Spiraling fractured alder bark and moss in deep fissures')
    grain.finish('Exposed growth rings on broken alder roots',False)
    fungi.finish('Layered amber polypore shelves with pale undersides')
    ground.finish('Partially buried water-worn rock')
    mosses_mesh.finish('Spreading mats of creek moss')
    grasses.finish('Sedge tucked between weathered roots')
    fern.finish('Fronds with individually folded fern pinnae')


def ellipsoid(name, at, radii, finish, segments=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=8,radius=1,location=at)
    obj = bpy.context.object
    obj.name, obj.scale = name,radii
    obj.data.materials.append(finish)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def wing(side, is_hind, pivot, accent):
    outline = [(0,0),(.032,-.017),(.070,-.027),(.128,-.033),(.181,-.022),
               (.202,-.008),(.202,.009),(.182,.026),(.135,.037),(.086,.032),(.031,.017)]
    p = Vector(pivot)
    def edge(u,v):
        return p+Vector((side*u*(.92 if is_hind else 1),v+u*(.27 if is_hind else -.13),.013*sin(pi*u/.216)))
    perimeter = [edge(u,v) for u,v in outline]
    veins_mesh = MeshParts([vein,accent,pale])
    center = [edge(.025,.001),edge(.073,.003),edge(.125,.002),edge(.173,.002),edge(.198,-.002)]
    skin = MeshParts([membrane,wing_smoke])
    verts = perimeter+[edge(.082,.004)]
    skin.add(verts,[(11,i,(i+1)%11) if side>0 else (i,11,(i+1)%11) for i in range(11)],
             [1 if i in (4,5,6) else 0 for i in range(11)])
    skin.finish('Gossamer wing membrane')
    tube(veins_mesh,perimeter+[perimeter[0]],[.0011]*12,5,0)
    tube(veins_mesh,center,[.0023,.0016,.0014,.0012,.0009],5,2)
    for i,tip in enumerate(perimeter[2:-1]):
        fork = center[min(3,int(i*.59)+1)]
        mid = fork.lerp(tip,.60)+Vector((side*.008,0,.0016))
        tube(veins_mesh,[fork,mid,tip],[.0010,.00085,.00058],4,0)
        if i in (3,4,5,6):
            tipline = mid.lerp(tip,.53)
            tube(veins_mesh,[tipline,tipline+Vector((side*.009,.007,-.0002))],[.00067,.00058],4,2)
    patch = [edge(.153,-.029),edge(.173,-.028),edge(.174,-.020),edge(.153,-.022)]
    veins_mesh.add(patch,[(0,1,2,3)] if side>0 else [(3,2,1,0)],1)
    veins_mesh.finish('Fine branching wing veins and opaque pterostigma')


def damselfly(name, point, accent, eye_color, poses, offset):
    before = set(bpy.context.collection.objects)
    body = MeshParts([chitin,accent,pale])
    ellipsoid('Sculpted chitin thorax',(0,-.011,0),(.021,.034,.020),chitin)
    ellipsoid('Domed damselfly head',(0,-.047,.005),(.026,.015,.019),accent)
    tube(body,[(0,.009,0),(0,.052,-.004),(0,.119,-.007),(0,.177,-.009),(0,.213,-.014)],
         [.014,.010,.008,.0064,.0048],9,0)
    for i in range(8):
        y = .044+i*.0226
        at = Vector((0,y,-.0035-i*.0014))
        tube(body,[at,at+Vector((0,.006,0)),at+Vector((0,.014,-.001))],
             [.009-i*.00059,.010-i*.00064,.008-i*.00052],9,1 if i in (0,1,4,6,7) else 2)
    for side in (-1,1):
        ellipsoid('Reflective compound eye',(side*.020,-.052,.010),(.014,.012,.012),eye_color)
        tube(body,[(side*.013,-.058,.014),(side*.019,-.071,.022),(side*.022,-.079,.021)],
             [.0018,.0014,.0009],5,0)
        for i in range(3):
            y = -.031+i*.018
            tube(body,[(side*.009,y,-.007),(side*.025,y+.005,-.024),(side*.020,y+.016,-.035),
                       (side*.016,y+.021,-.038)],[.0026,.0021,.0015,.0009],5,0)
    body.finish('Ringed abdomen, dark tarsi and threadlike antennae')
    parent = model.anchor(name+'Body',(0,0,0))
    model.attach(parent,[obj for obj in bpy.context.collection.objects if obj not in before and obj != parent])
    wings = []
    for side,side_name in ((-1,'Left'),(1,'Right')):
        for hind,wing_name in ((False,'Fore'),(True,'Hind')):
            pivot = (side*.016,-.019 if not hind else .013,.006)
            joint = model.component(name+side_name+wing_name,pivot,lambda: wing(side,hind,pivot,accent))
            joint.parent = parent
            wings.append((joint,side,hind))

    locations, rotations = [], []
    wing_keys = [[] for _ in wings]
    rest = Vector(point)
    for frame in range(1,242):
        time = (frame-1)/24
        for (start,a,azimuth), (end,b,next_yaw) in zip(poses,poses[1:]):
            if time <= end:
                t = max(0,(time-start)/(end-start))
                smooth = t*t*(3-2*t)
                at = Vector(a).lerp(Vector(b),smooth)
                yaw = azimuth+smooth*((next_yaw-azimuth+pi)%tau-pi)
                break
        strength = min(1.,max(0.,at.z*5))
        at.z += sin(time*tau*1.71+offset)*.046*strength
        locations.append((frame,rest+at))
        rotations.append((frame,(.13*sin(time*tau*.9)*strength,
                                 .19*cos(time*tau*.71+offset)*strength,yaw)))
        for index,(joint, side, hind) in enumerate(wings):
            phase = time*tau*(5.9+.23*sin(time*.5))+offset-(.78 if hind else 0)
            flap = strength*(.58*sin(phase)+.12*sin(phase*2)+.055)
            settle = 1.39*(1-strength)
            wing_keys[index].append((frame,(.052*sin(phase)*strength,-side*(flap+settle),side*(.03+(.22 if hind else .14)*(1-strength)))))
    model.keys(parent,'location',locations)
    model.keys(parent,'rotation_euler',rotations)
    for (joint,_,_),values in zip(wings,wing_keys):
        model.keys(joint,'rotation_euler',values)


def pool():
    rock = MeshParts(stones)
    shoots = MeshParts(greens)
    stems = MeshParts([greens[0],greens[1],seed_head])
    for i,(x,y,w,d,h) in enumerate(((-.32,-.30,.38,.28,.166),(.11,-.36,.51,.36,.153),
                                    (.36,.28,.36,.30,.157),(-.46,.30,.25,.29,.129),(.01,.19,.42,.30,.123))):
        stone(rock,(x,y,0),(w,d,h),380+i,True)
        grass_tuft(shoots,999+i,Vector((x-.04,y+.12,.022)),.38+.048*i,8,i%3)
    rock.finish('Small riparian perch stones with damp mineral seams')
    shoots.finish('Low sedge beneath the damselfly perches')
    first = (-.25,-.265,.565)
    second = (.288,.228,.695)
    for j,top in enumerate((first,second)):
        for i in range(3):
            x,y,h = top
            shift = (i-1)*.151
            end = Vector((x+shift,y+.085*abs(i-1),h-.16*abs(i-1)))
            start = Vector((end.x+.08,end.y+.020,0))
            tube(stems,[start,start.lerp(end,.45)+Vector((.072,.031,0)),end-UP*.04,end+UP*.043],
                 [.012,.010,.006,.003],6,0)
            tube(stems,[end-UP*.050,end-UP*.029,end+UP*.004,end+UP*.017],
                 [.006,.014,.011,.002],7,2)
    stems.finish('Jointed sedge perches with tapered ochre seed heads')
    zero = (0,0,0)
    damselfly('Azure',first,azure,azure_eye,
        [(0,zero,-.36),(.68,zero,-.36),(1.56,(-.32,-.08,.42),-.69),
         (2.59,(-1.17,-.47,.52),-1.24),(3.37,(-1.82,-.14,.45),-1.72),
         (4.52,(-1.63,.60,.34),2.58),(5.28,(-.90,.61,.62),1.68),
         (6.33,(-1.09,.11,.75),-.23),(7.30,(-.27,.30,.35),1.55),
         (8.15,zero,-.36),(10,zero,-.36)],0.)
    damselfly('Citrine',second,citrine,citrine_eye,
        [(0,zero,.56),(1.19,zero,.56),(2.00,(-.29,.11,.31),-1.38),
         (2.88,(-.83,.47,.51),-1.62),(3.73,(-1.39,.81,.67),-1.25),
         (4.57,(-1.67,1.26,.52),-2.25),(5.52,(-1.27,.89,.40),.31),
         (6.56,(-.77,1.21,.48),1.90),(7.46,(-.28,.50,.30),.99),
         (8.67,zero,.56),(10,zero,.56)],1.02)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = kit.material
    stones = [mat('Light mineral pre-cast material','7E857D',.86),mat('Wet mineral bedding','62726E',.75),
              mat('Velvet moss covering creek stones','58724B',.89)]
    mosses = [mat('Feather moss sprigs '+str(i),color,.86) for i,color in enumerate(('718854','9CA45B','536F42'))]
    greens = [mat('Rain garden reed Alder '+str(i),color,.80) for i,color in enumerate(('59773E','708F4D','88A456'))]
    flowers = [mat('Meadow petal Alder iris '+str(i),color,.59) for i,color in enumerate(('DFB44B','EED47A','C77832','F6D15A'))]
    amber = mat('Copper filament in iris throat','966337',.64)
    ochre = mat('Fine golden iris vein','B98037',.58)
    bark = mat('Riven alder bark','836152',.79)
    deep_bark = mat('Deep wet grain in alder bark','483B34',.85)
    pith = [mat('Fractured wood ring '+str(i),color,.79) for i,color in enumerate(('BA8D67','D5B181','9F7248'))]
    shelves = [mat('Bracket mushroom ring '+str(i),color,.72) for i,color in enumerate(('996D4F','CB9B6D','E8BE83','C5A077'))]
    fern_green = mat('LUMA fern pinnate Alder fern','557C40',.70)
    fern_tip = mat('LUMA fern pinnate Alder shoot','80A956',.70)
    seed_head = mat('Sedge seed husk','AD8753',.81)
    chitin = mat('Damselfly deep blue and umber chitin','253937',.32,.14)
    azure = mat('Damselfly metallic cobalt enamel','3AADD1',.31,.35)
    azure_eye = mat('Damselfly graduated ocean compound eye','2C6E79',.21,.27)
    citrine = mat('Damselfly burnished lemon enamel','CEBB4F',.33,.32)
    citrine_eye = mat('Damselfly sea-green compound eye','526F3E',.23,.29)
    vein = mat('Damselfly pale slate wing vein','668684',.38,.12)
    pale = mat('Longitudinal silvery wing seam and tail band','B8D3BE',.34,.18)
    membrane = mat('Clear dew-blue damselfly membrane','B1DCEE',.27,.06)
    wing_smoke = mat('Frosted distal damselfly membrane','7FBFDE',.31,.08)
    for finish,alpha in ((membrane,.38),(wing_smoke,.62)):
        finish.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value = alpha
        finish.surface_render_method = 'DITHERED'
    scene = bpy.context.scene
    scene.name, scene.render.fps, scene.frame_end = 'Alder backwater',24,241
    assemblies = [model.assembly('alder-iris-bank',iris_bank,(.40,1.43,0)),
                  model.assembly('alder-driftwood-bank',driftwood_bank,(-.89,-.68,0)),
                  model.assembly('alder-damselfly-pool',pool,(.82,-1.0,0))]
    meadow.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((-.15,.30,.34))
    scene.camera.location = (4.1,-8.2,5.58)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 6.55
    scene.render.resolution_x, scene.render.resolution_y = 1550,1110
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'alder-backwater.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        meadow.surface_materials.dress(bpy.data.materials)
        scene.frame_set(58)
        scene.render.filepath = args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            for collection,_,_ in assemblies[:2]:
                collection.hide_render = True
            scene.frame_set(56)
            body = bpy.data.objects['AzureBody'].matrix_world
            focus = body @ Vector((0,.06,.005))
            scene.camera.location = focus+Vector((-.66,-.39,1.10))
            scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale = .62
            scene.render.filepath = args[1]
            bpy.ops.render.render(write_still=True)
