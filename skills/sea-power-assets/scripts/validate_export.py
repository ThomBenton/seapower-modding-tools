"""Run in a fresh Blender process: blender -b --factory-startup --python validate_export.py -- --asset ... --baseline ... --profile ... --output ..."""
import argparse
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import cli_args, load_json, save_json, refuse_overwrite
from inspect_asset import inspect


def import_asset(path):
    ext = Path(path).suffix.lower()
    if ext == '.fbx':
        if not hasattr(bpy.ops.wm, 'fbx_import') and not hasattr(bpy.ops.import_scene, 'fbx'):
            raise RuntimeError('FBX importer not installed/enabled in this Blender version')
        if hasattr(bpy.ops.wm, 'fbx_import'):
            bpy.ops.wm.fbx_import(filepath=path)
        else:
            bpy.ops.import_scene.fbx(filepath=path)
    elif ext in ('.glb', '.gltf'):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == '.obj':
        if hasattr(bpy.ops.wm, 'obj_import'):
            bpy.ops.wm.obj_import(filepath=path)
        else:
            bpy.ops.import_scene.obj(filepath=path)
    elif ext == '.blend':
        bpy.ops.wm.open_mainfile(filepath=path)
    else:
        raise RuntimeError(f'No verified importer for {ext}; use a known-working import script and extend import_asset')


def check(label, ok, detail=None):
    return {'check': label, 'status': 'pass' if ok else 'fail', 'detail': detail}


def skip(label, reason):
    return {'check': label, 'status': 'not_checked', 'detail': reason}


def compare(baseline, current, profile):
    cfg = profile.get('validation', {})
    tests = []
    a, b = baseline['objects'], current['objects']
    names_a, names_b = set(a), set(b)
    if cfg.get('compare_object_names', True):
        tests.append(check('all baseline object names present', names_a <= names_b, {'missing': sorted(names_a - names_b), 'added': sorted(names_b - names_a)}))
    else:
        tests.append(skip('object names', 'disabled in profile'))
    required = set(profile.get('expected_object_names', []))
    if required:
        tests.append(check('required object names', required <= names_b, {'missing': sorted(required - names_b)}))
    else:
        tests.append(skip('required object names', 'no verified required names provided'))
    if cfg.get('compare_dimensions', True):
        abs_tol = cfg.get('dimension_absolute_tolerance_m', 0.005)
        rel_tol = cfg.get('dimension_relative_tolerance', 0.001)
        differences = {}
        for name in names_a & names_b:
            x, y = a[name]['world_dimensions'], b[name]['world_dimensions']
            if any(abs(i-j) > abs_tol + rel_tol * max(abs(i), abs(j)) for i, j in zip(x, y)):
                differences[name] = {'baseline': x, 'reimported': y}
        tests.append(check('dimensions', not differences, differences))
    else:
        tests.append(skip('dimensions', 'disabled in profile'))
    for key, label, field in (
        ('compare_triangle_counts', 'source triangle counts', 'triangles'),
        ('compare_uv_layer_counts', 'UV layer counts', 'uv_layers'),
        ('compare_material_slot_counts', 'material slot counts', 'material_slots'),
    ):
        if not cfg.get(key, False):
            tests.append(skip(label, 'disabled until format preservation is verified'))
            continue
        diffs = {}
        for name in names_a & names_b:
            if 'mesh' not in a[name] or 'mesh' not in b[name]:
                continue
            va, vb = a[name]['mesh'][field], b[name]['mesh'][field]
            va = len(va) if isinstance(va, list) else va
            vb = len(vb) if isinstance(vb, list) else vb
            if va != vb:
                diffs[name] = [va, vb]
        tests.append(check(label, not diffs, diffs))
    if cfg.get('compare_pivots', False):
        diffs = {}
        for name in names_a & names_b:
            x, y = a[name]['world_origin'], b[name]['world_origin']
            if any(abs(i-j) > 1e-4 for i, j in zip(x, y)):
                diffs[name] = [x, y]
        tests.append(check('world pivots', not diffs, diffs))
    else:
        tests.append(skip('world pivots', 'disabled until format pivot behavior verified'))
    if cfg.get('compare_hierarchy', False):
        diffs = {n: [a[n]['parent'], b[n]['parent']] for n in names_a & names_b if a[n]['parent'] != b[n]['parent']}
        tests.append(check('parent hierarchy', not diffs, diffs))
    else:
        tests.append(skip('parent hierarchy', 'disabled until format hierarchy behavior verified'))
    tests.append(check('missing textures in reimport', not current['missing_textures'], current['missing_textures']))
    return tests


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--asset', required=True)
    p.add_argument('--baseline', required=True)
    p.add_argument('--profile', required=True)
    p.add_argument('--output', required=True)
    a = p.parse_args(cli_args())
    refuse_overwrite(a.output)
    profile = load_json(a.profile)
    baseline = load_json(a.baseline)
    result = {'schema': 'sea-power-validation-v1', 'asset': str(Path(a.asset).resolve()),
              'baseline': a.baseline, 'profile': a.profile, 'tests': [], 'error': None}
    try:
        if not Path(a.asset).is_file():
            raise FileNotFoundError(a.asset)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        import_asset(str(Path(a.asset).resolve()))
        current = inspect()
        result['reimport_inventory'] = current
        result['tests'] = compare(baseline, current, profile)
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
        result['tests'].append(check('import and inspection', False, result['error']))
    result['status'] = ('fail' if result['error'] or any(t['status'] == 'fail' for t in result['tests'])
                        else 'pass_with_unchecked' if any(t['status'] == 'not_checked' for t in result['tests']) else 'pass')
    save_json(a.output, result)
    print('Validation:', result['status'], '->', a.output)
    if result['status'] == 'fail':
        sys.exit(2)

if __name__ == '__main__':
    main()
