"""Author the Saltglass lighthouse, sheltered harbor and walking causeway."""

from importlib.util import module_from_spec, spec_from_file_location
from json import loads
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_saltglass_modeling',SOURCE/'build-alder-run.py')
creek = module_from_spec(spec)
spec.loader.exec_module(creek)
model, kit, source = creek.model, creek.kit, creek.source
box, slab, disc, tube, letters = source.box, source.slab, source.disc, source.tube, source.letters
DESIGN = loads((SOURCE.parents[1]/'src/shared/luma-saltglass.json').read_text())
BED, TIDE = DESIGN['bed'], DESIGN['tide']


def shell(name, profiles, material, sides=64):
    points = [(radius*cos(tau*j/sides),radius*sin(tau*j/sides),z) for radius,z in profiles for j in range(sides)]
    faces = [tuple(reversed(range(sides)))]
    for row in range(len(profiles)-1):
        for i in range(sides):
            a,b = row*sides+i,row*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.append(tuple(range((len(profiles)-1)*sides,len(points))))
    return kit.mesh(name,points,faces,material)


def glass_house():
    height = 6.25
    for i in range(12):
        a = i*tau/12
        xo,yo = 1.153*cos(a), 1.153*sin(a)
        obs = [1.155*cos(a+.493),1.155*sin(a+.493)]
        tube('Tapered bronze glazing mullion',[(1.18*cos(a),1.18*sin(a),height),
             (xo,yo,height+.39),(1.041*cos(a),1.041*sin(a),height+1.118)],.038,bronze)
        # Clear glass is modelled as the slim optical structural ribs, leaving the lens visible.
        shell_strip = [(xo,yo,height+.041),(obs[0],obs[1],height+.041),
                       (1.044*cos(a+.493),1.044*sin(a+.493),height+1.086),(1.044*cos(a),1.044*sin(a),height+1.086)]
        glass = kit.mesh('Faint polarized glass between the bronze ribs',shell_strip,[(0,1,2,3)],glazing)
        for polygon in glass.data.polygons:
            polygon.use_smooth = False
    for radius,z in ((1.169,6.296),(1.127,6.733),(1.056,7.340)):
        tube('Rolled circular glazing sash',[(radius*cos(tau*i/64),radius*sin(tau*i/64),z) for i in range(65)],.031,bronze)


def fresnel():
    shell('Reflector turntable with recessed ventilation',[(.46,6.284),(.628,6.337),(.633,6.414),(.466,6.458)],grip,48)
    shell('Warm optical lantern pedestal',[(.324,6.409),(.336,6.455),(.233,6.612),(.233,6.903),(.312,7.051),(.289,7.116)],bronze,48)
    for sign in (-1,1):
        y = sign*.289
        disc('Polished copper reflector housing',(0,y,6.752),.408,.232,enamel,(pi/2,0,0))
        disc('Soft opal center behind the Fresnel rings',(0,y+sign*.119,6.752),.335,.069,honey,(pi/2,0,0))
        for radius,delta in ((.343,.144),(.288,.154),(.230,.166),(.174,.173),(.113,.180)):
            tube('Stepped light guide in the Fresnel lens',[(radius*cos(tau*i/44),y+sign*delta,
                 6.752+radius*sin(tau*i/44)) for i in range(45)],.015 if radius>.23 else .011,opal)
        tube('Smooth champagne lens bezel',[(.389*cos(tau*i/44),y+sign*.118,6.752+.389*sin(tau*i/44))
                                            for i in range(45)],.028,bronze)
    model.anchor('BeaconBeamOrigin',(0,.484,6.752))
    model.anchor('BeaconBeamEnd',(0,1.469,6.585))


