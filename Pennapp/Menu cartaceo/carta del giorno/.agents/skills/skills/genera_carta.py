#!/usr/bin/env python3
"""Genera una carta del giorno per l'osteria in formato PDF.
Mantiene lo stesso template e font del PDF originale.
"""

import datetime
import re
from pathlib import Path

# Tentativo di importazione della libreria di generazione PDF
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import inch
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.colors import black
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False
    print("Errore: reportlab non è installato. Installalo con: pip install reportlab")

# Constants
PDF_OUTPUT_DIR = Path.cwd()
DEFAULT_FONT = "Times-Roman"
TITLE_FONT = "Helvetica-Bold"
PAGE_SIZE = A4
MARGIN = 0.6 * inch

# Header/section patterns
PAGE_TITLE_MARKERS = {"L’OSTERIA", "L'OSTERIA"}
SECTION_HEADINGS = (
    "PROPOSTA DEL MACELLAIO",
    "PROPOSTA DEL PESCATORE",
    "PROPOSTA VEGANA DELLO CHEF",
    "L’ANTIPASTO GOLOSO",
    "L'ANTIPASTO GOLOSO",
    "I NOSTRI TORTELLI",
)


def split_pages(text: str):
    """Divide il testo in pagine usando 'L’OSTERIA' come separatore."""
    # Normalizza e splitta mantenendo il contenuto dopo ogni intestazione
    lines = text.replace("\r\n", "\n").split("\n")
    pages = []
    current = []
    seen_first = False

    for line in lines:
        stripped = line.strip()
        if stripped in PAGE_TITLE_MARKERS:
            if seen_first and current:
                pages.append("\n".join(current))
                current = []
            seen_first = True
            # Salta l'intestazione e l'eventuale riga "Oggi abbiamo..."
            continue
        if stripped.lower() == "oggi abbiamo…".lower() or stripped.lower() == "oggi abbiamo...".lower():
            continue
        if seen_first:
            current.append(line.rstrip())

    if current:
        pages.append("\n".join(current))

    # Se non sono state trovate intestazioni, tratta tutto come una pagina
    if not pages and text.strip():
        pages = [text.strip()]
    return pages


def is_section_heading(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    # Match headings with or without trailing colon
    normalized = stripped.rstrip(":")
    return any(normalized == h.rstrip(":") for h in SECTION_HEADINGS)


def generate_pdf(menu_file: Path = Path("menu_oggi.txt")):
    """Genera il PDF della carta del giorno."""
    if not HAS_REPORTLAB:
        return

    if not menu_file.exists():
        print(f"Errore: file menu non trovato: {menu_file}")
        return

    text = menu_file.read_text(encoding="utf-8")
    pages = split_pages(text)

    today = datetime.datetime.now().strftime("%d-%m-%Y")
    pdf_filename = PDF_OUTPUT_DIR / f"Carta del giorno {today}.pdf"

    doc = SimpleDocTemplate(
        str(pdf_filename),
        pagesize=PAGE_SIZE,
        rightMargin=MARGIN, leftMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=MARGIN,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="OsteriaTitle",
        parent=styles["Heading1"],
        fontName=TITLE_FONT,
        fontSize=20,
        leading=24,
        alignment=TA_CENTER,
        textColor=black,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="OsteriaSubtitle",
        parent=styles["Normal"],
        fontName=DEFAULT_FONT,
        fontSize=12,
        leading=14,
        alignment=TA_CENTER,
        textColor=black,
        spaceAfter=14,
    ))
    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontName=TITLE_FONT,
        fontSize=13,
        leading=16,
        alignment=TA_LEFT,
        textColor=black,
        spaceBefore=10,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="MenuLine",
        parent=styles["Normal"],
        fontName=DEFAULT_FONT,
        fontSize=11.5,
        leading=14,
        alignment=TA_LEFT,
        textColor=black,
        spaceAfter=2,
    ))

    story = []

    for i, page_text in enumerate(pages):
        story.append(Paragraph("L’OSTERIA", styles["OsteriaTitle"]))
        story.append(Paragraph("Oggi abbiamo…", styles["OsteriaSubtitle"]))

        lines = page_text.split("\n")
        for raw in lines:
            line = raw.rstrip()
            stripped = line.strip()
            if not stripped:
                story.append(Spacer(1, 0.08 * inch))
                continue

            if is_section_heading(stripped):
                story.append(Paragraph(stripped, styles["SectionHeading"]))
                continue

            # Escape special chars for reportlab Paragraph (basic)
            safe = (stripped
                    .replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;"))
            story.append(Paragraph(safe, styles["MenuLine"]))

        if i < len(pages) - 1:
            story.append(PageBreak())

    if not story:
        story.append(Paragraph("L’OSTERIA", styles["OsteriaTitle"]))
        story.append(Paragraph("(Nessun contenuto trovato in menu_oggi.txt)", styles["MenuLine"]))

    doc.build(story)
    print(f"PDF generato: {pdf_filename}")


if __name__ == "__main__":
    generate_pdf(Path("menu_oggi.txt"))
