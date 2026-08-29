#!/usr/bin/env python3
"""Offline validator for the complete, human-gated public sample."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path


STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")
CHAPTERS = ("技术领域", "背景技术", "发明内容", "附图说明", "具体实施方式")
REQUIRED_PROVENANCE = ("source_id", "locator", "accessed_at", "verification_status")


def fail(message):
    raise ValueError(message)


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail(f"invalid JSON: {path.name}: {type(exc).__name__}")


def read_jsonl(path):
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except ValueError:
            fail(f"invalid JSONL at line {number}")
    return rows


def check_provenance(row, source_ids):
    for key in REQUIRED_PROVENANCE:
        if not row.get(key):
            fail(f"missing provenance field: {key}")
    if row["source_id"] not in source_ids:
        fail("unknown source_id")
    if not STAMP.fullmatch(row["accessed_at"]):
        fail("invalid accessed_at")
    if row["verification_status"] not in {"verified_public_readback", "public_url_recorded"}:
        fail("invalid verification_status")


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        fail(f"empty CSV: {path.name}")
    return rows


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(root):
    sample = root / "fixtures" / "public-sample"
    required = [
        "question_brief.md", "sources.jsonl", "evidence_ledger.jsonl",
        "literature_matrix.csv", "visualization_brief.md", "report.md",
        "patent_family_ledger.csv", "published_claim_atoms.csv",
        "prior_art_feature_matrix.csv", "risk_table.json", "risk_table.md",
        "source_map.json", "topic_selection_gate.json", "disclosure.md",
        "specification.md", "claims_draft.md", "public_source_gate.json",
        "published_claim_gate.json", "figure_source_passport.json",
        "figure_destination_passport.json", "public_patent_figure_handoff.json",
    ]
    for name in required:
        if not (sample / name).is_file():
            fail(f"missing sample artifact: {name}")

    sources = read_jsonl(sample / "sources.jsonl")
    source_ids = {row.get("source_id") for row in sources}
    if len(sources) != 2 or None in source_ids:
        fail("source registry must contain two named public records")
    for row in sources:
        for key in ("source_id", "public_url", "public_status", "authorization_basis", "locator", "verification_status"):
            if not row.get(key):
                fail("source missing required field")
        if not STAMP.fullmatch(row.get("accessed_at", "")):
            fail("source invalid accessed_at")
    if "SRC-US6285999B1" not in source_ids or "SRC-PAGERANK-STANFORD" not in source_ids:
        fail("required public sample sources missing")

    evidence = read_jsonl(sample / "evidence_ledger.jsonl")
    if len(evidence) < 2:
        fail("evidence ledger is incomplete")
    for row in evidence:
        check_provenance(row, source_ids)
        if not row.get("evidence_id") or not row.get("claim_id"):
            fail("evidence row missing identity")

    for filename, identity in (("literature_matrix.csv", "row_id"), ("patent_family_ledger.csv", "family_row_id"), ("prior_art_feature_matrix.csv", "feature_id")):
        for row in read_csv(sample / filename):
            if not row.get(identity):
                fail(f"{filename} missing identity")
            check_provenance(row, source_ids)

    claims = read_csv(sample / "published_claim_atoms.csv")
    for row in claims:
        check_provenance(row, source_ids)
        if not row.get("claim_id") or row.get("claim_status") != "published":
            fail("claim row is not a published claim atom")
        if len(row.get("claim_atom_short", "")) > 120:
            fail("claim atom is longer than a short paraphrase")
        if any(chapter in row.get("claim_atom_short", "") for chapter in CHAPTERS):
            fail("claim atom contains drafting chapter text")

    risks = read_json(sample / "risk_table.json")
    if not isinstance(risks, list) or not risks:
        fail("risk table is empty")
    for row in risks:
        check_provenance(row, source_ids)
        if not row.get("risk_id") or not row.get("feature_id") or not row.get("assessment"):
            fail("risk row missing identity or bounded assessment")

    mapping = read_json(sample / "source_map.json")
    mapped = {row.get("artifact_id") for row in mapping}
    for row in mapping:
        check_provenance(row, source_ids)
    for artifact in ("CLM-US6285999B1-SAMPLE", "FEAT-002", "CONCLUSION-001", "CONCLUSION-002"):
        if artifact not in mapped:
            fail("source map missing required artifact")

    report = (sample / "report.md").read_text(encoding="utf-8")
    for conclusion in ("CONCLUSION-001", "CONCLUSION-002"):
        line = next((x for x in report.splitlines() if conclusion in x), "")
        if not line or any(f"{key}=" not in line for key in REQUIRED_PROVENANCE):
            fail("report conclusion lacks complete provenance")

    gate = read_json(sample / "topic_selection_gate.json")
    if gate.get("status") != "WAITING_FOR_HUMAN" or gate.get("synthetic_test_fixture") is not False:
        fail("sample gate must remain human-waiting and non-synthetic")
    if gate.get("actor_type") != "human":
        fail("sample gate actor type is not human")
    for name in ("disclosure.md", "specification.md", "claims_draft.md"):
        body = (sample / name).read_text(encoding="utf-8").strip()
        if "BLOCKED_HUMAN_TOPIC_GATE" not in body or any(chapter in body for chapter in CHAPTERS):
            fail("pre-gate placeholder contains drafting structure")
        if len([line for line in body.splitlines() if line and "BLOCKED_HUMAN_TOPIC_GATE" not in line and not line.startswith("Status:")]) > 0:
            fail("pre-gate placeholder contains body text")
    if list(sample.rglob("*.docx")) or list(sample.rglob("*.pdf")):
        fail("pre-gate sample contains document artifact")
    source_gate = read_json(sample / "public_source_gate.json")
    claim_gate = read_json(sample / "published_claim_gate.json")
    handoff = read_json(sample / "public_patent_figure_handoff.json")
    if source_gate.get("status") != "PASS" or source_gate.get("contains_private_material") is not False or source_gate.get("contains_unpublished_material") is not False:
        fail("public figure source gate is not safely PASS")
    if claim_gate.get("status") != "PASS" or claim_gate.get("published_claims_only") is not True or claim_gate.get("contains_unpublished_draft") is not False:
        fail("published claim gate is not safely PASS")
    bindings = {
        "source_passport_sha256": "figure_source_passport.json",
        "destination_passport_sha256": "figure_destination_passport.json",
        "source_packet_sha256": "source_packet.json",
        "input_sha256": "prior_art_feature_matrix.csv",
        "public_source_gate_sha256": "public_source_gate.json",
        "published_claim_gate_sha256": "published_claim_gate.json",
    }
    for field, filename in bindings.items():
        if handoff.get(field) != digest(sample / filename):
            fail(f"public patent figure handoff hash mismatch: {field}")
    fixed = {
        "from_package_id": "public-patent-suite", "to_package_id": "academic-research-suite",
        "route_purpose": "PUBLIC_PATENT_FIGURE", "legal_scope": "NON_LEGAL_RESEARCH",
        "public_sources_confirmed": True, "published_claims_only": True,
        "contains_private_material": False, "contains_unpublished_draft": False,
        "contains_patent_body": False, "contains_drafting_artifact": False,
        "legal_conclusion_prohibited": True, "status": "NEEDS_SPECIFICATION",
    }
    if any(handoff.get(key) != value for key, value in fixed.items()):
        fail("public patent figure handoff violates fixed public-only route")
    if handoff.get("allowed_claim_ids") != ["CLM-US6285999B1-SAMPLE"]:
        fail("public patent figure handoff claim allowlist mismatch")
    return {"status": "PASS", "sources": len(sources), "claims": len(claims), "risks": len(risks), "gate": gate["status"]}


def main(argv=None):
    root = Path(argv[1] if argv and len(argv) > 1 else Path(__file__).resolve().parents[1])
    try:
        result = validate(root)
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