def light_station():
    slab('Recessed stone footing under the beacon',0,0,.122,3.69,3.58,.244,.360,stone)
    shell('Bathymetry-gray tower plinth',[(1.589,.152),(1.717,.232),(1.695,.393),(1.489,.469)],stone)
    shell('Glazed porcelain tower with soft-swept shoulders',[(1.364,.418),(1.429,.501),(1.389,.735),(1.286,1.774),
          (1.106,3.564),(.952,4.973),(1.008,5.466),(1.225,5.758),(1.278,5.893)],porcelain)
    for z,r,h in ((.616,1.414,.143),(4.727,.999,.173),(5.311,.968,.175)):
        shell('Satin celadon band around the tower',[(r-.030,z-h*.51),(r+.012,z-h*.39),(r+.012,z+h*.39),
                                               (r-.034,z+h*.51)],enamel,64)
    for i in range(8):
        a = i*tau/8
        ray = Vector((cos(a),sin(a),0))
        centers = [ray*1.414+Vector((0,0,.727)),ray*1.312+Vector((0,0,1.728)),ray*1.115+Vector((0,0,3.634)),
                   ray*.965+Vector((0,0,4.897)),ray*1.022+Vector((0,0,5.465)),ray*1.253+Vector((0,0,5.794))]
        tube('Vertical bronze joint following the ceramic taper',centers,.027,bronze)

    door = kit.rounded_outline(.864,1.574,.220,1.158)
    kit.profile('Shadow gap around the cast porch',door,-1.342,.151,grip,.034)
    kit.profile('Soft celadon watertight door',kit.rounded_outline(.744,1.440,.192,1.158),-1.435,.120,enamel,.039)
    kit.profile('Tall dark observation window',kit.rounded_outline(.386,.535,.135,1.439),-1.503,.025,deep,.014)
    for x in (-.086,.086):
        box('Champagne vertical light filter',(x,-1.522,1.439),(.019,.021,.427),bronze,.008)
    box('Rounded horizontal locking handle',(.227,-1.508,1.012),(.127,.079,.064),bronze,.024)
    for y,z,width in ((-1.593,.291,1.13),(-1.744,.178,1.20),(-1.932,.074,1.29)):
        slab('Rounded staggered harbor step',0,y,z,width,.418,.153,.091,stone)
    kit.profile('Porcelain lintel nameplate',kit.rounded_outline(1.001,.155,.049,2.029),-1.385,.147,porcelain,.023)
    letters('SALTGLASS',0,-1.462,2.024,.089,grip)
    source.practical('Warm service entrance downlight',(0,-1.546,1.920),5.9,3.6)

    for angle in (-.57,.57):
        outward, tangent = Vector((sin(angle),-cos(angle),0)),Vector((cos(angle),sin(angle),0))
        def window(u,z,d):
            radius = 1.106-(z-3.564)*.154/1.409
            return outward*(radius+d)+tangent*u+Vector((0,0,z))
        bezel=kit.rounded_outline(.252,.788,.104,3.875)
        glass=kit.rounded_outline(.173,.664,.071,3.875)
        kit.extrusion('Tall bronze window reveal in the upper tower',bezel,.126,bronze,
                      lambda u,z,d:window(u,z,d+.008),.028)
        kit.extrusion('Dark inset inspection window',glass,.035,deep,lambda u,z,d:window(u,z,d+.073),.014)
        marker=box('Small opal marker inside the inspection window',window(0,3.596,.095),(.053,.015,.012),honey,.005)
        marker.rotation_euler.z=angle

    shell('Cantilevered gallery deck',[(1.076,5.747),(1.301,5.762),(1.641,5.882),(1.648,6.022),
           (1.529,6.080),(1.344,6.074)],porcelain)
    shell('Damped rubber sill below the lantern bed',[(1.058,6.025),(1.275,6.075),(1.269,6.218),
           (1.189,6.283)],grip)
    for i in range(16):
        a = i*tau/16
        disc('Recessed cast railing post',(1.519*cos(a),1.519*sin(a),6.241),.031,.524,bronze)
        for j in range(2):
            radius = 1.398 + j*.083
            disc('Flush grip cap on the exterior gallery',(radius*cos(a),radius*sin(a),6.085),.023,.011,bronze)
    for z in (6.242,6.502):
        tube('Continuous champagne wraparound safety railing',[(1.546*cos(tau*i/72),1.546*sin(tau*i/72),z)
             for i in range(73)],.032,bronze)
    glass_house()
    shell('Curved celadon roof over the Fresnel lantern',[(1.050,7.316),(1.243,7.348),(1.258,7.457),
          (1.142,7.498),(.853,7.734),(.548,7.914),(.236,7.994),(.108,8.057)],enamel)
    for i in range(8):
        a = i*tau/8
        tube('Pale pressed seam in the green roof',[(r*cos(a),r*sin(a),z) for r,z in ((1.169,7.496),
             (.851,7.743),(.548,7.923),(.244,8.002),(.120,8.070))],.018,bronze)
    disc('Rounded ceramic weather finial',(0,0,8.094),.133,.148,porcelain)
    disc('Antenna pole above the lantern roof',(0,0,8.285),.025,.325,bronze)
    disc('Glowing locator over the weather mast',(0,0,8.458),.038,.057,opal)
    source.practical('Lantern room amber spill',(0,0,6.794),15,6.9)
    rotor = model.component('FresnelRotor',(0,0,6.433),fresnel)
    model.keys(rotor,'rotation_euler',[(1,(0,0,0)),(73,(0,0,pi*.5)),(145,(0,0,pi)),
                    (217,(0,0,pi*1.5)),(289,(0,0,tau))])
    channel = rotor.animation_data.action.layers[0].strips[0].channelbag(rotor.animation_data.action_slot)
    for curve in channel.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'
    rotor.animation_data.action.name = 'Fresnel rotation'


