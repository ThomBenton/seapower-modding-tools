---
name: sea-power-mod-check
description: Check Sea Power mod folders before and after in-game tests — scan .ini files for parse errors and unresolved file references, find ID and path clashes between installed mods, and triage Unity Player.log errors after a test. Use when a Sea Power unit doesn't appear, misbehaves, crashes the game, or before installing several mods together.
---
# Sea Power mod check

Two scripts in `scripts/`, both plain Python 3 (standard library, no Blender needed).

## When a unit doesn't show up or misbehaves

Work from evidence. Don't guess at config keys.

1. **Get the log.** Ask for `Player.log` from the test session (or find it:
   `Get-ChildItem "$env:USERPROFILE\AppData\LocalLow" -Recurse -Filter Player.log`).
   `Player-prev.log` holds the session before that.
2. **Triage it:**
   ```powershell
   python scripts/triage_log.py Player.log --ids swe_lvs23 swe_mpq65
   ```
   Issues that mention the unit IDs or a config file are ranked first, then exceptions, errors and warnings.
3. **Scan the mod:**
   ```powershell
   python scripts/scan_mods.py "<workshop>\<mod>" --prefix swe_ --game-dir "<game>\<data folder>"
   ```
4. **Compare with a known-working mod.** Put the failing .ini next to the corresponding file
   from a mod that works, and diff section names, keys and referenced names. Most
   failures are a misspelled or missing reference.
5. Propose the smallest fix, say which log line or scan finding it addresses, and say
   what to look for in the next test.

## Before installing or releasing several mods together

```powershell
python scripts/scan_mods.py modA modB modC --prefix swe_ --output reports/scan.json
```
- **Path clashes:** the same relative path in two mods. One may silently override the other.
  Give each mod its own file names.
- **Shared IDs:** an ID that appears in several mods. That's fine when one mod refers to another's
  unit (e.g. a launcher using a radar from another package). It's a clash when both
  define it. Check which.

## Reading the scan

- `PARSE`: duplicate sections, repeated keys and unreadable lines. Duplicates usually mean
  a copy-paste left over from another unit.
- `REF?`: a file name in a value that isn't in the mod. It may be a real typo, or a file the
  game supplies itself. `--game-dir` removes the second kind.
- The scanner doesn't know which keys Sea Power requires. Never report a key as
  "required" or "wrong" without a working example to compare against.

## Report back

List findings in order of likely impact, each tied to a log line or file:line, with the
proposed change. End with the in-game checks for the next test: unit visible under the
right nation, radar rotation, launcher tracking, firing/reload, engagement.
