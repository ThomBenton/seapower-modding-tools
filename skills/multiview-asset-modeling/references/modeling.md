# Reconstructing the Asset

Choose the construction method per part based on the evidence in the drawings. Keep construction profiles and section stations available until the asset passes shape review.

| Shape in the drawings | Blender construction option | Cross-view check |
|---|---|---|
| Long fuselage, hull, bodywork, or handle | Loft or bridge section loops along a shared datum. Add stations at shoulders, roots, taper changes, and openings. | Compare width and height at the same stations in plan and elevation. Inspect an oblique clay view for pinching, waves, or flat sections where curvature should continue. |
| Constant-thickness flat part | Trace one profile and use measured or inferred thickness. Add chamfers or tapers where the other view shows them. | Check both side edges and the thickness change in the adjacent view. |
| Rotationally symmetric part | Revolve the profile about a confirmed axis. Build off-axis fittings as separate geometry. | Compare apparent radius and center in an end view. Check axial shoulders and steps in side view. |
| Swept or tapered surface | Use sections oriented by a consistent local frame. Match both leading and trailing edges with separate guide curves if needed. | Check tip and root positions in plan and height in elevation or end view. |
| Overlapping panels, windows, or recesses | Model the opening and its surrounding frame from separate traces. Preserve actual inset depth where visible or documented. Keep shape-critical edges in geometry. | Check corner correspondences and shared junctions in close-up. Verify the opening remains legible after smoothing and export. |

### Place real landmarks and test inferred surfaces

- Use one shared 3D point for each physical corner or joint resolved across views. Where independent views report slightly different values on a shared axis, judge against registration quality and edge clarity. Keep the source disagreement in the handoff.
- Put sections at identifiable surface changes. Follow the leading and trailing edge envelopes between stations. Smooth gradients within the shape and preserve deliberate creases. Use sectional drawings at their marked cut location.
- A reference outline is the visible boundary from one direction. For a round body, its extremes in front, top, and side views can be on different surface points. Compare silhouette projections and station profiles to constrain such curves. Locate individual 3D landmarks from fixed features.
- Use true symmetry when supported by the asset. Continue checking opposite-side features such as access panels or a single fitting. Use repeatable transforms for repeated parts and verify whether the drawings show intentional spacing or orientation changes.

### Protect shape during production

Keep the major projected outlines and opening boundaries when reducing resolution or changing topology. Place fine flush marks in textures or normal maps if appropriate for the asset, and retain true openings, part splits, and silhouette steps in geometry. Inspect an untextured export for shifted origins, mirror seams, unintended sharp shading, or lost narrow openings. If there are multiple levels of detail, check each at the intended viewing distance.
