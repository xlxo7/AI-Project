"""Build a one-page English cover sheet for the project submission."""
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parent
OUT = BASE / "Cover_Sheet.docx"
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
GREY = RGBColor(0x55, 0x55, 0x55)


def font(run, size=11, bold=False, color=None, name="Arial"):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)


def border_bottom(paragraph, color="1F3A5F", size=8):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def build():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Faculty of Computers and Artificial Intelligence")
    font(r, size=11, bold=True, color=GREY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[University name]")
    font(r, size=11, bold=True, color=GREY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("AI310 / CS361 — Artificial Intelligence")
    font(r, size=12, bold=True, color=NAVY)
    border_bottom(p)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(16)
    r = p.add_run("PROJECT COVER SHEET")
    font(r, size=18, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("Intelligent Quoridor Player using Minimax, Alpha-Beta Pruning and Heuristic Evaluation")
    font(r, size=12.5, color=RGBColor(0x33, 0x33, 0x33))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("Fall Semester 2026–2027")
    font(r, size=11, color=GREY)

    # Group information
    table = doc.add_table(rows=0, cols=2)
    table.autofit = False
    rows = [
        ("Group number", "[Enter group number]"),
        ("Academic supervisor", "[Enter supervisor name]"),
        ("Teaching assistant", "[Enter teaching assistant name]"),
    ]
    for label, value in rows:
        cells = table.add_row().cells
        cells[0].width = Cm(6.5)
        cells[1].width = Cm(9.5)
        p0 = cells[0].paragraphs[0]
        r = p0.add_run(label)
        font(r, size=11, bold=True, color=NAVY)
        p1 = cells[1].paragraphs[0]
        r = p1.add_run(value)
        font(r, size=11)

    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run("TEAM MEMBERS")
    font(r, size=14, bold=True, color=NAVY)
    p.paragraph_format.space_after = Pt(8)

    table = doc.add_table(rows=1, cols=6)
    table.style = "Table Grid"
    headers = ["No.", "Member name", "University ID", "Level", "Department / Major", "Contribution"]
    widths = [Cm(1.3), Cm(3.9), Cm(2.9), Cm(2.0), Cm(3.2), Cm(3.2)]
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.width = widths[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        font(r, size=9.5, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "1F3A5F")
        cell._tc.get_or_add_tcPr().append(shd)
    for idx in range(1, 7):
        cells = table.add_row().cells
        values = [str(idx), "", "", "", "", ""]
        for i, value in enumerate(values):
            cells[i].width = widths[i]
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(value)
            font(r, size=10)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    r = p.add_run("Date:  ")
    font(r, size=10.5, bold=True, color=NAVY)
    r = p.add_run("12 / 12 / 2026")
    font(r, size=10.5)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(22)
    r = p.add_run("Note: print this sheet and bring it to the discussion session. Complete every field "
                  "accurately — member names, IDs, level, department and individual roles.")
    font(r, size=8.5, color=GREY)

    doc.core_properties.title = "Cover Sheet — Intelligent Quoridor Player"
    doc.core_properties.author = "[Team members]"
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
