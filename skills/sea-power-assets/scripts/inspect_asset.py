"""Blender -b file.blend --python inspect_asset.py -- --output reports/before.json"""
import argparse
import os
import sys
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import cli_args, save_json, sha256, refuse_overwrite


def vec(v):
    return [round(float(x), 8) for x in v]


def mesh_stats(obj, depsgraph):
    raw = obj.data
    raw.calc_loop_triangles()
    result = {
        'vertices': len(raw.vertices), 'edges': len(raw.edges),
        'polygons': len(raw.polygons), 'triangles': len(raw.loop_triangles),
        'uv_layers': [u.name for u in raw.uv_layers],
        'material_slots': [slot.material.name if slot.material else None for slot in obj.material_slots],
        'material_indices': sorted(set(int(p.material_index) for p in raw.polygons)),
        'shape_keys': [k.name for k in raw.shape_keys.key_blocks] if raw.shape_keys else [],
    }
    evaluated = obj.evaluated_get(depsgraph)
    temp = evaluated.to_mesh()
    try:
        temp.calc_loop_triangles()
        result['evaluated'] = {
            'vertices': len(temp.vertices), 'polygons': len(temp.polygons),
            'triangles': len(temp.loop_triangles)
        }
    finally:
        evaluated.to_mesh_clear()
    return result


def inspect():
    dg = bpy.context.evaluated_depsgraph_get()
    objects = {}
    for o in bpy.data.objects:
        row = {
            'type': o.type, 'parent': o.parent.name if o.parent else None,
            'location': vec(o.location), 'rotation_euler': vec(o.rotation_euler),
            'rotation_mode': o.rotation_mode, 'scale': vec(o.scale),
            'world_dimensions': vec(o.dimensions),
            'world_origin': vec(o.matrix_world.translation),
            'world_matrix': [[round(float(x), 8) for x in r] for r in o.matrix_world],
            'modifiers': [{'name': m.name, 'type': m.type} for m in o.modifiers],
            'animation_action': o.animation_data.action.name if o.animation_data and o.animation_data.action else None,
        }
        if o.type == 'MESH':
            row['mesh'] = mesh_stats(o, dg)
            row['mesh_data_name'] = o.data.name
        objects[o.name] = row
    textures = []
    for img in bpy.data.images:
        raw_path = img.filepath
        resolved = bpy.path.abspath(raw_path, library=img.library) if raw_path else ''
        packed = bool(img.packed_file)
        textures.append({'name': img.name, 'path': raw_path, 'resolved_path': resolved,
                         'packed': packed, 'source': img.source,
                         'exists': packed or (bool(resolved) and os.path.isfile(resolved)) or img.source == 'GENERATED'})
    material_images = {}
    for mat in bpy.data.materials:
        images = []
        if mat.use_nodes and mat.node_tree:
            for node in mat.node_tree.nodes:
                if node.type == 'TEX_IMAGE':
                    images.append({'node': node.name, 'image': node.image.name if node.image else None})
        material_images[mat.name] = images
    meshes = [r['mesh'] for r in objects.values() if 'mesh' in r]
    source = bpy.data.filepath
    return {
        'schema': 'sea-power-inventory-v1', 'source_blend': source,
        'source_sha256': sha256(source),
        'blender_version': bpy.app.version_string, 'render_engine': bpy.context.scene.render.engine,
        'unit_system': bpy.context.scene.unit_settings.system,
        'unit_scale_length': bpy.context.scene.unit_settings.scale_length,
        'objects': objects, 'textures': textures, 'material_images': material_images,
        'totals': {k: sum(m[k] for m in meshes) for k in ('vertices', 'edges', 'polygons', 'triangles')},
        'evaluated_triangles': sum(m['evaluated']['triangles'] for m in meshes),
        'missing_textures': [t['name'] for t in textures if not t['exists']]
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', required=True)
    p.add_argument('--allow-overwrite', action='store_true')
    a = p.parse_args(cli_args())
    if not a.allow_overwrite:
        refuse_overwrite(a.output)
    data = inspect()
    save_json(a.output, data)
    print(f"Inventory saved: {a.output} ({len(data['objects'])} objects, {data['totals']['triangles']} source triangles)")

if __name__ == '__main__':
    main()
