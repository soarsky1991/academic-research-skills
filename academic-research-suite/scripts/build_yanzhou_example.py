#!/usr/bin/env python3
"""Build the public RAG/DPR/FiD example in Yanzhou A4 frozen profile v1."""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


INK = "243447"
ACCENT = "1F4E79"
MUTED = "5B6573"
LIGHT = "EAF0F5"
# Arial Unicode MS is the frozen portable fallback for the bundled LibreOffice
# renderer. It is chosen because the macOS Songti/Heiti collection is not
# reliably exposed to that headless process.
BODY_FONT = "Arial Unicode MS"
HEADING_FONT = "Arial Unicode MS"


def set_font(run, name: str, size: float, *, bold: bool = False, color: str = INK):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)


def shade(cell, fill: str):
    properties = cell._tc.get_or_add_tcPr()
    element = OxmlElement("w:shd")
    element.set(qn("w:fill"), fill)
    properties.append(element)


def set_cell_width(cell, width_twips: int):
    properties = cell._tc.get_or_add_tcPr()
    width = properties.find(qn("w:tcW"))
    if width is None:
        width = OxmlElement("w:tcW")
    width.set(qn("w:w"), str(width_twips))
    width.set(qn("w:type"), "dxa")
    if width.getparent() is None:
        properties.append(width)


def add_page_field(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("第 1 页")
    set_font(run, BODY_FONT, 8.5, color=MUTED)


def configure_styles(doc: Document):
    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.45
    for name, size, before, after in (
        ("Heading 1", 16, 16, 8),
        ("Heading 2", 13, 12, 6),
        ("Heading 3", 11, 9, 4),
    ):
        style = doc.styles[name]
        style.font.name = HEADING_FONT
        style._element.rPr.rFonts.set(qn("w:eastAsia"), HEADING_FONT)
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(ACCENT)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def add_fixed_table(doc: Document, rows: list[list[str]], widths: list[int]):
    table = doc.add_table(rows=0, cols=len(widths))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    table_properties = table._tbl.tblPr
    table_width = OxmlElement("w:tblW")
    table_width.set(qn("w:w"), str(sum(widths)))
    table_width.set(qn("w:type"), "dxa")
    table_properties.append(table_width)
    table_indent = OxmlElement("w:tblInd")
    table_indent.set(qn("w:w"), "120")
    table_indent.set(qn("w:type"), "dxa")
    table_properties.append(table_indent)
    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for value in widths:
        column = OxmlElement("w:gridCol")
        column.set(qn("w:w"), str(value))
        grid.append(column)
    for row_index, values in enumerate(rows):
        cells = table.add_row().cells
        for index, (cell, value) in enumerate(zip(cells, values)):
            set_cell_width(cell, widths[index])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_before = Pt(2)
            paragraph.paragraph_format.space_after = Pt(2)
            run = paragraph.add_run(value)
            set_font(run, HEADING_FONT if row_index == 0 else BODY_FONT, 8.5, bold=row_index == 0)
            if row_index == 0:
                shade(cell, LIGHT)
    return table


def clean_markdown(text: str) -> str:
    text = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", text)
    return text.replace("**", "").replace("`", "")


def build(example: Path, output: Path):
    report = (example / "report.md").read_text(encoding="utf-8")
    doc = Document()
    section = doc.sections[0]
    section.start_type = WD_SECTION_START.NEW_PAGE
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(0.9)
    section.footer_distance = Cm(0.9)
    configure_styles(doc)

    header = section.header.paragraphs[0]
    header.text = "砚舟 A4 冻结模式 v1  |  公开学术样例"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in header.runs:
        set_font(run, HEADING_FONT, 8.5, color=MUTED)
    add_page_field(section.footer.paragraphs[0])

    kicker = doc.add_paragraph()
    kicker.paragraph_format.space_before = Pt(42)
    kicker.paragraph_format.space_after = Pt(16)
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(kicker.add_run("产业技术研究简报"), HEADING_FONT, 11, bold=True, color=ACCENT)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    set_font(title.add_run("检索增强生成技术脉络"), HEADING_FONT, 24, bold=True, color=INK)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(26)
    set_font(subtitle.add_run("RAG、DPR 与 FiD 的公开摘要级证据比较"), BODY_FONT, 13, color=MUTED)
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_after = Pt(32)
    set_font(note.add_run("证据边界：仅使用公开元数据与摘要；不推断全文机制或未报告结果"), BODY_FONT, 9.5, color=MUTED)

    matrix_path = example / "literature_matrix.csv"
    if matrix_path.is_file():
        with matrix_path.open(encoding="utf-8", newline="") as handle:
            matrix = list(csv.DictReader(handle))
        rows = [["来源", "公开定位", "证据深度", "关联主张"]]
        for row in matrix[:6]:
            rows.append([
                row.get("source_id", ""),
                row.get("locator", row.get("source_locator", "abstract")),
                row.get("evidence_depth", "abstract"),
                row.get("claim_ids", ""),
            ])
        add_fixed_table(doc, rows, [1650, 2700, 1500, 2700])
        source_note = doc.add_paragraph()
        source_note.paragraph_format.space_before = Pt(4)
        source_note.paragraph_format.space_after = Pt(12)
        set_font(source_note.add_run("表 1  证据矩阵摘要。主张 ID 可回链至 evidence_ledger.jsonl。"), BODY_FONT, 8.5, color=MUTED)

    for line in report.splitlines():
        line = clean_markdown(line.strip())
        if not line or line.startswith("# "):
            continue
        if line.startswith("### "):
            doc.add_paragraph(line[4:], style="Heading 3")
        elif line.startswith("## "):
            doc.add_paragraph(line[3:], style="Heading 2")
        elif line.startswith("> "):
            paragraph = doc.add_paragraph(line[2:])
            paragraph.paragraph_format.left_indent = Cm(0.6)
            paragraph.paragraph_format.right_indent = Cm(0.6)
            paragraph.paragraph_format.space_before = Pt(4)
            paragraph.paragraph_format.space_after = Pt(8)
            for run in paragraph.runs:
                set_font(run, BODY_FONT, 9.5, bold=True, color=ACCENT)
        elif line.startswith("- "):
            paragraph = doc.add_paragraph(style="List Bullet")
            paragraph.paragraph_format.space_after = Pt(3)
            paragraph.add_run(line[2:])
        else:
            paragraph = doc.add_paragraph(line)
            paragraph.paragraph_format.first_line_indent = Cm(0.74)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.title = "检索增强生成技术脉络"
    doc.core_properties.subject = "公开学术样例；砚舟 A4 冻结模式 v1"
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def main() -> int:
    suite = Path(__file__).resolve().parents[1]
    example = suite / "examples" / "rag-dpr-fid"
    output = example / "report.yanzhou.docx"
    if not (example / "report.md").is_file():
        print("BLOCKED_RUNTIME_INPUT: examples/rag-dpr-fid/report.md is missing", file=sys.stderr)
        return 2
    build(example, output)
    print(output.relative_to(suite))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
