"""Build the ash-and-ceramic Range shelter and its four-formation flight atlas."""

from importlib.util import module_from_spec, spec_from_file_location
from math import atan2, cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_range_gallery_modeling', SOURCE/'build-lantern-court.py')
base = module_from_spec(spec)
spec.loader.exec_module(base)
model, kit = base.model, base.kit
box, slab, tube, disc, letters = base.box, base.slab, base.tube, base.disc, base.letters
DECK = .235
TABLE = 1.195
YARDS = ((.622,.430),(-.622,.331),(.622,-.331),(-.622,-.430))


def vertical_ring(center, radius, thickness, finish, name):
    x,y,z=center
    tube(name,[(x+radius*cos(tau*i/24),y+radius*sin(tau*i/24),z) for i in range(25)],thickness,finish)


def platform():
    outline = [(-1.62,-3.2),(1.62,-3.2),(2.94,-3.045),(3.66,-2.73),(4.18,-2.01),(4.18,1.79),
               (3.69,2.64),(3.08,2.99),(1.62,3.2),(-1.62,3.2),(-3.08,2.99),(-3.69,2.64),
               (-4.18,1.79),(-4.18,-2.01),(-3.66,-2.73),(-2.94,-3.045)]
    for title,lo,hi,mat in (('Honed limestone skirt around the gallery platform',0,.102,stone),
                            ('Continuous inlaid ash floor',.103,DECK,ash)):
        kit.extrusion(title,outline,hi-lo,mat,lambda x,y,z:(x,y,(lo+hi)/2+z),.020)
    for i in range(29):
        y = -3.07+i*.219
        crossings=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
                   for a,b in zip(outline,outline[1:]+outline[:1]) if min(a[1],b[1])<y<max(a[1],b[1])]
        x0,x1=sorted(crossings)
        tube('Thin oil-darkened deck plank joint',[(x0+.081,y,DECK+.001),(x1-.081,y,DECK+.001)],.0065,grain)
    for side in (-1,1):
        for i in range(9):
            y=-2.56+i*.64
            box('Small bronze walkway stud set flush in ash',(side*.90,y,DECK+.006),(.065,.032,.012),bronze,.004)
    for front,face in ((-3.2,0),(3.2,2)):
        mark=model.anchor(f'GalleryWalkwayPort_{face}',(0,front,DECK))
        mark.rotation_euler.z=face*pi/2


def shelter_canopy(side, count):
    # Concave skylight trough near the center rising to a flared eave.
    def roof(u,v):
        return Vector((side*(.64+u*3.22),v*(2.71+.20*u-.12*v*v),
                       2.85+.76*u**1.56+.238*v*v+.16*side+.08*sin(v*pi)))
    for i in range(6):
        v=-.97+.388*i
        tube('Continuous curved bronze roof rib',[roof(j/12,v) for j in range(13)],.050,bronze)
        tube('Traced porcelain lining below the timber rib',[roof(j/12,v)-Vector((0,0,.074))
             for j in range(13)],.031,pearl)
    for j in range(count):
        u=(j+.50)/count
        points=[roof(u,v) for v in (-1,-.70,-.37,0,.34,.68,1)]
        tube('Sun-bleached ash louver along the compound roof curve',
             [p+Vector((0,0,.038)) for p in points],.051,ash)
        for p in (points[0],points[-1]):
            disc('Rounded fixing head at each outer louver clamp',p+Vector((0,0,.054)),.022,.023,bronze)
    for edge in (.08,.94):
        for row,mat in ((.005,pearl),(-.083,bronze)):
            tube('Continuous rolled eave fascia',[roof(edge,i/7)+Vector((0,0,row))
                 for i in range(-7,8)],.052,mat)
    for rear in (-1,1):
        x,y=side*3.34,rear*1.88
        slab('Tapered cast footing above the ash deck',x,y,.30,.42,.51,.135,.125,stone)
        disc('Readable bronze ring at the mast foot',(x,y,.387),.134,.081,bronze)
        tube('Laminated porcelain mast curling into the canopy',
             [(x,y,.39),(x-.11*side,y,1.43),(x-.24*side,y*.91,2.43),roof(.53,rear*.682)],.104,pearl)
        tube('Continuous oxidized bronze web on the main mast',
             [(x-.074*side,y+.024,.50),(x-.190*side,y+.049,1.47),
              (x-.319*side,y*.90,2.43),roof(.48,rear*.64)-Vector((0,0,.081))],.020,bronze)
        tube('Teal secondary branch carrying the long eave',
             [(x-.177*side,y*.94,1.89),(x+.04*side,y*.979,2.62),
              roof(.86,rear*.74)-Vector((0,0,.101))],.058,enamel)
    for v in (-.30,.49):
        tube('Warm opal task light recessed below the canopy',
             [roof(u,v)-Vector((0,0,.115)) for u in (.19,.31,.43,.58)],.023,opal)


