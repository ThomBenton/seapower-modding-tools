# Registering Two, Three, and Four Views

## Identify each view

Start with the drawings the user supplied. Use printed direction labels, physical landmarks, projection convention if stated, and the apparent orientation of asymmetrical features. A view's position on the page alone can be misleading. Side views may show different configurations, a top view may be rotated, and a head-on drawing can include parts cropped by the page. A section or cutaway describes the plane where it was taken. Treat perspective images as qualitative unless there is enough evidence to match a camera.

For each panel, record the source and page or panel, the direction the viewer is looking, whether image axes must be flipped, whether the entire asset is visible, and whether it shows the intended configuration. Keep native-resolution originals available. A high-resolution SVG or scan can support close inspection. The original source still limits what can be resolved.

## Obtain a shared coordinate frame

1. Pick explicit object axes. For a long vehicle or hull, choose fore-aft length, transverse width, and vertical height. For another asset, choose its natural principal directions. Use a centerline, base, joint, or ground plane as a datum if present.
2. Crop each panel with enough context to keep independent registration landmarks. Record rotation, reflection, crop offset, and scale so source coordinates can be recovered. Check image handedness before reflecting a panel, especially with asymmetric details.
3. Use a clearly applicable printed dimension or user-supplied measurement to set absolute scale if one is available. Match shared spans across views. A side elevation and a plan can share length. A front view and a side elevation can share height. A front view and a plan can share width. When physical size is unknown, select a documented provisional scale or work in relative units.
4. Confirm the alignment at several independent, widely separated landmarks. If possible, reserve at least one landmark as an alignment check. Avoid registering the entire view solely to the feature being reviewed. Prefer rotation, translation, and uniform scaling. Apply skew correction or axis-specific rescaling only with independent evidence, such as a known page grid or repeated dimension marks. Record the correction.
5. If two views disagree after alignment, check variant, handedness, scale, foreshortening, annotation conventions, line width, and scan distortion. Prefer the clearest applicable view for a particular feature and record why. Keep a disputed region editable.

## Interpret the available views

| What the drawings give you | How to use them |
|---|---|
| **Two views with different viewing axes** | Align the shared axis, such as fore-aft in side and top. Use the other visible coordinates to place shared landmarks. At each relevant station, constrain the section by the visible width and height where both can be read. Many section shapes can satisfy the same envelope. Mark the section shape as inferred unless the drawings also define corners, thickness, or section detail. |
| **Two views along the same axis** | Opposite side elevations can show different fittings or occlusion, but usually leave width underconstrained. Use a measured width, confirmed symmetry, or a conservative placeholder section as applicable. |
| **Three independent orthographic views** | Register the shared axes and project one common model back into all three. Side, plan, and end views constrain different extents and placements. Use end or sectional information to test local curvature only where the relevant surface is visible. |
| **Four views** | Use the extra view for what it actually reveals. An opposite side can confirm asymmetry. A rear view can resolve the tail. A bottom view can reveal geometry hidden in plan. A section can constrain depth at one specific station. A duplicate direction can confirm alignment or expose differences in configuration. |

### Visibility and correspondence

- Plan generally constrains length and width. Side elevation generally constrains length and height. Front or rear generally constrains width and height. Image directions change with the view orientation, so record the sign of each axis in the image.
- Label features **traced**, **inferred**, **hidden**, or **unresolved** per view as appropriate. Hidden lines can constrain a feature when the drawing explicitly uses that convention. Hatching, dimension leaders, centerlines, sweep circles, and alternate-position outlines can look like physical edges. Identify their meaning before tracing.
- When one view is cropped, compare only its visible region. Let another view constrain the missing portion. Keep variant-specific fittings out of registration unless both views show the same fitting in the same position.
