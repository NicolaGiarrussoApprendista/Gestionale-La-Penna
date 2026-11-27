"""Genera la Carta del giorno per SIET in PDF, nello stile della Carta dei dolci.

Uso:  python genera_carta_giorno_siet.py [output.pdf]

Lo sfondo (carta beige con bottiglia e calice ad acquerello), i colori bordeaux
e i font (Bodoni + Bernard condensing) sono gli stessi della "Carta dei dolci".
"""

from pathlib import Path
import sys

import pymupdf

BASE = Path(__file__).parent
SORGENTE = BASE / "Carta dei dolci 20-10-2026 .pdf"
OUTPUT = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "Carta del giorno SIET.pdf"

FONT_BODONI_BOLD = r"C:\Windows\Fonts\BOD_B.TTF"
FONT_BODONI_BOLD_ITALIC = r"C:\Windows\Fonts\BOD_BI.TTF"
FONT_BERNARD = r"C:\Windows\Fonts\BERNHC.TTF"

SCURO = tuple(c / 255 for c in (0x63, 0x24, 0x23))    # bordeaux scuro
ACCENTO = tuple(c / 255 for c in (0x94, 0x36, 0x34))  # bordeaux chiaro

PAGE_W, PAGE_H = 595.22, 842.0
CX = PAGE_W / 2

# Intestazione: spostata a destra perché a sinistra c'è il calice ad acquerello.
CX_TESTATA = 330.0

AZIENDA = "SIET"
SOTTOTITOLO = "Carta del giorno"
DATA = "Martedì 24 novembre 2026"

PRIMI = [
    "LASAGNE OPPURE PASTA AL RAGÙ",
    "PASTA PANNA E SALMONE",
    "PASTA POMODORO E BASILICO",
]

SECONDI = [
    "COTOLETTA DI POLLO CON PATATINE FRITTE",
    "VENTRESCA DI TONNO ARROSTO CON INSALATA",
    "POLPETTE AL SALMONE CON PURÈ E SALSA",
    "PARMIGIANA DI MELANZANE VEGANA",
]

BEVANDE = "Acqua e caffè"

CORPO = 21          # dimensione dei piatti
CATEGORIA = 27      # dimensione delle sezioni PRIMI / SECONDI
RIGA = 46           # distanza tra un piatto e il successivo


def add_fonts(page):
    page.insert_font(fontname="bodoni", fontfile=FONT_BODONI_BOLD)
    page.insert_font(fontname="bodoni_it", fontfile=FONT_BODONI_BOLD_ITALIC)
    page.insert_font(fontname="bernard", fontfile=FONT_BERNARD)


def centered(page, text, fontname, size, color, baseline, font, cx=CX):
    width = font.text_length(text, fontsize=size)
    page.insert_text((cx - width / 2, baseline), text, fontname=fontname,
                     fontsize=size, color=color)


def centered_tracked(page, text, fontname, size, color, baseline, font, cx=CX,
                     tracking=0.0):
    """Testo centrato con spaziatura tra le lettere (per il logo)."""
    widths = [font.text_length(ch, fontsize=size) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        page.insert_text((x, baseline), ch, fontname=fontname, fontsize=size,
                         color=color)
        x += w + tracking


def diamond(page, x, y, r=2.6, color=ACCENTO):
    page.draw_polyline([(x, y - r), (x + r, y), (x, y + r), (x - r, y), (x, y - r)],
                       color=color, fill=color, width=0.4)


def ornamento(page, y, ampiezza=52, colore=ACCENTO):
    """Piccola linea + rombo + linea, come separatore elegante."""
    page.draw_line((CX - ampiezza - 22, y), (CX - 22, y), color=colore, width=0.7)
    page.draw_line((CX + 22, y), (CX + ampiezza + 22, y), color=colore, width=0.7)
    diamond(page, CX, y)


def main():
    src = pymupdf.open(SORGENTE)
    doc = pymupdf.open()

    bodoni = pymupdf.Font(fontfile=FONT_BODONI_BOLD)
    bodoni_it = pymupdf.Font(fontfile=FONT_BODONI_BOLD_ITALIC)
    bernard = pymupdf.Font(fontfile=FONT_BERNARD)

    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    add_fonts(page)

    # Sfondo originale: carta beige con bottiglia e calice ad acquerello.
    xref = src[0].get_images(full=True)[0][0]
    img = src.extract_image(xref)
    page.insert_image(pymupdf.Rect(0, -0.72, 595.62, 842.64), stream=img["image"])

    # ---- Intestazione ----
    centered_tracked(page, AZIENDA, "bodoni", 44, SCURO, 100.0, bodoni,
                     cx=CX_TESTATA, tracking=5.0)
    centered(page, SOTTOTITOLO, "bodoni_it", 26, ACCENTO, 152.2, bodoni_it,
             cx=CX_TESTATA)

    # ---- PRIMI ----
    centered(page, "PRIMI", "bernard", CATEGORIA, SCURO, 237.0, bernard)
    for i, piatto in enumerate(PRIMI):
        centered(page, piatto, "bernard", CORPO, SCURO, 283.0 + i * RIGA, bernard)

    # ---- SECONDI ----
    centered(page, "SECONDI", "bernard", CATEGORIA, SCURO, 447.0, bernard)
    for i, piatto in enumerate(SECONDI):
        centered(page, piatto, "bernard", CORPO, SCURO, 493.0 + i * RIGA, bernard)

    # ---- Bevande ----
    ornamento(page, 690.0, ampiezza=58)
    centered(page, BEVANDE, "bodoni_it", 25, ACCENTO, 727.0, bodoni_it)

    # ---- Piede ----
    page.draw_line((CX - 60, 780), (CX + 60, 780), color=ACCENTO, width=0.5)
    centered(page, DATA, "bodoni_it", 12.5, ACCENTO, 800.0, bodoni_it)

    doc.set_metadata({
        "title": f"Carta del giorno SIET - {DATA}",
        "author": "SIET",
        "subject": "Carta del giorno",
    })
    doc.save(OUTPUT, garbage=3, deflate=True)
    print("Creato:", OUTPUT)


if __name__ == "__main__":
    main()
