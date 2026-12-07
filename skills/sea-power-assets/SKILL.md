---
name: sea-power-assets
description: Prepare, edit, validate and wire up Blender 3D assets for Sea Power (Naval Combat in the Missile Age) unit mods — hierarchy and node empties, Unity-axis node positions for .ini files, safe edits on working copies, export reimport checks and change reports. Use for any Sea Power model, radar, launcher, turret, missile, aircraft or vehicle asset work in Blender.
---
# Sea Power asset engineering

Scripts are in `scripts/`. They run in Blender (`blender -b <file> --python <script> -- <args>`),
or with system Python where noted. All of them refuse to overwrite existing files.

## Pick the path for the task

| Task | Do this |
|---|---|
| **New unit** from a finished model | Inventory → working copy → skeleton → node positions → (user writes .ini) → export → validate → previews |
| **Edit** an existing unit (move a radar, fix a pivot, swap a part) | Inventory → working copy → edit → inventory again → export → validate → report |
| **Quick check** of a model someone sent | Inventory only, then summarise hierarchy, names, scale, pivots and missing textures |
| **Node positions** only | `export_nodes.py` on the current file |
| Config/log problems, conflicts between mods | Use the `sea-power-mod-check` skill |
| Packaging for the Workshop | Use the `sea-power-workshop-release` skill |

Don't run every stage for a small job. Do say which stages you skipped.

## House conventions (defaults)

Read `references/house_conventions.md`. In short: `ROOT_<unit>` empty at the origin with
all meshes beneath it; node prefixes `Mount_`, `Node_Radar_`, `Effect_`, `Collider_`;
Unity axes +X right, +Y up, +Z forward; unique unit IDs with a nation prefix (e.g. `swe_`);
keep original proportions; Swedish vehicles in M90 camouflage, export variants in olive.

These are the user's working conventions, proven in their released mods. Use them as
defaults without asking. They are **not** a game specification: when a stage depends on
something game-specific (exporter settings, .ini keys, animation behaviour), check it
against a known-working unit, and if none is available, say the result needs an in-game test.

## Rules that always apply

- Never edit the source file. `save_working_copy.py` first, then work on the copy.
- Preserve names, pivots, hierarchy, material slots, UVs, texture paths and scale unless the
  user asked to change them. No automatic decimate, triangulate, apply-modifiers, delete or rename.
- Scripts must be rerunnable without duplicating objects (the skeleton builder tags what it creates).
- Export with the **user's** known-working exporter settings. Don't guess an exporter.
- Report unverified checks as `not_checked`, never as `pass`. Blender success ≠ in-game success.

## Commands

```powershell
$S = '<path-to-this-skill>/scripts'
# 1. Inventory the untouched source
blender -b source/unit.blend --python "$S/inspect_asset.py" -- --output reports/before.json
# 2. Working copy
blender -b source/unit.blend --python "$S/save_working_copy.py" -- --output working/unit_working.blend
# 3. Skeleton: ROOT_<unit>, hull parented, one empty per node (spec: references/unit_spec.example.json)
blender -b working/unit_working.blend --python "$S/build_unit_skeleton.py" -- --spec unit_spec.json --output working/unit_skeleton.blend
# 4. Node positions in Unity axes (+ naming lint, overall size) -> JSON + CSV
blender -b working/unit_skeleton.blend --python "$S/export_nodes.py" -- --unit swe_unit --blender-forward=-Y --output reports/swe_unit_nodes.json
# 5. Inventory after edits
blender -b working/unit_skeleton.blend --python "$S/inspect_asset.py" -- --output reports/after.json
# 6. Export with the user's own exporter, then reimport-check in a clean process
blender -b --factory-startup --python "$S/validate_export.py" -- --asset exports/unit.fbx --baseline reports/after.json --profile project_profile.json --output validation/check.json
# 7. Orthographic previews (front, rear, left, right, top, 3/4); --engine CYCLES if there is no GPU
blender -b working/unit_skeleton.blend --python "$S/render_previews.py" -- --output-dir renders/unit
# 8. Report (system Python)
python "$S/generate_report.py" --before reports/before.json --after reports/after.json --validation validation/check.json --output reports/report.md
```

### Writing the skeleton spec

Build `unit_spec.json` from what the user tells you and what the model shows. Put
locations in Blender coordinates relative to the parent (the root unless `parent` is set).
A node that moves with a part goes under that part: a tracking radar on a launcher gets
`"parent": "Mount_Launcher_01"`. Give colliders `half_extents`. Set `apply_transforms`
to true only if the user agrees, because it bakes rotation and scale into the hull mesh.

### Choosing --blender-forward

Look at the model: if the nose points along −Y in Blender (the usual case for models built
facing the front view), use `-Y`. Write it as `--blender-forward=-Y`, otherwise the minus
sign is read as an option. If unsure, check the sign of the Y position of a node you know
is at the front.

## Sea Power-specific review points

- Radars, turrets, launchers and missiles are separate named objects with their own pivots.
  A pivot in the wrong place makes the part orbit instead of rotate.
- Don't assume the game uses Blender animation. Rotation and elevation normally come from config.
- `.ini` references (unit, sensor, weapon, model names) must match a working example
  exactly. A plausible name is not proof.
- Needs in-game confirmation: unit appears under the right nation, radar rotates, launcher
  tracks, missiles fire and disappear/reload, unit engages targets.

## Stopping rules

If Blender, an importer, the known-working exporter or a reference is missing, finish the
stages you can and list exactly what's blocked. `references/REFERENCE_CHECKLIST.md` lists
what to ask for. Record verified findings in a copy of
`references/project_profile.example.json` and leave unverified entries null. Every run should leave JSON output and,
for multi-stage work, a markdown report.