def bench():
    y=.33
    for s in (-1,1):
        tube('Satin porcelain bench foot and armrest',[(2.35,y+s*.98,.24),(2.29,y+s*.98,.54),
             (2.31,y+s*.98,.85),(2.51,y+s*.98,.915),(2.84,y+s*.98,.839),(2.93,y+s*.98,.542)],.051,pearl)
    slab('One-piece jade bench shell under the ash canopy',2.606,y,.693,.659,2.145,.233,.179,enamel)
    for j in range(8):
        x=2.34+.071*j
        tube('Steam-curved ribbed bench seat',[(x,-.586,.758),(x-.006,-.34,.772),(x,.33,.777),
             (x+.009,.92,.765),(x,1.245,.758)],.031,ash)
    for z in (.89,1.03):
        tube('Laminated ash backrest with rolled ends',[(2.96,-.62,z-.03),(3.00,-.43,z),
             (3.02,.32,z+.013),(3.00,1.12,z),(2.96,1.26,z-.04)],.044,ash)
    for cy in (-2.03,2.08):
        tube('Leaning ledge for standing visitors',[(2.24,cy,.251),(2.31,cy,.661),
             (2.49,cy,.975),(2.76,cy,1.035)],.045,enamel)
        slab('Soft ceramic ledge with bronze edge',2.59,cy,1.062,.53,.57,.080,.16,pearl)


def gallery():
    platform()
    shelter_canopy(-1,30)
    shelter_canopy(1,30)
    bench()
    for polarity in (-1,1):
        y=-3.033 if polarity<0 else 3.033
        anchor_x=1.57*polarity
        box('Cast bronze bracket below the gallery wayfinding rail',(anchor_x,y,2.802),(.17,.348,.146),bronze,.052)
        slab('Porcelain sign for the central gallery',(anchor_x-.37*polarity),y,2.742,1.682,.156,.312,.074,pearl)
        text=letters('SURVEY GALLERY',anchor_x-.37*polarity,y+polarity*.082,2.740,.104,slate)
        if polarity>0:
            text.rotation_euler.z+=pi


def frame_contour(path,z,r,finish,name):
    tube(name,[(x,y,z) for x,y in path],r,finish)


def map_face():
    # Metallic contour inlays sit just proud of the dark ceramic map plate.
    slab('Limestone plinth below the instrument',0,0,.064,2.45,1.08,.126,.257,stone)
    for s in (-1,1):
        x=s*.91
        kit.extrusion('Tapered cast atlas support',[(.42,.126),(.67,.176),(.81,.271),(.84,.604),
                      (.68,.821),(.39,1.105),(0,1.105),(.21,.814),(.25,.563),(.221,.264)],
                      .422,pearl,lambda u,z,d:(s*u,-.076+d,z),.052)
        tube('Curving bronze reveal on the rear support',[(s*.57,.149,.199),(s*.62,.172,.423),
             (s*.58,.178,.674),(s*.35,.190,1.043)],.018,bronze)
        disc('Countersunk bronze adjustment screw',(x*.73,-.303,.272),.032,.035,bronze,(pi/2,0,0))
    slab('Recessed sea-glass underdeck',0,0,1.034,2.68,1.468,.229,.261,enamel)
    slab('Slim bronze lip around the plan surface',0,0,1.128,2.97,1.768,.108,.276,bronze)
    slab('Graphite glass-ceramic plan surface',0,0,TABLE-.015,2.813,1.622,.030,.215,slate)
    for s in (-1,1):
        for v in (-1,1):
            x,y=s*1.286,v*.706
            disc('Flush indigo table retaining screw',(x,y,TABLE+.004),.023,.014,bronze)
    for x in (-.75,-.5,-.25,0,.25,.5,.75):
        frame_contour([(x,-.573),(x,.580)],TABLE+.002,.003,pale,
                      'Fine north-south grid of the map')
    for y in (-.48,-.24,0,.24,.48):
        frame_contour([(-1.06,y),(1.06,y)],TABLE+.002,.003,pale,'Fine east-west grid of the map')
    for radius in (.205,.435,.654,.882):
        frame_contour([(radius*cos(tau*i/48),radius*.604*sin(tau*i/48)) for i in range(49)],
                      TABLE+.006,.0054,trace,'Fine bronze range ring')
    for index,((x,y),finish) in enumerate(zip(YARDS,(apricot,celadon,glacier,iris))):
        box('Recessed glazed survey yard on the situation map',(x,y,TABLE+.007),(.223,.145,.016),finish,.029)
        for i in range(3):
            for j in range(2):
                box('Inlaid dock on the range plan',(x+(i-1)*.056,y+(j-.5)*.054,TABLE+.017),
                    (.035,.029,.009),slate,.005)
        for delta in (-1,1):
            frame_contour([(x-.05*delta,y),(x-(.255+.04*index)*delta,y*.78),
                           (x-.45*delta,y*.44)],TABLE+.006,.006,graphite,'Fine etched survey leg')
    for sign in (-1,1):
        for i in range(13):
            x=(i-6)*.16
            frame_contour([(x,sign*.616),(x,sign*(.633+.009*(i%3==0)))],TABLE+.004,.004,bronze,'Apron scale division')
    letters('RANGE  /  FLIGHT ATLAS',0,-.914,1.128,.077,pearl)
    letters('FORMATION POSITIONS',.67,.889,1.074,.048,pearl).rotation_euler.z+=pi
    for x in (-.97,0,.97):
        box('Diffused downlight inside the atlas apron',(x,-.576,.998),(.199,.052,.044),opal,.020)
    # Anchors describe the projected rectangle in the exported model's coordinates.
    model.anchor('FlightAtlasMap',(0,0,TABLE+.056))
    model.anchor('FlightAtlasCorner',(1.05,-.572,TABLE+.056))


