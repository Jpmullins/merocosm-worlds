"""Build the Forum's louver canopy, terrace screen, and crescent garden seat."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(SOURCE))
import surface_materials

spec=spec_from_file_location('luma_forum_shade_modeling',SOURCE/'build-campus-tram.py')
model=module_from_spec(spec)
spec.loader.exec_module(model)
kit=model.kit
box,disc,slab,letters=model.box,model.disc,model.slab,model.letters
tube,bead=model.equipment.tube,model.equipment.bead


def louver_motion(pivot,axis,angle):
    values=[]
    for frame,fraction in ((1,0),(85,1),(109,1),(193,0)):
        rotation=[0,0,0]
        rotation[axis]=angle*fraction
        values.append((frame,tuple(rotation)))
    model.keys(pivot,'rotation_euler',values)


def fastener(name, x, y, z, axis):
    bolt=disc(name,(x,y,z),.032,.023,bronze)
    bolt.rotation_euler[axis]=pi/2
    return bolt


def roof_louver(y,z,index):
    # Sweep each ceramic slat to narrowed round ends and keep its rain seal on the moving edge.
    xs=(-1.677,-1.650,-1.585,-1.470,-1.22,-.69,0,.69,1.22,1.470,1.585,1.650,1.677)
    breadth=(.35,.56,.79,.97,1,1,1,1,1,.97,.79,.56,.35)
    cross=(-1,-.93,-.68,0,.66,.91,1)
    verts=[(x,y+u*.237*w,z+.026*(1-u*u)+.013*cos(pi*x/3.354)-.009*u)
           for x,w in zip(xs,breadth) for u in cross]
    rows=len(cross)
    shell=kit.mesh('Pulled ceramic louver shell',verts,
        [(i*rows+j,(i+1)*rows+j,(i+1)*rows+j+1,i*rows+j+1)
         for i in range(len(xs)-1) for j in range(rows-1)],pearl if index in (0,3,6) else celadon)
    for face in shell.data.polygons:
        face.use_smooth=True
    shell.modifiers.new('Rolled shell gauge','SOLIDIFY').thickness=.057
    for sign in (-1,1):
        strip=[(x,y+sign*.143*w,z-.031-.015*cos(x)) for x,w in zip(xs[2:-2],breadth[2:-2])]
        tube('Continuous ash underside batten',strip,.023,ash)
    rail=[(x,y+.237*w,z-.007) for x,w in zip(xs,breadth)]
    tube('Bronze rolled leading bead',rail,.010,bronze)
    tube('Compressible rain seal on the trailing edge',
         [(x,y-.244*w,z+.014) for x,w in zip(xs,breadth)],.011,graphite)
    for x in (-1.721,1.721):
        shank=disc('Stainless hinge spindle',(x,y,z-.008),.072,.143,bronze)
        shank.rotation_euler.y=pi/2
        box('Keyed graphite spindle shoe',(x,y-.071,z-.016),(.103,.169,.106),graphite,.031)
    if index in (0,3,6):
        tube('Inset apricot panel identifier',[(-1.37,y+.191,z+.019),(-1.03,y+.211,z+.019)],.013,apricot)


def canopy():
    for side in (-1,1):
        slab('Low limestone sill at a portal foot',side*1.655,0,.071,.519,3.86,.142,.212,stone)
        slab('Brushed bronze rebate along the sill',side*1.656,0,.142,.348,3.62,.052,.152,bronze)
        for y in (-1.43,1.43):
            slab('Enameled portal base shoe',side*1.653,y,.224,.354,.422,.158,.123,celadon)
            outline=[(-.166,.236),(.174,.236),(.115,.615),(.085,1.414),
                (.109,2.253),(.217,2.507),(.188,2.699),(-.129,2.753),
                (-.217,2.546),(-.139,2.279),(-.119,1.638),(-.180,.907),(-.211,.453)]
            kit.extrusion('Tapered sculptural porcelain portal post',outline,.268,pearl,
                          lambda x,z,d:(side*1.65+side*x,y+d,z),.057)
            tube('Celadon reinforcement follows the curve of the column',[
                (side*1.744,y+.15,.359),(side*1.734,y+.157,.821),(side*1.721,y+.159,1.605),
                (side*1.741,y+.155,2.239),(side*1.785,y+.147,2.596)],.033,celadon)
            for x in (-.124,.124):
                disc('Fastener through the post base shoe',(side*1.653+x,y,.317),.034,.020,bronze)
        slab('Glazed continuous side beam with concealed actuator',side*1.68,0,2.722,.254,3.64,.244,.112,celadon)
        tube('Thin brushed alloy service edge along the roof beam',
             [(side*1.814,y,2.737) for y in (-1.71,-1.39,1.39,1.71)],.020,bronze)
        for index in range(7):
            y=(index-3)*.473
            fastener('Visible circular louver bearing',side*1.833,y,2.875,1)
            box('Ash-covered rainwater drain passage',(side*1.683,y,2.548),(.163,.108,.087),ash,.022)
    for y in (-1.725,1.725):
        box('Slender bronze cross-tie between the rails',(0,y,2.729),(3.302,.112,.126),bronze,.040)
    for index in range(7):
        y=(index-3)*.473
        z=2.874+.010*index
        pivot=model.component('ForumRoofBlade'+str(index+1),(0,y,z),lambda:roof_louver(y,z,index))
        louver_motion(pivot,0,1.272)


def vane(x, index):
    zs=(.374,.415,.503,.634,.946,1.260,1.573,1.820,2.061,2.134,2.169)
    fullness=(.26,.59,.90,1,1,1,1,1,.90,.57,.28)
    ds=(-1,-.91,-.55,0,.55,.91,1)
    vertices=[(x+d*.199*f,.029*cos(pi*d/2)+.024*sin(pi*(z-.374)/1.80),z)
              for z,f in zip(zs,fullness) for d in ds]
    width=len(ds)
    skin=kit.mesh('Curved terrace privacy vane with a lifted hem',vertices,
        [(j*width+i,(j+1)*width+i,(j+1)*width+i+1,j*width+i+1)
         for j in range(len(zs)-1) for i in range(width-1)],mist if index in (1,4) else celadon if index in (0,5) else pearl)
    for face in skin.data.polygons:
        face.use_smooth=True
    skin.modifiers.new('Coated aluminum rim gauge','SOLIDIFY').thickness=.047
    for side in (-1,1):
        tube('Fine bronze lip rolled over the outer edge',
             [(x+side*.199*f, .023+ .024*sin(pi*(z-.374)/1.8),z)
              for z,f in zip(zs,fullness)],.013,bronze)
    for y in (-.041,.078):
        if index in (2,3):
            for i in range(5):
                z=.679+i*.195
                bar=box('Vent-grain oak inlay inside the central vanes',(x,y,z),(.266,.020,.036),ash,.012)
                bar.rotation_euler.y=-.205
    disc('Vane lower journal',(x,0,.383),.055,.144,bronze)
    disc('Vane upper journal',(x,0,2.157),.053,.136,bronze)


def screen():
    slab('Rounded limestone foot for the low terrace screen',0,0,.068,2.97,.79,.136,.175,stone)
    slab('Drainage joint under the celadon screen beam',0,0,.153,2.825,.545,.090,.163,graphite)
    slab('Honed porcelain bottom rail',0,0,.279,2.831,.316,.186,.103,pearl)
    slab('Sea-glass top rail with the closing linkage inside',0,0,2.306,2.837,.305,.184,.118,celadon)
    for side in (-1,1):
        x=side*1.311
        outline=[(-.075,.300),(.117,.268),(.133,.523),(.121,1.236),(.154,1.921),(.177,2.287),
                 (-.091,2.358),(-.147,2.050),(-.118,1.380),(-.131,.716)]
        kit.extrusion('Soft porcelain screen post',outline,.194,pearl,lambda u,z,d:(x+side*u,d,z),.038)
        tube('Integrated apricot visitor-side handle',[(x-.044,-.089,.817),(x-.043,-.154,.886),
             (x-.041,-.154,1.244),(x-.034,-.088,1.334)],.033,apricot)
        for z in (.512,2.100):
            fastener('Screen pivot cover screw',x,-.111,z,0)
    for index in range(6):
        x=(index-2.5)*.391
        pivot=model.component('ForumSideVane'+str(index+1),(x,0,1.307),lambda:vane(x,index))
        louver_motion(pivot,2,1.414)


def arc_strip(name,x,y,profile,angles,material):
    vertices=[(x+r*cos(a),y+r*sin(a),h) for a in angles for r,h in profile]
    count=len(profile)
    faces=[(j*count+i,(j+1)*count+i,(j+1)*count+(i+1)%count,j*count+(i+1)%count)
           for j in range(len(angles)-1) for i in range(count)]
    faces.extend([tuple(range(count)),tuple(reversed(range(len(vertices)-count,len(vertices))))])
    obj=kit.mesh(name,vertices,faces,material)
    for p in obj.data.polygons:
        p.use_smooth=len(p.vertices)==4


def succulent(x,y,h,seed):
    for i in range(9):
        a=i*2.3999+seed
        spread=.135+.21*(.5+.5*sin(i*3.13+seed))
        height=h+.135+.18*(.5+.5*sin(i*5.21))
        width=.046+.023*sin(seed+i)**2
        vertices=[]
        for j in range(9):
            t=j/8
            radius=spread*t**1.44
            z=h+(height-h)*t+.097*sin(pi*t)
            for side in (-1,0,1):
                w=side*width*max(.015,sin(pi*t))**.61
                vertices.append((x+radius*cos(a)-w*sin(a+.26*t),y+radius*sin(a)+w*cos(a+.26*t),z+abs(w)*.24))
        leaf=kit.mesh('Sculpted succulent leaf with center ridge',vertices,
             [(j*3+k,j*3+k+1,(j+1)*3+k+1,(j+1)*3+k) for j in range(8) for k in range(2)],
             garden[i%len(garden)])
        leaf.modifiers.new('Soft fleshy leaf edge','SOLIDIFY').thickness=.009
    for i in range(3):
        a=seed+i*2.25
        dx,dy=.142*cos(a),.142*sin(a)
        tip=(x+dx,y+dy,h+.37+.09*sin(i+seed))
        tube('Bent garden flower stem',[(x,y,h),(x+dx*.5,y+dy*.42,h+.23),tip],.008,garden[0])
        for petal in range(5):
            p=petal*tau/5
            bead('Blue-violet frost flower',(tip[0]+.019*cos(p),tip[1]+.019*sin(p),tip[2]),
                 (.021,.021,.013),indigo)


def seat():
    slab('Honed limestone plinth below the crescent',0,0,.055,2.83,1.85,.110,.206,stone)
    angles=[pi*(.18+1.36*i/38) for i in range(39)]
    cy=.104
    foot=[(.588,.107),(1.100,.107),(1.176,.170),(1.161,.285),(1.109,.406),(.642,.408),(.545,.324),(.548,.171)]
    arc_strip('Curved ivory seat body',0,cy,foot,angles,pearl)
    arc_strip('Narrow celadon inlay below the ash back edge',0,cy,
              [(1.100,.299),(1.162,.300),(1.153,.340),(1.092,.341)],angles,celadon)
    for index in range(6):
        r=.680+index*.075
        for section in range(3):
            a=angles[0]+(angles[-1]-angles[0])*section/3+.017
            b=angles[0]+(angles[-1]-angles[0])*(section+1)/3-.017
            arc_strip('Curved ash seat slat with a drainage gap',0,cy,
                      [(r,.398),(r+.056,.404),(r+.057,.468),(r+.012,.473),(r-.001,.453)],
                      [a+(b-a)*i/14 for i in range(15)],ash)
    slab('Shaped ceramic inner planter',0,cy,.351,1.219,1.154,.478,.433,celadon)
    slab('Dark soil and pumice in the flower bed',0,cy,.587,1.071,1.018,.062,.388,soil)
    for i,(x,y) in enumerate(((-.34,.10),(.01,-.20),(.31,.129),(-.15,.336),(.17,.362))):
        succulent(x,y,.599,.623*i)
        for n in range(4):
            a=n*2.4+i
            bead('Water-rounded pumice at a root pocket',(x+.111*cos(a),y+.111*sin(a),.615),
                 (.042,.036,.024),stone)
    for sign in (-1,1):
        slab('Opal footlight set into the night seating recess',sign*.607,-.455,.185,.256,.097,.051,.036,opal)
        luminous=(sign*.589,-.480,.224)
        bpy.ops.object.light_add(type='POINT',location=luminous)
        light=bpy.context.object
        light.name='Recessed crescent path light'
        light.data.energy=19
        light.data.color=(1,.735,.493)
        light.data.use_custom_distance=True
        light.data.cutoff_distance=2.35
        light.data.shadow_soft_size=.15


def materials():
    rgb=kit.material
    global pearl,celadon,stone,ash,apricot,bronze,graphite,mist,soil,opal,indigo,garden
    pearl=rgb('Warm porcelain composite','F4EBDD',.34,.11)
    celadon=rgb('Milled celadon ceramic','81ADA3',.34,.19)
    stone=rgb('Limestone composite in warm gray','D0C2AB',.72,.02)
    ash=rgb('Ash service joinery','BA8D66',.55,.02)
    bronze=rgb('Brushed champagne architectural bronze','C7A77E',.30,.62)
    graphite=rgb('Charcoal louver edge seal','415456',.66,.12)
    apricot=rgb('Apricot enamel visitor hardware','E29F85',.40,.19)
    mist=rgb('Pressed blue-green translucent vane','8CBEBB',.30,.12)
    mist.surface_render_method='BLENDED'
    mist.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.59
    soil=rgb('Lightweight dark planting medium','594941',.9)
    opal=rgb('Recessed warm opal footlight','F7CD95',.38,.07,.44)
    indigo=rgb('Frost-flower petals in mauve blue','A49ACD',.61,.04)
    garden=[rgb('Rain garden reed '+variant,color,.68) for variant,color in
            [('juniper jade','488166'),('silver sage','91A78A'),('pale sea green','779C82')]]


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    materials()
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Forum Shade Court',24,193
    pieces=[('forum-louver-canopy',canopy,(-1.90,0,0)),('forum-terrace-screen',screen,(2.01,1.02,0)),
            ('forum-planter-seat',seat,(2.04,-1.15,0))]
    assemblies=[model.assembly(name,builder,position) for name,builder,position in pieces]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    scene.camera.location=(6.7,-9.8,7.05)
    focus=Vector((0,0,1.12))
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=10.60
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'forum-shade.blend'),compress=True)
