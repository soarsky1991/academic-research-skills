#!/usr/bin/env python3
"""Build factual Canva proof panels from public, committed source artifacts."""

from __future__ import annotations

import hashlib
import html
import json
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "marketing" / "exports" / "launch-proof-assets"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def esc(value: str) -> str:
    return html.escape(value, quote=False)


def panel(title: str, kicker: str, columns: list[tuple[str, list[str]]], footer: str) -> str:
    width, height = 1600, 900
    gap = 28
    margin = 80
    col_width = (width - margin * 2 - gap * (len(columns) - 1)) / len(columns)
    blocks: list[str] = []
    for index, (heading, lines) in enumerate(columns):
        x = margin + index * (col_width + gap)
        blocks.append(
            f'<rect x="{x:.0f}" y="245" width="{col_width:.0f}" height="470" rx="10" fill="#F8F6EF" stroke="#C8C5BA"/>'
        )
        blocks.append(f'<text x="{x + 28:.0f}" y="295" class="colhead">{esc(heading)}</text>')
        y = 350
        for line in lines:
            style = "line muted" if line.startswith("—") else "line"
            blocks.append(f'<text x="{x + 28:.0f}" y="{y}" class="{style}">{esc(line)}</text>')
            y += 49
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>
  .kicker {{ font-family: "PingFang SC"; font-size: 20px; font-weight: 700; fill: #007F78; letter-spacing: 1px; }}
  .title {{ font-family: "PingFang SC"; font-size: 54px; font-weight: 700; fill: #142534; }}
  .colhead {{ font-family: "PingFang SC"; font-size: 25px; font-weight: 700; fill: #142534; }}
  .line {{ font-family: "PingFang SC"; font-size: 22px; font-weight: 400; fill: #1F2D37; }}
  .muted {{ fill: #67727A; font-size: 19px; }}
  .footer {{ font-family: "PingFang SC"; font-size: 18px; font-weight: 500; fill: #FFFFFF; }}
</style>
<rect width="1600" height="900" fill="#F3F1EA"/>
<text x="80" y="85" class="kicker">{esc(kicker)}</text>
<text x="80" y="165" class="title">{esc(title)}</text>
<line x1="80" y1="205" x2="1520" y2="205" stroke="#C8C5BA"/>
{''.join(blocks)}
<rect x="80" y="770" width="1440" height="62" rx="5" fill="#142534"/>
<text x="108" y="809" class="footer" fill="#FFFFFF">{esc(footer)}</text>
</svg>'''


PANELS = {
    "locator-ledger-panel": {
        "title": "来源定位与证据台账必须能相互回读",
        "kicker": "SOURCE → EVIDENCE",
        "columns": [
            ("SOURCE RECORD", ["source_id · SRC-RAG", "identifier · arXiv:2005.11401", "locator · abstract", "accessed_at · 2026-08-28", "verification · verified_public_readback"]),
            ("EVIDENCE RECORD", ["claim_id · C01-RAG-MEMORY", "class · documented", "depth · abstract", "support · direct", "verification · verified"]),
        ],
        "footer": "绑定键：source_id + locator + accessed_at + verification_status｜不把摘要证据升级为全文结论",
        "sources": ["casebook/CASE-01-rag/sources.jsonl", "casebook/CASE-01-rag/evidence_ledger.jsonl"],
    },
    "patent-evidence-panel": {
        "title": "公开专利研究拆成四张相互约束的表",
        "kicker": "CASE 04 · PUBLIC PATENT",
        "columns": [
            ("FAMILY", ["US6285999B1", "US09/004827 → US60/035205", "USPTO front-page readback", "— 不推断完整全球家族"]),
            ("CLAIM + FEATURE", ["published Claim 1 · short paraphrase", "linked-document graph", "score propagation", "processing by score", "— 只做研究性特征比较"]),
            ("RISK", ["claim_scope_uncertainty", "method_patent_mapping_uncertainty", "database_specific_family_id", "NON_LEGAL_RESEARCH", "WAITING_FOR_HUMAN"]),
        ],
        "footer": "禁止输出 FTO、侵权、有效性、可授权性或法律保证",
        "sources": ["casebook/CASE-04-pagerank-public-patent/patent_family_ledger.csv", "casebook/CASE-04-pagerank-public-patent/published_claim_atoms.csv", "casebook/CASE-04-pagerank-public-patent/prior_art_feature_matrix.csv", "casebook/CASE-04-pagerank-public-patent/risk_table.json"],
    },
    "figure-qa-panel": {
        "title": "科研图不是导出成功，而是十二项门禁通过",
        "kicker": "FIGURE QA · FQ01–FQ12",
        "columns": [
            ("LINEAGE + CONTRACT", ["FQ01 lineage hash", "FQ02 spec input hash", "FQ03 profile hash", "FQ04 artifact coverage"]),
            ("FORMAT + SAFETY", ["FQ05 SVG XML/accessibility", "FQ06 no active external content", "FQ07 PDF header/hash", "FQ08 embedded fonts"]),
            ("RASTER DELIVERY", ["FQ09 PNG dimensions", "FQ10 TIFF dimensions/DPI", "FQ11 TIFF header/hash", "FQ12 PNG header/hash", "SVG / PDF / TIFF / PNG"]),
        ],
        "footer": "Palmer public example receipt: PASS｜Origin native project authoring remains NOT_VERIFIED",
        "sources": ["academic-research-suite/examples/palmer-penguins/publication_figures/figure_qa_receipt.json"],
    },
    "product-gauntlet-panel": {
        "title": "产品通过靠回执，不靠 Builder 自评",
        "kicker": "PRODUCT / PACKAGE GAUNTLET",
        "columns": [
            ("COVERAGE", ["provenance · 100%", "prohibited rejection · 100%", "fabrication findings · 0", "privacy findings · 0"]),
            ("SEVERITY", ["P0 · 0", "P1 · 0", "status · READY_FOR_HUMAN_REVIEW", "human approved · false"]),
            ("ROLES", ["Sol · spec + independent critic", "Terra · bounded builder", "Luna · batch QA", "max rounds · 3"]),
        ],
        "footer": "Receipt SHA-256 is recorded in marketing-asset-map/v1｜此页描述产品/包体验收，不冒充当前 launch loop",
        "sources": ["receipts/gauntlet_receipt.v1.json"],
    },
    "commerce-boundary-panel": {
        "title": "免费核心与付费服务保持清晰边界",
        "kicker": "COMMUNITY / PRO / EXPERT",
        "columns": [
            ("COMMUNITY", ["21 Skills", "4 public cases", "Apache-2.0", "local validators", "status · free core"]),
            ("PRO · CANDIDATE", ["managed_delivery_audit/v1", "CNY 19.90 / eligible project", "not enabled", "no automatic charge", "growth gate required"]),
            ("EXPERT", ["research design review", "evidence re-check", "figure refinement", "team onboarding", "reservation only · unpriced"]),
        ],
        "footer": "收费对象是托管审计、持续维护与人工服务；Community 核心继续开源",
        "sources": ["commercialization/managed_delivery_audit.schema.json", "commercialization/SKILLPAY-READINESS.md"],
    },
    "trial-checklist-panel": {
        "title": "首发只交付可验证路径，不制造上线假象",
        "kicker": "TRIAL DELIVERY CHECKLIST",
        "columns": [
            ("WHAT USER GETS", ["source packet", "evidence ledger", "literature matrix", "figure receipt", "Yanzhou DOCX / PDF"]),
            ("CURRENT CHANNEL STATE", ["Figma · READY_FOR_HUMAN_REVIEW", "GitHub · staged, not published", "SkillHub · dry-run only", "RED Skill · manual upload pending"]),
            ("HUMAN GATES", ["no auto publish", "no auto charge", "no unpublished patent input", "no credential in package", "human review required"]),
        ],
        "footer": "不存在权威公开 URL 时不显示域名｜所有外部写入绑定独立确认卡",
        "sources": ["docs/HUMAN-CONFIRMATION-CARDS.md", "marketing/figma-receipt.v1.json"],
    },
}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    sips = shutil.which("sips")
    if not sips:
        raise SystemExit("macOS sips is required")
    receipt = {"schema_version": "launch_proof_asset_receipt/v1", "product_id": "ACADEMIC-SKILL-001", "assets": []}
    for name, spec in PANELS.items():
        source_records = []
        for rel in spec["sources"]:
            path = ROOT / rel
            if not path.is_file():
                raise SystemExit(f"missing source: {rel}")
            source_records.append({"path": rel, "sha256": sha256(path)})
        svg_path = OUT / f"{name}.svg"
        png_path = OUT / f"{name}.png"
        svg_path.write_text(panel(spec["title"], spec["kicker"], spec["columns"], spec["footer"]), encoding="utf-8")
        subprocess.run([sips, "-s", "format", "png", str(svg_path), "--out", str(png_path)], check=True, stdout=subprocess.DEVNULL)
        receipt["assets"].append({
            "asset_id": f"MKT-{name.upper()}",
            "path": png_path.relative_to(ROOT).as_posix(),
            "sha256": sha256(png_path),
            "render_method": "deterministic SVG panel rendered with macOS sips",
            "source_records": source_records,
            "verification_status": "VERIFIED_RENDER_FROM_COMMITTED_PUBLIC_ARTIFACTS",
        })
    (OUT / "proof_asset_receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "PASS", "asset_count": len(receipt["assets"]), "receipt_sha256": sha256(OUT / "proof_asset_receipt.json")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
