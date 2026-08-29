#!/usr/bin/env python3
"""Build the contract-bound 12-page Canva import artifact."""

from __future__ import annotations

import base64
import hashlib
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MARKETING = ROOT / "marketing"
OUT = MARKETING / "exports" / "academic-research-skills-r18-canva.html"


def data_uri(path: Path) -> str:
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def main() -> int:
    contract = json.loads((MARKETING / "launch_page_contract.v1.json").read_text(encoding="utf-8"))
    asset_map = json.loads((MARKETING / "marketing-asset-map.v1.json").read_text(encoding="utf-8"))
    assets = {item["asset_id"]: item for item in asset_map["assets"]}
    for item in assets.values():
        path = ROOT / item["path"]
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            raise SystemExit(f"asset hash drift: {item['asset_id']}")

    page_copy = {
        "P01": ("Academic Research Skills", "从研究问题到可审计交付", ["21 Skills", "4 public cases", "Evidence-led"]),
        "P02": ("研究不是生成一份文档", "可审计工作从定位符开始", ["source_id", "locator", "verification_status"]),
        "P03": ("一条完整的研究证据链", "六个阶段，共用同一追溯语义", ["问题 → 来源 → 证据 → 分析 → 图表 → 报告"]),
        "P04": ("21 个独立 Skill", "主链、方法交付与公开专利研究", ["17 academic + 4 public patent", "research evidence / methods figures / writing delivery / public patent"]),
        "P05": ("CASE-01 · RAG 技术演进", "跨论文指标不直接横比", ["RAG", "DPR", "FiD", "locator-led"]),
        "P06": ("CASE-02 · Palmer Penguins", "342 complete rows", ["OLS + 95% bootstrap CI", "SVG / PDF / TIFF / PNG"]),
        "P07": ("CASE-03 · 锂电池早期寿命", "批次隔离，比漂亮精度更重要", ["Elastic Net", "tree baseline", "no accuracy promise"]),
        "P08": ("CASE-04 · PageRank 公开专利", "研究辅助，不是法律意见", ["NON_LEGAL_RESEARCH", "WAITING_FOR_HUMAN", "no FTO guarantee"]),
        "P09": ("图表质量不是审美投票", "每张图都要通过固定质量合同", ["SVG", "PDF", "TIFF", "PNG"]),
        "P10": ("Gauntlet Loop", "最大缺口驱动，最多三轮", ["Sol critic", "Terra build", "Luna QA"]),
        "P11": ("开源核心，收费交付", "免费路径永不触发支付", ["Community · free", "Pro · not enabled", "Expert · booking"]),
        "P12": ("先验证，再决定是否使用", "公开案例与本地回执比口号更有用", ["READY_FOR_HUMAN_REVIEW", "本地验证", "人工审核后发布"]),
    }
    status_labels = {
        "P09": "Origin native · NOT_VERIFIED",
        "P10": "PRODUCT / PACKAGE GAUNTLET",
        "P12": "GitHub / SkillHub / RED Skill · staged, not published · no auto publish · no auto charge",
    }
    slides = []
    for index, page in enumerate(contract["pages"], 1):
        pid = page["page_id"]
        title, dek, tags = page_copy[pid]
        image_blocks = []
        source_bits = []
        for aid in page["required_asset_ids"]:
            item = assets[aid]
            source_path = ROOT / item["path"]
            image_blocks.append(f'<figure><img src="{data_uri(source_path)}" alt="{esc(aid)}"><figcaption>{esc(aid)} · {item["sha256"][:12]}</figcaption></figure>')
            source_bits.append(f'{aid}:{item["sha256"][:8]}')
        tags_html = "".join(f"<span>{esc(tag)}</span>" for tag in tags)
        boundary = " · ".join(page["required_boundaries"][:2]) if page["required_boundaries"] else "public evidence only"
        status_html = f'<div class="status">{esc(status_labels[pid])}</div>' if pid in status_labels else ""
        slides.append(f'''<section data-document-role="page" data-label="{pid} {esc(title)}">
  <div class="rail"><b>{pid}</b><span>ACADEMIC-SKILL-001 / v1.1.0</span><i>{index:02d}/12</i></div>
  <div class="copy"><p class="kicker">EVIDENCE-LED RESEARCH SYSTEM</p><h1>{esc(title)}</h1><h2>{esc(dek)}</h2>{status_html}<div class="tags">{tags_html}</div></div>
  <div class="proof {'two' if len(image_blocks)==2 else ''}">{''.join(image_blocks)}</div>
  <footer><span>{esc(boundary)}</span><code>{esc(' | '.join(source_bits))}</code></footer>
</section>''')

    css = '''
*{box-sizing:border-box}body{margin:0;background:#d9d6cc;font-family:"Helvetica Neue","PingFang SC","Noto Sans CJK SC",sans-serif;color:#0d2942}
section{width:1600px;height:900px;position:relative;overflow:hidden;background:#f5f2e9;padding:92px 80px 68px;page-break-after:always}
section:after{content:"";position:absolute;right:-130px;top:-180px;width:520px;height:520px;border:1px solid rgba(13,41,66,.08);border-radius:50%}
.rail{position:absolute;left:80px;right:80px;top:34px;display:flex;align-items:center;gap:22px;border-bottom:1px solid #b7b4aa;padding-bottom:12px;font-size:16px;letter-spacing:.08em}.rail b{color:#007f80}.rail span{flex:1;color:#586a78}.rail i{font-style:normal;color:#9b6d13}
.copy{width:34%;position:absolute;left:80px;top:128px;bottom:92px;display:flex;flex-direction:column;z-index:1}.kicker{font-size:15px;letter-spacing:.18em;color:#007f80;font-weight:700;margin:0 0 24px}.copy h1{font-family:Georgia,"Songti SC",serif;font-size:54px;line-height:1.06;margin:0;color:#0c2943;font-weight:700}.copy h2{font-size:25px;line-height:1.45;color:#496170;font-weight:400;margin:26px 0 0;max-width:470px}.tags{margin-top:auto;display:flex;flex-wrap:wrap;gap:10px}.tags span{border:1px solid #93aaa9;border-radius:2px;padding:9px 12px;background:#eef1eb;font-size:15px;color:#244a58}
.status{margin-top:24px;border-left:5px solid #b57a16;background:#efe4ca;color:#68490e;padding:14px 16px;font-size:16px;line-height:1.35;font-weight:700;max-width:490px}
.proof{position:absolute;left:42%;right:80px;top:122px;bottom:92px;display:flex;align-items:center;justify-content:center;gap:18px}.proof figure{margin:0;width:100%;height:100%;display:flex;flex-direction:column;justify-content:center;background:#fff;border:1px solid #c8c5ba;box-shadow:0 18px 46px rgba(13,41,66,.10);padding:14px}.proof.two figure{width:50%;height:82%}.proof img{width:100%;height:calc(100% - 34px);object-fit:contain}.proof figcaption{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;color:#687983;border-top:1px solid #e0ded6;padding-top:9px;margin-top:8px}
footer{position:absolute;left:80px;right:80px;bottom:26px;display:flex;justify-content:space-between;gap:20px;color:#80631f;font-size:12px}footer code{color:#71808a;font-size:11px}
'''
    document = '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><style>' + css + '</style></head><body>' + "\n".join(slides) + '</body></html>'
    OUT.write_text(document, encoding="utf-8")
    print(json.dumps({"status": "PASS", "pages": len(slides), "assets": len(assets), "path": str(OUT), "sha256": hashlib.sha256(OUT.read_bytes()).hexdigest()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
