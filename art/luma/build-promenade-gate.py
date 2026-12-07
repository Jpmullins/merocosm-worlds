"""Author the glazed wayfinding gate spanning the LUMA campus promenade."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(SOURCE))
import surface_materials

spec = spec_from_file_location('luma_gate_modeling',SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters


def arch(name, radii, y, material, segments=36):
    angles = [pi*i/segments for i in range(segments+1)]
    outer,inner = radii
    def point(radius, angle):
        return radius*cos(angle),1.62+radius*.77*sin(angle)
    profile = [point(outer,a) for a in angles]+[point(inner,a) for a in reversed(angles)]
    kit.profile(name,profile,y,.18,material,.027)


def gate():
    for side in (-1,1):
        x = side*2.155
        slab('Grounded stone bicycle-side foundation',x,0,.064,.53,1.09,.128,.15,stone)
        slab('Isolation mat for the removable post',x,0,.151,.46,.76,.05,.11,deep)
        outline = [(x-.171,.17),(x+.171,.17),(x+.162,.81),(x+.124,1.65),(x-.124,1.65),(x-.152,.81)]
        kit.profile('Shaped porcelain post guard',outline,0,.37,ivory,.034)
        box('Sea-glass post insert',(x,-.198,.768),(.184,.058,1.01),sage,.031)
        box('Punched bronze joint plate',(x,-.246,1.27),(.171,.032,.25),metal,.029)
        for off in (-.073,.074):
            disc('Flush hinge door bolt',(x,-.27,1.27+off),.023,.016,deep,(pi/2,0,0))
        box('Reflective foot access strip',(x,-.245,.325),(.149,.033,.029),amber,.009)
        box('Inset upward wall washer',(x,.20,1.43),(.147,.154,.053),lamp,.016)
        for y in (-.385,.385):
            box('Curved gate stabilizer strut',(x,y,.903),(.105,.133,1.34),sage,.044).rotation_euler.x = -.29 if y>0 else .29
    for y in (-.342,.342):
        arch('Laminated ivory load arch',(2.285,2.07),y,ivory)
        arch('Celadon inner return of the arch',(2.096,2.012),y,sage)
    nodes = [j*pi/12 for j in range(13)]
    for a in nodes:
        x,z = 2.172*cos(a),1.62+2.172*.77*sin(a)
        strut = box('Satin transversal spreader',(x,0,z),(.066,.73,.063),metal,.019)
        strut.rotation_euler.y = pi/2-a
    for a,b in zip(nodes,nodes[1:]):
        outline = [(2.243*cos(t),1.62+2.243*.77*sin(t)) for t in (a+.011,(a+b)/2,b-.011)]
        outline += [(x,z-.049) for x,z in reversed(outline)]
        kit.profile('Frosted rain-glass ribbon',outline,0,.535,glass,.014)
    for y in (-.447,.447):
        box('Milled enamel panel with rounded ends',(0,y,2.937),(1.98,.218,.368),deep,.066)
        box('Apricot direction tab',(-.824,y+(-.114 if y<0 else .114),2.94),(.232,.025,.247),amber,.036)
    letters('‹',-.82,-.575,2.948,.133,deep)
    letters('LUMA  PROMENADE',.094,-.565,2.96,.112,ivory)
    letters('GARDENS  /  TRAM',.094,-.565,2.849,.067,sage)
    box('Protected warm path light',(0,0,2.732),(1.51,.208,.044),lamp,.011)
    for x in (-.65,.65):
        box('Concealed suspended sign tie',(x,0,3.064),(.058,.865,.301),metal,.014)


if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    stone = rgb('Light mineral pre-cast material','BDBEAC',.76,.07)
    ivory = rgb('Warm porcelain composite','F1EBD9',.36,.10)
    sage = rgb('Sea-glass jade satin enamel','80B1A1',.35,.19)
    deep = rgb('Marine etched sign enamel','345555',.42,.13)
    amber = rgb('Apricot inlaid traffic ceramic','E1A183',.39,.10)
    glass = rgb('Glazed opaline roof panel','7FAEAA',.31,.34)
    metal = rgb('Champagne architectural fittings','B2A684',.29,.56)
    lamp = rgb('Soft warm path light','FFF0CD',.36,.09,1.17)
    collection,root,_ = model.assembly('promenade-gate',gate,(0,0,0))
    surface_materials.lay_out_uvs([(collection,root,())])
    dressed = surface_materials.dress(bpy.data.materials,packed=True)
    bpy.context.scene.name = 'LUMA promenade gate'
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        view = area.spaces.active
        view.shading.color_type = 'MATERIAL'
        view.region_3d.view_location = (0,0,1.65)
        view.region_3d.view_distance = 8
        view.region_3d.view_rotation = Vector((-3,8,-3)).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'promenade-gate.blend'))
    surface_materials.disconnect(dressed)
    model.publish(collection,root)
