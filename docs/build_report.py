"""Build a formatted DOCX report from report.md."""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

BASE = Path(__file__).resolve().parent
REPORT = BASE / "report.md"
OUT = BASE / "Quoridor_Project_Report.docx"

NAVY = RGBColor(0x1F, 0x3A, 0x5F)
DARK = RGBColor(0x1B, 0x1B, 0x1B)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
ACCENT = RGBColor(0x2E, 0x5E, 0x8A)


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


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for name, value in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        el = OxmlElement(f"w:{name}")
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        tcMar.append(el)
    tcPr.append(tcMar)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run_font(run, size=8.5, color=GREY)


def add_bottom_border(paragraph, color="1F3A5F", size=6):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_horizontal_rule(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    add_bottom_border(p, color="C9D3DF", size=4)


def normalize_formula(text: str) -> str:
    # Keep code spans untouched so filenames such as run_experiments.py survive.
    parts = re.split(r"(`[^`]+`)", text)
    for idx, part in enumerate(parts):
        if part.startswith("`") and part.endswith("`"):
            continue
        part = part.replace(r"\(", "").replace(r"\)", "")
        part = part.replace(r"\[", "").replace(r"\]", "")
        part = re.sub(r"\\text\{([^{}]*)\}", r"\1", part)
        part = part.replace(r"\quad", "  ")
        part = part.replace(r"\,", " ")
        part = part.replace(r"\ ", " ")
        part = re.sub(r"([A-Za-z])_([A-Za-z0-9]+)", r"\1(\2)", part)
        parts[idx] = part
    return "".join(parts)


def add_inline(paragraph, raw_text, size=None, color=DARK):
    text = normalize_formula(raw_text)
    def link_replacement(match):
        label, url = match.group(1), match.group(2)
        return label if label == url else f"{label} — {url}"
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", link_replacement, text)
    pattern = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+`)")
    for part in pattern.split(text):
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
            set_run_font(run, name="Courier New", size=(size - 0.5 if size else 9), color=color)
        else:
            run = paragraph.add_run(part)
            set_run_font(run, size=size, color=color)


def add_paragraph(doc, text, style=None, size=10.5, color=DARK, align=WD_ALIGN_PARAGRAPH.LEFT,
                  space_after=6, bold=False, italic=False):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.alignment = align
    add_inline(p, text, size=size, color=color)
    if bold:
        for run in p.runs:
            run.bold = True
    if italic:
        for run in p.runs:
            run.italic = True
    return p


def add_heading(doc, text, level):
    text = re.sub(r"\*(.*?)\*", r"\1", text, flags=re.S)
    p = doc.add_heading(text, level=level)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    if level == 1:
        p.paragraph_format.page_break_before = True
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(12)
        for run in p.runs:
            set_run_font(run, size=17, bold=True, color=NAVY)
    elif level == 2:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        for run in p.runs:
            set_run_font(run, size=12.5, bold=True, color=ACCENT)
    else:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        for run in p.runs:
            set_run_font(run, size=10.8, bold=True, color=NAVY)
    return p


def add_table(doc, rows):
    if not rows:
        return
    ncols = max(len(row) for row in rows)
    table = doc.add_table(rows=0, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    if ncols == 3:
        widths = [Cm(2.5), Cm(7.25), Cm(7.25)]
    elif ncols == 6:
        widths = [Cm(2.2), Cm(2.8), Cm(2.8), Cm(2.8), Cm(2.8), Cm(3.6)]
    elif ncols == 5:
        widths = [Cm(3.2), Cm(3.2), Cm(2.8), Cm(3.2), Cm(4.6)]
    else:
        widths = [Cm(17 / ncols)] * ncols
    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        for c_idx in range(ncols):
            cell = cells[c_idx]
            cell.width = widths[c_idx]
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.space_before = Pt(1)
            text = row[c_idx] if c_idx < len(row) else ""
            if r_idx == 0:
                shade(cell, "1F3A5F")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                add_inline(p, text, size=8.5, color=RGBColor(0xFF, 0xFF, 0xFF))
                for run in p.runs:
                    run.bold = True
            else:
                if r_idx % 2 == 0:
                    shade(cell, "F3F6FA")
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                add_inline(p, text, size=8.3, color=DARK)
    # repeat header row
    tr = table.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def add_figure(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Inches(6.25))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.space_after = Pt(12)
    add_inline(cap, caption, size=8.3, color=GREY)
    for run in cap.runs:
        run.italic = True


def build():
    lines = REPORT.read_text(encoding="utf-8").splitlines()
    doc = Document()

    # Page setup
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    # Normal style
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    rPr = normal.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), "Arial")
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "en-US")
    lang.set(qn("w:eastAsia"), "en-US")
    lang.set(qn("w:bidi"), "ar-SA")
    normal.element.get_or_add_rPr().append(lang)

    # Header / footer
    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = hp.add_run("AI310 / CS361 — Intelligent Quoridor Player")
    set_run_font(r, size=8, color=GREY)
    add_bottom_border(hp, color="C9D3DF", size=4)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run("Page ")
    set_run_font(r, size=8.5, color=GREY)
    add_page_field(fp)

    # ---------------- cover page
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Artificial Intelligence Project")
    set_run_font(r, size=13, bold=True, color=ACCENT)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("Intelligent Quoridor Player")
    set_run_font(r, size=30, bold=True, color=NAVY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("Minimax  •  Alpha-Beta Pruning  •  Evaluation Based on Shortest-Path Search")
    set_run_font(r, size=11.5, color=GREY)
    add_horizontal_rule(doc)

    info = [
        ("Course", "AI310 / CS361 — Artificial Intelligence"),
        ("Section", "[Enter section number]"),
        ("Academic level", "[Enter level]"),
        ("Department", "[Enter department]"),
        ("Date", "December 12, 2026"),
    ]
    for label, value in info:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(f"{label}:  ")
        set_run_font(r, size=10.5, bold=True, color=NAVY)
        r = p.add_run(value)
        set_run_font(r, size=10.5, color=DARK)

    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Note: this report contains placeholders for the team members' names and roles; "
                  "complete them before uploading the document, and print the cover sheet "
                  "required for the discussion session.")
    set_run_font(r, size=8.5, color=GREY, italic=True)

    doc.add_page_break()

    # ---------------- table of contents
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run("Table of Contents")
    set_run_font(r, size=18, bold=True, color=NAVY)
    add_horizontal_rule(doc)
    toc = [
        ("1.", "Introduction and Project Overview"),
        ("2.", "Literature Review"),
        ("3.", "Proposed Solution and System Design"),
        ("4.", "Implemented Algorithms"),
        ("5.", "Experiments and Results"),
        ("6.", "Analysis and Discussion"),
        ("7.", "Conclusion and Future Work"),
        ("8.", "References"),
        ("9.", "Appendices"),
    ]
    for num, title in toc:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.left_indent = Cm(0.5)
        r = p.add_run(f"{num}\t{title}")
        set_run_font(r, size=11, color=DARK)
    doc.add_page_break()

    # ---------------- body
    i = 0
    in_code = False
    code_lines = []
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            if not in_code:
                in_code = True
                code_lines = []
            else:
                in_code = False
                p = doc.add_paragraph()
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.space_after = Pt(8)
                p.paragraph_format.left_indent = Cm(0.4)
                for code_line in code_lines:
                    r = p.add_run(code_line + "\n")
                    set_run_font(r, name="Courier New", size=7.8, color=DARK)
                # light shading
                pPr = p._p.get_or_add_pPr()
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "F4F6F8")
                pPr.append(shd)
            i += 1
            continue

        if in_code:
            code_lines.append(line)
            i += 1
            continue

        if not stripped:
            i += 1
            continue

        if stripped.startswith("<!--"):
            if "pagebreak" in stripped:
                doc.add_page_break()
            i += 1
            continue

        if stripped == "---":
            add_horizontal_rule(doc)
            i += 1
            continue

        if stripped.startswith("# "):
            add_heading(doc, stripped[2:].strip(), 1)
            i += 1
            continue
        if stripped.startswith("## "):
            add_heading(doc, stripped[3:].strip(), 1)
            i += 1
            continue
        if stripped.startswith("### "):
            add_heading(doc, stripped[4:].strip(), 2)
            i += 1
            continue

        # images
        m = re.match(r"!\[(.*?)\]\((.*?)\)", stripped)
        if m:
            caption = m.group(1).strip()
            image_path = BASE / m.group(2).strip()
            if image_path.exists():
                add_figure(doc, image_path, caption)
            i += 1
            continue

        # tables
        if stripped.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in table_lines:
                if re.match(r"^\|[\s:\-|]+\|$", tl):
                    continue
                cells = [c.strip() for c in tl.strip("|").split("|")]
                rows.append(cells)
            if rows:
                add_table(doc, rows)
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        # lists
        m = re.match(r"^[-*]\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run("•  ")
            set_run_font(r, size=10.5, color=NAVY, bold=True)
            add_inline(p, m.group(1), size=10.5)
            i += 1
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.paragraph_format.space_after = Pt(3)
            r = p.add_run(f"{m.group(1)}.  ")
            set_run_font(r, size=10.5, color=NAVY, bold=True)
            add_inline(p, m.group(2), size=10.5)
            i += 1
            continue

        # ordinary paragraph; merge consecutive non-empty lines
        para_lines = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(
                r"^(#|\||!\[|- |\* |\d+\.\s|```|---)", lines[i].strip()):
            para_lines.append(lines[i].strip())
            i += 1
        text = " ".join(para_lines)
        add_paragraph(doc, text)

    doc.core_properties.title = "Intelligent Quoridor Player — Project Report"
    doc.core_properties.subject = "AI310 / CS361 — Project Report"
    doc.core_properties.author = "[Team members]"
    doc.core_properties.comments = "AI310 / CS361 project report"

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
