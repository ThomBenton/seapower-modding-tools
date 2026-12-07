"""System Python: python generate_report.py --before ... --after ... --validation ... --output ..."""
import argparse
from pathlib import Path
from common import load_json, save_json, refuse_overwrite


def fmt(v):
    return ', '.join(f'{x:.4f}' for x in v)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--before', required=True)
    p.add_argument('--after', required=True)
    p.add_argument('--validation', required=True)
    p.add_argument('--output', required=True)
    a = p.parse_args()
    refuse_overwrite(a.output)
    b, c, v = (load_json(x) for x in (a.before, a.after, a.validation))
    names_b, names_c = set(b['objects']), set(c['objects'])
    changed = {}
    for name in sorted(names_b & names_c):
        x, y = b['objects'][name], c['objects'][name]
        fields = ['location', 'rotation_euler', 'scale', 'world_dimensions', 'world_origin', 'parent', 'modifiers', 'mesh']
        diffs = {k: {'before': x.get(k), 'after': y.get(k)} for k in fields if x.get(k) != y.get(k)}
        if diffs:
            changed[name] = diffs
    report = {
        'schema': 'sea-power-change-report-v1',
        'source': b.get('source_blend'), 'source_sha256': b.get('source_sha256'),
        'working_file': c.get('source_blend'), 'blender_version': c.get('blender_version'),
        'before_totals': b['totals'], 'after_totals': c['totals'],
        'before_evaluated_triangles': b.get('evaluated_triangles'),
        'after_evaluated_triangles': c.get('evaluated_triangles'),
        'objects_added': sorted(names_c - names_b), 'objects_removed': sorted(names_b - names_c),
        'objects_modified': changed,
        'missing_textures_before': b.get('missing_textures', []),
        'missing_textures_after': c.get('missing_textures', []),
        'export_validation_status': v.get('status'), 'validation_tests': v.get('tests', []),
        'in_game_test': 'not_performed'
    }
    lines = [
        '# Sea Power asset change report', '',
        f"- Source: `{report['source']}`", f"- Source SHA-256: `{report['source_sha256']}`",
        f"- Working file: `{report['working_file']}`", f"- Blender: {report['blender_version']}",
        f"- Export validation: **{report['export_validation_status']}**", '- In-game test: **not performed**', '',
        '## Mesh statistics', '', '| Metric | Before | After |', '|---|---:|---:|'
    ]
    for key in ('vertices', 'edges', 'polygons', 'triangles'):
        lines.append(f"| {key} | {b['totals'][key]} | {c['totals'][key]} |")
    lines.append(f"| evaluated triangles | {b.get('evaluated_triangles')} | {c.get('evaluated_triangles')} |")
    lines += ['', '## Object changes', '',
              f"- Added: {', '.join(report['objects_added']) or 'none'}",
              f"- Removed: {', '.join(report['objects_removed']) or 'none'}",
              f"- Modified: {', '.join(changed) or 'none'}", '', '## Missing textures', '',
              f"- Before: {', '.join(report['missing_textures_before']) or 'none'}",
              f"- After: {', '.join(report['missing_textures_after']) or 'none'}", '',
              '## Reimport validation', '']
    for test in v.get('tests', []):
        lines.append(f"- **{test['status']}** — {test['check']}: `{test.get('detail')}`")
    lines += ['', '## Notes', '',
              '- No game-specific format or animation compatibility is inferred from Blender reimport alone.',
              '- Review the JSON report for per-object before/after changes and unresolved checks.', '']
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('\n'.join(lines), encoding='utf-8')
    save_json(str(out.with_suffix('.json')), report)
    print('Reports saved:', out, out.with_suffix('.json'))

if __name__ == '__main__':
    main()
