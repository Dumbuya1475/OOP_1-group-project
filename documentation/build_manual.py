"""Build a print-friendly PDF from USER_MANUAL.md (requires requirements-docs.txt)."""
from pathlib import Path
import html
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
)


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "documentation" / "USER_MANUAL.md"
OUTPUT = ROOT / "output" / "pdf" / "ClassTrack_User_Manual.pdf"
TEAL = colors.HexColor("#147D75")
NAVY = colors.HexColor("#102A43")
MUTED = colors.HexColor("#52677A")


def inline_markup(value):
    value = html.escape(value, quote=False)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`(.+?)`", r'<font name="Courier">\1</font>', value)
    return value


def make_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "ManualTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=25, leading=30, textColor=NAVY, alignment=TA_LEFT,
        spaceAfter=8, keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ManualH1", parent=styles["Heading1"], fontName="Helvetica-Bold",
        fontSize=17, leading=21, textColor=NAVY, spaceBefore=15, spaceAfter=7,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ManualH2", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=11.5, leading=15, textColor=TEAL, spaceBefore=10, spaceAfter=4,
        keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        "ManualBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=9.5, leading=14, textColor=colors.HexColor("#243B53"),
        spaceAfter=6, alignment=TA_LEFT,
    ))
    styles.add(ParagraphStyle(
        "ManualSmall", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=8, leading=10, textColor=MUTED,
    ))
    return styles


def parse_manual(text, styles):
    flow = []
    paragraph_lines = []
    list_items = []
    list_kind = None

    def flush_paragraph():
        if paragraph_lines:
            flow.append(Paragraph(inline_markup(" ".join(paragraph_lines)), styles["ManualBody"]))
            paragraph_lines.clear()

    def flush_list():
        nonlocal list_kind
        if list_items:
            items = [ListItem(Paragraph(inline_markup(item), styles["ManualBody"]), leftIndent=10)
                     for item in list_items]
            flow.append(ListFlowable(
                items, bulletType="bullet" if list_kind == "bullet" else "1",
                start="1", leftIndent=21, bulletFontName="Helvetica", bulletFontSize=8,
                bulletColor=TEAL, spaceAfter=5,
            ))
            list_items.clear()
        list_kind = None

    in_code = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            flush_paragraph(); flush_list()
            continue
        if in_code:
            paragraph_lines.append(line)
            continue
        if not line:
            flush_paragraph(); flush_list()
            continue
        heading = re.match(r"^(#{1,2})\s+(.+)$", line)
        if heading:
            flush_paragraph(); flush_list()
            level = len(heading.group(1))
            style = styles["ManualTitle"] if level == 1 else styles["ManualH2"]
            flow.append(Paragraph(inline_markup(heading.group(2)), style))
            continue
        bullet = re.match(r"^[-*]\s+(.+)$", line)
        number = re.match(r"^\d+\.\s+(.+)$", line)
        if bullet or number:
            flush_paragraph()
            kind = "bullet" if bullet else "number"
            if list_kind and kind != list_kind:
                flush_list()
            list_kind = kind
            list_items.append((bullet or number).group(1))
            continue
        flush_list()
        paragraph_lines.append(line)
    flush_paragraph(); flush_list()
    return flow


def draw_page(canvas, document):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(TEAL)
    canvas.rect(0, height - 8 * mm, width, 8 * mm, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(NAVY)
    canvas.drawString(18 * mm, height - 15 * mm, "CLASSTRACK  |  USER MANUAL")
    canvas.setStrokeColor(colors.HexColor("#D9E2EC"))
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "PROG211 - School Attendance Management System")
    canvas.drawRightString(width - 18 * mm, 10 * mm, f"Page {document.page}")
    canvas.restoreState()


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    styles = make_styles()
    document = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4,
        rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=23 * mm, bottomMargin=21 * mm,
        title="ClassTrack User Manual", author="ClassTrack Group Project",
    )
    document.build(parse_manual(SOURCE.read_text(encoding="utf-8-sig"), styles),
                   onFirstPage=draw_page, onLaterPages=draw_page)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
