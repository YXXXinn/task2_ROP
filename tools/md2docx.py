#!/usr/bin/env python3
"""Convert the experiment report (Markdown) into a Word document.

Usage:
    .venv/bin/python tools/md2docx.py REPORT.md REPORT.docx

Supports the subset of Markdown used by REPORT.md: ATX headings, fenced code
blocks, pipe tables, blockquotes (including fenced code inside a quote),
ordered/unordered lists, images and inline bold/code spans.
"""
import argparse
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BODY_LATIN = "Times New Roman"
BODY_EAST = "宋体"
HEAD_EAST = "黑体"
MONO = "Consolas"
BODY_SIZE = 12.0
QUOTE_SIZE = 10.5
TABLE_SIZE = 10.5
CODE_SIZE = 9.5
IMAGE_WIDTH = Cm(14.5)

INLINE_RE = re.compile(r"(\*\*.+?\*\*|`[^`]+`)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
LIST_RE = re.compile(r"^(\d+\.|[-*])\s+(.*)$")
IMAGE_RE = re.compile(r"^!\[(.*?)\]\((.*?)\)$")


def set_font(run, size, bold=False, latin=BODY_LATIN, east=BODY_EAST, color=None):
    run.font.name = latin
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    fonts.set(qn("w:ascii"), latin)
    fonts.set(qn("w:hAnsi"), latin)
    fonts.set(qn("w:eastAsia"), east)
    if color is not None:
        run.font.color.rgb = color


def shade(element, fill):
    """Apply a solid background fill to a paragraph or table cell."""
    props = element._element.get_or_add_pPr() if hasattr(element, "_element") else element
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    props.append(shd)


def add_inline(paragraph, text, size, bold=False, latin=BODY_LATIN, east=BODY_EAST, color=None):
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            set_font(paragraph.add_run(part[2:-2]), size, bold=True, latin=latin, east=east, color=color)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            set_font(paragraph.add_run(part[1:-1]), size - 1.0, bold=bold, latin=MONO, east=east, color=color)
        else:
            set_font(paragraph.add_run(part), size, bold=bold, latin=latin, east=east, color=color)


def add_page_number_footer(section):
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for element in (begin, instr, separate, end):
        run._r.append(element)
    set_font(run, 10.5)


def configure_document(document):
    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)
    add_page_number_footer(section)

    normal = document.styles["Normal"]
    normal.font.name = BODY_LATIN
    normal.font.size = Pt(BODY_SIZE)
    rpr = normal.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    fonts.set(qn("w:eastAsia"), BODY_EAST)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)


def add_heading(document, level, text):
    if level == 1:
        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(12)
        add_inline(paragraph, text, 16, bold=True, east=HEAD_EAST)
        return paragraph
    # ## -> Heading 1, ### -> Heading 2: keeps the Word navigation pane usable.
    paragraph = document.add_heading(level=min(level - 1, 4))
    paragraph.paragraph_format.space_before = Pt(10)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.line_spacing = 1.5
    size = 14 if level == 2 else 12
    add_inline(paragraph, text, size, bold=True, east=HEAD_EAST, color=RGBColor(0, 0, 0))
    return paragraph


def add_body(document, text, indent=True):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Pt(24) if indent else Pt(0)
    paragraph.paragraph_format.space_after = Pt(4)
    add_inline(paragraph, text, BODY_SIZE)
    return paragraph


def add_list_item(document, marker, text, indent_cm=0.75):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(indent_cm)
    paragraph.paragraph_format.first_line_indent = Cm(-0.75)
    paragraph.paragraph_format.space_after = Pt(2)
    prefix = "•  " if marker in ("-", "*") else marker + " "
    set_font(paragraph.add_run(prefix), BODY_SIZE)
    add_inline(paragraph, text, BODY_SIZE)
    return paragraph


def add_code_block(document, lines, indent_cm=0.0):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(indent_cm)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(6)
    shade(paragraph, "F2F2F2")
    for index, line in enumerate(lines):
        if index:
            paragraph.add_run().add_break()
        set_font(paragraph.add_run(line), CODE_SIZE, latin=MONO)
    return paragraph


