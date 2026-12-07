"""Standard-height promenade surfaces, shelter, junction and sloped landing."""

from json import loads
from math import cos, pi, sin
from pathlib import Path


SPEC = loads((Path(__file__).resolve().parents[2]/'src/shared/luma-walkways.json').read_text())
PORTS = SPEC['ports']
NAMES = ('walkway-straight', 'walkway-corner', 'walkway-canopy', 'walkway-junction', 'walkway-landing')


def recipes(model, palette):
    kit, box, disc, slab = model.kit, model.box, model.disc, model.slab
    tube = model.equipment.tube
    ivory, stone, jade, dark, brass, amber, light, wood, paving, solar = palette
    roof_blue = kit.material('Opaline solar canopy interlayer', '94B9B9', .32, .19)
    chip = kit.material('Honed cool limestone paving mark', 'BAC7BD', .58, .04)

    def cast(name, outline, material, bottom, top, edge=.018):
        return kit.extrusion(name, outline, top-bottom, material, lambda x,y,z:(x,y,(top+bottom)/2+z),edge)

    def slab_rails(*paths):
        for path in paths:
            tube('Continuous chamfered sea-glass kerb',[(x,y,.253) for x,y in path],.097,jade)
            tube('Brushed hand rail',[(x,y,.763) for x,y in path],.043,brass)
            for index,(x,y) in enumerate(path):
                if index not in (0,len(path)-1) and index%max(1,(len(path)-1)//4):
                    continue
                box('Shaped rail stanchion',(x,y,.499),(.066,.066,.497),jade,.013)
                disc('Stainless footing collar',(x,y,.284),.075,.040,brass)
                box('Frosted tread marker on a rail post',(x,y,.690),(.077,.075,.048),light,.014)

    def joints(z, cap=False, x0=0):
        for x in (-1.17,1.17):
            box('Amber ceramic wayfinding dot',(x+x0,z,.233),(.122,.15,.014),amber,.009)
        for lane in range(13):
            box('Recessed metal landing strip',(x0+(lane-6)*.159,z,.231),(.134,.046,.010),chip if cap else brass,.003)

    def straight(length=4, rails=True):
        for z,height,mat,outline,name in [(.058,.116,dark,(3.2,length,.09),'Mineral load-bearing foundation'),
            (.136,.086,ivory,(3.16,length,.08),'Edge-glazed deck shell'),
            (.198,.074,paving,(3.12,length,.066),'Slip-resistant pale limestone walkway')]:
            slab(name,0,0,z,outline[0],outline[1],height,outline[2],mat)
        for side in (-1,1):
            box('Satin path-edge inlay',(side*1.259,0,.237),(.044,length-.23,.011),jade,.005)
        for idx in range(1,round(length/.80)):
            box('Flush point-jointed tile seam',(0,-length/2+idx*length/round(length/.8),.232),(2.43,.020,.013),chip,.004)
        for edge in (-1,1):
            joints(edge*(length/2-.19))
        if rails:
            path = [ -length/2+.19+i*(length-.38)/4 for i in range(5) ]
            slab_rails([(-1.43,y) for y in path],[(1.43,y) for y in path])

    def corner():
        center = SPEC['corner']
        def arc(radius, steps=24, margin=0):
            return [(center['x'] + radius*cos(pi + margin+i*(pi/2-2*margin)/steps),
                     -(center['z'] + radius*sin(pi + margin+i*(pi/2-2*margin)/steps))) for i in range(steps+1)]
        outline = arc(center['radius']+1.6) + list(reversed(arc(center['radius']-1.6)))
        cast('Curved mineral base poured in one sweep',outline,dark,0,.116)
        cast('Sculpted porcelain turn liner',outline,ivory,.116,.178)
        cast('Curved limestone path surface',outline,paving,.178,.235)
        slab_rails(arc(4.03,32,.043),arc(1.17,32,.095))
        for i in range(1,8):
            theta = pi + i*pi/16
            guide = [(2.1 + r*cos(theta),-(2.1 + r*sin(theta)),.238) for r in (1.36,3.86)]
            tube('Fan-shaped limestone joint',guide,.007,chip)
        joints(-1.93,x0=-.5)
        for edge in (-1,1):
            peg = box('Flush brass turn approach marker',(1.91,.5+edge*.65,.239),(.15,.11,.015),brass,.009)
            peg.rotation_euler.z = pi/2

    def canopy():
        straight(6,False)
        rails = [-2.81,-1.88,0,1.88,2.81]
        slab_rails([(-1.46,y) for y in rails],[(1.46,y) for y in rails])
        def roof_height(x):
            return 3.10 + .28*(1-(abs(x)/1.53)**2.45)

        for y in (-2.51,0,2.51):
            for side in (-1,1):
                tube('Curved porcelain canopy leg',[(side*1.42,y,.245),(side*1.41,y,1.71),(side*1.27,y,2.58),
                    (side*1.49,y,3.103)],.080,ivory)
                box('Plug-in bronze footplate',(side*1.42,y,.303),(.221,.278,.092),brass,.023)
            tube('Continuous transverse canopy rib',[(x,y,roof_height(x)-.027) for x in [-1.49+i*2.98/22 for i in range(23)]],.046,brass)
        for i in range(15):
            x = (i-7)*.195
            top = roof_height(x)
            blade = box('Replaceable laminated photovoltaic roof blade',(x,0,top),(.184,5.36,.040),
                        solar if i%6 in (1,2) else roof_blue if i%2 else ivory,.012)
            blade.rotation_euler.y = (roof_height(x-.018)-roof_height(x+.018))/.036
            for y in (-1.74,-.87,0,.87,1.74):
                if i%6 in (1,2):
                    box('Inset conductive copper cell ribbon',(x,y,top+.021),(.15,.014,.005),brass,.002)
        for side in (-1,1):
            tube('Sealed roof-edge rain collector',[(side*1.53,y,3.113) for y in (-2.70,-2.51,0,2.51,2.70)],.060,jade)
            for y in (-1.27,1.27):
                box('Warm indirect walkway lighting',(side*1.12,y,3.18),(.090,1.99,.043),light,.017)
        for y in (-.96,.96):
            box('Slatted ash rest rail',(-1.15,y,.82),(.354,1.35,.096),wood,.040)
            for dy in (-.42,.42):
                box('Canted mount below rest rail',(-1.26,y+dy,.559),(.16,.126,.435),jade,.027)
            for dx in (-.102,.012,.111):
                box('Raised narrow ash seat board',(-1.15+dx,y,.877),(.079,1.27,.041),wood,.015)

    def junction():
        outline = [(-2.6,2.1),(2.6,2.1),(2.6,-1.1),(1.6,-1.1),(1.6,-2.1),(-1.6,-2.1),(-1.6,-1.1),(-2.6,-1.1)]
        for name,material,lower,upper in [('Cast subgrade',dark,0,.116),('Weather-sealed deck edge',ivory,.116,.174),
            ('Slip-resistant glazed junction pavement',paving,.174,.235)]:
            cast(name,outline,material,lower,upper)
        slab_rails([(-2.42,1.95),(0,1.95),(2.42,1.95)],
            [(-2.42,-.958),(-1.43,-.958),(-1.43,-1.92)], [(2.42,-.958),(1.43,-.958),(1.43,-1.92)])
        for x in (-.604,0,.604):
            box('Perforated seat segment',(x,1.38,.743),(.558,.427,.091),wood,.047)
            box('Jade seat foot',(x,1.38,.470),(.104,.237,.442),jade,.029)
            for i in range(3):
                box('Fine seat water-return groove',(x-.17+i*.171,1.38,.787),(.024,.340,.008),chip,.004)
        for j in range(3):
            for i in range(3):
                box('Ceramic navigation medallion',(i*.137-.137,.30+j*.137,.237),(.104,.104,.010),jade if i==j else chip,.009)
        joints(-1.90)

    def landing():
        cross_sections = [(-point['z'],point['y']) for point in SPEC['landing']]
        vertices = [(x,y,z) for y,top in cross_sections for x,z in [(-1.60,0),(1.60,0),(-1.60,top),(1.60,top)]]
        quads = [(0,1,3,2)]
        for i in range(len(cross_sections)-1):
            a,b = i*4,(i+1)*4
            quads.extend([(a+2,a+3,b+3,b+2),(a,b,b+1,a+1),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)])
        a = 4*(len(cross_sections)-1)
        quads.append((a+1,a,a+2,a+3))
        body = kit.mesh('Continuous low-threshold limestone ramp',vertices,quads,paving,.009)
        body.data.materials.append(ivory)
        for face in body.data.polygons:
            if face.index == 0 or (face.index-1)%4:
                face.material_index = 1
        slab_rails([(-1.43,y) for y in (-1.81,-1.06,-.46,.12)],[(1.43,y) for y in (-1.81,-1.06,-.46,.12)])
        for y,top in cross_sections[1:-1]:
            box('Inset brushed anti-slip tread',(0,y,top+.003),(2.82,.065,.015),brass,.008)
        joints(-1.82,True)

    def with_ports(name, builder):
        def build():
            builder()
            for port in PORTS['luma/'+name]:
                marker = model.anchor('WalkwayPort_'+str(port['face']),(port['x'],-port['z'],SPEC['deckHeight']))
                marker.rotation_euler.z = port['face']*pi/2
        return build

    return {name: with_ports(name, builder) for name,builder in zip(NAMES,(straight,corner,canopy,junction,landing),strict=True)}
