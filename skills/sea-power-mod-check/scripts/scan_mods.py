#!/usr/bin/env python3
"""Scan one or more Sea Power mod folders for config problems and conflicts between mods.

    python scan_mods.py <mod_folder> [<mod_folder> ...] [--prefix swe_] [--game-dir <path>]
                        [--output scan.json]

Standard library only. It reads .ini files tolerantly (sections, key = value, ; and #
comments) and reports:

* parse problems: lines it can't read, duplicate sections in a file, duplicate keys in a section
* file references: values that look like file names (.fbx .png .dds .wav ...) and can't be
  found in the mod (or in --game-dir, if given). Shown as "unresolved", because the game
  may load some of them from its own data.
* IDs: tokens starting with --prefix (e.g. swe_). An ID used in more than one mod is
  listed so you can check the overlap is intentional.
* path clashes: the same relative file path in more than one mod.
* materials: a `_Color` brighter than the stock 0.5 grey (`{*}808080ff`). Stock aircraft and
  ships use 0.5; 1.0 (`{*}ffffffff`) renders the diffuse about twice as bright, so paint
  and insignia look pale and washed out in game although the texture is right. Also a
  `_SpecTex` PNG with no alpha channel (no gloss map), which renders as polished paint.

It knows nothing about which keys the game requires. Compare those against a
known-working mod.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

FILE_EXT = (".fbx", ".obj", ".glb", ".gltf", ".png", ".dds", ".jpg", ".jpeg", ".tga",
            ".wav", ".ogg", ".mp3", ".ini", ".txt", ".csv", ".json", ".xml", ".bundle", ".unity3d")
FILE_RE = re.compile(r"[\w\-./\\ ]+?(?:" + "|".join(re.escape(e) for e in FILE_EXT) + r")\b", re.I)


def parse_ini(path):
    issues, sections, current = [], defaultdict(list), None
    seen_sections, keys_in_section = defaultdict(int), defaultdict(set)
    entries = []
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        text = path.read_text(encoding="latin-1")
        issues.append({"line": 0, "issue": "not UTF-8; read as Latin-1"})
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line[0] in ";#" or line.startswith("//"):
            continue
        hdr = re.match(r"^\[([^\]]+)\]\s*(?:[;#].*|//.*)?$", line)
        if hdr:
            current = hdr.group(1).strip()
            seen_sections[current] += 1
            if seen_sections[current] == 2:
                issues.append({"line": n, "issue": f"section [{current}] appears more than once"})
            continue
        if "=" in line:
            key, value = (p.strip() for p in line.split("=", 1))
            value = re.split(r"\s[;#]", value, maxsplit=1)[0].strip()
            k = (current, key.lower())
            if key.lower() in keys_in_section[current]:
                issues.append({"line": n, "issue": f"key '{key}' repeated in [{current}]"})
            keys_in_section[current].add(key.lower())
            entries.append({"line": n, "section": current, "key": key, "value": value})
            continue
        issues.append({"line": n, "issue": f"unreadable line: {line[:80]}"})
    return entries, issues, text


STOCK_COLOR = 0x80          # stock aircraft / ship materials: _Color=Color,{*}808080ff
BRIGHT_LIMIT = 0x90
COLOR_RE = re.compile(r"(?:\{\*\}|#)([0-9a-fA-F]{6})")


def png_has_alpha(path):
    """True/False from the PNG header (colour type 4 or 6, or a tRNS chunk), None if not a PNG."""
    try:
        with open(path, "rb") as f:
            head = f.read(33)
            if head[:8] != b"\x89PNG\r\n\x1a\n":
                return None
            if head[25] in (4, 6):
                return True
            data = f.read(1 << 16)
            return b"tRNS" in data
    except OSError:
        return None


def check_material(entries, mod, by_name):
    """Material checks for one .ini: returns a list of {line, issue}."""
    out = []
    shader = next((e["value"] for e in entries if (e["section"] or "").lower() == "shader" and e["key"].lower() == "path"), "")
    for e in entries:
        key = e["key"].lower()
        if key == "_color":
            m = COLOR_RE.search(e["value"])
            if m:
                rgb = [int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)]
                if max(rgb) > BRIGHT_LIMIT:
                    out.append({"line": e["line"], "issue": f"_Color {m.group(1)} is brighter than the stock 808080 "
                                f"(x{max(rgb) / STOCK_COLOR:.1f}): the paint will render pale/washed out"
                                + (f" [{shader}]" if shader else "")})
        elif key == "_spectex":
            name = Path(e["value"].replace("\\", "/")).name.lower()
            for rel in by_name.get(name, []):
                if rel.lower().endswith(".png") and png_has_alpha(mod / rel) is False:
                    out.append({"line": e["line"], "issue": f"_SpecTex {name} has no alpha channel (no gloss): renders as polished paint"})
                    break
    return out


def index_files(root):
    by_name = defaultdict(list)
    rels = []
    for f in root.rglob("*"):
        if f.is_file():
            rel = f.relative_to(root).as_posix()
            rels.append(rel)
            by_name[f.name.lower()].append(rel)
    return rels, by_name


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mods", nargs="+", type=Path)
    ap.add_argument("--prefix", help="ID prefix to track, e.g. swe_")
    ap.add_argument("--game-dir", type=Path, help="Game data folder to search for unresolved references")
    ap.add_argument("--output", type=Path, help="Write full results as JSON")
    a = ap.parse_args()

    game_names = set()
    if a.game_dir:
        game_names = {f.name.lower() for f in a.game_dir.rglob("*") if f.is_file()}

    report = {"mods": {}, "path_clashes": {}, "shared_ids": {}}
    path_owner = defaultdict(list)
    id_owner = defaultdict(set)
    id_re = re.compile(r"\b" + re.escape(a.prefix) + r"[A-Za-z0-9_]+") if a.prefix else None

    for mod in a.mods:
        if not mod.is_dir():
            sys.exit(f"Not a folder: {mod}")
        rels, by_name = index_files(mod)
        for rel in rels:
            path_owner[rel.lower()].append(mod.name)
        mod_rep = {"ini_files": 0, "parse_issues": [], "unresolved_refs": [], "material_issues": [], "ids": []}
        ids = set()
        for ini in sorted(mod.rglob("*.ini")):
            mod_rep["ini_files"] += 1
            rel_ini = ini.relative_to(mod).as_posix()
            entries, issues, text = parse_ini(ini)
            for i in issues:
                mod_rep["parse_issues"].append({"file": rel_ini, **i})
            for i in check_material(entries, mod, by_name):
                mod_rep["material_issues"].append({"file": rel_ini, **i})
            for e in entries:
                for m in FILE_RE.findall(e["value"]):
                    name = Path(m.strip().replace("\\", "/")).name.lower()
                    if name and name not in by_name and name not in game_names:
                        mod_rep["unresolved_refs"].append({"file": rel_ini, "line": e["line"],
                                                           "key": e["key"], "ref": m.strip()})
            if id_re:
                ids.update(id_re.findall(text))
        if id_re:
            for rel in rels:
                ids.update(id_re.findall(Path(rel).stem))
        for i in ids:
            id_owner[i].add(mod.name)
        mod_rep["ids"] = sorted(ids)
        report["mods"][mod.name] = mod_rep

    if len(a.mods) > 1:
        report["path_clashes"] = {p: o for p, o in sorted(path_owner.items()) if len(set(o)) > 1}
        report["shared_ids"] = {i: sorted(o) for i, o in sorted(id_owner.items()) if len(o) > 1}

    for name, r in report["mods"].items():
        print(f"== {name}: {r['ini_files']} .ini files, {len(r['parse_issues'])} parse issues, "
              f"{len(r['unresolved_refs'])} unresolved refs, {len(r['material_issues'])} material issues, {len(r['ids'])} IDs")
        for i in r["material_issues"]:
            print(f"  MAT!   {i['file']}:{i['line']}  {i['issue']}")
        for i in r["parse_issues"]:
            print(f"  PARSE  {i['file']}:{i['line']}  {i['issue']}")
        for u in r["unresolved_refs"]:
            print(f"  REF?   {u['file']}:{u['line']}  {u['key']} = {u['ref']}")
    if report["path_clashes"]:
        print("== Same file path in several mods (one may override the other):")
        for p, o in report["path_clashes"].items():
            print(f"  {p}: {', '.join(o)}")
    if report["shared_ids"]:
        print("== IDs used in several mods (fine if one mod refers to another's unit; a clash if both define it):")
        for i, o in report["shared_ids"].items():
            print(f"  {i}: {', '.join(o)}")
    if a.output:
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print("JSON:", a.output)


if __name__ == "__main__":
    main()
