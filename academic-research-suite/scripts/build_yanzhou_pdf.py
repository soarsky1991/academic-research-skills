#!/usr/bin/env python3
"""Build a searchable, font-embedded A4 PDF for the public academic sample."""

from __future__ import annotations

import csv
import os
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


FONT_NAME = "YanzhouEmbeddedCJK"
INK = colors.HexColor("#243447")
ACCENT = colors.HexColor("#1F4E79")
MUTED = colors.HexColor("#5B6573")
LIGHT = colors.HexColor("#EAF0F5")


def plain(text: str) -> str:
    text = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "")


def page_frame(canvas, document):
    canvas.saveState()
    canvas.setFont(FONT_NAME, 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(A4[0] - 20 * mm, A4[1] - 12 * mm, "砚舟 A4 冻结模式 v1  |  公开学术样例")
    canvas.drawRightString(A4[0] - 20 * mm, 11 * mm, f"第 {document.page} 页")
    canvas.restoreState()


def build(example: Path, output: Path, font_file: Path):
    if not font_file.is_file():
        raise FileNotFoundError("portable CJK font unavailable")
    pdfmetrics.registerFont(TTFont(FONT_NAME, str(font_file)))
    # ReportLab initializes a page with the Base-14 Helvetica name even when
    # every visible style uses FONT_NAME. Override that name with the same
    # authorized TTF so the final PDF has no unembedded font objects.
    pdfmetrics.registerFont(TTFont("Helvetica", str(font_file)))
    document = SimpleDocTemplate(
        str(output), pagesize=A4, rightMargin=20 * mm, leftMargin=22 * mm,
        topMargin=22 * mm, bottomMargin=20 * mm, title="检索增强生成技术脉络",
        author="", subject="公开学术样例；砚舟 A4 冻结模式 v1",
    )
    styles = getSampleStyleSheet()
    body = ParagraphStyle("BodyCJK", parent=styles["BodyText"], fontName=FONT_NAME,
                          fontSize=10.5, leading=16, textColor=INK, alignment=TA_JUSTIFY,
                          firstLineIndent=7.4 * mm, spaceAfter=5)
    h1 = ParagraphStyle("H1CJK", parent=styles["Heading1"], fontName=FONT_NAME,
                        fontSize=16, leading=22, textColor=ACCENT, spaceBefore=14,
                        spaceAfter=7, keepWithNext=True)
    h2 = ParagraphStyle("H2CJK", parent=h1, fontSize=13, leading=18, spaceBefore=10, spaceAfter=5)
    callout = ParagraphStyle("CalloutCJK", parent=body, fontSize=9.5, leading=14,
                             textColor=ACCENT, leftIndent=7 * mm, rightIndent=7 * mm,
                             firstLineIndent=0, spaceBefore=6, spaceAfter=10)
    small = ParagraphStyle("SmallCJK", parent=body, fontSize=8.5, leading=12,
                           textColor=MUTED, firstLineIndent=0, alignment=TA_LEFT)
    centered = ParagraphStyle("CenterCJK", parent=body, alignment=TA_CENTER, firstLineIndent=0)
    story = [
        Spacer(1, 26 * mm),
        Paragraph("产业技术研究简报", ParagraphStyle("Kicker", parent=centered, fontName=FONT_NAME, fontSize=11, leading=15, textColor=ACCENT, spaceAfter=12)),
        Paragraph("检索增强生成技术脉络", ParagraphStyle("TitleCJK", parent=centered, fontName=FONT_NAME, fontSize=24, leading=31, textColor=INK, spaceAfter=8)),
        Paragraph("RAG、DPR 与 FiD 的公开摘要级证据比较", ParagraphStyle("SubCJK", parent=centered, fontName=FONT_NAME, fontSize=13, leading=18, textColor=MUTED, spaceAfter=20)),
        Paragraph("证据边界：仅使用公开元数据与摘要；不推断全文机制或未报告结果", ParagraphStyle("NoteCJK", parent=centered, fontName=FONT_NAME, fontSize=9.5, leading=14, textColor=MUTED, spaceAfter=22)),
    ]

    matrix_path = example / "literature_matrix.csv"
    with matrix_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    table_data = [[Paragraph(x, small) for x in ("来源", "公开定位", "证据深度", "关联主张")]]
    for row in rows:
        table_data.append([Paragraph(str(x), small) for x in (
            row.get("source_id", ""),
            row.get("locator", row.get("source_locator", "abstract")),
            row.get("evidence_depth", "abstract"),
            row.get("claim_ids", row.get("evidence_claim_id", "")),
        )])
    table = Table(table_data, colWidths=[28 * mm, 43 * mm, 28 * mm, 51 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), LIGHT),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK),
        ("FONTNAME", (0, 0), (-1, -1), FONT_NAME),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#C9D3DC")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([table, Paragraph("表 1  证据矩阵摘要。主张 ID 可回链至 evidence_ledger.jsonl。", small), Spacer(1, 4 * mm)])

    report = (example / "report.md").read_text(encoding="utf-8")
    for raw in report.splitlines():
        line = plain(raw.strip())
        if not line or line.startswith("# "):
            continue
        if line.startswith("### "):
            story.append(Paragraph(line[4:], h2))
        elif line.startswith("## "):
            story.append(Paragraph(line[3:], h1))
        elif line.startswith("> "):
            story.append(Paragraph(line[2:], callout))
        elif line.startswith("- "):
            story.append(Paragraph("• " + line[2:], ParagraphStyle("BulletCJK", parent=body, firstLineIndent=0, leftIndent=6 * mm)))
        else:
            story.append(Paragraph(line, body))
    output.parent.mkdir(parents=True, exist_ok=True)
    document.build(story, onFirstPage=page_frame, onLaterPages=page_frame)


def main() -> int:
    suite = Path(__file__).resolve().parents[1]
    example = suite / "examples" / "rag-dpr-fid"
    output = example / "report.yanzhou.pdf"
    if not (example / "report.md").is_file():
        print("BLOCKED_RUNTIME_INPUT: examples/rag-dpr-fid/report.md is missing", file=sys.stderr)
        return 2
    font_value = os.environ.get("ACADEMIC_CJK_FONT")
    if not font_value:
        print("BLOCKED_RUNTIME_DEPENDENCY: set ACADEMIC_CJK_FONT to an authorized CJK TTF", file=sys.stderr)
        return 2
    try:
        build(example, output, Path(font_value))
    except (OSError, ValueError) as exc:
        print(f"BLOCKED_RUNTIME_DEPENDENCY: {type(exc).__name__}", file=sys.stderr)
        return 2
    print(output.relative_to(suite))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
