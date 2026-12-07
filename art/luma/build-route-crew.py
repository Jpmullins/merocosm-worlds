"""Export two route crew costumes, including the cargo hold, carry and guide actions."""

from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import bpy
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location('route_crew_rig',SOURCE/'build-crew.py')
crew = module_from_spec(spec)
spec.loader.exec_module(crew)

LOOKS = [
    ('luma-courier','Field courier',('AD664B','624137','F2C087','E2AD88'),'C-08',-1,'courier'),
    ('luma-guide','Garden guide',('568E83','34594F','C9C698','DBE9C7'),'G-12',1,'guide'),
]

for index,(asset,name,palette,badge,side,costume) in enumerate(LOOKS):
    collection = bpy.data.collections.new(name)
    crew.scene.collection.children.link(collection)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children[collection.name]
    rig, mesh = crew.character(name,palette,badge,side,costume)
    crew.clips(rig,costume)
    crew.scene.frame_set(1)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=str(crew.output / (asset + '.glb')),use_selection=True,
                              export_animations=True,export_animation_mode='NLA_TRACKS',
                              export_optimize_animation_size=True,export_frame_range=False,
                              export_all_vertex_colors=False)
    rig.location.x = (index-.5)*1.70
    if costume == 'courier':
        for track in rig.animation_data.nla_tracks:
            track.mute = track.name != 'Hold cargo'

crew.scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.region_3d.view_location = (0,0,1.19)
            view.region_3d.view_distance = 5.30
            view.region_3d.view_rotation = Vector((2,-9,2.55)).to_track_quat('Z','Y')
            view.shading.color_type = 'MATERIAL'
            view.overlay.show_overlays = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'route-crew.blend'),compress=True)
