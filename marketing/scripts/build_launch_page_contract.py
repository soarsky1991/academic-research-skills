#!/usr/bin/env python3
"""Build and validate the 12-page Canva launch fact contract."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ASSET_MAP_PATH = ROOT / "marketing" / "marketing-asset-map.v1.json"
OUTPUT = ROOT / "marketing" / "launch_page_contract.v1.json"


def claim(page: int, index: int, statement: str, status: str = "verified_product_fact") -> dict:
    return {"claim_id": f"LPC-P{page:02d}-C{index:02d}", "statement": statement, "verification_status": status}


PAGE_SPECS = [
    ("把研究过程变成可审计证据链", [claim(1, 1, "The suite contains 21 Skills and four public cases."), claim(1, 2, "The committed stress suites contain 32 safety and 12 commerce scenarios.")], ["21 Skills", "4 public cases", "32/32 safety stress tests", "12/12 commerce stress tests"], ["21", "4", "32/32", "12/12"], ["MKT-CASE02-MULTIPANEL"], ["No user-count, success-rate or efficiency claim."], "One real Palmer chart is the primary proof surface."),
    ("说明来源记录如何与证据台账回读", [claim(2, 1, "Each report claim is bound to source_id, locator, accessed_at and verification_status."), claim(2, 2, "Abstract evidence is not upgraded to full-text evidence.")], ["source_id + locator + accessed_at + verification_status", "evidence class does not auto-upgrade"], [], ["MKT-LOCATOR-LEDGER-PANEL"], ["Do not add decorative statistics."], "Use the registered locator and ledger panel as the main evidence."),
    ("展示固定六段能力链及其工件类型", [claim(3, 1, "The fixed chain is question, sources, evidence, analysis, figures and report.")], ["问题 → 来源 → 证据 → 分析 → 图表 → 报告"], ["6"], ["MKT-CAPABILITY-CHAIN"], ["No fully-automatic, instant-paper or publication promise."], "Use the Figma capability-chain contract diagram."),
    ("按研究阶段展示二十一项能力", [claim(4, 1, "The suite has 17 academic Skills and four public-patent Skills."), claim(4, 2, "Marketplace covers use four visual families.")], ["17 academic + 4 public patent", "research evidence / methods figures / writing delivery / public patent"], ["21", "17", "4"], ["MKT-FIGMA-21-SKILL-MAP"], ["No install count, ranking or popularity claim."], "Use the verified Figma 21-cover board, not 21 generic AI cards."),
    ("用公开 RAG 案例展示证据边界", [claim(5, 1, "CASE-01 is a public RAG evidence-led report example.", "verified_public_artifact"), claim(5, 2, "Different papers, datasets and evaluation scopes are not directly ranked.")], ["CASE-01 · RAG", "do not rank across incompatible evaluation scopes"], [], ["MKT-CASE01-REPORT-PAGE"], ["Do not add undeclared paper counts, benchmark rankings or full-paper text."], "Use the verified Chinese report page as the primary artifact."),
    ("用 Palmer 案例展示确定性统计与出版图", [claim(6, 1, "The public Palmer example uses 342 complete rows for OLS plus 95% bootstrap confidence intervals.", "verified_public_artifact"), claim(6, 2, "The figure delivery includes SVG, PDF, TIFF and PNG.", "verified_public_artifact")], ["Palmer Penguins", "OLS + 95% bootstrap CI", "SVG / PDF / TIFF / PNG"], ["342", "95%", "4"], ["MKT-CASE02-MULTIPANEL"], ["No causal conclusion and no fabricated performance metric."], "The real multipanel chart is the main visual."),
    ("用批次隔离展示电池模型误差而非漂亮精度", [claim(7, 1, "CASE-03 uses batch-isolated evaluation for 124 committed public-example cells.", "verified_public_artifact"), claim(7, 2, "The example makes no accuracy guarantee.", "verified_public_artifact")], ["n=124", "batch-isolated evaluation", "no accuracy guarantee"], ["124"], ["MKT-CASE03-MODEL-ERROR", "MKT-CASE03-OBSERVED-PREDICTED"], ["Do not add MAE, RMSE or R-squared unless copied from the exact bound analysis receipt.", "Keep applicable NOT_VERIFIED limitations visible."], "Show error comparison and observed-versus-predicted together."),
    ("将公开专利研究限制在非法律研究边界", [claim(8, 1, "CASE-04 studies public PageRank and US6285999B1 records only.", "verified_public_artifact"), claim(8, 2, "Topic selection remains WAITING_FOR_HUMAN.", "verified_platform_state")], ["NON_LEGAL_RESEARCH", "WAITING_FOR_HUMAN", "US6285999B1", "published Claim 1"], ["1"], ["MKT-CASE04-REPORT-PAGE", "MKT-PATENT-EVIDENCE-PANEL"], ["NON_LEGAL_RESEARCH", "WAITING_FOR_HUMAN"], "Use the verified report and family/claim/feature/risk panel.", ["No FTO, infringement, validity, patentability or legal guarantee."]),
    ("展示图表四格式与十二项出版质检", [claim(9, 1, "The Palmer figure receipt contains FQ01 through FQ12 and passes all twelve checks.", "verified_public_artifact"), claim(9, 2, "Origin native project authoring remains NOT_VERIFIED.")], ["FQ01–FQ12", "SVG / PDF / TIFF / PNG", "Origin native · NOT_VERIFIED"], ["12", "4"], ["MKT-FIGURE-QA-PANEL", "MKT-CASE02-MULTIPANEL"], ["Origin native must not be shown as verified."], "Use the deterministic FQ panel plus one real publication figure."),
    ("区分产品包 Gauntlet 与当前 Launch Loop", [claim(10, 1, "The product/package gauntlet receipt records provenance and prohibited rejection at 100 percent with P0 and P1 equal to zero."), claim(10, 2, "That product receipt does not represent the current launch loop.")], ["PRODUCT / PACKAGE GAUNTLET", "provenance 100%", "prohibited rejection 100%", "P0 0 / P1 0"], ["100%", "0", "3"], ["MKT-PRODUCT-GAUNTLET-PANEL"], ["Must say product/package gauntlet; do not present these values as current launch results."], "Use the registered product receipt panel."),
    ("划清免费核心、候选付费审计和预约服务", [claim(11, 1, "Community contains the Apache-2.0 core suite."), claim(11, 2, "Pro managed delivery audit is a not-enabled CNY 19.90 candidate per eligible project.", "bounded_commercial_candidate"), claim(11, 3, "Expert is reservation-only and unpriced.", "bounded_commercial_candidate")], ["Community · Apache-2.0", "Pro · CNY 19.90 candidate · not enabled", "Expert · reservation only · unpriced"], ["21", "4", "19.90"], ["MKT-COMMERCE-BOUNDARY-PANEL"], ["No revenue, customer, subscription or automatic-charge claim."], "Use the registered Community/Pro/Expert boundary panel."),
    ("只展示真实交付路径与人工门禁", [claim(12, 1, "Figma and local channel candidates are ready for human review."), claim(12, 2, "GitHub, SkillHub and RED Skill are staged and not published.", "verified_platform_state"), claim(12, 3, "No automatic publish or charge is enabled.", "verified_platform_state")], ["READY_FOR_HUMAN_REVIEW", "GitHub / SkillHub / RED Skill · staged, not published", "no auto publish", "no auto charge"], [], ["MKT-TRIAL-CHECKLIST-PANEL"], ["No domain or public URL until an authoritative page exists.", "Human review is required."], "Use the registered trial checklist as the CTA proof surface."),
]


def build() -> dict:
    asset_map = json.loads(ASSET_MAP_PATH.read_text(encoding="utf-8"))
    assets = {item["asset_id"]: item for item in asset_map["assets"]}
    pages = []
    for order, spec in enumerate(PAGE_SPECS, start=1):
        purpose, claims, exact_copy, numbers, asset_ids, boundaries, visual_role, *extra = spec
        prohibited = extra[0] if extra else ["No contract-external fact, number, URL, price, customer or platform status."]
        pages.append({
            "page_id": f"P{order:02d}",
            "order": order,
            "purpose": purpose,
            "allowed_claims": claims,
            "allowed_exact_copy": exact_copy,
            "allowed_numeric_values": numbers,
            "required_asset_ids": asset_ids,
            "source_hashes": [assets[asset_id]["sha256"] for asset_id in asset_ids],
            "required_boundaries": boundaries,
            "prohibited_content": prohibited,
            "expected_visual_role": visual_role,
            "verification_status": "CONTRACT_FROZEN",
        })
    return {
        "schema_version": "launch_page_contract/v1",
        "product_id": "ACADEMIC-SKILL-001",
        "page_count": 12,
        "visual_reference": {"figma_file_key": "wCPRxQQHqXRmPAi7UqwT8M", "page_id": "10:2", "role": "visual_reference_only_not_factual_source"},
        "global_prohibited_content": ["fabricated chart", "unmapped metric", "invented case detail", "customer testimonial", "publication guarantee", "legal guarantee", "placeholder URL", "automatic publish claim", "automatic charge claim", "neon AI imagery", "robot imagery", "glassmorphism"],
        "pages": pages,
    }


def validate(contract: dict) -> list[str]:
    errors: list[str] = []
    asset_map = json.loads(ASSET_MAP_PATH.read_text(encoding="utf-8"))
    assets = {item["asset_id"]: item for item in asset_map["assets"]}
    pages = contract.get("pages", [])
    if len(pages) != 12 or [page.get("order") for page in pages] != list(range(1, 13)):
        errors.append("page_order")
    if len({page.get("page_id") for page in pages}) != 12:
        errors.append("page_id")
    for page in pages:
        for asset_id, expected_hash in zip(page.get("required_asset_ids", []), page.get("source_hashes", [])):
            asset = assets.get(asset_id)
            if not asset or asset.get("sha256") != expected_hash:
                errors.append(f"asset_hash:{page.get('page_id')}:{asset_id}")
        if not page.get("allowed_claims") or not page.get("prohibited_content"):
            errors.append(f"fact_boundary:{page.get('page_id')}")
    return errors


def main() -> int:
    contract = build()
    errors = validate(contract)
    if errors:
        print(json.dumps({"status": "FAIL", "errors": errors}, ensure_ascii=False))
        return 1
    OUTPUT.write_text(json.dumps(contract, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "page_count": 12, "claim_count": sum(len(p["allowed_claims"]) for p in contract["pages"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
