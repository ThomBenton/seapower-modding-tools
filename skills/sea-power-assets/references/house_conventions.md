# House conventions

The working conventions used across these Sea Power mods. Apply them as defaults.
Anything marked *verify* depends on the game or the exporter and must be confirmed against a
known-working unit or in game.

## Hierarchy
- `ROOT_<unit_id>`: empty at the world origin, rotation 0, scale 1. All meshes go beneath it.
- Moving parts (radar antennas, turrets, launchers, missile rails) are separate objects with
  pivots on their real rotation axes. Children follow the part they move with.

## Node empties
| Prefix | Shape | Marks |
|---|---|---|
| `Mount_` | cube | weapon mounts, launchers, turrets |
| `Node_Radar_` | single arrow | radar/sensor positions |
| `Effect_` | sphere | muzzle flash, exhaust, smoke |
| `Collider_` | cube scaled to half-extents | hitboxes |

Suffix with a description and side/number: `Mount_Launcher_01`, `Effect_Exhaust_L`.

## Axes
- Unity/game: +X right, +Y up, +Z forward.
- Blender: +Z up. Nose along −Y or +Y depending on the model; pass it to `export_nodes.py`.
- *Verify:* the exporter's axis settings; check one visible node in game.

## IDs and files
- Unit IDs: nation prefix + short name, lower case: `swe_lvs23`, `swe_ps90`, `swe_rbs15ka_mk34`.
- Variants get their own ID: `swe_lvakan48d`, `swe_giraffe75_exp`.
- Every mod is stand-alone, with unique IDs and file paths, so several can be installed together.

## Look
- Keep original proportions. If the size is wrong, scale uniformly or set the in-game height. Never stretch one axis.
- Swedish service vehicles: M90 camouflage. Export variants: plain military olive green.

## Publishing
- Only models and textures the author made or may redistribute. Ripped or restricted
  assets stay in private builds (see the `sea-power-workshop-release` skill).
