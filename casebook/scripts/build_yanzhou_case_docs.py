#!/usr/bin/env python3
"""Build public casebook reports in the frozen Yanzhou A4 profile.

Inputs are Markdown-only case reports. The builder intentionally has no network,
browser, patent-drafting, or external-service behavior.
"""
from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


BODY_FONT = "Arial Unicode MS"
PDF_FONT = "YanzhouCasebookCJK"
INK = "243447"
ACCENT = "1F4E79"
MUTED = "5B6573"


def set_font(run, size: float, *, bold: bool = False, color: str = INK) -> None:
    run.font.name = BODY_FONT
    fonts = run._element.get_or_add_rPr().rFonts
    for key in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        fonts.set(qn(key), BODY_FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def plain(text: str) -> str:
    text = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "")


def report_lines(path: Path):
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = plain(raw.strip())
        if line:
            yield line


def configure_docx(doc: Document, header_label: str) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.2677)
    section.page_height = Inches(11.6929)
    section.top_margin = Inches(0.72)
    section.bottom_margin = Inches(0.72)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.line_spacing = 1.31
    normal.paragraph_format.space_after = Pt(6.5)
    for style_name, size, before, after in (("Heading 1", 16.5, 16, 8), ("Heading 2", 12.5, 12, 6), ("Heading 3", 11.5, 8, 4)):
        style = doc.styles[style_name]
        style.font.name = BODY_FONT
        style._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(ACCENT)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(header.add_run(header_label), 8.5, color=MUTED)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(footer.add_run("砚舟 A4 冻结模式 v1 | 公开研究候选件"), 8.5, color=MUTED)


def build_docx(case_dir: Path, title: str, subtitle: str, header_label: str) -> Path:
    doc = Document()
    configure_docx(doc, header_label)
    kicker = doc.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kicker.paragraph_format.space_before = Pt(28)
    kicker.paragraph_format.space_after = Pt(12)
    set_font(kicker.add_run("公开来源 · 证据边界 · 研究辅助"), 10.5, bold=True, color=ACCENT)
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_after = Pt(8)
    set_font(title_p.add_run(title), 21, bold=True)
    sub_p = doc.add_paragraph()
    sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub_p.paragraph_format.space_after = Pt(18)
    set_font(sub_p.add_run(subtitle), 11, color=MUTED)
    for line in report_lines(case_dir / "report.md"):
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            doc.add_paragraph(line[3:], style="Heading 1")
        elif line.startswith("### "):
            doc.add_paragraph(line[4:], style="Heading 2")
        elif line.startswith("> "):
            p = doc.add_paragraph(line[2:])
            p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.right_indent = Inches(0.22)
            for run in p.runs:
                set_font(run, 9.5, bold=True, color=ACCENT)
        else:
            p = doc.add_paragraph(line)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Inches(0.28)
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.title = title
    doc.core_properties.subject = "砚舟 A4 冻结模式 v1；公开来源研究候选件"
    output = case_dir / "report.yanzhou.docx"
    doc.save(output)
    return output


def build_pdf(case_dir: Path, title: str, subtitle: str, header_label: str, font_file: Path) -> Path:
    if not font_file.is_file():
        raise FileNotFoundError("authorized CJK font is missing")
    pdfmetrics.registerFont(TTFont(PDF_FONT, str(font_file)))
    pdfmetrics.registerFont(TTFont("Helvetica", str(font_file)))
    styles = getSampleStyleSheet()
    ink, accent, muted = colors.HexColor("#" + INK), colors.HexColor("#" + ACCENT), colors.HexColor("#" + MUTED)
    body = ParagraphStyle("CaseBody", parent=styles["BodyText"], fontName=PDF_FONT, fontSize=10,
                          leading=13.1, textColor=ink, alignment=TA_JUSTIFY, firstLineIndent=7.1 * mm,
                          spaceAfter=6.5, wordWrap="CJK")
    h1 = ParagraphStyle("CaseH1", parent=body, fontSize=16.5, leading=22, textColor=accent,
                        firstLineIndent=0, spaceBefore=14, spaceAfter=7, keepWithNext=True)
    h2 = ParagraphStyle("CaseH2", parent=body, fontSize=12.5, leading=17, textColor=accent,
                        firstLineIndent=0, spaceBefore=10, spaceAfter=5, keepWithNext=True)
    center = ParagraphStyle("CaseCenter", parent=body, alignment=TA_CENTER, firstLineIndent=0)
    output = case_dir / "report.yanzhou.pdf"
    document = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=0.75 * 72,
                                 rightMargin=0.75 * 72, topMargin=0.72 * 72, bottomMargin=0.72 * 72,
                                 title=title, author="", subject="公开来源研究候选件；砚舟 A4 冻结模式 v1")
    def frame(canvas, report_doc):
        canvas.saveState()
        canvas.setFont(PDF_FONT, 8.5)
        canvas.setFillColor(muted)
        canvas.drawRightString(A4[0] - 0.75 * 72, A4[1] - 0.38 * 72, header_label)
        canvas.drawRightString(A4[0] - 0.75 * 72, 0.34 * 72, f"第 {report_doc.page} 页")
        canvas.restoreState()
    story = [
        Spacer(1, 14 * mm),
        Paragraph("公开来源 · 证据边界 · 研究辅助", ParagraphStyle("Kicker", parent=center, fontName=PDF_FONT, fontSize=10.5, leading=14, textColor=accent, spaceAfter=9)),
        Paragraph(title, ParagraphStyle("Title", parent=center, fontName=PDF_FONT, fontSize=21, leading=28, textColor=ink, spaceAfter=6)),
        Paragraph(subtitle, ParagraphStyle("Subtitle", parent=center, fontName=PDF_FONT, fontSize=11, leading=15, textColor=muted, spaceAfter=14)),
    ]
    for line in report_lines(case_dir / "report.md"):
        if line.startswith("# "):
            continue
        if line.startswith("## "):
            story.append(Paragraph(line[3:], h1))
        elif line.startswith("### "):
            story.append(Paragraph(line[4:], h2))
        elif line.startswith("> "):
            story.append(Paragraph(line[2:], ParagraphStyle("Callout", parent=body, fontSize=9.5, leading=13, textColor=accent, firstLineIndent=0, leftIndent=6 * mm, rightIndent=6 * mm, spaceAfter=8)))
        else:
            story.append(Paragraph(line, body))
    document.build(story, onFirstPage=frame, onLaterPages=frame)
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--case-dir", required=True)
    parser.add_argument("--title", required=True)
    parser.add_argument("--subtitle", required=True)
    parser.add_argument("--header-label", required=True)
    parser.add_argument("--cjk-font", required=True)
    args = parser.parse_args()
    case_dir = Path(args.case_dir).resolve()
    if not (case_dir / "report.md").is_file():
        raise SystemExit("BLOCKED_RUNTIME_INPUT: report.md is missing")
    try:
        docx = build_docx(case_dir, args.title, args.subtitle, args.header_label)
        pdf = build_pdf(case_dir, args.title, args.subtitle, args.header_label, Path(args.cjk_font))
    except (OSError, ValueError, RuntimeError) as exc:
        raise SystemExit(f"BLOCKED_RUNTIME_DEPENDENCY: {type(exc).__name__}: {exc}")
    print(docx)
    print(pdf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
