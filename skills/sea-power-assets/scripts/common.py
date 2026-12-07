"""Shared helpers; importable from Blender's Python and system Python."""
import json
import os
import sys
import hashlib
from pathlib import Path


def cli_args():
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


def save_json(path, data):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def sha256(path):
    if not path or not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def refuse_overwrite(path):
    if Path(path).exists():
        raise FileExistsError(f'Refusing to overwrite existing file: {path}')
