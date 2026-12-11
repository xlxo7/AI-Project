"""Build a one-page cover sheet for the project submission."""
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
    r = p.add_run("كلية الحاسبات والذكاء الاصطناعي")
    font(r, size=11, bold=True, color=GREY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("[اسم الجامعة]")
    font(r, size=11, bold=True, color=GREY)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("AI310 / CS361 — الذكاء الاصطناعي")
    font(r, size=12, bold=True, color=NAVY)
    border_bottom(p)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(14)
    r = p.add_run("ورقة تغطية مشروع دورتي")
    font(r, size=18, bold=True, color=NAVY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    r = p.add_run("لاعب كوريدور ذكي باستخدام Minimax و Alpha-Beta وتقنيات التقييم")
    font(r, size=13, color=RGBColor(0x33, 0x33, 0x33))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run("Fall Semester 2026–2027")
    font(r, size=11, color=GREY)

    # Group info table
    table = doc.add_table(rows=0, cols=2)
    table.autofit = False
    rows = [
        ("رقم المجموعة", "[أدخل رقم المجموعة]"),
        ("اسم المشرف الأكاديمي", "[أدخل اسم المشرف]"),
        ("اسم مساعد التدريس", "[أدخل اسم مساعد التدريس]"),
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
    r = p.add_run("أعضاء الفريق")
    font(r, size=14, bold=True, color=NAVY)
    p.paragraph_format.space_after = Pt(8)

    table = doc.add_table(rows=1, cols=5)
    table.style = "Table Grid"
    headers = ["رقم الترتيب", "اسم العضو", "رقم الجامعة", "المستوى", "القسم / الشعبة"]
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.width = Cm([2.0, 4.6, 3.4, 2.4, 4.0][i])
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
        values = [str(idx), "", "", "", ""]
        for i, value in enumerate(values):
            cells[i].width = Cm([2.0, 4.6, 3.4, 2.4, 4.0][i])
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(value)
            font(r, size=10)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    r = p.add_run("التاريخ:  ")
    font(r, size=10.5, bold=True, color=NAVY)
    r = p.add_run("11 / 12 / 2026")
    font(r, size=10.5)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(22)
    r = p.add_run("ملاحظة: يجب طباعة هذه الورقة وإحضارها يوم المناقشة، مع إكمال بيانات أعضاء الفريق بدقة.")
    font(r, size=8.5, color=GREY)

    doc.core_properties.title = "Cover Sheet — Intelligent Quoridor Player"
    doc.core_properties.author = "[أسماء الفريق]"
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