def causeway():
    slab('Cast mineral platform under the cedar promenade',0,0,.048,4.88,6.80,.096,.221,stone)
    slab('Raised ash spine joining the pedestrian rails',0,0,.133,2.203,6.80,.204,.081,wood)
    for y in (-2.93,-1.94,-.96,0,.96,1.94,2.93):
        box('Recessed seam between wide floorboards',(0,y,.235),(2.02,.027,.011),grip,.004)
    for side in (-1,1):
        for index,y in enumerate((-3.10,-2.27,-1.20,0,1.20,2.27,3.10)):
            x=side*(1.19+.095*(index not in (0,6)))
            box('Porcelain stanchion supporting the rounded rail',(x,y,.644),(.13,.13,.911),porcelain,.028)
            slab('Champagne shoe on the stanchion',x,y,.268,.199,.199,.125,.047,bronze)
        line=[(side*x,y,0) for x,y in [(1.19,-3.36),(1.285,-2.27),(1.285,0),(1.285,2.27),(1.19,3.36)]]
        for z,width,mat in ((.567,.023,bronze),(.809,.023,bronze),(1.11,.060,wood)):
            tube('Laminated ash walking rail' if z>1 else 'Straight bronze infill stay',[(x,y,z) for x,y,_ in line],width,mat)
        x = side*1.934
        for y in (-2.79,2.79):
            slab('Low capstan with glazed warning band',x,y,.265,.326,.361,.382,.103,enamel)
            slab('Warm diffuse signal strip',x,y,.339,.339,.373,.073,.106,opal)
            source.practical('Warm harbor path light',(x,y*.971,.335),3.6,3.6)


