#!/usr/bin/env python3
"""Summarize landmark offsets in already registered source-pixel coordinates."""

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path


COLUMNS = {
    "view", "feature", "reference_x", "reference_y", "model_x", "model_y",
    "tolerance_px",
}


def parse_number(value, name):
    value = value.strip()
    if not value:
        return None
    try:
        number = float(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be a finite number or blank") from exc
    if not math.isfinite(number):
        raise ValueError(f"{name} must be a finite number or blank")
    return number


def parse_point(row, prefix):
    x, y = (parse_number(row[f"{prefix}_{axis}"], f"{prefix}_{axis}") for axis in "xy")
    if (x is None) != (y is None):
        raise ValueError(f"{prefix} coordinates must both be provided or both be blank")
    return None if x is None else (x, y)


def measure_row(row):
    if None in row or any(value is None for value in row.values()):
        raise ValueError("the number of fields does not match the header")
    view, feature = row["view"].strip(), row["feature"].strip()
    if not view or not feature:
        raise ValueError("view and feature are required")

    reference = parse_point(row, "reference")
    model = parse_point(row, "model")
    tolerance = parse_number(row["tolerance_px"], "tolerance_px")
    if tolerance is not None and tolerance < 0:
        raise ValueError("tolerance_px must be non-negative")

    result = {
        "view": view,
        "feature": feature,
        "reference_xy": reference,
        "model_xy": model,
        "tolerance_px": tolerance,
        "dx_px": None,
        "dy_px": None,
        "distance_px": None,
        "status": "unmeasured",
    }
    if reference is None or model is None:
        return result

    dx, dy = model[0] - reference[0], model[1] - reference[1]
    distance = math.hypot(dx, dy)
    if not math.isfinite(distance):
        raise ValueError("the distance is out of numeric range")

    status = "measured_without_tolerance"
    if tolerance is not None:
        status = "within_tolerance" if distance <= tolerance else "outside_tolerance"
    result.update(dx_px=dx, dy_px=dy, distance_px=distance, status=status)
    return result


def read_measurements(path):
    seen = set()
    results = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if not reader.fieldnames or set(reader.fieldnames) != COLUMNS or len(reader.fieldnames) != len(COLUMNS):
            raise ValueError("CSV header must contain each of: " + ", ".join(sorted(COLUMNS)))
        for row in reader:
            try:
                result = measure_row(row)
                key = (result["view"], result["feature"])
                if key in seen:
                    raise ValueError(f"duplicate feature {key[1]!r} in view {key[0]!r}")
            except ValueError as exc:
                raise ValueError(f"CSV line {reader.line_num}: {exc}") from exc
            seen.add(key)
            results.append(result)
    if not results:
        raise ValueError("CSV contains no landmark rows")
    return results


def summarize(results):
    by_view = defaultdict(list)
    for measurement in results:
        by_view[measurement["view"]].append(measurement)

    summary = {}
    for view, measurements in sorted(by_view.items()):
        distances = [row["distance_px"] for row in measurements if row["distance_px"] is not None]
        counts = {
            status: sum(row["status"] == status for row in measurements)
            for status in ("within_tolerance", "outside_tolerance", "measured_without_tolerance", "unmeasured")
        }
        scale = math.sqrt(len(distances))
        summary[view] = {
            **counts,
            "rms_px": math.hypot(*(distance / scale for distance in distances)) if distances else None,
            "max_px": max(distances) if distances else None,
        }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="UTF-8 CSV of traced and model landmarks")
    args = parser.parse_args()
    try:
        results = read_measurements(args.csv_file)
    except (csv.Error, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"by_view": summarize(results), "landmarks": results}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
