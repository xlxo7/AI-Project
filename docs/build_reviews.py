"""Build a formatted DOCX with the six literature reviews."""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
MD = BASE / "Literature_Review.md"
OUT = BASE / "Literature_Review.docx"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
DARK = RGBColor(0x1B, 0x1B, 0x1B)
GREY = RGBColor(0x5A, 0x5A, 0x5A)


def set_run_font(run, name="Arial", size=None, bold=None, italic=None, color=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:cs"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_horizontal_rule(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "C9D3DF")
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_inline(paragraph, text, size=10.5, color=DARK):
    for part in re.split(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2])
            set_run_font(run, size=size, bold=True, color=color)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            set_run_font(run, size=size, italic=True, color=color)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            set_run_font(run, name="Courier New", size=(size - 1 if size else 9), color=color)
        else:
            run = paragraph.add_run(part)
            set_run_font(run, size=size, color=color)


def add_paragraph(doc, text, size=10.5, color=DARK, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.alignment = align
    add_inline(p, text, size=size, color=color)
    return p


def add_heading(doc, text, level):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18 if level <= 2 else 12)
    p.paragraph_format.space_after = Pt(6 if level <= 2 else 4)
    r = p.add_run(text)
    if level == 1:
        set_run_font(r, size=17, bold=True, color=NAVY)
    elif level == 2:
        set_run_font(r, size=13, bold=True, color=RGBColor(0x2E, 0x5E, 0x8A))
    else:
        set_run_font(r, size=11, bold=True, color=NAVY)
    return p


def build():
    lines = MD.read_text(encoding="utf-8").splitlines()
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.different_first_page_header_footer = False

    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.space_after = Pt(6)

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = hp.add_run("AI310 / CS361 — Literature Review — Six Studies")
    set_run_font(r, size=8, color=GREY)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Page")
    set_run_font(r, size=8.5, color=GREY)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Literature Review")
    set_run_font(r, size=26, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run("Six studies reviewed for Project #5 — Intelligent Quoridor Player")
    set_run_font(r, size=13, color=GREY)
    add_horizontal_rule(doc)

    para_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# "):
            add_heading(doc, stripped[2:].strip(), 1)
            continue
        if stripped.startswith("## "):
            add_heading(doc, stripped[3:].strip(), 2)
            continue
        if stripped == "---":
            add_horizontal_rule(doc)
            continue
        if not stripped:
            if para_lines:
                add_paragraph(doc, " ".join(para_lines))
                para_lines = []
            continue
        m = re.match(r"^-\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run("•  ")
            set_run_font(r, size=10.5, color=NAVY, bold=True)
            add_inline(p, m.group(1), size=10.5)
            continue
        para_lines.append(stripped)
    if para_lines:
        add_paragraph(doc, " ".join(para_lines))

    doc.core_properties.title = "Literature Review — Six Studies"
    doc.core_properties.author = "AI310 / CS361"
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
