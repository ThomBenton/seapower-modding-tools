---
name: sea-power-workshop-release
description: Prepare a Sea Power mod for Steam Workshop release — licence/provenance gate for every model, texture and sound, preview image under 1 MB, BBCode description with credits and changelog, and a final release checklist. Use when packaging, publishing or updating a Sea Power Workshop item.
---
# Sea Power Workshop release

Scripts in `scripts/` use plain Python 3. `make_preview.py` also needs Pillow.

## 1. Licence gate (do this first)

A release can only contain assets the author made or may redistribute. Models from other
games, ripped assets and anything marked private stay in private builds.

1. Create `provenance.json` next to the mod from `references/provenance.example.json`.
   List every model, texture and sound pattern with source, author and licence. Ask the
   user where an asset came from rather than guessing. An unknown source is `unknown`.
2. Run:
   ```powershell
   python scripts/check_provenance.py "<mod folder>" --manifest provenance.json
   ```
   - `BLOCK`: remove or replace the asset before release. Exit code 2.
   - `review`: non-commercial, no-derivatives or unrecognised licences. Read the
     licence terms and tell the user plainly what they allow. Don't give a legal verdict.
   - The "Credits" lines go into the description.

## 2. Preview image

The Workshop preview must be under 1 MB. House style: dramatic, moody artwork with only the
unit name and a Swedish flag as text.
```powershell
python scripts/make_preview.py artwork.png release/preview.jpg
```
Add `--square` for a 1:1 crop. Check the result visually: text must still be readable.

## 3. Description

Fill in `references/description_template.bbcode`: unit name and ID, what's included,
in-game behaviour, compatibility, known issues (be honest), credits, changelog. Keep it
short. Give the user the finished BBCode in a code block, ready to paste.

## 4. Release checklist

Go through it with the user and mark each item done, skipped (with reason) or failed:

- [ ] Licence gate passes with no BLOCK
- [ ] Unique unit IDs and file paths (`sea-power-mod-check`: `scan_mods.py` with the user's other mods)
- [ ] No parse issues in .ini files. Unresolved references explained.
- [ ] In-game test on the release build: unit appears under the right nation, radar rotates,
      launcher tracks, fires, reloads, engages. Player.log checked after the test.
- [ ] Preview image under 1 MB, plus 3–5 in-game screenshots
- [ ] Description and changelog updated, version number raised for updates
- [ ] No leftover test files, .blend1 backups or source files in the upload folder

## Updates to an existing item

Raise the version and add a changelog line. Keep IDs and file paths the same, otherwise
existing missions and saves that use the unit break. If an ID must change, say so in the
changelog.
