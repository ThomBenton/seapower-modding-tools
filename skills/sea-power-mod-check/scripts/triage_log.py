#!/usr/bin/env python3
"""Summarise a Unity Player.log after an in-game test.

    python triage_log.py Player.log [--ids swe_lvs23 swe_mpq65] [--top 25] [--output triage.json]

Standard library only. Groups repeated errors (numbers and hex addresses are normalised),
keeps the first stack-trace lines, and ranks the result: groups that mention one of --ids
(or a mod/config file) come first, then exceptions, errors and warnings.

Where to find the log on Windows (Unity games write it under LocalLow):
    Get-ChildItem "$env:USERPROFILE\\AppData\\LocalLow" -Recurse -Filter Player.log
The previous session is kept as Player-prev.log.
"""
import argparse
import json
import re
from collections import OrderedDict
from pathlib import Path

LEVELS = [
    ("exception", re.compile(r"Exception\b|^\s*Unhandled", re.I)),
    ("error", re.compile(r"\berror\b|\bfailed\b|not found|missing|could not|couldn't|invalid", re.I)),
    ("warning", re.compile(r"\bwarning\b", re.I)),
]
TRACE = re.compile(r"^\s+at |^\s*\(Filename:|^\s*UnityEngine\.|^\s*\w[\w.<>`]+:\w+ ?\(")
INI_REF = re.compile(r"\.ini\b")
NORM = re.compile(r"0x[0-9a-f]+|\b\d+(\.\d+)?\b", re.I)


def classify(line):
    for name, rx in LEVELS:
        if rx.search(line):
            return name
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log", type=Path)
    ap.add_argument("--ids", nargs="*", default=[], help="Unit IDs or file names to highlight")
    ap.add_argument("--top", type=int, default=25)
    ap.add_argument("--output", type=Path)
    a = ap.parse_args()

    lines = a.log.read_text(encoding="utf-8", errors="replace").splitlines()
    ids = [i.lower() for i in a.ids]
    groups = OrderedDict()
    i = 0
    while i < len(lines):
        line = lines[i]
        level = classify(line) if line.strip() and not TRACE.match(line) else None
        if not level:
            i += 1
            continue
        trace = []
        j = i + 1
        while j < len(lines) and (TRACE.match(lines[j]) or (lines[j].strip() == "" and j + 1 < len(lines) and TRACE.match(lines[j + 1]))):
            if lines[j].strip() and len(trace) < 6:
                trace.append(lines[j].strip())
            j += 1
        sig = NORM.sub("#", line.strip())[:200]
        g = groups.setdefault(sig, {"level": level, "message": line.strip()[:300], "first_line": i + 1,
                                    "count": 0, "trace": trace, "mentions": []})
        g["count"] += 1
        blob = (line + " " + " ".join(trace)).lower()
        for t in ids:
            if t in blob and t not in g["mentions"]:
                g["mentions"].append(t)
        if INI_REF.search(blob) and "config" not in g["mentions"]:
            g["mentions"].append("config")
        i = j

    order = {"exception": 0, "error": 1, "warning": 2}
    ranked = sorted(groups.values(), key=lambda g: (not g["mentions"], order[g["level"]], -g["count"]))
    counts = {k: sum(1 for g in groups.values() if g["level"] == k) for k in order}
    print(f"{a.log}: {len(lines)} lines, {len(groups)} distinct issues "
          f"({counts['exception']} exceptions, {counts['error']} errors, {counts['warning']} warnings)")
    for g in ranked[:a.top]:
        tag = f" [{', '.join(g['mentions'])}]" if g["mentions"] else ""
        print(f"\n{g['level'].upper():9} x{g['count']:<4} line {g['first_line']}{tag}\n  {g['message']}")
        for t in g["trace"][:3]:
            print(f"    {t}")
    if ids and not any(t in ids for g in groups.values() for t in g["mentions"]):
        print(f"\nNone of {', '.join(a.ids)} appear in any error or warning. If a unit is missing in game, "
              "check that the mod was loaded at all (search the log for the mod folder name).")
    if a.output:
        a.output.write_text(json.dumps({"counts": counts, "issues": ranked}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
