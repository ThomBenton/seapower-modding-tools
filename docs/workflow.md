# Workflow: from source model to Workshop

This is the order I work in. Steps marked 🤖 are where a Claude skill from `skills/` helps.

## 1. Gather references
- Drawings, photos and dimensions of the real system.
- A **known-working unit** of the same kind (its model, export and `.ini` files). This is
  the single most useful thing you can have. Copy its structure instead of guessing.
- 🤖 `sea-power-assets` → `references/REFERENCE_CHECKLIST.md` lists what to collect.

## 2. Model (or adapt) the asset
- 🤖 `multiview-asset-modeling`: `setup_reference_views.py` places the drawings at true scale.
  Then register two to four drawing views, trace contours,
  build the volume and compare overlays until the silhouette matches.
- 🤖 `windscreen-pane-review`: for aircraft, the cockpit glazing usually needs its own pass.
- Keep moving parts as separate objects with correct pivots.

## 3. Inventory and working copy
```powershell
$S = 'skills/sea-power-assets/scripts'
blender -b source/unit.blend --python "$S/inspect_asset.py" -- --output reports/before.json
blender -b source/unit.blend --python "$S/save_working_copy.py" -- --output working/unit_working.blend
```

## 4. Build the skeleton and read off node positions
```powershell
blender -b working/unit_working.blend --python "$S/build_unit_skeleton.py" -- `
    --spec unit_spec.json --output working/unit_skeleton.blend
blender -b working/unit_skeleton.blend --python "$S/export_nodes.py" -- `
    --unit swe_unit --blender-forward=-Y --output reports/swe_unit_nodes.json
```
Adjust node positions in the spec (or in Blender) and rerun until they sit where they should.

## 5. Write the `.ini` files
Start from the known-working unit's `.ini` files and change values, rather than writing
them from scratch. Use `reports/<unit>_nodes.csv` for positions. Check every referenced
sensor, weapon and model name against a working example.

## 6. Export and validate
- Export with your own known-working exporter settings.
- 🤖 `sea-power-assets`: reimport the export in a clean Blender process, compare it with
  the baseline, render preview views and generate a change report:
```powershell
blender -b --factory-startup --python "$S/validate_export.py" -- --asset exports/unit.fbx `
    --baseline reports/after.json --profile project_profile.json --output validation/check.json
python "$S/generate_report.py" --before reports/before.json --after reports/after.json `
    --validation validation/check.json --output reports/report.md
```

## 7. Test in game
Blender passing doesn't mean the game agrees. Spawn the unit and check: it appears under
the right nation, radars rotate, launchers track, missiles fire and disappear/reload, and
it actually engages targets.
- 🤖 `sea-power-mod-check`: `triage_log.py Player.log --ids <unit ids>` groups the errors
  and puts the ones about your unit first. `scan_mods.py` finds .ini typos, missing files
  and clashes with your other mods.
- If the paint looks pale or washed out in game, look for `MAT!` in the scan before touching
  the texture: a material `_Color` above the stock `{*}808080ff` renders about twice as bright.

## 8. Publish
- 🤖 `sea-power-workshop-release`: `check_provenance.py` blocks any model, texture or sound
  without a publishable source, `make_preview.py` gets the preview under 1 MB, and the
  BBCode template covers the description, credits and changelog.
- Unique IDs and paths (see [conventions](conventions.md)). Keep them unchanged in updates.
