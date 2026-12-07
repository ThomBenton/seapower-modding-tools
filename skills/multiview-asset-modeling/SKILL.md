---
name: multiview-asset-modeling
description: Build and verify editable 3D assets from two-, three-, or four-view drawings. Use for orthographic blueprint alignment, precise contour tracing, Blender modeling, and overlay review.
---

# Multiview Asset Modeling

Build or review an editable 3D asset against supplied drawings. Match the shape of the silhouette, important internal contours, and the relative placement of parts across views. Keep reference-derived geometry and inferred depth identifiable so the user can revise either.

Work in the requested mode. For tracing or planning, produce the registered views, traces, and an evidence-based modeling plan. For an existing asset review, inspect the model and report discrepancies. For a build or requested revision, create or correct the geometry in the available 3D tool and verify the resulting scene. If you have no working 3D tool, complete the reference work the inputs support and distinguish it from scene edits and geometry checks requiring execution.

## 1. Identify and register the views

- Inventory each panel's projection, visible side, configuration, visible features, resolution, crop, and any printed scale or dimension. Establish common object axes, a reference origin, and units. Treat the drawing layout as a clue to orientation and resolve it using labels or physical landmarks before importing or mirroring any view.
- In Blender, place the drawings with `scripts/setup_reference_views.py`. Give it the real length and width, the pixel span of that length or width in each image, and optionally an anchor pixel (nose tip, centreline at ground) that should land on the world origin. It creates half-transparent `REF_<view>` image empties that only show in their own orthographic view. Rerunning it updates them. Check one known dimension in the viewport before building on it.
- Use [the registration guide](references/registration.md) to align views and determine what two, three, or four views actually constrain. Keep source images and registration transforms editable. Align the drawings to physical features before evaluating a model, and hold the registration fixed during comparisons.
- Mark hidden, clipped, or unclear geometry. If the view count overstates the available evidence, infer only the depth needed to continue. Keep it editable and record the basis. Ask for the missing view or dimension only when that information materially changes the requested result and useful progress depends on it.

## 2. Trace the contours and create shared landmarks

- Trace the silhouette for each major part in every usable projection. Identify overlap and occlusion so one part's visible edge does not become an edge of the wrong part. Trace important interior boundaries such as openings, glazing, hard changes in surface direction, and hinges separately.
- Follow the contour in detail. Capture corners, extrema, shoulders, changes in curvature, tangent transitions, and taper with editable curves or an equivalent representation. Preserve intentional flats and small shape breaks. For a wide printed stroke, locate the edge within the ink band. Treat double lines as distinct boundaries only where the drawing supports that reading. Use the original when a cleaned trace drops narrow gaps or introduces jagged edges.
- Name matching landmarks across views. A landmark should refer to the same physical point or section station wherever it appears. Smooth silhouette edges are view-dependent and often mark different points on the same curved surface. Use those curves to constrain the envelope and section profiles. Use real corners, seams, holes, and junctions for point correspondences.

## 3. Reconstruct the volume

- Block out major volumes against the registered plan, elevation, and end views that exist. Where a shape changes along an axis, build cross sections at meaningful stations, then bridge or loft between them. Place extra stations around transitions that the drawing actually shows. Use each drawing as a check on the relevant projection of one shared 3D shape.
- Choose mesh, curve, or surface construction based on the form. Preserve joints, moving parts, and replaceable fittings as separate editable elements when they matter to the task. [Modeling guidance](references/modeling.md) covers common shape families, openings, and projection traps.
- Once the main volume agrees across views, fit secondary forms, then small details. Review exterior silhouettes with materials hidden. Keep detail density consistent with the asset's purpose. Apply retopology, UVs, materials, levels of detail, pivots, and export settings only where the requested asset needs them.

## 4. Compare, correct, and deliver

- Render or project the actual geometry through cameras matched to the registered views. Keep the same view transform and crop across iterations. Compare silhouette and internal features, both across the whole asset and in enlarged crops around high-priority details.
- Measure landmark offsets in source units where the evidence supports it. When exact alignment is limited by ink width, scan skew, or occlusion, report the uncertainty alongside the discrepancy. Use [the review guide](references/review.md) for comparison, an optional measurement helper, and the handoff format.
- Correct the largest reliable mismatches first. After changing a point, section, or contour, rerender its other constrained views and check neighboring edges. Review an oblique clay or wireframe view for the depth and surface transitions that the orthographic views leave ambiguous.
- Deliver the requested asset or trace package with the reference registration, useful overlays, and a short list of assumptions and unresolved geometry. For a game export, reimport the exported file and check scale, axes, silhouette, geometry, materials, and pivots as applicable. Report the exact environment used for any in-engine checks.
- For a Sea Power unit, hand over to the `sea-power-assets` skill once the shape is approved: keep moving parts (radars, turrets, launchers, control surfaces) as separate objects with pivots on their real axes, then build the skeleton and node positions there. Keep the model's real proportions. If the in-game size must change, scale uniformly.