def add_quote_paragraph(document, text):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.left_indent = Cm(0.75)
    paragraph.paragraph_format.space_after = Pt(2)
    add_inline(paragraph, text, QUOTE_SIZE, color=RGBColor(0x40, 0x40, 0x40))
    return paragraph


def add_table(document, rows):
    table = document.add_table(rows=len(rows), cols=len(rows[0]))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row_index, row in enumerate(rows):
        for col_index, cell_text in enumerate(row):
            cell = table.cell(row_index, col_index)
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.space_after = Pt(0)
            add_inline(paragraph, cell_text.strip(), TABLE_SIZE, bold=(row_index == 0))
            if row_index == 0:
                shade(cell._tc.get_or_add_tcPr(), "D9D9D9")
    document.add_paragraph().paragraph_format.space_after = Pt(4)
    return table


def add_image(document, alt, path, base_dir):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)
    full = os.path.join(base_dir, path)
    if not os.path.exists(full):
        add_inline(paragraph, "[缺少图片: %s]" % path, QUOTE_SIZE, color=RGBColor(0xC0, 0x00, 0x00))
        return paragraph
    run = paragraph.add_run()
    run.add_picture(full, width=IMAGE_WIDTH)
    if alt:
        caption = document.add_paragraph()
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_inline(caption, alt, QUOTE_SIZE, color=RGBColor(0x40, 0x40, 0x40))
    return paragraph


def split_table_row(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def convert(md_path, docx_path):
    base_dir = os.path.dirname(os.path.abspath(md_path))
    with open(md_path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()

    document = Document()
    configure_document(document)

    index = 0
    total = len(lines)
    while index < total:
        line = lines[index]
        stripped = line.strip()

        if not stripped or set(stripped) <= {"-", "*"} and len(stripped) >= 3 and stripped[0] in "-*":
            index += 1
            continue

        heading = HEADING_RE.match(stripped)
        if heading:
            add_heading(document, len(heading.group(1)), heading.group(2))
            index += 1
            continue

        if stripped.startswith("```"):
            index += 1
            block = []
            while index < total and not lines[index].strip().startswith("```"):
                block.append(lines[index])
                index += 1
            index += 1
            add_code_block(document, block)
            continue

        if stripped.startswith("|"):
            rows = []
            while index < total and lines[index].strip().startswith("|"):
                rows.append(split_table_row(lines[index]))
                index += 1
            if len(rows) > 1 and set("".join(rows[1])) <= set("- :|"):
                rows.pop(1)
            add_table(document, rows)
            continue

        if stripped.startswith(">"):
            while index < total and lines[index].strip().startswith(">"):
                inner = lines[index].strip()[1:].strip()
                index += 1
                if inner.startswith("```"):
                    block = []
                    while index < total and lines[index].strip().startswith(">"):
                        candidate = lines[index].strip()[1:].strip()
                        index += 1
                        if candidate.startswith("```"):
                            break
                        block.append(candidate)
                    add_code_block(document, block, indent_cm=0.75)
                    continue
                if inner:
                    add_quote_paragraph(document, inner)
            continue

        image = IMAGE_RE.match(stripped)
        if image:
            add_image(document, image.group(1), image.group(2), base_dir)
            index += 1
            continue

        item = LIST_RE.match(stripped)
        if item:
            add_list_item(document, item.group(1), item.group(2))
            index += 1
            continue

        add_body(document, stripped)
        index += 1

    document.core_properties.title = "实验 2A ROP 利用实验报告"
    document.save(docx_path)
    return document


def main():
    parser = argparse.ArgumentParser(description="Markdown report to Word document")
    parser.add_argument("source", nargs="?", default="REPORT.md")
    parser.add_argument("output", nargs="?", default="REPORT.docx")
    args = parser.parse_args()
    document = convert(args.source, args.output)
    print("wrote %s: %d paragraphs, %d tables" % (args.output, len(document.paragraphs), len(document.tables)))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # pragma: no cover
        sys.exit("md2docx failed: %s" % error)
