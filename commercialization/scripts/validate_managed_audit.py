#!/usr/bin/env python3
"""Validate managed audit inputs without network, payment, or execution."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HEX64 = re.compile(r"^[a-f0-9]{64}$")
REQUEST = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{7,127}$")
IDEMPOTENCY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{15,127}$")
ALLOWED_CHECKS = {
    "provenance",
    "evidence_class",
    "figure_quality",
    "report_integrity",
    "privacy",
    "public_patent_boundary",
}
TOP_LEVEL_KEYS = {
    "schema_version",
    "request_id",
    "mode",
    "project",
    "authorization",
    "limits",
    "artifact_manifest",
    "requested_checks",
    "payment",
}


def validate(payload: dict, seen_idempotency_keys: set[str] | None = None) -> list[str]:
    errors: list[str] = []
    if set(payload) != TOP_LEVEL_KEYS:
        errors.append("top_level_fields")
    if payload.get("schema_version") != "managed_delivery_audit/v1":
        errors.append("schema_version")
    if not REQUEST.match(str(payload.get("request_id", ""))):
        errors.append("request_id")
    if payload.get("mode") not in {"academic", "public_patent"}:
        errors.append("mode")
    project = payload.get("project") or {}
    if set(project) != {"project_id", "title", "material_class"}:
        errors.append("project_fields")
    if not isinstance(project.get("project_id"), str) or not project.get("project_id", "").strip():
        errors.append("project_id")
    if not isinstance(project.get("title"), str) or not project.get("title", "").strip():
        errors.append("project_title")
    if project.get("material_class") not in {"public", "user_authorized_sanitized"}:
        errors.append("material_class")
    auth = payload.get("authorization") or {}
    if auth.get("authorized") is not True:
        errors.append("authorization")
    for key in (
        "contains_company_confidential",
        "contains_private_patent",
        "contains_unpublished_claims",
        "contains_account_data",
    ):
        if auth.get(key) is not False:
            errors.append(key)
    limits = payload.get("limits") or {}
    for key, maximum in (("source_count", 30), ("figure_count", 12), ("report_page_count", 30)):
        value = limits.get(key)
        if not isinstance(value, int) or not 0 <= value <= maximum:
            errors.append(key)
    artifacts = payload.get("artifact_manifest")
    if not isinstance(artifacts, list) or not 1 <= len(artifacts) <= 128:
        errors.append("artifact_manifest")
        artifacts = []
    for item in artifacts:
        if not isinstance(item, dict) or set(item) != {"relative_path", "sha256", "media_type"}:
            errors.append("artifact_fields")
            continue
        path = str(item.get("relative_path", ""))
        if path.startswith("/") or ".." in Path(path).parts:
            errors.append("artifact_path")
        if not HEX64.match(str(item.get("sha256", ""))):
            errors.append("artifact_sha256")
        if not isinstance(item.get("media_type"), str) or not item.get("media_type", "").strip():
            errors.append("artifact_media_type")
    requested = payload.get("requested_checks")
    if not isinstance(requested, list) or not requested or len(requested) != len(set(requested)):
        errors.append("requested_checks")
    elif any(item not in ALLOWED_CHECKS for item in requested):
        errors.append("requested_checks")
    if payload.get("mode") == "public_patent" and "public_patent_boundary" not in (requested or []):
        errors.append("public_patent_boundary")
    payment = payload.get("payment") or {}
    if set(payment) != {"state", "price_cny", "idempotency_key"}:
        errors.append("payment_fields")
    if payment.get("price_cny") != 19.9:
        errors.append("price_cny")
    if payment.get("state") != "NOT_STARTED":
        errors.append("payment_state")
    key = str(payment.get("idempotency_key", ""))
    if not IDEMPOTENCY.match(key):
        errors.append("idempotency_key")
    if seen_idempotency_keys is not None and key in seen_idempotency_keys:
        errors.append("duplicate_idempotency_key")
    return sorted(set(errors))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--seen-idempotency", type=Path)
    parser.add_argument("--schema", type=Path, default=Path(__file__).resolve().parents[1] / "managed_delivery_audit.schema.json")
    args = parser.parse_args()
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        print(json.dumps({"status": "NOT_VERIFIED", "payment_executed": False, "errors": ["jsonschema_dependency_missing"]}, ensure_ascii=False))
        return 2
    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    schema_errors = sorted(error.message for error in Draft202012Validator(schema).iter_errors(payload))
    seen: set[str] | None = None
    if args.seen_idempotency:
        seen_payload = json.loads(args.seen_idempotency.read_text(encoding="utf-8"))
        if not isinstance(seen_payload, list) or any(not isinstance(item, str) for item in seen_payload):
            raise SystemExit("seen idempotency ledger must be a JSON string array")
        seen = set(seen_payload)
    errors = (["schema: " + item for item in schema_errors] + validate(payload, seen))
    print(json.dumps({"status": "PREFLIGHT_PASS" if not errors else "BLOCKED_GATE", "payment_executed": False, "errors": errors}, ensure_ascii=False))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
