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
3. **Scan the mod** (also run it when the unit looks wrong rather than broken: pale paint is a `MAT!` finding):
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
- `MAT!`: a material problem that shows only as a look in game, never in the log.
  - `_Color` brighter than `{*}808080ff`: stock aircraft and ship materials use 0.5 grey. At 1.0
    (`{*}ffffffff`) the diffuse renders about twice as bright, so the paint and insignia look pale
    and washed out even though the texture is right (Göteborg, Il-102, E-1B, Su-7). Fix the
    material, not the texture: set `_Color=Color,{*}808080ff`. If the unit is then too dark, raise
    the texture colours instead of setting `_Color` back to 1.0.
  - `_SpecTex` PNG without an alpha channel: no gloss map, so the paint renders as polished
    gloss. Give it an alpha (matt paint about 60).
- **"It looks pale / washed out / too white in game"**: run the scan first and check `MAT!`
  before touching the texture.
- The scanner doesn't know which keys Sea Power requires. Never report a key as
  "required" or "wrong" without a working example to compare against.

## Report back

List findings in order of likely impact, each tied to a log line or file:line, with the
proposed change. End with the in-game checks for the next test: unit visible under the
right nation, radar rotation, launcher tracking, firing/reload, engagement.
