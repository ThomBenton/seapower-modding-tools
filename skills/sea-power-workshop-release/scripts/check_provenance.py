#!/usr/bin/env python3
"""Licence gate: every model, texture and sound in a mod must have a known, publishable source.

    python check_provenance.py <mod_folder> --manifest provenance.json [--output provenance_report.json]

Standard library only. The manifest lists where each asset came from (see
references/provenance.example.json). Patterns are matched against paths relative to the
mod folder, using shell-style wildcards (* and ?).

Result per file:
    ok      licence allows redistribution (own work, CC0, CC-BY, CC-BY-SA, MIT, permission on file)
    review  allowed with conditions to check (non-commercial, no-derivatives, attribution text)
    block   not publishable: unknown source, ripped/extracted, private-only, or not in the manifest

Exit code 2 if anything is blocked, so this can stop a release script.
"""
import argparse
import fnmatch
import json
import sys
from pathlib import Path

TRACKED = {".fbx", ".obj", ".blend", ".glb", ".gltf", ".dae", ".3ds",
           ".png", ".dds", ".jpg", ".jpeg", ".tga", ".tif", ".tiff", ".psd", ".exr",
           ".wav", ".ogg", ".mp3", ".flac", ".bundle", ".unity3d", ".assetbundle"}
OK = {"own", "cc0", "cc-by", "cc-by-sa", "mit", "public-domain", "permission"}
REVIEW = {"cc-by-nc", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd"}
BLOCK = {"unknown", "ripped", "private", "extracted"}


def norm_licence(s):
    s = (s or "unknown").strip().lower().replace(" ", "-")
    for suffix in ("-4.0", "-3.0", "-2.0", "-1.0"):
        s = s.replace(suffix, "")
    return s


def judge(licence):
    lic = norm_licence(licence)
    if lic in OK:
        return "ok", lic
    if lic in REVIEW:
        return "review", lic
    if lic in BLOCK:
        return "block", lic
    return "review", lic


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mod", type=Path)
    ap.add_argument("--manifest", type=Path, required=True)
    ap.add_argument("--output", type=Path)
    a = ap.parse_args()

    manifest = json.loads(a.manifest.read_text(encoding="utf-8"))
    entries = manifest.get("assets", [])
    results = []
    for f in sorted(a.mod.rglob("*")):
        if not f.is_file() or f.suffix.lower() not in TRACKED:
            continue
        rel = f.relative_to(a.mod).as_posix()
        match = next((e for e in entries if fnmatch.fnmatch(rel.lower(), e["path"].lower())), None)
        if match is None:
            results.append({"file": rel, "status": "block", "licence": None,
                            "reason": "not listed in the manifest"})
            continue
        status, lic = judge(match.get("licence"))
        reason = {"ok": "", "review": "check the licence conditions for a free Workshop release",
                  "block": "source not publishable"}[status]
        if status == "review" and lic not in REVIEW:
            reason = f"unrecognised licence '{match.get('licence')}', so check it by hand"
        results.append({"file": rel, "status": status, "licence": lic, "licence_text": match.get("licence"),
                        "source": match.get("source"),
                        "author": match.get("author"), "reason": reason})

    unused = [e["path"] for e in entries
              if not any(fnmatch.fnmatch(r["file"].lower(), e["path"].lower()) for r in results)]
    counts = {s: sum(r["status"] == s for r in results) for s in ("ok", "review", "block")}
    print(f"{a.mod}: {len(results)} tracked files: {counts['ok']} ok, {counts['review']} review, {counts['block']} BLOCK")
    for r in results:
        if r["status"] != "ok":
            print(f"  {r['status'].upper():6} {r['file']}  ({r['licence'] or '-'}) {r['reason']}")
    for p in unused:
        print(f"  note   manifest entry '{p}' matches no file")
    attributions = sorted({f"{r['author']} ({r['source']}), {r['licence_text']}" for r in results
                           if r["status"] != "block" and r["licence"] not in ("own", None) and r.get("author")})
    if attributions:
        print("Credits for the Workshop description:")
        for line in attributions:
            print("  -", line)
    if a.output:
        a.output.write_text(json.dumps({"counts": counts, "files": results, "unused_entries": unused,
                                        "credits": attributions}, indent=2), encoding="utf-8")
    sys.exit(2 if counts["block"] else 0)


if __name__ == "__main__":
    main()
