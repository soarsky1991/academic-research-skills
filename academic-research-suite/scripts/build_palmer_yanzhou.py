#!/usr/bin/env python3
"""Build the Palmer public-data figure report in Yanzhou A4 frozen profile v1."""

from __future__ import annotations

import json
import hashlib
import os
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer


DOCX_FONT = "Noto Sans CJK SC"
FONT_NAME = "YanzhouEmbeddedCJK"
INK = "243447"
ACCENT = "1F4E79"
MUTED = "5B6573"


def set_font(run, size: float, *, bold: bool = False, color: str = INK) -> None:
    run.font.name = DOCX_FONT
    fonts = run._element.get_or_add_rPr().rFonts
    for key in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        fonts.set(qn(key), DOCX_FONT)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def require_passed_figure(example: Path) -> Path:
    receipt = example / "publication_figures" / "figure_qa_receipt.json"
    if not receipt.is_file():
        raise RuntimeError("figure QA receipt is missing")
    record = json.loads(receipt.read_text(encoding="utf-8"))
    if record.get("status") != "PASS":
        raise RuntimeError("figure QA receipt is not PASS")
    figure = example / "publication_figures" / "multipanel_island.png"
    if not figure.is_file():
        raise RuntimeError("passed multipanel figure is missing")
    expected = {item["path"]: item["sha256"] for item in record.get("artifact_hashes", [])}.get(figure.name)
    if not expected or hashlib.sha256(figure.read_bytes()).hexdigest() != expected:
        raise RuntimeError("embedded figure is not bound to the PASS QA receipt")
    spec = example / "visualization_spec.json"
    if not spec.is_file() or hashlib.sha256(spec.read_bytes()).hexdigest() != record.get("visualization_spec_sha256"):
        raise RuntimeError("visualization specification is not bound to the PASS QA receipt")
    return figure


