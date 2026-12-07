---
name: windscreen-pane-review
description: Trace, model and verify individual aircraft cockpit glazing — windscreen panes, frames and the nose contour around them — from technical drawings in Blender. Use for any aircraft game asset (e.g. Viggen, Draken, Lansen, Gripen, Tu-126) whose canopy or nose glazing must match drawings.
---

# Windscreen Pane Review

Use the supplied drawings to reconstruct or review the visible cockpit glazing. Treat each pane, each shared frame junction, and the adjacent nose skin as distinct geometric features. The two-dimensional fit and the way the assembly wraps around the nose both matter.

Work in the requested mode. For a trace-only task, deliver the pane map and reference uncertainties. For a review, inspect the existing model and report corrections. For a build or requested revision, model or correct the geometry and rerun the checks. Use an available Blender connector or local Blender Python when editing or rendering. If the scene cannot be opened, complete the reference work the inputs support and identify each unmeasured model check.

## Register the views before tracing

1. Make a tight, high-resolution crop of each usable view. Retain the source filename, page or panel, crop offset and scale, and any rotation or reflection. Use the cleaned drawing to follow edges and the original scan to resolve small openings, thin strokes, and doubled lines.
2. Register each exterior view to a shared aircraft datum with several visible landmarks outside the glazing, such as the nose tip, centerline where printed, and roof or underside transitions. Establish orientation, crop, and orthographic camera mapping before measuring pane fit. Hold that registration fixed between revisions. Treat unexplained disagreement between independent landmarks as evidence of scan distortion or a view mismatch.
3. Use each projection for the coordinates it actually constrains. Side elevation constrains fore-aft position and height. Plan constrains fore-aft position and lateral position. Head-on constrains lateral position and height. Use interior or perspective views to interpret adjacency and depth clues. Exact corner placement in those views requires a defensible camera match.
4. Place the drawings at true scale with `setup_reference_views.py` from the `multiview-asset-modeling` skill, then crop in on the cockpit.
5. If the aircraft has notes in `references/` (currently [Tu-126](references/tu-126.md)), read them before assigning a projection. They also serve as a worked example of what to record for a new aircraft: which sheet gives which view, what is interior vs exterior, and which marks are not glass.

## Trace the glass and frames at full detail

- Assign a stable ID to each distinct visible opening. Identify the glazing group and use aircraft left and right for side labels. Give every shared junction an ID so adjacent panes reference the same point where their frame paths meet.
- Trace the visible glass boundary, the outer edge of the surrounding frame, and the adjacent nose or roof contour wherever each feature is resolved. A thick single printed stroke typically locates an edge within the ink width. Treat two visibly separate edges as evidence of width. When just one edge is visible, record the thickness as inferred.
- Follow every side of each small or irregular pane. Capture corner positions, intentional corners and radii, edge bow, mullion taper, and the seam where the nose skin meets the frame. Check for tiny triangles, narrow side lites, and slivers that a cleaned trace may merge. Record which pane side each line belongs to.
- Track the same physical feature across views. Label every ambiguous feature as inferred, hidden, or unresolved as appropriate. Record conflicts between views and choose a working interpretation only where the model needs one. Use the clearest source view for the disputed feature and retain reversible geometry. Use mirrored geometry where the evidence supports it.

## Build or correct the 3D assembly

- Establish the nose envelope and glazing opening first. Place shared frame junctions as 3D landmarks using corresponding views. Reproject those points before constructing pane surfaces. Keep inferred depth editable.
- Fit each pane to its junctions, respecting its local rake and changes of plane. Use distinct glass faces or objects and retain selectable pane IDs. Keep the opaque frame integrated with the nose skin. Apply a shallow inset and bevel where supported, with adequate separation between surfaces.
- Review the glass-frame intersection at the top and bottom of the windscreen, side-window transitions, and tight triangular openings. Check the glazing in wireframe or a simple clay view. Smoothing and export triangulation should preserve the corners, pane breaks, and openings. Use a three-quarter view under soft side light to check the wrap into the nose, the rake changes, and consistent seams.
- Where the drawings show an opening canopy separate from a fixed windscreen, model the canopy as its own object with its pivot on the hinge (or the slide rail), so it can be posed or animated separately. Check the type of opening in the drawings rather than assuming it.
- If game export is in scope, reopen the exported result and inspect the same views. Verify that small panes survive triangulation, glass and frame remain readable, and the chosen material settings behave as expected in the tested target. Record the preview environment and version when known.

## Compare and report

Use [the review sheet](references/review-sheet.md) for measurements and handoff. Compare the projected mesh to the traced pane and frame edges with the same crop and registration used for the source. When both edges are clear, aim to fit within the uncertainty of the source ink and registration, or use the user’s specified tolerance. Evaluate pane corners, shared-frame widths, and the local nose profile independently of the aircraft’s full silhouette.

For each visible mismatch, record the pane or junction ID, affected view, direction and magnitude if measurable, source confidence, and proposed correction. When editing is in scope, fix the geometry using the strongest cross-view evidence and rerender the same crops. Verify adjoining panes after moving a shared junction. Keep the latest useful overlays and identify any checks that remain unresolved or untested.
