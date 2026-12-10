"""Apply the shared LUMA surfaces in Blender and lay out their asset-space UVs."""

from hashlib import blake2b
from json import loads
from pathlib import Path
from re import sub

import bpy


ROOT = Path(__file__).resolve().parents[2]
CATALOG = loads((ROOT / 'src/shared/luma-surface-materials.json').read_text())
BINDINGS = {name: (surface, definition) for surface,definition in CATALOG.items()
            for name in definition['materials']}
TEXTURES = ROOT / 'public' / 'luma-materials'


def binding(material):
    return BINDINGS.get(sub(r'\.\d{3}$','',material.name)) if material else None


def site_finish(entry, requested):
    finish = entry.get('finish')
    if not finish:
        return None
    options = finish['options']
    option = next((item for item in options if item['id'] == requested), options[0])
    return finish['material'], option


def tint_copy(source, option):
    material = source.copy()
    material.name = source.name + ' · ' + option['name']
    material.asset_clear()
    swatch = option['color'][1:]
    srgb = [int(swatch[i:i+2],16) / 255 for i in (0,2,4)]
    color = tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in srgb) + (1,)
    material.diffuse_color = tuple(a*b for a,b in zip(material.diffuse_color,color))
    shader = material.node_tree and material.node_tree.nodes.get('Principled BSDF')
    if shader:
        socket = shader.inputs['Base Color']
        if socket.is_linked:
            tree = material.node_tree
            base = socket.links[0].from_socket
            tint = tree.nodes.new('ShaderNodeMixRGB')
            tint.name, tint.blend_type = 'LUMA colorway', 'MULTIPLY'
            tint.inputs[0].default_value = 1
            tint.inputs[2].default_value = color
            tree.links.new(base,tint.inputs[1])
            tree.links.new(tint.outputs['Color'],socket)
        else:
            socket.default_value = tuple(a*b for a,b in zip(socket.default_value,color))
    return material


def lay_out_uvs(assemblies):
    bpy.context.view_layer.update()
    for collection,root,_ in assemblies:
        inverse = root.matrix_world.inverted()
        for obj in collection.objects:
            if obj.type != 'MESH':
                continue
            mesh = obj.data
            slots = [binding(material) for material in mesh.materials]
            if not any(slots):
                continue
            vertex_matrix = inverse @ obj.matrix_world
            normal_matrix = vertex_matrix.to_3x3().inverted_safe().transposed()
            uvs = mesh.uv_layers.active or mesh.uv_layers.new(name='UVMap')
            # Each dressed stone or board uses a reproducible offcut of its tile.
            digest = blake2b((collection.name+'\0'+obj.name).encode(),digest_size=4).digest()
            offset = (int.from_bytes(digest[:2],'little')/65536,int.from_bytes(digest[2:],'little')/65536)
            for face in mesh.polygons:
                finish = slots[face.material_index]
                if not finish:
                    continue
                size_u,size_v = finish[1]['tileMeters']
                normal = normal_matrix @ face.normal
                axis = max(range(3), key=lambda i: abs(normal[i]))
                u,v = [(2,1),(0,2),(0,1)][axis]
                for loop_index in face.loop_indices:
                    xyz = vertex_matrix @ mesh.vertices[mesh.loops[loop_index].vertex_index].co
                    uvs.uv[loop_index].vector = (xyz[u]/size_u+offset[0],xyz[v]/size_v+offset[1])


def dress(materials, packed=False):
    inputs = []
    for material in set(materials):
        match = binding(material)
        if not match or not material.use_nodes:
            continue
        name,definition = match
        tree = material.node_tree
        shader = tree.nodes.get('Principled BSDF')
        if shader is None or tree.nodes.get('LUMA albedo'):
            continue

        def image_node(kind, colorspace):
            image = bpy.data.images.load(str(TEXTURES / f'{name}-{kind}.png'),check_existing=True)
            image.colorspace_settings.name = colorspace
            if packed and not image.packed_file:
                image.pack()
            node = tree.nodes.new('ShaderNodeTexImage')
            node.name = 'LUMA albedo' if kind == 'color' else 'LUMA '+kind
            node.label = name+' '+kind
            node.image = image
            node.extension = 'REPEAT'
            return node

        albedo = image_node('color','sRGB')
        albedo.location = (-630,380)
        tint = tree.nodes.new('ShaderNodeMixRGB')
        tint.location = (-310,380)
        tint.blend_type = 'MULTIPLY'
        tint.inputs[0].default_value = 1
        tint.inputs[2].default_value = shader.inputs['Base Color'].default_value
        tree.links.new(albedo.outputs['Color'],tint.inputs[1])
        tree.links.new(tint.outputs['Color'],shader.inputs['Base Color'])
        normal = tree.nodes.new('ShaderNodeNormalMap')
        normal.location = (-310,100)
        normal.inputs['Strength'].default_value = definition['normalStrength']
        detail = image_node('normal','Non-Color')
        detail.location = (-630,100)
        tree.links.new(detail.outputs['Color'],normal.inputs['Color'])
        tree.links.new(normal.outputs['Normal'],shader.inputs['Normal'])
        roughness = image_node('roughness','Non-Color')
        roughness.location = (-630,-200)
        tree.links.new(roughness.outputs['Color'],shader.inputs['Roughness'])
        inputs.extend((tree,shader.inputs[key]) for key in ('Base Color','Normal','Roughness'))
        if packed:
            material.asset_mark()
            material.asset_data.description = 'LUMA ' + name.replace('-',' ') + ' with packed surface maps'
    return inputs


def disconnect(inputs):
    """Keep the Merocosm GLBs compact. The palette remains on the glTF material."""
    for tree,socket in inputs:
        for link in list(socket.links):
            tree.links.remove(link)
