"""Author the LUMA Waterline profiler and a portable planted estuary bank."""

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

spec = spec_from_file_location('luma_estuary_modeling', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters
tube = model.equipment.tube


def profiler():
    slab('Honed mineral plinth with accessible chamfer',0,0,.087,2.35,1.99,.174,.31,stone)
    slab('Satin drainage landing',0,0,.188,2.15,1.835,.089,.287,clay)
    slab('Cream composite forward survey bench',0,.027,.647,1.213,.962,.821,.299,white)
    slab('Inset blue-green instrument service door',0,-.442,.65,.957,.095,.591,.041,sea)
    box('Brushed metal service door hinge',(-.44,-.492,.66),(.044,.039,.384),bronze,.010)
    box('Line on recessed pull pocket',(.333,-.498,.654),(.148,.026,.054),seal,.010)
    for z in (.454,.522):
        for x in (-.268,-.167,-.066,.035,.136,.237):
            box('Dark angled intake between marine louvers',((x,-.497,z)),(.067,.016,.027),seal,.006)
    slab('Inset ceramic station label',0,-.490,.819,.637,.061,.140,.026,white)
    letters('WATERLINE',0,-.529,.828,.071,seal)
    for x in (-.933,.933):
        for y in (-.599,.599):
            disc('Flush anchoring socket',(x,y,.238),.052,.039,bronze)
    for side in (-1,1):
        x = side*.44
        outline = [(.282,.951),(.590,.951),(.512,1.24),(.338,1.76),
                   (.267,1.976),(.100,1.941),(.154,1.659),(.251,1.166)]
        kit.profile('Sculpted spaced porcelain bearing posts',[(side*u,z) for u,z in outline],.018,.198,white,.029)
        tube('Satin stem support wiring conduit',[(x,.177,1.024),(side*.38,.164,1.302),
            (side*.315,.126,1.583),(side*.233,.110,1.84)],.028,bronze)
        for z in (.999,1.064):
            disc('Concealed inspection cap',(x,-.098,z),.034,.028,bronze,(pi/2,0,0))
    disc('Marine rubber rotary bearing surround',(0,.018,1.865),.281,.135,seal)
    disc('Shell-white bearing collar',(0,.018,1.961),.295,.084,white)
    model.component('SurveyLamp',(0,0,0),lambda: disc('Frosted reading status halo',(0,.018,2.011),.302,.033,white))

    def head():
        slab('Swept pearl composite polarimeter housing',0,.075,2.207,1.455,.643,.325,.232,white)
        slab('Shaped blue upper optic shell',0,.129,2.376,1.342,.565,.140,.205,sea)
        slab('Three-lens polarimeter face',0,-.253,2.215,1.161,.125,.233,.052,seal)
        for index,x in enumerate((-.354,0,.354)):
            radius = .090 if index==1 else .077
            for name, y, r, depth, mat in [
                ('Recessed machined lens collar',-.315,radius,.052,bronze),
                ('Glazed polarizing glass',-.344,radius*.76,.031,optics),
                ('Lens catchlight',-.360,radius*.21,.009,shine),
            ]:
                disc(name,(x,y,2.216),r,depth,mat,(pi/2,0,0))
        slab('Apricot maritime visibility cap',0,.113,2.450,.59,.299,.042,.106,clay)
        for x in (-.378,.378):
            box('Rear optoelectronic heat sink',((x,.372,2.225)),(.232,.081,.129),seal,.018)
            for i in range(4):
                box('Fine porcelain cooling fin',((x+(i-1.5)*.043,.416,2.227)),(.015,.025,.092),white,.005)
        disc('Round sky-reference optic',(0,.105,2.489),.114,.063,bronze)
        disc('Cobalt diffuse sky-glass cap',(0,.106,2.527),.090,.036,optics)
    rotating = model.component('SurveyRotor',(0,.018,2.061),head)
    model.keys(rotating,'rotation_euler',[(frame,(0,0,-tau*t*t*(3-2*t))) for frame in range(1,98,4) for t in [(frame-1)/96]])
    rotating.animation_data.action.name = 'Waterline optical sweep'


def reed_bank():
    slab('Rounded reclaimed clay bank edge',0,0,.122,4.58,1.34,.244,.317,clay)
    slab('Tier of wet limestone and coir soil',0,.028,.267,4.37,1.21,.137,.253,soil)
    for side in (-1,1):
        slab('Polished folded retaining sill',0,side*.548,.344,4.235,.172,.117,.083,stone)
        for j in range(7):
            x = -1.783+j*.591
            disc('Inset round retaining fastener',(x,side*.565,.407),.027,.012,bronze)
    vertices,faces,leaf_slots = [],[],[]
    for clump in range(12):
        x = (clump%6-2.5)*.674
        y = (-.23 if clump<6 else .254)+.076*cos(clump*1.69)
        for blade in range(11):
            angle = blade*2.39996+clump*.99
            dx,dy = cos(angle),sin(angle)
            length = .238 + .492*((sin(blade*2.21+clump*.53)+1)*.5)
            reach = .112+.269*((cos(blade*.79-clump*.42)+1)*.5)
            start = len(vertices)
            for t in (0,.18,.39,.63,.81,1):
                xx,yy = x+dx*reach*t*t,y+dy*reach*t*t
                width = .042*(.09+sin(t*pi)**.8)
                z = .323+length*(t+.07*sin(t*pi))
                vertices.extend([(xx-dy*width,yy+dx*width,z),(xx+.012*dx,yy+.012*dy,z+.013),(xx+dy*width,yy-dx*width,z)])
            for row in range(5):
                i = start+row*3
                faces.extend([(i,i+1,i+4,i+3),(i+1,i+2,i+5,i+4)])
                leaf_slots.extend([(clump+blade)%3]*2)
        for j in range(3):
            a = clump*1.39+j*1.94
            dx,dy = cos(a)*.107,sin(a)*.107
            height = .82+.13*sin(a*2.6)**2
            end = (x+dx,y+dy,height)
            tube('Slender bronze-green bulrush stem',[(x,y,.318),(x+dx*.25,y+dy*.25,.62),end],.0074,reed[1])
            spike = disc('Spindle-shaped rust-gold seed head',end,.0215,.124,seed)
            spike.rotation_euler.y = dx*2.2
    blades = kit.mesh('Folded and bowed estuary reed blades',vertices,faces,reed[0])
    for leaf in reed[1:]:
        blades.data.materials.append(leaf)
    for poly,index in zip(blades.data.polygons,leaf_slots,strict=True):
        poly.material_index = index
    for j in range(12):
        x = (j%6-2.5)*.689 + .055*cos(j*2.19)
        y = -.392 if j<6 else .365
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,y,.376))
        obj = kit.add('Rounded sandstone cobble',bpy.context.object,stone if j%3 else shale)
        obj.scale = (.104+.036*sin(j*1.7)**2,.103,.074+.021*cos(j*.6)**2)
        obj.rotation_euler.z = j*1.31


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    white = rgb('Salt-white glazed porcelain','F0EADB',.33,.12)
    stone = rgb('Fine aggregate estuary limestone','C3C1AA',.79,.05)
    shale = rgb('Pale mussel-gray sandstone','8D9188',.78)
    soil = rgb('Wet mineral and coir soil','655A44',.91)
    sea = rgb('Estuary blue ceramic enamel','5D9DA1',.31,.19)
    clay = rgb('Warm apricot clay','CA9472',.51,.12)
    seal = rgb('Deep marine graphite elastomer','354B48',.59,.10)
    bronze = rgb('Salt-resistant satin aluminum','C6B299',.39,.64)
    optics = rgb('Blue-green polarized optics glass','467B87',.22,.47)
    shine = rgb('Mist white polarized catchlight','CBECDD',.29,.12,.66)
    reed = [rgb('Rain garden reed estuary '+str(i),color,.67) for i,color in enumerate(('75844E','5E7549','97A45C'))]
    seed = rgb('Rain garden reed gold seed spike','A28C50',.68)
    scene = bpy.context.scene
    scene.name,scene.frame_end,scene.render.fps = 'LUMA Estuary field instruments',97,24
    assemblies = [model.assembly('waterline-profiler',profiler,(-1.72,-.22,0)),
                  model.assembly('estuary-reed-bank',reed_bank,(1.25,.72,0))]
    surface_materials.lay_out_uvs(assemblies)
    model.studio()
    scene.camera.location = (5.8,-9.6,5.8)
    focus = Vector((.1,.2,1.05))
    scene.camera.rotation_euler = (focus-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.data.ortho_scale = 7.34
    scene.render.resolution_x,scene.render.resolution_y = 1500,930
    scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'estuary.blend'),compress=True)
    if '--' in sys.argv and (output := sys.argv[sys.argv.index('--')+1:]):
        surface_materials.dress(bpy.data.materials)
        scene.render.filepath = output[0]
        bpy.ops.render.render(write_still=True)
