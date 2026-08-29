#!/usr/bin/env python3
"""Validate source, claim, matrix, visualization, and report connectivity."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path


def jsonl(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def validate(root: Path) -> dict[str, object]:
    required = ["sources.jsonl", "evidence_ledger.jsonl", "literature_matrix.csv", "visualization_brief.md", "report.md", "evidence_semantics_gate.jsonl"]
    missing = [name for name in required if not (root / name).is_file()]
    if missing:
        return {"status": "FAIL", "errors": [f"missing {name}" for name in missing]}
    errors: list[str] = []
    sources = jsonl(root / "sources.jsonl")
    evidence = jsonl(root / "evidence_ledger.jsonl")
    gates = jsonl(root / "evidence_semantics_gate.jsonl")
    source_ids = {str(row.get("source_id")) for row in sources}
    claim_ids = {str(row.get("claim_id")) for row in evidence}
    passed_claims = {str(row.get("claim_id")) for row in gates if row.get("status") == "PASS" and row.get("locator_sufficient") is True and row.get("depth_sufficient") is True}
    for row in evidence:
        if row.get("source_id") not in source_ids:
            errors.append(f"claim {row.get('claim_id')} references unknown source")
        if row.get("claim_id") not in passed_claims:
            errors.append(f"claim {row.get('claim_id')} lacks a passing semantic gate")
        if row.get("evidence_depth") == "abstract" and row.get("locator_type") != "abstract":
            errors.append(f"claim {row.get('claim_id')} misstates abstract locator type")
    with (root / "literature_matrix.csv").open(encoding="utf-8", newline="") as handle:
        for index, row in enumerate(csv.DictReader(handle), start=2):
            if row.get("source_id") not in source_ids:
                errors.append(f"matrix row {index} references unknown source")
            raw_claims = row.get("claim_ids") or row.get("evidence_claim_id", "")
            linked = {part.strip() for part in raw_claims.split(";") if part.strip()}
            if not linked or not linked <= claim_ids:
                errors.append(f"matrix row {index} has invalid claim_ids")
    visual = (root / "visualization_brief.md").read_text(encoding="utf-8")
    report = (root / "report.md").read_text(encoding="utf-8")
    visual_ids = {claim_id for claim_id in claim_ids if claim_id in visual}
    report_ids = {claim_id for claim_id in claim_ids if claim_id in report}
    if not visual_ids or not visual_ids <= passed_claims:
        errors.append("visualization brief contains missing or unpassed claim mappings")
    if not report_ids or not report_ids <= passed_claims:
        errors.append("report contains missing or unpassed claim mappings")
    return {"status": "PASS" if not errors else "FAIL", "source_count": len(sources), "claim_count": len(evidence), "provenance_pct": 100 if not errors else 0, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("example_root", type=Path)
    args = parser.parse_args()
    result = validate(args.example_root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
