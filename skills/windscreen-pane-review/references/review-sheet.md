# Windscreen Review Sheet

Use this format for the measured overlay pass or a handoff. Include only fields supported by the available source and scene.

## Reference views

| View ID | Source and panel | Projection or viewing direction | Registration landmarks | Crop and transform | Limits |
|---|---|---|---|---|---|
| | | | | | |

- Record whether each view is a reliable exterior projection, a perspective or interior corroboration, or unresolved. Keep its handedness explicit.
- If the overlay is created from a raster crop, measure in original source pixels. Save the mapping from the displayed overlay back to the source before measuring. If an SVG has the original scan's coordinate system, record the corresponding SVG-to-source mapping.
- Use a stable camera and known crop across revisions. Check the registration with wireframe or solid line art against silhouette landmarks around the nose. Keep pane edges in a contrasting layer and show reference and model side by side or on a toggle when the lines obscure each other.

## Pane and junction inventory

| Pane ID | Glazing group and aircraft side | Corner or junction IDs in order | Shared edges and adjoining panes | Usable views | Evidence and uncertainties |
|---|---|---|---|---|---|
| | | | | | |

Use stable IDs such as `WS-L01` for left cockpit windscreen glass and `NZ-L01` for a left lower nose pane. Name frame junctions independently, such as `J07`. Record separate sample points where a curved edge reaches its largest deviation or a divider changes width.

Evidence labels

- **Traced** means the source resolves the feature in the named view.
- **Inferred** means the current placement follows adjacent features, symmetry, or another constraint where the edge is faint or depth is underdetermined.
- **Hidden** means the point exists but is obscured or out of frame in that view.
- **Unresolved** means the feature cannot be identified or measured confidently from the available material.

## Corrections

| Feature | View and landmark | Model offset in source pixels or described direction | Source confidence | Proposed change and views to recheck | Result |
|---|---|---|---|---|---|
| | | | | | |

For matched points use `model_xy - traced_xy`. With a normal raster origin at upper left, positive x means right and positive y means down in that image. For example, `(+3, -1) px` means the model point projects three source pixels right and one pixel up. Translate that observation into the aircraft coordinate system before moving geometry. A single projected offset constrains only the axes visible in that view.

For a curved edge, compare representative points along the same edge and record the greatest reliable perpendicular deviation and its location. For divider width, measure between the two facing glass boundaries across the metal at the same sample location on each version. Use a local perpendicular in the same registered view. A single measured width in a foreshortened view is a projected width. Include the estimated source-line ambiguity or registration error when it affects the conclusion.

Example entry for a hypothetical model

| Feature | View and landmark | Model offset | Source confidence | Proposed change and views to recheck | Result |
|---|---|---|---|---|---|
| Joint J07 shared by WS-L01 and WS-L02 | Side, lower rear corner | +3 px right and 1 px up | Clear edge, registration about 1 px | Move the shared junction toward the traced position in the side projection, then recheck both panes in front and side views | Open |

## Visual evidence

For a completed geometry review, retain the numbered pane map, high-magnification overlays from each usable exterior view, and a three-quarter clay or wireframe close-up. Add a material view and export reimport evidence when those checks are in scope. Inspect pane count and adjacency, corner alignment, frame width and junctions, nose-skin continuity, and any gaps, overlaps, or depth-fighting. List the exact views or checks that remain unverified.
