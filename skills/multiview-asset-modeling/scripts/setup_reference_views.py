"""Place orthographic reference drawings in Blender at true scale.

    blender -b model.blend --python setup_reference_views.py -- \
        --length-m 6.4 --width-m 2.5 \
        --view side drawings/side.png 1840 120 410 \
        --view top drawings/top.png 1838 \
        --view front drawings/front.png 702 351 600 \
        --output working/model_refs.blend

Each --view takes: NAME PATH SPAN_PX [ANCHOR_X ANCHOR_Y]
  NAME      side | top | front | rear
  SPAN_PX   pixel distance in that image that equals the real length (side, top)
            or the real width (front, rear)
  ANCHOR    optional pixel (from the image's top-left) that should land on the world
            origin, e.g. the nose tip in side/top or the centreline at ground in front.
            Without it the image is centred on the origin.

Assumes the model's nose points along -Y (so Blender's Front view looks at the nose)
and the side/top drawings show the nose on the LEFT. Use --flip side top for drawings
with the nose on the right.

Each image becomes an empty named REF_<view> in a "References" collection, half
transparent, drawn behind the model and only visible in its own orthographic view
(Numpad 3 = side, 7 = top, 1 = front, Ctrl+1 = rear). Rerunning updates the same
empties. Never overwrites an existing .blend.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy

# rotation (degrees) that maps the image plane onto the view plane,
# and the axis/sign used to push the image behind the model
VIEWS = {
    "side":  {"rot": (90, 0, 90),  "push": (-1, 0, 0), "span": "length"},
    "top":   {"rot": (0, 0, 90),   "push": (0, 0, -1), "span": "length"},
    "front": {"rot": (90, 0, 0),   "push": (0, 1, 0),  "span": "width"},
    "rear":  {"rot": (90, 0, 180), "push": (0, -1, 0), "span": "width"},
}
TAG = "spmt_reference_view"


def cli_args():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def collection():
    col = bpy.data.collections.get("References")
    if col is None:
        col = bpy.data.collections.new("References")
        bpy.context.scene.collection.children.link(col)
    return col


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--length-m", type=float, help="Real overall length (for side/top)")
    ap.add_argument("--width-m", type=float, help="Real overall width (for front/rear)")
    ap.add_argument("--view", nargs="+", action="append", required=True,
                    metavar="ARG", help="NAME PATH SPAN_PX [ANCHOR_X ANCHOR_Y]")
    ap.add_argument("--flip", nargs="*", default=[], choices=list(VIEWS))
    ap.add_argument("--opacity", type=float, default=0.5)
    ap.add_argument("--distance", type=float, help="How far behind the model to put images (default 2x the largest size)")
    ap.add_argument("--output", required=True)
    a = ap.parse_args(cli_args())

    out = Path(a.output).resolve()
    if out.exists():
        raise FileExistsError(f"Refusing to overwrite {out}")
    size_ref = max(v for v in (a.length_m, a.width_m) if v) if (a.length_m or a.width_m) else None
    if size_ref is None:
        raise ValueError("Give --length-m and/or --width-m")
    distance = a.distance if a.distance is not None else 2.0 * size_ref
    col = collection()

    for spec in a.view:
        if len(spec) not in (3, 5):
            raise ValueError(f"--view needs NAME PATH SPAN_PX [ANCHOR_X ANCHOR_Y], got {spec}")
        name, path, span_px = spec[0], spec[1], float(spec[2])
        if name not in VIEWS:
            raise ValueError(f"Unknown view '{name}', use one of {', '.join(VIEWS)}")
        cfg = VIEWS[name]
        real = a.length_m if cfg["span"] == "length" else a.width_m
        if not real:
            raise ValueError(f"View '{name}' needs --{cfg['span']}-m")
        img = bpy.data.images.load(str(Path(path).resolve()), check_existing=True)
        w, h = img.size
        if not w or not h:
            raise RuntimeError(f"Could not read image size for {path}")
        metres_per_px = real / span_px

        obj_name = f"REF_{name}"
        obj = bpy.data.objects.get(obj_name)
        if obj is not None and obj.get(TAG) is None:
            raise RuntimeError(f"'{obj_name}' exists and was not created by this script")
        if obj is None:
            obj = bpy.data.objects.new(obj_name, None)
            col.objects.link(obj)
            obj[TAG] = name
        obj.empty_display_type = "IMAGE"
        obj.data = img
        # Blender draws the image so that its longer side equals the display size
        obj.empty_display_size = max(w, h) * metres_per_px
        if len(spec) == 5:
            ax, ay = float(spec[3]), float(spec[4])
            # offsets are in fractions of the drawn image; (-0.5, -0.5) centres it
            obj.empty_image_offset = (-ax / w, -(1.0 - ay / h))
        else:
            obj.empty_image_offset = (-0.5, -0.5)
        obj.rotation_euler = [math.radians(d) for d in cfg["rot"]]
        obj.location = [c * distance for c in cfg["push"]]
        obj.scale = (-1.0 if name in a.flip else 1.0, 1.0, 1.0)
        obj.use_empty_image_alpha = True
        obj.color[3] = a.opacity
        obj.show_empty_image_only_axis_aligned = True
        obj.empty_image_depth = "BACK"
        obj.hide_select = True
        print(f"{obj_name}: {w}x{h}px, {metres_per_px * 1000:.2f} mm/px, "
              f"display {obj.empty_display_size:.3f} m, offset {tuple(round(v, 4) for v in obj.empty_image_offset)}")

    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), check_existing=True)
    print("Saved", out)


if __name__ == "__main__":
    main()
