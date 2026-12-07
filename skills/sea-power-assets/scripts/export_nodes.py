"""List every node under ROOT_<unit> with its position in Unity axes.

Use the output when filling in mount, sensor and effect positions in a unit's
.ini files, instead of reading coordinates off the Blender sidebar by hand.

    blender -b working/my_unit_skeleton.blend --python scripts/export_nodes.py -- \
        --unit swe_example --blender-forward=-Y --output reports/swe_example_nodes.json

Writes <output>.json and a matching <output>.csv.

Axis conversion
---------------
Unity: +X right, +Y up, +Z forward (left-handed). Blender: +Z up (right-handed).
Which Blender axis your model's nose points along depends on how it was built,
so --blender-forward is required (write it as --blender-forward=-Y so the minus
sign is not read as a new option):
    +Y  -> unity = ( x,  z,  y)
    -Y  -> unity = (-x,  z, -y)
Positions are in scene units multiplied by the scene's unit scale. Check one
known node in game before trusting the rest; your exporter settings decide what
the game actually sees.

The script also lints the hierarchy: empties under the root whose names don't
use a known prefix are reported as warnings.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

PREFIXES = ("Mount_", "Node_Radar_", "Effect_", "Collider_")


def cli_args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def to_unity(v, forward):
    x, y, z = v
    return (x, z, y) if forward == "+Y" else (-x, z, -y)


def category(name):
    for p in PREFIXES:
        if name.startswith(p):
            return p.rstrip("_")
    return None


def walk(obj):
    for child in obj.children:
        yield child
        yield from walk(child)


def r(vals, n=4):
    return [round(float(v), n) + 0.0 for v in vals]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--unit", required=True)
    p.add_argument("--blender-forward", required=True, choices=["+Y", "-Y"])
    p.add_argument("--output", required=True, help="Path for the .json (a .csv is written next to it)")
    a = p.parse_args(cli_args())

    root = bpy.data.objects.get(f"ROOT_{a.unit}")
    if root is None:
        raise RuntimeError(f"ROOT_{a.unit} not found; run build_unit_skeleton.py first")
    scale = bpy.context.scene.unit_settings.scale_length
    bpy.context.view_layer.update()

    nodes, warnings = [], []
    if scale != 1.0:
        warnings.append(f"Scene unit scale is {scale}, not 1.0; positions below are multiplied by it")
    for obj in walk(root):
        cat = category(obj.name)
        if obj.type == "EMPTY" and cat is None:
            warnings.append(f"Empty '{obj.name}' has no known prefix ({', '.join(PREFIXES)})")
        if cat is None:
            continue
        world = [c * scale for c in obj.matrix_world.translation]
        nodes.append({
            "name": obj.name,
            "category": cat,
            "parent": obj.parent.name if obj.parent else None,
            "blender_world": r(world),
            "unity": r(to_unity(world, a.blender_forward)),
        })

    meshes = [o for o in walk(root) if o.type == "MESH"]
    extents = None
    if meshes:
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        lo = [min(p[i] for p in pts) * scale for i in range(3)]
        hi = [max(p[i] for p in pts) * scale for i in range(3)]
        size = [h - l for l, h in zip(lo, hi)]
        # width = Blender X, length = Blender Y, height = Blender Z for either forward choice
        extents = {"length_m": round(size[1], 3), "width_m": round(size[0], 3), "height_m": round(size[2], 3)}
    else:
        warnings.append("No mesh objects under the root; overall size not computed")

    result = {
        "schema": "seapower-nodes-v1",
        "unit": a.unit,
        "source_blend": bpy.data.filepath,
        "blender_forward": a.blender_forward,
        "overall_size": extents,
        "nodes": nodes,
        "warnings": warnings,
    }
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    with out.with_suffix(".csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["name", "category", "parent", "unity_x", "unity_y", "unity_z"])
        for n in nodes:
            w.writerow([n["name"], n["category"], n["parent"], *n["unity"]])
    print(f"{len(nodes)} nodes, {len(warnings)} warnings -> {out} (+ .csv)")
    for msg in warnings:
        print("WARNING:", msg)


if __name__ == "__main__":
    main()
