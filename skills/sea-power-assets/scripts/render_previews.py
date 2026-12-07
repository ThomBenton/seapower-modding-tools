"""Render non-destructive technical views from temporary cameras/lights in current process."""
import argparse
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import cli_args

p = argparse.ArgumentParser()
p.add_argument('--output-dir', required=True)
p.add_argument('--engine', default='WORKBENCH', choices=['WORKBENCH', 'EEVEE', 'CYCLES'],
               help='WORKBENCH (default) is fastest and gives clean technical views')
a = p.parse_args(cli_args())
out = Path(a.output_dir)
if out.exists() and any(out.glob('*.png')):
    raise FileExistsError('Output directory already contains PNG previews; refusing overwrite')
out.mkdir(parents=True, exist_ok=True)
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if not meshes:
    raise RuntimeError('No meshes to render')
pts = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
mins = Vector([min(v[i] for v in pts) for i in range(3)])
maxs = Vector([max(v[i] for v in pts) for i in range(3)])
center = (mins + maxs) * 0.5
radius = max((maxs-mins).length, 1.0)
cam_data = bpy.data.cameras.new('_preview_camera_data')
cam = bpy.data.objects.new('_preview_camera', cam_data)
bpy.context.scene.collection.objects.link(cam)
light_data = bpy.data.lights.new('_preview_light_data', 'AREA')
light = bpy.data.objects.new('_preview_light', light_data)
bpy.context.scene.collection.objects.link(light)
light.location = center + Vector((radius, -radius, radius))
light_data.energy = 1500
light_data.shape = 'DISK'
light_data.size = radius
scene = bpy.context.scene
old_camera, old_path, old_engine = scene.camera, scene.render.filepath, scene.render.engine
old_x, old_y, old_pct = scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage
views = {'front': (0, -1, 0), 'rear': (0, 1, 0), 'left': (-1, 0, 0), 'right': (1, 0, 0), 'top': (0, 0, 1), 'three_quarter': (1, -1, 0.7)}
try:
    scene.camera = cam
    wanted = {'WORKBENCH': ['BLENDER_WORKBENCH'], 'CYCLES': ['CYCLES'],
              # EEVEE was called BLENDER_EEVEE_NEXT in Blender 4.2-4.x and BLENDER_EEVEE before and after
              'EEVEE': ['BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE']}[a.engine]
    engine = None
    for candidate in wanted:
        try:
            scene.render.engine = candidate
            engine = candidate
            break
        except TypeError:
            continue
    if engine is None:
        raise RuntimeError(f'Render engine {a.engine} is not available in this Blender build')
    if engine == 'CYCLES':
        scene.cycles.samples = 16
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1024, 768, 100
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = radius * 1.3
    for name, direction in views.items():
        cam.location = center + Vector(direction).normalized() * radius * 2.0
        cam.rotation_euler = (center-cam.location).to_track_quat('-Z', 'Y').to_euler()
        target = out / f'{name}.png'
        if target.exists():
            raise FileExistsError(target)
        scene.render.filepath = str(target)
        bpy.ops.render.render(write_still=True)
        print('Rendered', target)
finally:
    scene.camera, scene.render.filepath, scene.render.engine = old_camera, old_path, old_engine
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = old_x, old_y, old_pct
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(light, do_unlink=True)
    bpy.data.cameras.remove(cam_data)
    bpy.data.lights.remove(light_data)
