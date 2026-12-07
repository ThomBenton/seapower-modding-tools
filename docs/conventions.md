# Conventions

These are the conventions I use in my own Sea Power mods. They keep models readable and
make the `.ini` work predictable. They are **not** requirements published by the game's
developers. Check anything that matters against a known-working unit.

## Axes

| | Right | Up | Forward |
|---|---|---|---|
| Unity / in game | +X | +Y | +Z |
| Blender | depends on model | +Z | +Y or -Y, depending on how the model was built |

`export_nodes.py` converts Blender world positions to Unity axes. Pick
`--blender-forward` to match where your model's nose points in Blender. Then check one
node in game (a radar or launcher is easiest to see) before trusting the rest, because
your exporter's axis settings also play a part.

## Hierarchy

```
ROOT_<unit>            empty at the world origin, no rotation, scale 1
├── Hull               mesh(es), always under the root
├── Mount_Launcher_01
│   └── Node_Radar_Track   children follow the part they move with
├── Node_Radar_Search
├── Effect_Exhaust_L
└── Collider_Hull
```

- Moving parts (radar antennas, turrets, launchers) stay as separate named objects with
  their own pivots. Don't join them into the hull.
- Put a node under the part it moves with, so it follows that part when it rotates.

## Node naming

| Prefix | What it marks |
|---|---|
| `Mount_` | weapon mounts, launchers, turrets |
| `Node_Radar_` | radar and sensor positions |
| `Effect_` | muzzle flash, exhaust, smoke and similar effects |
| `Collider_` | hitbox volumes |

Follow the prefix with a descriptive name: `Mount_Launcher_01`, `Node_Radar_Search`,
`Effect_Exhaust_L`. `export_nodes.py` warns about empties under the root that don't
use one of these prefixes.

## Stand-alone mods

- Give every unit a unique ID with a clear prefix (I use `swe_` for Swedish units, e.g.
  `swe_lvs23`), and use unique file and folder paths. Then several mods can be installed
  together without overwriting each other.
- Don't override base-game files when you can add new ones instead.

## Models

- Keep a model's original proportions. If it needs a different in-game size, scale it
  uniformly or set the height in config. Don't stretch one axis.
- Work on copies. Keep the untouched source model next to the working file.
- Only publish models and textures you made yourself or have a licence to redistribute.

## Workshop releases

- Preview image under 1 MB.
- Include screenshots and a ready-to-paste Steam description (BBCode).
