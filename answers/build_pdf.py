#!/usr/bin/env python3
"""Renders the assessment answers to a PDF.

    python3 answers/build_pdf.py       # English  -> Assessment-Answers.pdf
    python3 answers/build_pdf.py es    # Spanish  -> Respuestas-Prueba-Tecnica.pdf
"""
import importlib
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer, Table,
                                TableStyle)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LANGS = {
    "en": {
        "module": "content",
        "out": "Assessment-Answers.pdf",
        "title": "Technical Assessment — Backend Engineer (Node.js / NestJS)",
        "subtitle": "Answers to Parts A, B and C. Code for Parts B and C: "
                    "<font face='Courier'>./inventory-sync</font> (NestJS + MongoDB + Redis/BullMQ).",
    },
    "es": {
        "module": "content_es",
        "out": "Respuestas-Prueba-Tecnica.pdf",
        "title": "Prueba Técnica — Backend Engineer (Node.js / NestJS)",
        "subtitle": "Respuestas a las Partes A, B y C. Código de las Partes B y C: "
                    "<font face='Courier'>./inventory-sync</font> (NestJS + MongoDB + Redis/BullMQ).",
    },
}

INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#6b6b6b")
ACCENT = colors.HexColor("#0f4c81")
RULE = colors.HexColor("#d8d8d8")
CODE_BG = colors.HexColor("#f5f5f3")
QUESTION_BG = colors.HexColor("#eef2f7")

base = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold",
                            fontSize=17, leading=21, textColor=INK, alignment=0,
                            spaceAfter=3),
    "subtitle": ParagraphStyle("subtitle", parent=base["Normal"], fontName="Helvetica",
                               fontSize=9.5, leading=13, textColor=MUTED, spaceAfter=14),
    "h1": ParagraphStyle("h1", parent=base["Normal"], fontName="Helvetica-Bold",
                         fontSize=13.5, leading=17, textColor=ACCENT,
                         spaceBefore=16, spaceAfter=8),
    "h2": ParagraphStyle("h2", parent=base["Normal"], fontName="Helvetica-Bold",
                         fontSize=11, leading=14, textColor=INK,
                         spaceBefore=13, spaceAfter=5),
    "p": ParagraphStyle("p", parent=base["Normal"], fontName="Helvetica", fontSize=9.5,
                        leading=13.6, textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6),
    "b": ParagraphStyle("b", parent=base["Normal"], fontName="Helvetica", fontSize=9.5,
                        leading=13.6, textColor=INK, alignment=TA_JUSTIFY,
                        leftIndent=11, bulletIndent=2, spaceAfter=4.5),
    "note": ParagraphStyle("note", parent=base["Normal"], fontName="Helvetica-Oblique",
                           fontSize=8.8, leading=12.4, textColor=MUTED,
                           alignment=TA_JUSTIFY, leftIndent=8, borderPadding=0,
                           spaceBefore=3, spaceAfter=7),
    "code": ParagraphStyle("code", parent=base["Code"], fontName="Courier", fontSize=7.4,
                           leading=9.6, textColor=INK, backColor=CODE_BG,
                           borderPadding=(6, 6, 6, 6), leftIndent=2, spaceBefore=4,
                           spaceAfter=8),
    "q": ParagraphStyle("q", parent=base["Normal"], fontName="Helvetica", fontSize=9,
                        leading=12.6, textColor=INK, alignment=TA_JUSTIFY,
                        backColor=QUESTION_BG, borderPadding=(7, 8, 7, 8),
                        spaceBefore=2, spaceAfter=9),
    "th": ParagraphStyle("th", parent=base["Normal"], fontName="Helvetica-Bold",
                         fontSize=8.6, leading=11.5, textColor=INK),
    "td": ParagraphStyle("td", parent=base["Normal"], fontName="Helvetica", fontSize=8.6,
                         leading=11.5, textColor=INK),
}


def decorate(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 12 * mm, doc.title)
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, str(doc.page))
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.4)
    canvas.line(20 * mm, 15.5 * mm, A4[0] - 20 * mm, 15.5 * mm)
    canvas.restoreState()


def build(out_path, lang):
    spec = LANGS[lang]
    content = importlib.import_module(spec["module"])
    CANDIDATE, CONTENT, TITLE = content.CANDIDATE, content.CONTENT, spec["title"]

    doc = BaseDocTemplate(out_path, pagesize=A4, title=TITLE, author=CANDIDATE or "",
                          leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=18 * mm, bottomMargin=20 * mm)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body")
    doc.addPageTemplates([PageTemplate(id="main", frames=[frame], onPage=decorate)])

    story = [Paragraph(TITLE, S["title"])]
    sub = spec["subtitle"]
    if CANDIDATE:
        sub = f"<b>{CANDIDATE}</b> &nbsp;&middot;&nbsp; " + sub
    story.append(Paragraph(sub, S["subtitle"]))

    for kind, payload in CONTENT:
        if kind == "pagebreak":
            story.append(PageBreak())
        elif kind == "b":
            story.append(Paragraph(payload, S["b"], bulletText="•"))
        elif kind == "code":
            story.append(Preformatted(payload, S["code"]))
        elif kind == "table":
            rows = [[Paragraph(c, S["th"] if i == 0 else S["td"]) for c in row]
                    for i, row in enumerate(payload)]
            t = Table(rows, colWidths=[24 * mm, 68 * mm, 78 * mm], hAlign="LEFT")
            t.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TEXTCOLOR", (0, 1), (0, -1), ACCENT),
                ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, RULE),
                ("LINEBELOW", (0, 1), (-1, -2), 0.3, RULE),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]))
            story.extend([Spacer(1, 3), t, Spacer(1, 8)])
        elif kind in ("h1", "h2"):
            story.append(KeepTogether([Paragraph(payload, S[kind]), Spacer(1, 1)]))
        else:
            story.append(Paragraph(payload, S[kind]))

    doc.build(story)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "en"
    if lang not in LANGS:
        sys.exit(f"unknown language {lang!r}; choose one of {', '.join(LANGS)}")

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build(os.path.join(root, LANGS[lang]["out"]), lang)