def pointer(point, finish):
    x,y,z=point
    outline=[(0,-.123),(.046,-.059),(.114,-.029),(.127,.013),(.095,.049),(.049,.052),
             (.026,.078),(-.026,.078),(-.049,.052),(-.095,.049),(-.127,.013),(-.114,-.029),(-.046,-.059)]
    kit.extrusion('Sculpted formation aircraft symbol with swept wings',outline,.039,finish,
                  lambda u,v,d:(x+u,y+v,z+d),.010)
    slab('Dark strip below the miniature cabin',x,y-.020,z+.023,.062,.094,.016,.023,slate)
    for side in (-1,1):
        px=x+side*.084
        disc('Round inset fan well in the sculpted pointer',(px,y+.008,z+.023),.032,.027,graphite)
        vertical_ring((px,y+.008,z+.042),.029,.006,finish,'Glazed guard ring around the pointer fan')
        tube('Silvery registration stripe on the forward wing',[(x+.04*side,y-.038,z+.022),
             (x+.095*side,y-.026,z+.024)],.004,pale)
    slab('Tiny glowing cockpit spot',x,y-.070,z+.034,.031,.037,.016,.009,opal)


def flight_atlas():
    map_face()
    for index,((x,y),finish) in enumerate(zip(YARDS,(pearl,celadon,glacier,iris))):
        start=Vector((x,y,TABLE+.059))
        joint=model.component(f'FlightAtlasPointer{index+1:02d}',start,lambda:pointer(start,finish))
        side=1 if x>0 else -1
        direction=1 if y>0 else -1
        delay=5*index
        points=[
            (1,start), (16+delay,start), (37+delay,start+Vector((0,0,.233))),
            (66+delay,Vector((side*.65,direction*.44,TABLE+.267))),
            (95+delay,Vector((side*.35,direction*.20,TABLE+.218))),
            (122+delay,Vector((side*.82,direction*.34,TABLE+.312))),
            (145+delay,start+Vector((0,0,.178))),
            (167+delay,start), (193,start)]
        model.keys(joint,'location',points)
        toward=atan2(side,-direction)
        model.keys(joint,'rotation_euler',[(1,(0,0,0)),(35+delay,(0,0,0)),
                   (61+delay,(.13,.17*side,-toward)),(95+delay,(-.10,0,-toward*.72)),
                   (123+delay,(.03,.13,toward*.61)),(153+delay,(0,0,0)),(193,(0,0,0))])


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=kit.material
    pearl=mat('Warm porcelain composite','F0EAE0',.35,.12)
    stone=mat('Limestone composite in warm gray','BCAD96',.79,.06)
    ash=mat('Ash service joinery','A97D57',.54,.04)
    grain=mat('Ash joinery seams','765C49',.67,.03)
    bronze=mat('Brushed champagne bronze','B69973',.37,.51)
    enamel=mat('Sea-glass jade satin enamel','77A798',.33,.18)
    slate=mat('Deep spruce glass ceramic','29474A',.42,.18)
    graphite=mat('Dark slate engraved recess','395A61',.67,.05)
    trace=mat('Silvery bronze route engraving','819796',.62,.36)
    pale=mat('Soft blue-gray flight grid','558382',.64,.16)
    opal=mat('Warm custard opal diffuser','FFF0C1',.29,.02,.63)
    apricot=mat('Apricot survey ceramic','E98B5B',.36,.17)
    celadon=mat('Celadon survey ceramic','62BA90',.36,.17)
    glacier=mat('Glacier survey ceramic','5AADD9',.36,.17)
    iris=mat('Iris survey ceramic','A487D9',.36,.17)
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Range Gallery',24,193
    gallery_asset=model.assembly('range-gallery-shelter',gallery,(0,0,0))
    atlas_asset=model.assembly('range-flight-atlas',flight_atlas,(-2.08,0,0))
    base.surface_materials.lay_out_uvs([gallery_asset,atlas_asset])
    model.studio()
    focus=Vector((.0,.0,1.60))
    scene.camera.location=(7.8,-12.5,7.0)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=12.4
    scene.render.resolution_x,scene.render.resolution_y=1560,1110
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'range-gallery.blend'),compress=True)
    if '--' in sys.argv and (args:=sys.argv[sys.argv.index('--')+1:]):
        base.surface_materials.dress(bpy.data.materials)
        atlas_asset[1].rotation_euler.z=pi/2
        scene.frame_set(61)
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            gallery_asset[0].hide_render=True
            focus=Vector((-2.08,.02,.84))
            scene.camera.location=focus+Vector((3.6,-3.4,4.13))
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=4.18
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
