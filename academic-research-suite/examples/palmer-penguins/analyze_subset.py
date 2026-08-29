#!/usr/bin/env python3
"""Recompute the committed Palmer Penguins subset descriptives without dependencies."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path


def calculate(input_path: Path) -> dict:
    with input_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    required = ("bill_length_mm", "body_mass_g")
    included = [row for row in rows if all(row[field].strip() for field in required)]
    species = {}
    for name in sorted({row["species"] for row in included}):
        group = [row for row in included if row["species"] == name]
        species[name] = {
            "count": len(group),
            "mean_bill_length_mm": round(sum(float(row["bill_length_mm"]) for row in group) / len(group), 2),
            "mean_body_mass_g": round(sum(float(row["body_mass_g"]) for row in group) / len(group), 2),
        }
    return {
        "analysis_id": "palmer_penguins_subset_descriptives/v1",
        "input_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(),
        "input_rows": len(rows),
        "included_rows": len(included),
        "missing_required_measurement_rows": len(rows) - len(included),
        "species": species,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("input_subset.csv"))
    parser.add_argument("--check", type=Path, default=Path(__file__).with_name("analysis_results.json"))
    args = parser.parse_args()
    actual = calculate(args.input)
    expected = json.loads(args.check.read_text(encoding="utf-8"))
    if actual != expected:
        print("FAIL: committed result does not match deterministic recalculation")
        return 1
    print("PASS: deterministic recalculation matches committed result")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
