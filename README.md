# Sea Power modding tools

Blender tooling and Claude skills for building unit mods for
*Sea Power: Naval Combat in the Missile Age*.

This is the workflow behind my Swedish unit mods on the Steam Workshop (air-defence
systems, radars, coastal missile batteries, aircraft and a Swedish voice pack,
21,000+ subscribers in total). Sea Power has very little modding documentation, so most of
this came from trial and error. I'm publishing it so other modders don't have to start
from zero.

> **Status:** early and growing. The scripts are tested in Blender 5.0 (headless `bpy`).
> Game behaviour always needs an in-game test. Nothing here is an official file-format
> specification.

## What's in here

Everything is organised as Claude skills. Each folder is self-contained, and the scripts
inside also work on their own from the command line.

```
skills/
  multiview-asset-modeling/   drawings -> accurate 3D model
    scripts/setup_reference_views.py   place blueprint images in Blender at true scale
    scripts/measure_landmarks.py       measure model-vs-drawing offsets
  windscreen-pane-review/     cockpit glazing and canopy accuracy
  sea-power-assets/           model -> game-ready unit
    scripts/build_unit_skeleton.py     ROOT_<unit> + Mount_/Node_Radar_/Effect_/Collider_ empties
    scripts/export_nodes.py            node positions in Unity axes (JSON + CSV) + naming lint
    scripts/inspect_asset.py, save_working_copy.py, validate_export.py,
            render_previews.py, generate_report.py
  sea-power-mod-check/        config and in-game debugging
    scripts/scan_mods.py               .ini parse errors, unresolved files, ID/path clashes,
                                       pale materials (_Color above stock 808080, spec maps without gloss)
    scripts/triage_log.py              group and rank errors in Unity's Player.log
  sea-power-workshop-release/ packaging
    scripts/check_provenance.py        licence gate for every model/texture/sound
    scripts/make_preview.py            Workshop preview image under 1 MB
docs/
  conventions.md              hierarchy, node naming and axis conventions
  workflow.md                 the full model-to-Workshop workflow
```

## Quick start

You need Blender 4.2 or later on your PATH (tested with 5.0) and Python 3.9+.
`make_preview.py` also needs Pillow (`pip install pillow`).

**1. Build the unit skeleton** on a copy of your model. List your hull objects and nodes
in a spec (see [`unit_spec.example.json`](skills/sea-power-assets/references/unit_spec.example.json)):

```powershell
blender -b working/my_unit.blend --python skills/sea-power-assets/scripts/build_unit_skeleton.py -- `
    --spec my_unit_spec.json --output working/my_unit_skeleton.blend
```

This creates `ROOT_<unit>`, parents the hull under it, and adds one empty per node:

| Prefix | Empty shape | Used for |
|---|---|---|
| `Mount_` | cube | weapon mounts, launchers, turrets |
| `Node_Radar_` | single arrow | radar and sensor reference points |
| `Effect_` | sphere | muzzle flash, exhaust, smoke |
| `Collider_` | cube scaled to half-extents | hitboxes |

You can run it again after editing the spec. Nodes are updated in place, not duplicated,
and the script won't touch objects it didn't create. It never overwrites a `.blend`.

**2. Get the node positions in Unity axes** for your `.ini` files:

```powershell
blender -b working/my_unit_skeleton.blend --python skills/sea-power-assets/scripts/export_nodes.py -- `
    --unit my_unit --blender-forward=-Y --output reports/my_unit_nodes.json
```

`--blender-forward` is the Blender axis your model's nose points along (`+Y` or `-Y`).
The script writes JSON and CSV, reports overall length/width/height, and warns about
empties that don't follow the naming convention.

**3. Validate the export.** `sea-power-assets` also inventories a model before and after
editing, reimports your export in a clean Blender process, compares it with the baseline
and writes a change report. See [its SKILL.md](skills/sea-power-assets/SKILL.md).

**4. After an in-game test**, make sense of the log and check your configs:

```powershell
python skills/sea-power-mod-check/scripts/triage_log.py Player.log --ids swe_my_unit
python skills/sea-power-mod-check/scripts/scan_mods.py path\to\my_mod path\to\other_mod --prefix swe_
```

**5. Before release**, check every asset's licence and make the preview image:

```powershell
python skills/sea-power-workshop-release/scripts/check_provenance.py path\to\my_mod --manifest provenance.json
python skills/sea-power-workshop-release/scripts/make_preview.py artwork.png preview.jpg
```

## Using the Claude skills

Each folder under `skills/` is a self-contained [Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview):
a `SKILL.md` with instructions plus scripts and references.

- **Claude Code:** copy the folder into `.claude/skills/` in your project (or `~/.claude/skills/`).
- **Claude apps:** zip the folder and upload it as a skill.

The skills are deliberately cautious. They work on copies, never overwrite originals,
treat anything game-specific as unverified until checked against a known-working mod, and
report checks they couldn't run as `not_checked` instead of passing them.

## Docs

- [Conventions](docs/conventions.md): hierarchy, naming, axes and stand-alone mod layout
- [Workflow](docs/workflow.md): from source model to Workshop release

## Contributing

Issues and pull requests are welcome, especially verified notes about how the game reads
unit configs, and fixes for other Blender versions. If you add something game-specific,
say how you verified it.

## Licence

MIT. See [LICENSE](LICENSE). The code and docs only: no game files, models or textures
are included or covered.
