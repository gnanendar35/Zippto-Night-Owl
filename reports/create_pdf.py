from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, PageBreak, HRFlowable
)

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "project_report.md"
OUTPUT = ROOT / "project_report.pdf"

font_path = Path("C:/Windows/Fonts/arial.ttf")
bold_path = Path("C:/Windows/Fonts/arialbd.ttf")

if font_path.exists() and bold_path.exists():
    pdfmetrics.registerFont(TTFont("Arial", str(font_path)))
    pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold_path)))
    FONT, BOLD = "Arial", "Arial-Bold"
else:
    FONT, BOLD = "Helvetica", "Helvetica-Bold"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="ReportTitle", parent=styles["Title"],
    fontName=BOLD, fontSize=23, leading=29,
    textColor=colors.HexColor("#263B63"),
    alignment=TA_CENTER, spaceAfter=16
))
styles.add(ParagraphStyle(
    name="H1Custom", parent=styles["Heading1"],
    fontName=BOLD, fontSize=17, leading=22,
    textColor=colors.HexColor("#263B63"),
    spaceBefore=15, spaceAfter=9
))
styles.add(ParagraphStyle(
    name="H2Custom", parent=styles["Heading2"],
    fontName=BOLD, fontSize=13, leading=17,
    textColor=colors.HexColor("#287A9B"),
    spaceBefore=11, spaceAfter=6
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"],
    fontName=FONT, fontSize=9.5, leading=14,
    spaceAfter=7
))
styles.add(ParagraphStyle(
    name="SmallCustom", parent=styles["BodyText"],
    fontName=FONT, fontSize=8, leading=11
))

def inline(text):
    text = escape(text.strip())
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    text = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", text)
    return text

def page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont(FONT, 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(20 * mm, 12 * mm, "Zippto Night Owl | Project Report")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()

lines = SOURCE.read_text(encoding="utf-8").splitlines()
story = []
i = 0
first_title = True

while i < len(lines):
    line = lines[i].strip()

    if not line:
        i += 1
        continue

    if line.startswith("# "):
        if "CFO MEMO" in line.upper():
            story.append(PageBreak())
            story.append(Paragraph(inline(line[2:]), styles["ReportTitle"]))
        elif first_title:
            story.append(Spacer(1, 35 * mm))
            story.append(Paragraph(inline(line[2:]), styles["ReportTitle"]))
            first_title = False
        else:
            story.append(Paragraph(inline(line[2:]), styles["H1Custom"]))
        i += 1
        continue

    if line.startswith("## "):
        story.append(Paragraph(inline(line[3:]), styles["H1Custom"]))
        i += 1
        continue

    if line.startswith("### "):
        story.append(Paragraph(inline(line[4:]), styles["H2Custom"]))
        i += 1
        continue

    if line.startswith("---"):
        story.append(HRFlowable(width="100%", color=colors.lightgrey))
        story.append(Spacer(1, 8))
        i += 1
        continue

    if line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                rows.append([Paragraph(inline(c), styles["SmallCustom"]) for c in cells])
            i += 1
        if rows:
            table = Table(rows, repeatRows=1, hAlign="LEFT")
            table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B63")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), FONT),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F1F5F9")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.extend([table, Spacer(1, 9)])
        continue

    if line.startswith("- ") or re.match(r"^\d+\.\s", line):
        bullet = "• " if line.startswith("- ") else ""
        content = line[2:] if line.startswith("- ") else re.sub(r"^\d+\.\s", "", line)
        story.append(Paragraph(bullet + inline(content), styles["BodyCustom"]))
        i += 1
        continue

    story.append(Paragraph(inline(line), styles["BodyCustom"]))
    i += 1

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4,
    rightMargin=20 * mm, leftMargin=20 * mm,
    topMargin=18 * mm, bottomMargin=20 * mm,
    title="Zippto Night Owl Project Report",
    author="Gnanendar Reddy"
)
doc.build(story, onFirstPage=page_number, onLaterPages=page_number)

print("PDF CREATED:", OUTPUT)
print("PDF SIZE:", OUTPUT.stat().st_size, "bytes")
