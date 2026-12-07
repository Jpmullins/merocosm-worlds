"""Author the interchangeable ceramic waterworks for the LUMA nursery."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import atan2, cos, hypot, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_nursery_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube, bead = model.equipment.tube, model.equipment.bead

HALF = loads((ROOT/'src/shared/luma-nursery-rill.json').read_text())['cell'] / 2
WATERLINE = .354
PROFILE = [
    (-.677,.13),(-.646,.252),(-.586,.462),(-.552,.518),(-.494,.534),
    (-.424,.523),(-.393,.473),(-.362,.362),(-.300,.278),(-.232,.253),
    (.232,.253),(.300,.278),(.362,.362),(.393,.473),(.424,.523),
    (.494,.534),(.552,.518),(.586,.462),(.646,.252),(.677,.13),
]


def arm(start, end, divisions=12):
    x,z = start
    u,v = end
    length = hypot(u-x,v-z)
    return [(x+(u-x)*i/divisions,z+(v-z)*i/divisions,(v-z)/length,-(u-x)/length,1)
            for i in range(divisions+1)]


def bend():
    return [(HALF*(1-cos(a)),HALF*(sin(a)-1),cos(a),-sin(a),1)
            for a in (pi*i/64 for i in range(33))]


def at(row, u, h):
    x,z,nx,nz,width = row
    return (x+u*nx*width,-z-u*nz*width,h)


def strip(name, path, profile, material, closed=False):
    vertices = [at(row,u,h) for row in path for u,h in profile]
    count = len(profile)
    faces = []
    for j in range(len(path)-1):
        for i in range(count if closed else count-1):
            side = (i+1)%count
            faces.append((j*count+i,(j+1)*count+i,(j+1)*count+side,j*count+side))
    if closed:
        faces.extend([tuple(range(count)),tuple(reversed(range(len(vertices)-count,len(vertices))))])
    obj = kit.mesh(name,vertices,faces,material)
    if closed:
        for face in obj.data.polygons:
            face.use_smooth = len(face.vertices) == 4
    return obj


def surface(path, offset=0):
    profile = [(u,WATERLINE) for u in (-.355,-.285,-.178,0,.178,.285,.355)]
    pane = strip('Continuous water surface with downstream UVs',path,profile,water)
    length = [offset]
    for a,b in zip(path,path[1:]):
        length.append(length[-1]+hypot(a[0]-b[0],a[1]-b[1]))
    uv = pane.data.uv_layers.new(name='Downstream coordinates')
    for loop in pane.data.loops:
        row,col = divmod(loop.vertex_index,len(profile))
        uv.data[loop.index].uv = (col/(len(profile)-1),1-length[row])
    return pane


def shell(path):
    strip('Continuous cast porcelain and glazed channel',path,PROFILE,pearl,True)
    for face in (-1,1):
        lip = [(face*u,h) for u,h in ((.416,.528),(.461,.541),(.519,.538),(.564,.504),(.591,.432))]
        if face < 0:
            lip.reverse()
        strip('Milled celadon coping',path,lip,celadon)
        tube('Champagne alloy line below the glazed coping',[at(row,.588*face,.439) for row in path[1:-1]],.015,bronze)
    strip('Jade glazed floor and inner walls',path,
          [(u*.993,h+.007) for u,h in PROFILE[6:14]],jade)
    surface(path)


def foundation(name, width, depth=2*HALF):
    slab(name,0,0,.061,width,depth,.122,.142,stone)
    slab('Inset elastomer bed',0,0,.119,width-.054,depth-.054,.045,.119,dark)


def badge(name, x, z, angle=0):
    plaque = slab('Rounded plant-service enamel plaque',x,-z,.118,.43,.237,.060,.067,dark)
    plaque.rotation_euler.z = angle
    inscription = letters(name,x,-z-.041,.150,.085,pearl)
    if angle:
        center = Vector((x,-z,.150))
        relative = inscription.location-center
        rotation = Vector((0,0,angle))
        from mathutils import Euler
        turn = Euler(rotation).to_matrix()
        inscription.location = center+turn@relative
        inscription.rotation_euler.z += angle
    for direction in (-1,1):
        dx = direction*.176*cos(angle)
        dy = direction*.176*sin(angle)
        disc('Flush screw in the service plaque',(x+dx,-z+dy,.153),.013,.006,bronze)


def curb_fittings(path, rows):
    for row_index in rows:
        row = path[row_index]
        for side in (-1,1):
            disc('Recessed glaze inspection stud',at(row,side*.501,.545),.029,.017,bronze)
            disc('Nylon center of inspection stud',at(row,side*.501,.557),.011,.006,dark)


def straight():
    foundation('Pale limestone sill',1.58)
    path = arm((0,-HALF),(0,HALF))
    shell(path)
    curb_fittings(path,(2,6,10))
    for side in (-1,1):
        for z in (-.80,.80):
            slab('Ice-resistant retaining shoe',side*.697,-z,.157,.148,.288,.168,.040,celadon)
            disc('Stone anchor pin',(side*.737,-z,.248),.021,.016,bronze)


def elbow():
    foundation('Square service paver under the curved rill',2*HALF)
    path = bend()
    shell(path)
    curb_fittings(path,(5,16,27))
    # Radial weep grating in the outside service apron.
    for i in range(10):
        a = .22+i*.108
        x,z = HALF-2.35*cos(a),-HALF+2.35*sin(a)
        bar = box('Rounded radial inspection grille bar',(x,-z,.152),(.312,.040,.045),bronze,.013)
        bar.rotation_euler.z = a
    badge('BEND',-.98,.91)


def divider():
    foundation('Limestone fork apron',2*HALF)
    # A full-width floor under the two outlet arms; both feed the same shallow chamber.
    main = arm((-HALF,0),(HALF,0),24)
    strip('Satin liner in the fork chamber',main,[(-.431,.259),(.431,.259)],jade)
    incoming = arm((0,-HALF),(0,-.443))
    shell(incoming)
    curb_fittings(incoming,(2,8))
    strip('Continuous outer wall across both outlets',main,PROFILE[:9],pearl,True)
    strip('Glazed outlet wall crest',main,[(-.575,.479),(-.520,.536),(-.461,.541),(-.415,.527)],celadon)
    # The south coping stops at the mouth of the incoming channel.
    for start,end in (((-HALF,0),(-.440,0)),((.440,0),(HALF,0))):
        lip = arm(start,end)
        strip('Returned wall around the feed mouth',lip,PROFILE[11:],pearl,True)
        strip('Celadon feed-mouth coping',lip,[(.414,.526),(.462,.541),(.520,.538),(.576,.473)],celadon)
    for side in (-1,1):
        outlet = arm((0,0),(side*HALF,0))
        surface(outlet,HALF)
        for x in (.86,1.18):
            disc('Rim stud at the service fork',(side*x,-.495,.552),.027,.012,bronze)
    patch = arm((0,-.443),(0,-.355),3)
    surface(patch,HALF-.443)
    # The bronze prow diverts the current and makes the branch legible from above.
    outline = [(-.162,.385),(-.134,.126),(0,-.175),(.134,.126),(.162,.385)]
    kit.mesh('Sculpted fork splitter with rounded nose',
                   [(x,-z,h) for h in (.259,.443) for x,z in outline],
                   [(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],
                   apricot,.032)
    badge('SPLIT',0,.962)


def cistern():
    foundation('Insulated cistern foundation',2.03)
    # A backwash tank feeds a single standard channel at its forward edge.
    tank_z = -.421
    for label,h,w,d,t,material in [
        ('Enameled tank foot',.177,1.82,1.70,.168,celadon),
        ('Seamless pearl storage tank',.806,1.75,1.63,1.226,pearl),
        ('Cistern shoulder gasket',1.314,1.791,1.653,.085,dark),
        ('Milled celadon tank lid',1.415,1.84,1.715,.202,celadon),
        ('Porcelain lid escutcheon',1.520,.910,.954,.051,pearl),
    ]:
        slab(label,0,-tank_z,h,w,d,t,.268 if w>1 else .165,material)
    for s in (-1,1):
        for j in range(8):
            y = -tank_z-.48+j*.138
            box('Ribbed shroud around the tank',(s*.873,y,.838),(.068,.060,.843),celadon,.024)
        tube('Protected copper line on the valve panel',
             [(s*.63,-.438,.602),(s*.645,-.449,.942),(s*.607,-.449,1.151),(s*.483,-.451,1.173)],.035,bronze)
    slab('Dark recessed gauge panel on the cistern',0,-.436,1.091,.872,.086,.267,.039,dark)
    letters('CISTERN',0,-.487,1.093,.118,pearl)
    for index in range(7):
        box('Etched scale mark',(index*.071-.213,-.488,.991),(.033,.014,.021),bronze if index<5 else apricot,.004)
    for x in (-.654,.654):
        disc('Lid anchor boss',(x,-tank_z,1.529),.092,.071,bronze)
        disc('Ceramic hardware cap',(x,-tank_z,1.571),.043,.025,pearl)
    disc('Pressure relief collar',(0,.51,1.587),.139,.091,bronze)
    tube('Downturned pressure relief vent',[(0,.51,1.617),(0,.51,1.767),(0,.515,1.790),(0,.663,1.797),(0,.712,1.739)],.051,celadon)
    tube('Gooseneck brass spill tube',[(0,-.415,.789),(0,-.560,.789),(0,-.635,.733),(0,-.682,.566)],.094,bronze)
    lower_bowl = arm((0,.274),(0,HALF))
    shell(lower_bowl)
    curb_fittings(lower_bowl,(4,10))
    # Asset-space UVs on the falling water as on every part of the rill.
    flow = kit.mesh('Short sheet pouring into the rill',
                    [(-.063,-.679,.562),(-.088,-.742,.357),(.088,-.742,.357),(.063,-.679,.562)],
                    [(0,1,2,3)],water)
    flow_uv = flow.data.uv_layers.new(name='Downstream coordinates')
    for loop,coords in zip(flow_uv.data,((0,1),(0,.8),(1,.8),(1,1))):
        loop.uv = coords


def sluice():
    foundation('Edge-set limestone maintenance plinth',1.72)
    path = arm((0,-HALF),(0,HALF))
    shell(path)
    curb_fittings(path,(1,4,8,11))
    for side in (-1,1):
        slab('Glazed end of the sluice upright',side*.598,0,.635,.213,.421,.748,.077,celadon)
        box('Exposed guideway for the rising blade',(side*.465,-.016,.738),(.082,.155,.756),bronze,.018)
        for angle in range(4):
            disc('Large guide-frame bolt',(side*.596+(angle%2-.5)*.109,(angle//2-.5)*.233,1.014),.031,.029,dark)
        tube('Isolated apricot grab rail on the guide post',[(side*.708,-.142,.681),(side*.778,-.118,.741),
             (side*.793,.114,.740),(side*.708,.157,.683)],.029,apricot)
    slab('Cast upper bridge across the guide posts',0,0,1.043,1.435,.359,.153,.074,pearl)
    slab('Enamel service designation',0,-.181,1.051,.478,.055,.117,.026,dark)
    letters('SLUICE',0,-.214,1.047,.079,pearl)
    disc('Brass bearing for the acme thread',(0,0,1.141),.123,.104,bronze)

    def lift():
        slab('Counterweighted ceramic sluice blade',0,0,.474,.937,.111,.413,.048,celadon)
        box('Crease-seal edge under the sluice blade',(0,0,.273),(.745,.089,.046),dark,.012)
        for x in (-.304,0,.304):
            box('Swaged reinforcement down the blade',(x,-.060,.469),(.064,.037,.302),pearl,.017)
        disc('Visible acme-thread shaft',(0,0,.937),.047,.637,bronze)
        spiral = [(.055*cos(i*tau/10),.055*sin(i*tau/10),.702+i*.0047) for i in range(138)]
        tube('Machined acme thread lifting the blade',spiral,.014,bronze)

    def handwheel():
        h = 1.302
        tube('Champagne bronze handwheel rim',[(.251*cos(a),.251*sin(a),h) for a in
             (tau*i/64 for i in range(65))],.034,bronze)
        disc('Dark enamel handwheel hub',(0,0,h),.095,.081,dark)
        for index in range(5):
            a = tau*index/5
            tube('Cast handwheel spoke',[(.064*cos(a),.064*sin(a),h-.013),(.148*cos(a),.148*sin(a),h),
                    (.238*cos(a),.238*sin(a),h)],.020,bronze)
        disc('Apricot rotating handle',(.251,0,h+.066),.057,.153,apricot)

    blade = model.component('RillGateLift',(0,0,0),lift)
    wheel = model.component('RillDriveWheel',(0,0,0),handwheel)
    model.keys(blade,'location',[(1,(0,0,0)),(9,(0,0,0)),(54,(0,0,.251)),(76,(0,0,.251)),(111,(0,0,0)),(121,(0,0,0))])
    model.keys(wheel,'rotation_euler',[(1,(0,0,0)),(9,(0,0,0)),(54,(0,0,1.78*pi)),
               (76,(0,0,1.78*pi)),(111,(0,0,0)),(121,(0,0,0))])
    blade.animation_data.action.name = 'Raise and reseat the ceramic blade'
    wheel.animation_data.action.name = 'Turn the brass handwheel'


def plant(x,z,count,seed):
    for i in range(count):
        angle = i*2.39996+seed
        height = .19+.39*(.5+.5*sin(i*4.123+seed))
        spread = .088+.241*(.5+.5*cos(i*3.1+seed))
        width = .017+.024*(.5+.5*sin(i*7.1))
        root = (x+.081*cos(angle),-z+.100*sin(angle))
        vertices = []
        for step in range(7):
            t = step/6
            a = angle+t*.53
            center = (root[0]+spread*cos(angle)*t**1.66,root[1]+spread*sin(angle)*t**1.66,.316+height*t-.090*t**5)
            for side in (-1,0,1):
                w = side*max(.015,sin(pi*t))**.68*width
                vertices.append((center[0]-w*sin(a),center[1]+w*cos(a),center[2]+abs(w)*.35))
        blade = kit.mesh('Bent aquatic reed blade',vertices,
              [(j*3+k,j*3+k+1,(j+1)*3+k+1,(j+1)*3+k) for j in range(6) for k in range(2)], greens[i%len(greens)])
        blade.modifiers.new('Natural blade thickness','SOLIDIFY').thickness = .004
    for i in range(3):
        alpha = i*2.27+seed
        dx,dz = .12*cos(alpha),.12*sin(alpha)
        h = .70+.14*sin(seed+i)
        tube('Fine curved reed flower stem',[(x,-z,.33),(x+dx*.38,-z+dz*.36,.61),(x+dx,-z+dz,h)],.010,greens[1])
        seedhead = bead('Ochre reed flower cluster',(x+dx,-z+dz,h+.047),(.024,.022,.070),gold)
        seedhead.rotation_euler.y = dx*2


def reed_bed():
    foundation('Planted bed perimeter in honed limestone',2.36)
    path = [(0,-HALF+i*.213,1,0,w) for i,w in enumerate(
            (1,1,1.04,1.24,1.48,1.58,1.59,1.61,1.58,1.50,1.37,1.13,1.0))]
    shell(path)
    slab('Porcelain end dam and reed root wall',0,-1.159,.340,1.345,.284,.399,.112,pearl)
    slab('Celadon glazed cap above the reed outfall',0,-1.169,.531,1.339,.291,.068,.105,celadon)
    for j,(x,z) in enumerate(((-.37,-.374),(.48,-.13),(-.45,.195),(.32,.48),(-.27,.81),(.32,.982))):
        plant(x,z,9+j%3,j*.71)
        for i in range(5):
            a = i*2.4+j
            stone_x,stone_z = x+cos(a)*(.09+.041*i),z+sin(a)*(.077+.016*i)
            cobble = bead('Rounded nursery filter gravel',(stone_x,-stone_z,.287),
                          (.089,.058,.074 if i%3==0 else .051),gravel[i%3])
            cobble.rotation_euler.z = a
    for side in (-1,1):
        for j in range(5):
            slab('Glazed moisture indicator insert',side*1.043,-(.167+j*.132),.158,.098,.084,.047,.028,apricot if j==4 else celadon)
    badge('REEDS',.815,-.856,tau/4)


def make_materials():
    rgb = kit.material
    global pearl, celadon, jade, water, stone, bronze, dark, apricot, greens, gravel, gold
    pearl = rgb('Warm porcelain composite','F1EBDD',.32,.13)
    celadon = rgb('Milled celadon ceramic','88B7A6',.31,.16)
    jade = rgb('Glazed nursery trough lining','568D7E',.38,.13)
    water = rgb('LUMA nursery rill water','54B8B3',.162,.18)
    stone = rgb('Limestone composite in warm gray','CFC4AF',.72,.02)
    bronze = rgb('Brushed champagne alloy','CEAE79',.31,.65)
    dark = rgb('Deep graphite glide rails','33484B',.63,.17)
    apricot = rgb('Apricot enamel at the lock gate','E8A281',.37,.12)
    greens = [rgb('Rain garden reed '+name,color,.67) for name,color in
              [('jade','386C56'),('sage','70965C'),('new growth','95AF66'),('river mint','537D54')]]
    gravel = [rgb('Water-rounded gravel '+name,color,.56) for name,color in
              [('rose','B99174'),('clay','D0BEA1'),('silver','868D86')]]
    gold = rgb('Bronze-green reed blossom','B09658',.74)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_materials()
    scene = bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps = 'LUMA Nursery Waterworks',121,24
    pieces = [('cistern',cistern,(-2.41,2.35,0)),('straight',straight,(0,2.35,0)),
              ('elbow',elbow,(2.50,2.35,0)),('divider',divider,(-2.95,-2.35,0)),
              ('sluice',sluice,(0,-2.35,0)),('reed-bed',reed_bed,(2.59,-2.35,0))]
    assemblies = [model.assembly('nursery-rill-'+name,builder,position) for name,builder,position in pieces]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus = Vector((0,0,.30))
    scene.camera.location = (-7.1,-11.6,10.2)
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 12.1
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'nursery-rill.blend'),compress=True)