def inlet():
    box('Submerged harbor substrate',(0,0,BED+.092),(17.8,22,.184),shale,.021)
    rows=[]
    for i in range(47):
        y=11-i*22/46
        rows.append([(-8.76+j*17.52/32,y,TIDE+.006*sin(.62*i+.398*j)*sin(i*pi/46)) for j in range(33)])
    creek.grid('Open tidal surface over the dark rock shelf',rows,sea)
    r=Random(75632)
    for side in (-1,1):
        rows=[]
        for i in range(37):
            y=11-22*i/36
            boundary=7.71 + .273*cos(i*.43+side)+.117*sin(i*.95)
            row=[(side*x,y,z) for x,z in ((boundary-.51,-.521),(boundary,TIDE-.107),(boundary+.234,TIDE+.056),
                                    (8.77,-.074),(9.15,.081),(9.42,.031))]
            rows.append(row if side>0 else list(reversed(row)))
        creek.grid('Travel-worn rock shelf under the tidal edge',rows,shale)
        for i in range(31):
            y=-10.42+i*.684+r.uniform(-.13,.13)
            x=side*(8.159+.313*cos(i*.497)+r.uniform(-.16,.19))
            creek.boulder('Large fractured salt-stained ledge',(x,y,-.136),
                          (r.uniform(.50,.92),min(r.uniform(.41,.79),(10.98-abs(y))/1.17),r.uniform(.35,.87)),561+60*side+i,i%5!=1)
            if i%5 in (1,3):
                creek.rush(side*(8.84+r.uniform(-.11,.19)),y,.027,1005+25*side+i)
    for end in (-1,1):
        box('Submerged end seal blending the rock to turf',(0,end*10.603,(BED-.035)/2),(17.84,.794,-.035-BED),shale,.029)
        for i in range(25):
            x=-8.46+i*.704+r.uniform(-.079,.079)
            y=end*(10.464+.108*sin(i*.56+end))
            creek.boulder('Interlocking stone along the harbor end shelf',(x,y,-.133),(.581,.377,.586),669+i+25*end,i%4!=2)
    for i in range(21):
        x = 6.04+.75*cos(i*.67)
        y = -7.7+i*.762
        creek.boulder('Half-submerged saltgrass reef stone',(x,y,TIDE-.091),(.308,.552,.338),982+i,i%3==0)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb=kit.material
    stone=rgb('Limestone composite in warm gray','C4B5A0',.71,.05)
    porcelain=rgb('Warm porcelain composite','F0E9DD',.38,.10)
    enamel=rgb('Sea-glass jade satin enamel','86B6AD',.32,.19)
    bronze=rgb('Milled champagne bronze','C1A581',.35,.58)
    grip=rgb('Matte graphite service rubber','374650',.60,.08)
    deep=rgb('Polarized indigo inspection glass','3C6370',.21,.21)
    wood=rgb('Ash service joinery','A77F59',.57,.02)
    honey=rgb('Warm honey beacon diffuser','FFD282',.24,.09,1.45)
    opal=rgb('Pale opal navigation strip','FFECC6',.30,.08,.72)
    sea=rgb('LUMA tidal water','33766F',.20,.21)
    shale=rgb('Exposed basalt at the harbor waterline','596461',.86,.03)
    glazing=rgb('Saltglass lantern glazing','BBCFC9',.18,.04)
    glazing.diffuse_color=(*glazing.diffuse_color[:3],.16)
    glazing.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.16
    glazing.surface_render_method='DITHERED'
    creek.basalt=rgb('Fine aggregate estuary limestone','747D75',.76,.06)
    creek.shale=shale
    creek.seam=rgb('Pale wave-worn bedding','8B9689',.76,.06)
    creek.moss=rgb('Salt-meadow grasses at the ledge','738250',.94,.03)
    creek.reed=rgb('LUMA meadow grass shore sedge','90A471',.92,.01)
    scene=bpy.context.scene
    scene.name,scene.render.fps,scene.frame_end='LUMA Saltglass Lighthouse',24,289
    assemblies=[model.assembly('saltglass-lighthouse',light_station,(.59,.77,0)),
                model.assembly('saltglass-causeway',causeway,(-.49,-4.55,0)),
                model.assembly('saltglass-inlet',inlet,(-11.7,-1.65,0))]
    source.surface_materials.lay_out_uvs(assemblies)
    model.studio()
    focus=Vector((.24,-.47,3.81))
    scene.camera.location=(13.2,-17.9,12.48)
    scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale=12.65
    scene.render.resolution_x,scene.render.resolution_y=1500,1280
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'saltglass-light.blend'),compress=True)
    if '--' in sys.argv and (args := sys.argv[sys.argv.index('--')+1:]):
        source.surface_materials.dress(bpy.data.materials)
        scene.frame_set(41)
        assemblies[2][0].hide_render=True
        scene.camera.data.ortho_scale=13.3
        scene.render.filepath=args[0]
        bpy.ops.render.render(write_still=True)
        if len(args)>1:
            assemblies[2][0].hide_render=False
            stage=bpy.data.collections['Daylit transit product studio']
            next(obj for obj in stage.objects if obj.type=='MESH').location.z=BED-.026
            focus=Vector((-7.66,-1.49,1.94))
            scene.camera.location=(13.86,-28.45,22.62)
            scene.camera.rotation_euler=(focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
            scene.camera.data.ortho_scale=31.65
            scene.render.filepath=args[1]
            bpy.ops.render.render(write_still=True)
