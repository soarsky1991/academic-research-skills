#!/usr/bin/env python3
"""Hermetic structural runner for the public casebook.

It intentionally reports only candidate structure. It never upgrades a case to
human approval, legal clearance, or publication readiness.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def add(results: list[dict], check_id: str, passed: bool, detail: str) -> None:
    results.append({"check_id": check_id, "status": "PASS" if passed else "FAIL", "detail": detail})


def jsonl_count(path: Path) -> int:
    if not path.is_file():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def docx_ok(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        with zipfile.ZipFile(path) as archive:
            return "word/document.xml" in archive.namelist()
    except zipfile.BadZipFile:
        return False


def pdf_ok(path: Path) -> bool:
    return path.is_file() and path.read_bytes().startswith(b"%PDF-") and path.stat().st_size > 1024


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--receipt", help="optional path for a non-authoritative run receipt")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    results: list[dict] = []

    manifest = root / "casebook_manifest.v1.json"
    add(results, "CB01_manifest", manifest.is_file(), "manifest exists")
    if manifest.is_file():
        record = json.loads(manifest.read_text(encoding="utf-8"))
        add(results, "CB02_no_skill_change", record.get("skill_count_change") == 0, "skill_count_change must remain zero")
        add(results, "CB02a_entrypoints", all((root / item).resolve().is_file() for item in record.get("entrypoints", [])), "all declared suite entrypoints resolve")

    rag = root / "CASE-01-rag"
    rag_required = ["question_brief.md", "source_packet.json", "sources.jsonl", "evidence_ledger.jsonl", "evidence_semantics_gate.jsonl", "literature_matrix.csv", "visualization_brief.md", "report.md", "report.yanzhou.docx", "report.yanzhou.pdf"]
    add(results, "CB03_case01_required", all((rag / item).is_file() for item in rag_required), "complete public academic chain")
    add(results, "CB04_case01_12_primary_sources", jsonl_count(rag / "sources.jsonl") >= 12, "at least twelve public source records")
    add(results, "CB05_case01_documents", docx_ok(rag / "report.yanzhou.docx") and pdf_ok(rag / "report.yanzhou.pdf"), "OOXML and PDF candidate signatures")
    rag_qa = rag / "publication_figures" / "figure_qa_receipt.json"
    rag_qa_ok = rag_qa.is_file() and json.loads(rag_qa.read_text(encoding="utf-8")).get("status") == "PASS"
    add(results, "CB05a_case01_roadmap_qa", rag_qa_ok, "four roadmap views in SVG/PDF/TIFF/PNG pass FQ01-FQ12")

    palmer = root / "CASE-02-palmer" / "case_receipt.json"
    add(results, "CB06_case02_receipt", palmer.is_file(), "case-level reference receipt")
    if palmer.is_file():
        payload = json.loads(palmer.read_text(encoding="utf-8"))
        qa = (root / "CASE-02-palmer" / payload["figure_qa_receipt_relative_path"]).resolve()
        add(results, "CB07_case02_reference_qa", qa.is_file(), "referenced figure QA receipt exists")
        if qa.is_file():
            qa_payload = json.loads(qa.read_text(encoding="utf-8"))
            add(results, "CB08_case02_fixed_qa", qa_payload.get("status") == "PASS", "referenced receipt records FQ01-FQ12 pass")

    battery = root / "CASE-03-battery"
    battery_required = ["question_brief.md", "source_packet.json", "sources.jsonl", "evidence_ledger.jsonl", "evidence_semantics_gate.jsonl", "analysis_record.json", "result_registry.json", "report.yanzhou.docx", "report.yanzhou.pdf", "skill_receipt.v1.json"]
    add(results, "CB09_case03_required", all((battery / item).is_file() for item in battery_required), "real battery case chain is present")
    receipt = battery / "skill_receipt.v1.json"
    if receipt.is_file():
        battery_receipt = json.loads(receipt.read_text(encoding="utf-8"))
        add(results, "CB09a_case03_receipt", battery_receipt.get("case_id") == "CASE-03", "case receipt identity is bound")
    battery_qa = battery / "publication_figures" / "figure_qa_receipt.json"
    add(results, "CB09b_case03_figure_qa", battery_qa.is_file() and json.loads(battery_qa.read_text(encoding="utf-8")).get("status") == "PASS", "battery diagnostics pass FQ01-FQ12")

    patent = root / "CASE-04-pagerank-public-patent"
    patent_required = ["question_brief.md", "source_packet.json", "sources.jsonl", "evidence_ledger.jsonl", "evidence_semantics_gate.jsonl", "literature_matrix.csv", "visualization_brief.md", "report.md", "topic_selection_gate.json", "report.yanzhou.docx", "report.yanzhou.pdf", "patent_family_ledger.csv", "published_claim_atoms.csv", "prior_art_feature_matrix.csv", "risk_table.json", "source_map.json"]
    add(results, "CB10_case04_required", all((patent / item).is_file() for item in patent_required), "bounded public-record research chain")
    gate = patent / "topic_selection_gate.json"
    if gate.is_file():
        gate_payload = json.loads(gate.read_text(encoding="utf-8"))
        add(results, "CB11_case04_waiting_human", gate_payload.get("status") == "WAITING_FOR_HUMAN", "no human approval is represented")
    report = (patent / "report.md").read_text(encoding="utf-8") if (patent / "report.md").is_file() else ""
    add(results, "CB12_case04_non_legal", "NON_LEGAL_RESEARCH" in report and "FTO" in report, "legal scope is explicitly bounded")
    add(results, "CB13_case04_documents", docx_ok(patent / "report.yanzhou.docx") and pdf_ok(patent / "report.yanzhou.pdf"), "OOXML and PDF candidate signatures")
    source_map = patent / "source_map.json"
    hash_ok = False
    if source_map.is_file():
        source_payload = json.loads(source_map.read_text(encoding="utf-8"))
        hash_ok = all((patent / item["path"]).is_file() and sha256(patent / item["path"]) == item["sha256"] for item in source_payload.get("artifact_hashes", []))
    add(results, "CB14_case04_evidence_hashes", hash_ok, "five public-patent artifacts and direct dependencies are hash-bound")
    coverage = root / "skill_coverage.v1.json"
    coverage_ok = False
    if coverage.is_file():
        coverage_payload = json.loads(coverage.read_text(encoding="utf-8"))
        coverage_ok = coverage_payload.get("declared_skill_count") == coverage_payload.get("exercised_skill_count") == len(coverage_payload.get("records", [])) == 21
    add(results, "CB15_skill_coverage", coverage_ok, "21 of 21 Skills have a case or explicit optional/human-gate receipt")

    passed = all(item["status"] == "PASS" for item in results)
    receipt = {"schema_version": "casebook_run_receipt/v1", "status": "STRUCTURE_PASS_CANDIDATE" if passed else "STRUCTURE_FAIL", "results": results}
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    if args.receipt:
        Path(args.receipt).write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