def build_docx(example: Path, output: Path, figure: Path) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.0)
    normal = doc.styles["Normal"]
    normal.font.name = DOCX_FONT
    for key in ("w:eastAsia", "w:ascii", "w:hAnsi"):
        normal._element.rPr.rFonts.set(qn(key), DOCX_FONT)
    normal.font.size = Pt(10.5)
    normal.paragraph_format.line_spacing = 1.45
    normal.paragraph_format.space_after = Pt(6)
    for name, size in (("Heading 1", 16), ("Heading 2", 13)):
        style = doc.styles[name]
        style.font.name = DOCX_FONT
        for key in ("w:eastAsia", "w:ascii", "w:hAnsi"):
            style._element.rPr.rFonts.set(qn(key), DOCX_FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(ACCENT)
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(header.add_run("砚舟 A4 冻结模式 v1  |  公开科研图形验证"), 8.5, color=MUTED)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_font(footer.add_run("第 1 页"), 8.5, color=MUTED)

    kicker = doc.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kicker.paragraph_format.space_before = Pt(20)
    set_font(kicker.add_run("公开数据 · 可复现图形 · 出版质量门禁"), 10.5, bold=True, color=ACCENT)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(title.add_run("Palmer Penguins 科研图形验证报告"), 22, bold=True)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    set_font(subtitle.add_run("完整 CC0 数据集的多面板描述性可视化"), 12, color=MUTED)

    doc.add_picture(str(figure), width=Cm(16.3))
    caption = doc.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(caption.add_run("图 1  不同岛屿的喙长与鳍长关系。颜色与点型均编码物种；阴影为回归置信带。"), 8.5, color=MUTED)

    sections = [
        ("1  数据来源与证据边界", "数据来自帕默群岛企鹅项目公开仓库的完整数据文件，许可为 CC0。图形仅由证据台账中的全量数据图形声明授权，范围限定为固定 344 行快照的描述性图形与聚合；不主张因果关系、物种总体规律或未记录的实验结论。"),
        ("2  图形与统计口径", "图形使用毫米作为坐标单位，按岛屿分面，并以颜色和点型进行非颜色冗余编码。回归线和置信带用于呈现样本内的描述性关联，不替代分层模型或因果分析。"),
        ("3  复现与交付状态", "输入数据、可视化规格、数据处理步骤、渲染环境以及 SVG、PDF、TIFF、PNG 产物均由 SHA-256 串联。只有独立 figure-publication-qa 回执通过后，本报告才允许嵌入该图。"),
    ]
    for heading, text in sections:
        doc.add_paragraph(heading, style="Heading 1")
        paragraph = doc.add_paragraph(text)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.first_line_indent = Cm(0.74)

    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.title = "Palmer Penguins 科研图形验证报告"
    doc.core_properties.subject = "砚舟 A4 冻结模式 v1；公开数据；出版级图形 QA"
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def build_pdf(example: Path, output: Path, figure: Path, font_file: Path) -> None:
    if not font_file.is_file():
        raise FileNotFoundError("authorized CJK TTF is unavailable")
    pdfmetrics.registerFont(TTFont(FONT_NAME, str(font_file)))
    pdfmetrics.registerFont(TTFont("Helvetica", str(font_file)))
    ink = colors.HexColor("#" + INK)
    accent = colors.HexColor("#" + ACCENT)
    muted = colors.HexColor("#" + MUTED)
    styles = getSampleStyleSheet()
    body = ParagraphStyle("Body", parent=styles["BodyText"], fontName=FONT_NAME,
                          fontSize=10.5, leading=16, textColor=ink,
                          alignment=TA_JUSTIFY, firstLineIndent=7.4 * mm,
                          spaceAfter=6, wordWrap="CJK")
    heading = ParagraphStyle("Heading", parent=body, fontSize=15, leading=21,
                             textColor=accent, firstLineIndent=0,
                             spaceBefore=10, spaceAfter=5, keepWithNext=True)
    center = ParagraphStyle("Center", parent=body, alignment=TA_CENTER, firstLineIndent=0)

    def frame(canvas, document):
        canvas.saveState()
        canvas.setFont(FONT_NAME, 8)
        canvas.setFillColor(muted)
        canvas.drawRightString(A4[0] - 20 * mm, A4[1] - 12 * mm, "砚舟 A4 冻结模式 v1  |  公开科研图形验证")
        canvas.drawRightString(A4[0] - 20 * mm, 11 * mm, f"第 {document.page} 页")
        canvas.restoreState()

    document = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=22 * mm,
                                 rightMargin=20 * mm, topMargin=22 * mm,
                                 bottomMargin=20 * mm,
                                 title="Palmer Penguins 科研图形验证报告",
                                 author="", subject="公开数据；砚舟 A4 冻结模式 v1")
    story = [
        Spacer(1, 10 * mm),
        Paragraph("公开数据 · 可复现图形 · 出版质量门禁", ParagraphStyle("Kicker", parent=center, fontName=FONT_NAME, fontSize=10.5, leading=15, textColor=accent, spaceAfter=8)),
        Paragraph("Palmer Penguins 科研图形验证报告", ParagraphStyle("Title", parent=center, fontName=FONT_NAME, fontSize=22, leading=29, textColor=ink, spaceAfter=6)),
        Paragraph("完整 CC0 数据集的多面板描述性可视化", ParagraphStyle("Subtitle", parent=center, fontName=FONT_NAME, fontSize=12, leading=17, textColor=muted, spaceAfter=12)),
        Image(str(figure), width=163 * mm, height=58.7 * mm),
        Paragraph("图 1  不同岛屿的喙长与鳍长关系。颜色与点型均编码物种；阴影为回归置信带。", ParagraphStyle("Caption", parent=center, fontName=FONT_NAME, fontSize=8.5, leading=12, textColor=muted, spaceAfter=6)),
    ]
    sections = [
        ("1  数据来源与证据边界", "数据来自帕默群岛企鹅项目公开仓库的完整数据文件，许可为 CC0。图形仅由证据台账中的全量数据图形声明授权，范围限定为固定 344 行快照的描述性图形与聚合；不主张因果关系、物种总体规律或未记录的实验结论。"),
        ("2  图形与统计口径", "图形使用毫米作为坐标单位，按岛屿分面，并以颜色和点型进行非颜色冗余编码。回归线和置信带用于呈现样本内的描述性关联，不替代分层模型或因果分析。"),
        ("3  复现与交付状态", "输入数据、可视化规格、数据处理步骤、渲染环境以及 SVG、PDF、TIFF、PNG 产物均由 SHA-256 串联。只有独立 figure-publication-qa 回执通过后，本报告才允许嵌入该图。"),
    ]
    for title, text in sections:
        story.extend([Paragraph(title, heading), Paragraph(text, body)])
    output.parent.mkdir(parents=True, exist_ok=True)
    document.build(story, onFirstPage=frame, onLaterPages=frame)


def main() -> int:
    suite = Path(__file__).resolve().parents[1]
    example = suite / "examples" / "palmer-penguins"
    try:
        figure = require_passed_figure(example)
        font_value = os.environ.get("ACADEMIC_CJK_FONT")
        if not font_value:
            raise RuntimeError("set ACADEMIC_CJK_FONT to an authorized CJK TTF")
        build_docx(example, example / "report.yanzhou.docx", figure)
        build_pdf(example, example / "report.yanzhou.pdf", figure, Path(font_value))
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"BLOCKED_RUNTIME_DEPENDENCY: {exc}", file=sys.stderr)
        return 2
    print("examples/palmer-penguins/report.yanzhou.docx")
    print("examples/palmer-penguins/report.yanzhou.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
