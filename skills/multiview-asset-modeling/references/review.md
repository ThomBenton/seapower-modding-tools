# Overlay and Handoff

## Camera and overlay pass

1. Render an unlit silhouette or clay image through each registered orthographic camera. Configure the image aspect, camera framing, and output crop to match the reference mapping. Isolate components or overlay selected edges when internal contours would be hidden by fill. Exclude ground shadows and presentation effects from silhouette comparisons.
2. Place the actual model projection over the source with a distinct line color. Compare the opaque silhouette only where the corresponding source silhouette is visible. Inspect both the overall shape and separate major components. Use close-up crops for small openings and junctions.
3. Measure comparable features in original source pixels or a documented common physical coordinate frame. Compare smooth contour deviations perpendicular to the local line and report where they peak. Use distinct named landmarks for point measurements. A silhouette overlap score can summarize gross fit when clean masks exist. A large matching body can dominate that score, so also inspect small parts, interior lines, and local edge offsets.
4. Determine practical tolerance from the user brief, source line width, and registration residuals. Use an explicit per-view or per-feature tolerance when available. Describe uncertainty for unreadable marks, out-of-frame areas, and features with no reliable matching projection. Check volume and fit in an oblique view under neutral lighting.

## Optional measurement helper

Use the bundled `scripts/measure_landmarks.py` to quantify point errors after projecting scene landmarks into the same source-pixel coordinates used for the trace. It uses only the standard library in Python 3.8 or later. Run it from the skill folder or use the full script path.

```text
python scripts/measure_landmarks.py path/to/pairs.csv
```

Provide a UTF-8 CSV with these exact column names. Coordinates are source pixels with the origin at top left. Positive x points right and positive y points down. Keep coordinates for a point blank as a pair when the point cannot be measured. Leave tolerance blank when you have no suitable threshold.

```csv
view,feature,reference_x,reference_y,model_x,model_y,tolerance_px
side,window-rear-corner,341,191,344,190,2
front,window-rear-corner,184,211,185,211,2
top,roof-seam,520,280,519.5,280,
front,covered-hinge,90,120,,,
```

Use matching feature coordinates in each row. Names can repeat across views. The report includes signed model-minus-reference offsets, point distance, and RMS and maximum distance by view. The side example is 3 px right and 1 px up, about 3.16 px from the reference and outside the supplied 2 px tolerance. A result without a tolerance stays a measurement. An incomplete pair stays unmeasured. Use the report with the overlays to review the geometry.

## Handoff worksheet

| View and feature | Observation or measured error | Confidence and basis | Change or remaining uncertainty | Recheck result |
|---|---|---|---|---|
| | | | | |

For a completed build or model review, retain the matched overlays, useful feature crops, and an oblique clay or wireframe view. Include source panel choices, registration notes, actual dimensions or provisional scale, and design decisions made where depth was unclear. State which model files and exports were checked and whether the checks ran in the authoring tool, a reimported file, or the target runtime.
