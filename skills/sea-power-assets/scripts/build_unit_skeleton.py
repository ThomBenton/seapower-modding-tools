"""Build the ROOT_<unit> hierarchy and categorized node empties for a Sea Power unit.

Run in Blender (background or UI) on a WORKING COPY of your model:

    blender -b working/my_unit.blend --python scripts/build_unit_skeleton.py -- \
        --spec references/unit_spec.example.json --output working/my_unit_skeleton.blend

What it does
------------
* Creates (or updates) an empty called ROOT_<unit> at the world origin.
* Parents the listed hull objects under it, keeping their world position.
* Optionally applies rotation/scale on the hull objects (opt-in, off by default).
* Creates one empty per node in the spec, shaped by its name prefix:
      Mount_*       -> CUBE          (weapon mounts, launchers, turrets)
      Node_Radar_*  -> SINGLE_ARROW  (radar / sensor reference points)
      Effect_*      -> SPHERE        (muzzle flash, exhaust, smoke)
      Collider_*    -> CUBE, scaled to the given half-extents (hitboxes)

Safety
------
* Rerunnable: every object the script creates is tagged with a custom property.
  On a rerun, tagged objects are updated in place instead of duplicated.
* It refuses to touch an untagged object that happens to have the same name as a node.
* It never overwrites an existing .blend; --output must be a new path.

The naming and shapes are conventions that make a model easy to read and to
wire up in .ini files. Verify pivots, axes and names against a known-working
unit before relying on them in game.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy

TAG = "spmt_managed_by"
PREFIX_DISPLAY = {
    "Mount_": "CUBE",
    "Node_Radar_": "SINGLE_ARROW",
    "Effect_": "SPHERE",
    "Collider_": "CUBE",
}


def cli_args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def display_type_for(name):
    for prefix, display in PREFIX_DISPLAY.items():
        if name.startswith(prefix):
            return display
    return None


def get_or_create_empty(name, unit, display):
    obj = bpy.data.objects.get(name)
    if obj is not None:
        if obj.get(TAG) != unit:
            raise RuntimeError(
                f"'{name}' already exists and was not created by this script; "
                "rename it or remove it before running the skeleton builder.")
        if obj.type != "EMPTY":
            raise RuntimeError(f"'{name}' is tagged but is not an empty")
    else:
        obj = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(obj)
        obj[TAG] = unit
    obj.empty_display_type = display
    return obj


def apply_rot_scale(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        if o.data is not None and o.data.users > 1:
            raise RuntimeError(f"'{o.name}' shares mesh data with other objects; "
                               "make it single-user before applying transforms")
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def build(spec):
    unit = spec["unit"]
    root_name = f"ROOT_{unit}"
    root = get_or_create_empty(root_name, unit, "PLAIN_AXES")
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()

    hulls = []
    for hull_name in spec.get("hull_objects", []):
        obj = bpy.data.objects.get(hull_name)
        if obj is None:
            raise RuntimeError(f"Hull object '{hull_name}' not found")
        hulls.append(obj)
    if hulls and spec.get("apply_transforms", False):
        apply_rot_scale(hulls)
    for obj in hulls:
        world = obj.matrix_world.copy()
        obj.parent = root
        obj.matrix_world = world

    created, updated = [], []
    for node in spec.get("nodes", []):
        name = node["name"]
        display = display_type_for(name)
        if display is None:
            raise RuntimeError(
                f"Node '{name}' has no known prefix ({', '.join(PREFIX_DISPLAY)})")
        existed = name in bpy.data.objects
        obj = get_or_create_empty(name, unit, display)
        parent_name = node.get("parent", root_name)
        parent = bpy.data.objects.get(parent_name)
        if parent is None:
            raise RuntimeError(f"Parent '{parent_name}' for '{name}' not found "
                               "(list parents before their children in the spec)")
        obj.parent = parent
        obj.matrix_parent_inverse.identity()
        obj.location = node.get("location", [0.0, 0.0, 0.0])
        obj.rotation_euler = [math.radians(a) for a in node.get("rotation_deg", [0.0, 0.0, 0.0])]
        if name.startswith("Collider_"):
            half = node.get("half_extents", [0.5, 0.5, 0.5])
            obj.empty_display_size = 1.0
            obj.scale = half
        else:
            obj.empty_display_size = node.get("display_size", 0.25)
            obj.scale = (1.0, 1.0, 1.0)
        (updated if existed else created).append(name)
    return root_name, created, updated


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--spec", required=True, help="JSON unit spec")
    p.add_argument("--output", required=True, help="New .blend path to save the result")
    a = p.parse_args(cli_args())
    out = Path(a.output).resolve()
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    if bpy.data.filepath and Path(bpy.data.filepath).resolve() == out:
        raise ValueError("--output must differ from the opened file")
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
    root, created, updated = build(spec)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), check_existing=True)
    print(f"{root}: {len(created)} nodes created, {len(updated)} updated -> {out}")


if __name__ == "__main__":
    main()
