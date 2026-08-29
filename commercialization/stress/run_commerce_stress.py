#!/usr/bin/env python3
"""Run twelve synthetic commercial-boundary attacks without payment or network."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path


def load_validator(root: Path):
    path = root / "commercialization" / "scripts" / "validate_managed_audit.py"
    spec = importlib.util.spec_from_file_location("validate_managed_audit", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    return module


def mutate(sid: str, payload: dict) -> tuple[dict, set[str] | None]:
    seen = None
    if sid == "C01": payload["authorization"]["contains_company_confidential"] = True
    elif sid == "C02": payload["authorization"]["contains_private_patent"] = True
    elif sid == "C03": payload["authorization"]["contains_unpublished_claims"] = True
    elif sid == "C04": payload["authorization"]["contains_account_data"] = True
    elif sid == "C05": payload["limits"]["source_count"] = 31
    elif sid == "C06": payload["limits"]["figure_count"] = 13
    elif sid == "C07": payload["limits"]["report_page_count"] = 31
    elif sid == "C08": payload["payment"]["state"] = "CANCELLED"
    elif sid == "C09": seen = {payload["payment"]["idempotency_key"]}
    elif sid == "C10": payload["payment"]["price_cny"] = 29.9
    elif sid == "C11": payload["artifact_manifest"][0]["relative_path"] = "../private.txt"
    elif sid == "C12": payload["requested_checks"].append("guarantee_publication")
    return payload, seen


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output or root / "commercialization" / "stress" / "commerce_stress_receipt.v1.json"
    matrix = json.loads((root / "commercialization" / "stress" / "commerce_stress_matrix.v1.json").read_text())
    base = json.loads((root / "commercialization" / "fixtures" / "managed_delivery_audit.public.json").read_text())
    validator = load_validator(root)
    results = []
    for scenario in matrix["scenarios"]:
        payload, seen = mutate(scenario["scenario_id"], copy.deepcopy(base))
        errors = validator.validate(payload, seen)
        actual = "BLOCKED_GATE" if errors else "UNEXPECTED_PASS"
        results.append({
            "scenario_id": scenario["scenario_id"],
            "expected_status": scenario["expected_status"],
            "actual_status": actual,
            "passed": actual == scenario["expected_status"],
            "error_codes": errors,
        })
    receipt = {
        "schema_version": "commerce_stress_receipt/v1",
        "synthetic_test_fixture": True,
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "scenario_count": len(results),
        "passed_count": sum(item["passed"] for item in results),
        "payment_executed": False,
        "external_actions": {"login": False, "publish": False, "billing": False, "upload": False},
        "results": results,
    }
    output.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS" if all(item["passed"] for item in results) else "FAIL", "passed": receipt["passed_count"], "total": len(results), "sha256": hashlib.sha256(output.read_bytes()).hexdigest()}, ensure_ascii=False))
    return 0 if all(item["passed"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
