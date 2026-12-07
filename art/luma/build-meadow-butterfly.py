"""Build an original, articulated meadow pollinator with membrane veins and edge spots."""

from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector


SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('luma_assembly', SOURCE/'build-campus-tram.py')
model = module_from_spec(spec)
spec.loader.exec_module(model)
kit = model.kit
tube = model.equipment.tube


def ellipsoid(name, center, size, material, segments=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=center)
    obj = bpy.context.object
    obj.name, obj.scale = name,size
    obj.data.materials.append(material)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def membrane(side, shape, center, hindwing):
    # The bands follow the outline and each cell shares its border with the next.
    # This keeps the dramatic edge markings legible even in the campus overview.
    vertices = []
    outline = []
    for i,start in enumerate(shape):
        end = shape[(i+1)%len(shape)]
        outline.extend(tuple(a*(1-t)+b*t for a,b in zip(start,end)) for t in (.19,.81))
    count = len(outline)
    def point(x, y, u):
        z = .011*sin(pi*u) - .009*(x-.045) + (.002 if hindwing else .008)
        return (side*x, y, z)
    for fraction in (.05,.55,.78,.89,1):
        vertices += [point(center[0]+(x-center[0])*fraction,center[1]+(y-center[1])*fraction,fraction) for x,y in outline]
    polygons = [tuple(range(count))] + [(row*count+i,row*count+(i+1)%count,(row+1)*count+(i+1)%count,(row+1)*count+i)
                for row in range(4) for i in range(count)]
    if side<0:
        polygons = [tuple(reversed(poly)) for poly in polygons]
    skin = kit.mesh('Sculpted chitin wing membrane', vertices, polygons, tangerine)
    for material in (ochre,scarlet,edge):
        skin.data.materials.append(material)
    for i, polygon in enumerate(skin.data.polygons):
        if i>0:
            band, segment = divmod(i-1,count)
            lane = segment//2
            polygon.material_index = 3 if band == 3 else (2 if (lane+2*band)%5 == 0 else 1 if band==0 or lane%4==0 else 0)
        polygon.use_smooth = True
    skin.modifiers.new('Thin chitin membrane','SOLIDIFY').thickness = .0009

    for i,(x,y) in enumerate(shape):
        if x<.082 or i%2:
            continue
        u,v = center
        knot = point(u+(x-u)*.39,v+(y-v)*.43,.44)
        tip = point(u+(x-u)*.91,v+(y-v)*.91,.91)
        points = [(side*u,v,.013 if hindwing else .019), (knot[0],knot[1],knot[2]+.0011), (tip[0],tip[1],tip[2]+.0010)]
        tube('Pigmented branching wing vein',points,.00086,vein)
    for i,(x,y) in enumerate(shape):
        if x<.085 or i%3==1:
            continue
        u,v = center
        cx,cy,cz = point(u+(x-u)*.941,v+(y-v)*.941,.941)
        ellipsoid('Cream spot inside the dark trailing edge',(cx,cy,cz+.0006),(.0068,.0045,.0023),cream,12,6)


def butterfly():
    ellipsoid('Velvet thorax',(0,-.019,.016),(.026,.064,.030),edge)
    ellipsoid('Tapered sienna abdomen',(0,.073,.017),(.021,.083,.023),vein)
    ellipsoid('Fur-lined head',(0,-.090,.018),(.026,.025,.024),edge)
    for side in (-1,1):
        ellipsoid('Reflective compound eye',(side*.019,-.099,.026),(.012,.015,.014),eye)
        terminal = (side*.059,-.204,.058)
        tube('Tapered antenna with recurved tip',[(side*.010,-.105,.037),(side*.024,-.133,.048),(side*.051,-.180,.058),terminal],.0025,edge)
        ellipsoid('Smooth club on antenna',terminal,(.0048,.010,.0042),vein,12,6)
        for row in range(3):
            y = -.052+row*.037
            tube('Articulated walking leg',[(side*.013,y,.004),(side*.038,y+.011,-.018),(side*.048,y+.024,-.039),
                (side*.039,y+.041,-.044)],.0029,edge)
    fore = [(.028,-.014),(.080,-.099),(.137,-.145),(.208,-.173),(.275,-.178),(.327,-.156),(.339,-.126),(.313,-.081),
        (.291,-.041),(.244,-.006),(.196,.019),(.139,.034),(.075,.022)]
    hind = [(.028,.008),(.091,-.011),(.147,.006),(.205,.029),(.253,.061),(.257,.091),(.241,.126),(.219,.135),
        (.205,.159),(.173,.151),(.150,.161),(.121,.144),(.092,.150),(.059,.108),(.034,.065)]
    wings = []
    for side,name in ((-1,'ButterflyLeftWing'),(1,'ButterflyRightWing')):
        wing = model.anchor(name,(side*.018,0,.016))
        before = set(bpy.context.collection.objects)
        ellipsoid('Flexible root of the wing',(side*.025,0,.014),(.021,.021,.010),vein,12,6)
        membrane(side,hind,(.091,.058),True)
        membrane(side,fore,(.108,-.041),False)
        model.attach(wing,[obj for obj in bpy.context.collection.objects if obj not in before])
        wings.append(wing)
    return wings


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rgb = kit.material
    tangerine = rgb('Warm monarch amber membrane','DF9A46',.55)
    ochre = rgb('Honey inner membrane','E8BB69',.54)
    scarlet = rgb('Burnt terracotta membrane','B6603A',.57)
    edge = rgb('Deep cocoa chitin edge','483528',.60)
    vein = rgb('Cinnamon pigment and wing veins','794D34',.60)
    cream = rgb('Soft cream edge spots','F2DDB1',.55)
    eye = rgb('Dark polished compound eye','3B2D24',.28,.09)
    scene = bpy.context.scene
    scene.name = 'Meadow butterfly'
    scene.render.fps,scene.frame_end = 24,73
    collection,root,wings = model.assembly('meadow-butterfly',butterfly,(0,0,.052))
    for wing,sign in zip(wings,(-1,1)):
        keys = [(frame,(0,-sign*angle,0)) for frame,angle in [(1,0),(5,.94),(9,-.19),(13,.87),(17,-.11),(22,.91),
            (27,.13),(33,.17),(39,.86),(43,-.16),(47,.91),(52,.14),(60,.21),(65,.82),(69,-.12),(73,0)]]
        model.keys(wing,'rotation_euler',keys)
    model.studio()
    view = Vector((0,0,.061))
    scene.camera.location = (.74,-1.16,1.38)
    scene.camera.data.ortho_scale = .94
    scene.camera.rotation_euler = (view-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
    bpy.ops.object.select_all(action='DESELECT')
    for area in (area for screen in bpy.data.screens for area in screen.areas if area.type=='VIEW_3D'):
        space = area.spaces.active
        space.shading.color_type = 'MATERIAL'
        space.region_3d.view_location,space.region_3d.view_distance = view,1.6
        space.region_3d.view_rotation = (view-scene.camera.location).to_track_quat('-Z','Y')
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'meadow-butterfly.blend'))
    model.publish(collection,root,wings,animations=True)
