"""Save current opened .blend to a new, non-existing path."""
import argparse
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import cli_args, refuse_overwrite

p = argparse.ArgumentParser()
p.add_argument('--output', required=True)
a = p.parse_args(cli_args())
if not bpy.data.filepath:
    raise RuntimeError('Open a saved source .blend first.')
source = Path(bpy.data.filepath).resolve()
target = Path(a.output).resolve()
if source == target:
    raise ValueError('Working copy path must differ from source.')
refuse_overwrite(target)
target.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(target), check_existing=True)
print(f'Saved working copy: {target}')
