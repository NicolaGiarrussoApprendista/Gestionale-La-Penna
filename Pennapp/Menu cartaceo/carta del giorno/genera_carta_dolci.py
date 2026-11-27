"""Genera la Carta dei dolci in PDF mantenendo grafica e impaginazione originali.

Uso:  python genera_carta_dolci.py
Sorgente grafico: "Carta dei dolci 20-10-2026 .pdf" (immagine di sfondo con il monogramma "L").
"""

from pathlib import Path
import sys

import pymupdf

BASE = Path(__file__).parent
SORGENTE = BASE / "Carta dei dolci 20-10-2026 .pdf"
OUTPUT = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "Carta dei dolci 14-11-2026.pdf"

FONT_BODONI_BOLD = r"C:\Windows\Fonts\BOD_B.TTF"
FONT_BODONI_BOLD_ITALIC = r"C:\Windows\Fonts\BOD_BI.TTF"
FONT_BERNARD = r"C:\Windows\Fonts\BERNHC.TTF"

SCURO = tuple(c / 255 for c in (0x63, 0x24, 0x23))    # bordeaux scuro
ACCENTO = tuple(c / 255 for c in (0x94, 0x36, 0x34))  # bordeaux chiaro

PAGE_W, PAGE_H = 595.22, 842.0
CX = PAGE_W / 2

# (nome, prezzo, abbinamento) - l'abbinamento None lascia solo il dolce
DOLCI = [
    ("PENACCINI CON CREMA PASTICCERA E CIOCCOLATO FONDENTE", "6€", "Abbinamento: Rum Zacapa 23 7€"),
    ("TIRAMISU DELL’OSTERIA", "5,5€", "Abbinamento: Calice di 61 Saten di Berlucchi 7€"),
    ("SALAME DI CIOCCOLATO", "6,5€", "Abbinamento: Rum Barcelo 40° 14€"),
    ("TORTA DI MELE VEGANA(SENZA DERIVATI ANIMALI)", "5,5€", "Abbinamento: Calice di Pfefferer 2024 5€"),
    ("PANNA COTTA AL MOSTO D’UVA E CILIEGIA SCIROPPATA", "5,5€", "Abbinamento: Calice di 61 Rosè Berlucchi 7€"),
    ("CHEESECAKE AI FRUTTI ROSSI", "5,5€", "Abbinamento: Calice di 61 Rosè Berlucchi 7€"),
    ("GNOCCO FRITTO ALLA NUTELLA OPPURE ALLA NUTELLA VEGANA", "8,5€", "Abbinamento: Oban 14 8€"),
    ("GELATO OPPURE SORBETTO", "4,5€", "Fragola, Fiordilatte, Limone, Fiordilatte capperi e limone"),
]

PRIMO_BASELINE = 208.3   # baseline del primo dolce (come nell'originale)
PASSO = 74.5             # passo ridotto per far stare 8 dolci su una pagina
SECONDA_RIGA = 31.4      # distanza tra dolce e abbinamento/lista gusti com'erano
# La prima riga è molto lunga: la sposto un po' a destra per non finire
# sopra il ricciolo del monogramma "L" stampato sullo sfondo.
CENTRO_PRIMA_RIGA = 314.5
CORPO = 17        # dimensione di dolci, prezzi e abbinamenti
CORPO_HASH = 10   # il cancelletto è più piccolo, come nell'originale


def add_fonts(page):
    page.insert_font(fontname="bodoni", fontfile=FONT_BODONI_BOLD)
    page.insert_font(fontname="bodoni_it", fontfile=FONT_BODONI_BOLD_ITALIC)
    page.insert_font(fontname="bernard", fontfile=FONT_BERNARD)


def centered(page, text, fontname, size, color, baseline, font):
    width = font.text_length(text, fontsize=size)
    page.insert_text((CX - width / 2, baseline), text, fontname=fontname, fontsize=size, color=color)


def main():
    src = pymupdf.open(SORGENTE)
    doc = pymupdf.open()

    bodoni = pymupdf.Font(fontfile=FONT_BODONI_BOLD)
    bodoni_it = pymupdf.Font(fontfile=FONT_BODONI_BOLD_ITALIC)
    bernard = pymupdf.Font(fontfile=FONT_BERNARD)

    # ---- PAGINA 1 ----
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    add_fonts(page)

    # sfondo originale (carta beige + monogramma "L")
    xref = src[0].get_images(full=True)[0][0]
    img = src.extract_image(xref)
    page.insert_image(pymupdf.Rect(0, -0.72, 595.62, 842.64), stream=img["image"])

    # intestazione, posizionata accanto al monogramma come nell'originale
    page.insert_text((318.7, 96.5), "L’OSTERIA", fontname="bodoni", fontsize=28.02, color=SCURO)
    page.insert_text((297.7, 152.2), "La Carta dei dolci", fontname="bodoni_it", fontsize=24, color=ACCENTO)

    for i, (nome, prezzo, nota) in enumerate(DOLCI):
        base = PRIMO_BASELINE + i * PASSO
        centro = CENTRO_PRIMA_RIGA if i == 0 else CX
        w_nome = bernard.text_length(nome, fontsize=CORPO)
        w_hash = bernard.text_length("#", fontsize=CORPO_HASH)
        w_prezzo = bernard.text_length(prezzo, fontsize=CORPO)
        gap1, gap2 = 4.4, 2.6
        x = centro - (w_nome + gap1 + w_hash + gap2 + w_prezzo) / 2

        page.insert_text((x, base), nome, fontname="bernard", fontsize=CORPO, color=SCURO)
        x += w_nome + gap1
        page.insert_text((x, base - 7.0), "#", fontname="bernard", fontsize=CORPO_HASH, color=SCURO)
        x += w_hash + gap2
        page.insert_text((x, base), prezzo, fontname="bernard", fontsize=CORPO, color=SCURO)

        if nota:
            centered(page, nota, "bernard", CORPO, ACCENTO, base + SECONDA_RIGA, bernard)

    # ---- PAGINA 2: copiata identica dall'originale (digestivi) ----
    doc.insert_pdf(src, from_page=1, to_page=1)

    doc.set_metadata({
        "title": "Carta dei dolci 14-11-2026",
        "author": "Nicola",
        "subject": "Carta dei dolci",
    })
    doc.save(OUTPUT, garbage=3, deflate=True)
    print("Creato:", OUTPUT)


if __name__ == "__main__":
    main()
