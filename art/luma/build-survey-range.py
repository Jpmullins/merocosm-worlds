"""Build the LUMA aerial survey station and its optical sweep."""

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

spec = spec_from_file_location('luma_survey_range_model', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
box, disc, slab, letters = model.box, model.disc, model.slab, model.letters


def aerial_survey_station():
    slab('Isolated dark mineral footing', 0, 0, .047, 2.64, 2.16, .094, .42, carbon)
    slab('Limestone service plinth', 0, 0, .122, 2.58, 2.10, .112, .40, stone)
    slab('Recessed vibration damper', 0, .10, .26, 1.21, .94, .176, .25, carbon)
    slab('Glazed porcelain cabinet', 0, .10, .537, 1.18, .908, .410, .25, ivory)
    slab('Celadon cabinet lid with soft edges', 0, .10, .763, 1.229, .95, .096, .25, sage)
    box('Lockable recessed meter panel', (0,-.364,.538), (.778,.060,.292), carbon, .045)
    box('Service screen glass', (-.087,-.397,.546), (.484,.024,.195), glass, .034)
    letters('AIR DATA', -.086, -.413, .572, .071, ivory)
    for i, length in enumerate((.092,.126,.068,.110)):
        box('Etched wavelength trace', (-.231+i*.095,-.412,.493), (.044,.013,length*.20), mint, .003)
    box('Gloved hand grip', (.307,-.402,.454), (.134,.051,.057), alloy, .018)
    for x in (-.942,.942):
        for y in (-.63,.63):
            disc('Flush four-point lift socket', (x,y,.179), .074, .020, carbon)
            disc('Countersunk lift pin', (x,y,.193), .046, .013, alloy)
        rail = box('Folded apricot guide strip', (x,-.02,.182), (.117,.72,.022), apricot, .009)
        rail.rotation_euler.z = .12 if x > 0 else -.12
    for side in (-1,1):
        for row in range(4):
            box('Hooded rear ventilation slot', (side*.313,.556,.442+row*.059), (.248,.040,.027), carbon, .006)
        outline = [(.275,.79),(.468,.79),(.468,.918),(.314,1.303),(.247,1.814),(.140,1.978),
                   (.010,1.919),(.098,1.744),(.150,1.276),(.270,.934)]
        kit.extrusion('Sculpted porcelain tower rib', [(side*x,z) for x,z in outline], .32, ivory,
                      lambda x,z,d:(x,.10+d,z), .036)
        disc('Top rib captive bearing pin', (side*.144,-.081,1.886), .045, .043, alloy, (pi/2,0,0))
    disc('Bearing pedestal bellows', (0,.10,1.16), .126, .71, carbon)
    disc('Champagne optical spindle', (0,.10,1.520), .103, .832, alloy)
    for height in (1.505,1.602,1.698):
        disc('Vibration collar ring', (0,.10,height), .131, .036, sage)
    disc('Upper glazed bearing', (0,.10,1.978), .308, .149, sage)
    disc('Shadow channel under sweep ring', (0,.10,2.062), .314, .039, carbon)

    rotor = model.anchor('SurveyRotor', (0,.10,2.11))
    moving = [slab('Elliptic ceramic optical head', 0,.10,2.208,1.298,.887,.292,.339,ivory),
              slab('Replaceable silicone lens gasket', 0,-.280,2.206,1.085,.159,.210,.100,carbon),
              slab('Apricot overhead glare hood', 0,-.024,2.371,1.35,.830,.125,.31,apricot),
              slab('Recessed celadon skyplate', 0,.155,2.448,.789,.496,.052,.179,sage)]
    for x, radius in ((-.262,.145),(.118,.092),(.366,.071)):
        moving.extend([disc('Chamfered optical collar', (x,-.355,2.211), radius+.032, .092, alloy, (pi/2,0,0)),
                       disc('Multicoated optical lens', (x,-.402,2.211), radius, .032, glass, (pi/2,0,0)),
                       disc('Pale reflected light', (x-radius*.26,-.422,2.211+radius*.32), radius*.30, .008, mint, (pi/2,0,0))])
    moving.extend([disc('Satin base for upward-facing photometer', (0,.10,2.484), .271,.058,alloy),
                   disc('Upper diffuse photometer cap', (0,.10,2.533), .235,.105,mint),
                   disc('Flush photometer window', (0,.10,2.590), .188,.020,glass)])
    for index in range(8):
        angle = index*pi/4
        wing = box('Photometer crown ceramic separator', (.204*cos(angle),.10+.204*sin(angle),2.575), (.063,.023,.042), ivory, .007)
        wing.rotation_euler.z = angle
        moving.append(wing)
    model.attach(rotor, moving)
    status = model.anchor('SurveyLamp', (0,0,0))
    model.attach(status, [disc('Diffused scan status ring', (0,.10,2.092), .295,.044,ivory),
                          disc('Service panel status lens', (.296,-.388,.572), .071,.045,ivory,(pi/2,0,0))])
    model.keys(rotor, 'rotation_euler', [(1,(0,0,0)), (34,(0,0,pi/2)), (73,(0,0,3*pi/2)), (107,(0,0,2*pi))])
    rotor.animation_data.action.name = 'Aerial optical sweep'
    return rotor, status


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    ivory = rgb('Glazed porcelain composite', 'F1ECE1', .35, .12)
    sage = rgb('Celadon satin enamel', '79A89D', .38, .15)
    apricot = rgb('Apricot edge enamel', 'DFA582', .42, .10)
    carbon = rgb('Deep marine rubber', '334B50', .63, .08)
    stone = rgb('Limestone composite in warm gray', 'D3D2C3', .72, .08)
    glass = rgb('Twilight optical glass', '3A6472', .22, .40)
    alloy = rgb('Brushed champagne alloy', 'D3CAB4', .33, .61)
    mint = rgb('Mint-white frosted lens', 'DAEEE3', .34, .12)
    collection, root, moving = model.assembly('aerial-survey-station', aerial_survey_station, (0,0,0))
    surface_materials.lay_out_uvs([(collection,root,moving)])
    dressed = surface_materials.dress(bpy.data.materials, packed=True)
    model.studio()
    scene = bpy.context.scene
    scene.name = 'LUMA aerial survey station'
    scene.frame_end = 107
    scene.frame_set(1)
    camera = scene.camera
    camera.location = (4,-7,4.1)
    focus = Vector((0,0,1.19))
    camera.data.ortho_scale = 4.04
    camera.rotation_euler = (focus-camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type == 'VIEW_3D'):
        view = area.spaces.active
        view.shading.type = 'MATERIAL'
        view.region_3d.view_location = focus
        view.region_3d.view_distance = 5.8
        view.region_3d.view_rotation = (focus-camera.location).to_track_quat('-Z','Y')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'survey-range.blend'))
    surface_materials.disconnect(dressed)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
    model.publish(collection, root, moving, animations=True)
