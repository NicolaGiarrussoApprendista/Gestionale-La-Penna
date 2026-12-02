"""Aggiorna la carta dei vini al 27-11-2026.

Fonti:
  - lista Autunno 2026 (PDF): etichette, cantine, gradi, cl e prezzi correnti;
  - archivio "Carta dei Vini 26-02-25.xlsx": schede tecniche e foto etichetta.

Output (su Desktop):
  - Carta dei Vini AGGIORNATA 27-11-2026.xlsx
  - Lista Vini Enoteca AGGIORNATA 27-11-2026.pdf
  - lista-vini-enoteca-aggiornata-27-11-2026.html (sorgente del PDF)
"""

from __future__ import annotations

from collections import defaultdict
from io import BytesIO
from pathlib import Path
import html
import re
import sys
import unicodedata

import openpyxl
import pymupdf
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DESKTOP = Path(r"C:\Users\Nicola\Desktop")
BASE = Path(__file__).parent
SRC_PDF = DESKTOP / "Lista Vini con Enoteca Autunno 2026 Pag1 BIANCHI .pdf"
SRC_XLSX = DESKTOP / "Carta dei Vini 26-02-25.xlsx"
OUT_XLSX = DESKTOP / "Carta dei Vini AGGIORNATA 27-11-2026.xlsx"
OUT_HTML = BASE / "lista-vini-enoteca-aggiornata-27-11-2026.html"
OUT_PDF = DESKTOP / "Lista Vini Enoteca AGGIORNATA 27-11-2026.pdf"

DATA_AGG = "27-11-2026"
DATA_AGG_LUNGA = "27 novembre 2026"

# ---------------------------------------------------------------------------
# 1. Estrazione della lista Autunno 2026
# ---------------------------------------------------------------------------

SEZIONI = ("Bianchi fermi", "Bolle italiane e poi francesi", "Rosati fermi")

# Ordine geografico: nord -> sud, poi estero.
ORDINE_REGIONI = [
    "Piemonte", "Lombardia", "Trentino", "Alto Adige", "Veneto", "Friuli",
    "Toscana", "Umbria", "Marche", "Sicilia", "Alsace", "Francia",
]


def norm(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def pulisci(value: object) -> str:
    if value is None:
        return ""
    text = str(value).replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", text).strip()


def parse_lista(pdf_path: Path) -> list[dict]:
    pagina = pymupdf.open(pdf_path)[0]
    parole = sorted(pagina.get_text("words"), key=lambda w: w[1])

    righe: list[tuple[float, list[tuple[float, str]]]] = []
    for w in parole:
        x0, y0, _x1, _y1, testo = w[:5]
        if righe and abs(y0 - righe[-1][0]) <= 3.0:
            righe[-1][1].append((x0, testo))
        else:
            righe.append((y0, [(x0, testo)]))

    def colonna(items: list[tuple[float, str]], lo: float, hi: float) -> str:
        return " ".join(t for x, t in sorted(items) if lo <= x < hi).strip()

    vini: list[dict] = []
    sezione = None
    regione = None

    for _y, items in righe:
        nome = colonna(items, 80, 290)
        etichetta_sezione = colonna(items, 60, 290)
        if etichetta_sezione in SEZIONI and not colonna(items, 290, 595):
            sezione = etichetta_sezione
            regione = None
            continue
        if not nome:
            continue

        reg = colonna(items, 0, 80)
        if reg:
            regione = reg

        gradi = colonna(items, 290, 325)
        cl = colonna(items, 325, 344)
        cantina = colonna(items, 344, 440)
        if not (gradi and cl and cantina):
            continue

        vini.append({
            "sezione": sezione,
            "regione": regione,
            "nome": nome,
            "gradi": gradi,
            "cl": cl,
            "cantina": cantina,
            "bicchiere": colonna(items, 440, 488).replace("€", "").strip(),
            "tavola": colonna(items, 488, 535).replace("€", "").strip(),
            "asporto": colonna(items, 535, 600).replace("€", "").strip(),
        })

    # Riordino: sezioni come nella lista, regioni in ordine geografico.
    indice_sezione = {s: i for i, s in enumerate(SEZIONI)}
    indice_regione = {r: i for i, r in enumerate(ORDINE_REGIONI)}
    vini.sort(key=lambda v: (
        indice_sezione.get(v["sezione"], 99),
        indice_regione.get(v["regione"], 98),
        norm(v["nome"]),
    ))
    return vini


# ---------------------------------------------------------------------------
# 2. Raccordo con l'archivio storico
# ---------------------------------------------------------------------------

# Chiave: nome esatto della lista Autunno 2026 -> riga del foglio "vini".
# None = scheda tecnica non presente in archivio: i campi restano vuoti.
MAPPA_ARCHIVIO: dict[str, int | None] = {
    "Pinot blanc d’Alsace": None,
    "Pfefferer": 3,
    "Gewurtztraminer Base": 4,
    "Chardonnay Altkirch": 5,
    "Pinot Bianco Berg": 6,
    "Pfefferer Sun": 7,
    "Gewurztraminer Ris. Perelise": 8,
    "Moscato bianco Ris. Sand": 9,
    "Sauvignon la Foa": 10,
    "Ribolla gialla": 11,
    "Lugana Eufrasia": 12,
    "Lugana Sirmio": 13,
    "Lugana": 26,
    "Lugana Le Crete": 14,
    "Riesling": 18,
    "Chardonnay del Garda D’Alloro": 19,
    "Chardonnay Bio Amphora": None,
    "Torre d’orti Garda Doc": None,
    "Custoza Superiore Amedeo": 20,
    "Se dì Bio (Candia)": None,
    "Per Medé Bio (Candia)": None,
    "La Randa": 24,
    "Olmobuco": 23,
    "Verdicchio di jesi": 22,
    "Grillo Feud’o Bianco": 25,
    "Premiere brut": None,
    "Imperiale brut": None,
    "Rosè rosa brut": None,
    "Res. Supreme extra brut": None,
    "Metodo classico rosato (Nebbiolo)": None,
    "Metodo classico Tempesta": None,
    "Franciacorta Dosaggio Zero 61 Nature": 43,
    "Franciacorta 61 Saten": 44,
    "Franciacorta 61 Rosé": 45,
    "Franciacorta 61 Extra Brut": 42,
    "Franciacorta Cuvee Royal Brut": 46,
    "Franciacorta Dosaggio zero 2015": None,
    "Desiderio Brut Rosè": None,
    "Prosecco DOCG Tittoni": 38,
    "Metodo classico Durello": 41,
    "Champagne Gran Brut": 61,
    "Champagne Premier cru brut Rosé": None,
    "Champagne Blanc de blancs": 65,
    "Champagne Blanc de noir": 66,
    "Chiaretto Rosabel": 85,
    "Valtènesi Riviera del Garda DOC": 86,
    "L’aura": 88,
    "Pfefferer Pink": 89,
}

COLONNE_ARCHIVIO = {
    "anno": 8, "denominazione": 9, "vitigno": 10, "alcohol": 11,
    "temperatura": 12, "colore": 13, "profumo": 14, "gusto": 15,
    "abbinamenti": 16, "descrizione": 17,
}


def carica_archivio(path: Path) -> tuple[dict[int, dict], dict[int, list[bytes]]]:
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["vini"]

    schede: dict[int, dict] = {}
    for riga in range(1, ws.max_row + 1):
        if not ws.cell(riga, 5).value:
            continue
        schede[riga] = {chiave: ws.cell(riga, idx).value for chiave, idx in COLONNE_ARCHIVIO.items()}

    foto: dict[int, list[bytes]] = defaultdict(list)
    for img in getattr(ws, "_images", []):
        try:
            riga = img.anchor._from.row + 1
            foto[riga].append(img._data())
        except Exception:
            continue

    return schede, foto


# ---------------------------------------------------------------------------
# 3. Excel aggiornato
# ---------------------------------------------------------------------------

INTESTAZIONI = [
    "CODICE", "TIPOLOGIA", "REGIONE", "ETICHETTA", "CANTINA",
    "GRADO", "CL", "BICCHIERE", "A TAVOLA (OSTERIA)", "DA ASPORTO (ENOTECA)",
    "ANNO", "DENOMINAZIONE", "VITIGNO", "ALCOOL (ARCHIVIO)",
    "TEMPERATURA", "COLORE", "PROFUMO", "GUSTO", "ABBINAMENTI",
    "DESCRIZIONE", "FOTO ETICHETTA",
]

TIPOLOGIA_EXCEL = {
    "Bianchi fermi": "BIANCHI FERMI",
    "Bolle italiane e poi francesi": "BOLLE",
    "Rosati fermi": "ROSATI FERMI",
}


def build_excel(vini: list[dict], schede: dict[int, dict], foto: dict[int, list[bytes]]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Carta vini AGG 27-11-26"

    ws.append(INTESTAZIONI)

    bordo = Border(bottom=Side(style="hair", color="D8C6B4"))
    testata_fill = PatternFill("solid", fgColor="7B1113")
    sezione_fill = PatternFill("solid", fgColor="F1E4D6")
    regione_fill = PatternFill("solid", fgColor="FAF5EE")

    for cella in ws[1]:
        cella.font = Font(name="Calibri", bold=True, color="FFFFFF", size=10)
        cella.fill = testata_fill
        cella.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cella.border = bordo
    ws.row_dimensions[1].height = 34

    sezione_precedente = None
    regione_precedente = None

    for i, vino in enumerate(vini, 1):
        riga_sorgente = MAPPA_ARCHIVIO.get(vino["nome"])
        scheda = schede.get(riga_sorgente, {}) if riga_sorgente else {}

        ws.append([
            i,
            TIPOLOGIA_EXCEL[vino["sezione"]],
            vino["regione"],
            vino["nome"],
            vino["cantina"],
            vino["gradi"],
            vino["cl"],
            vino["bicchiere"] or None,
            vino["tavola"] or None,
            vino["asporto"] or None,
            pulisci(scheda.get("anno")),
            pulisci(scheda.get("denominazione")),
            pulisci(scheda.get("vitigno")),
            pulisci(scheda.get("alcohol")),
            pulisci(scheda.get("temperatura")),
            pulisci(scheda.get("colore")),
            pulisci(scheda.get("profumo")),
            pulisci(scheda.get("gusto")),
            pulisci(scheda.get("abbinamenti")),
            pulisci(scheda.get("descrizione")),
            None,
        ])

        r = ws.max_row
        cambio_sezione = vino["sezione"] != sezione_precedente
        cambio_regione = vino["regione"] != regione_precedente
        sezione_precedente = vino["sezione"]
        regione_precedente = vino["regione"]

        for cella in ws[r]:
            cella.font = Font(name="Calibri", size=10)
            cella.alignment = Alignment(vertical="top", wrap_text=True)
            cella.border = bordo
        if cambio_sezione:
            for cella in ws[r]:
                cella.fill = sezione_fill
                cella.font = Font(name="Calibri", size=10, bold=True, color="7B1113")
        elif cambio_regione:
            for cella in ws[r]:
                cella.fill = regione_fill

        ws.cell(r, 8).number_format = "0.00"
        ws.cell(r, 9).number_format = "0.00"
        ws.cell(r, 10).number_format = "0.00"

        immagini = foto.get(riga_sorgente, []) if riga_sorgente else []
        if immagini:
            try:
                img = XLImage(BytesIO(immagini[0]))
                img.width = 58
                img.height = 80
                ws.add_image(img, f"U{r}")
                ws.row_dimensions[r].height = 62
            except Exception:
                pass
        else:
            ws.row_dimensions[r].height = 30

    larghezze = [7, 17, 15, 32, 22, 8, 6, 11, 18, 19, 8, 28, 32, 17,
                 16, 30, 45, 45, 45, 50, 20]
    for i, larghezza in enumerate(larghezze, 1):
        ws.column_dimensions[get_column_letter(i)].width = larghezza

    ws.freeze_panes = "F2"
    ws.auto_filter.ref = f"A1:U{ws.max_row}"

    note = wb.create_sheet("Note aggiornamento")
    note_rows = [
        ["Carta dei vini aggiornata al", DATA_AGG_LUNGA],
        ["Fonte prezzi e selezione", SRC_PDF.name],
        ["Fonte schede tecniche e foto", SRC_XLSX.name],
        ["Vini inclusi", len(vini)],
        ["Schede tecniche recuperate", sum(1 for v in vini if MAPPA_ARCHIVIO.get(v["nome"]))],
        ["Schede da completare", sum(1 for v in vini if not MAPPA_ARCHIVIO.get(v["nome"]))],
        ["Criterio ordina", "Regioni italiane da nord a sud, poi Alsace e Francia"],
        ["Campi vuoti", "Lasciati vuoti dove l'archivio non contiene l'informazione"],
    ]
    for row in note_rows:
        note.append(row)
    note.column_dimensions["A"].width = 34
    note.column_dimensions["B"].width = 80
    for cella in note["A"]:
        cella.font = Font(bold=True)

    wb.save(OUT_XLSX)
    print("Creato:", OUT_XLSX)


# ---------------------------------------------------------------------------
# 4. PDF stampabile
# ---------------------------------------------------------------------------

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Garamond", "Book Antiqua", Georgia, serif;
  color: #2a211c;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.page {
  position: relative;
  width: 210mm;
  height: 297mm;
  overflow: hidden;
  background: #fbf8f2;
  page-break-after: always;
  break-after: page;
  padding: 8mm 7mm;
}
.page:last-child { page-break-after: auto; break-after: auto; }

.testata { text-align: center; border-bottom: 0.5pt solid #c9a98f; padding-bottom: 2.5mm; }
.testata .eyebrow { font-size: 6pt; letter-spacing: .34em; text-transform: uppercase; color: #967f6c; }
.testata h1 { margin: 1.5mm 0 0; font-size: 18pt; font-weight: normal; color: #7b1113; }
.testata h1 em { display: block; font-size: 13pt; font-weight: normal; }
.testata .agg { margin-top: 1.4mm; font-size: 6.5pt; font-style: italic; color: #8a7461; }

table { width: 100%; border-collapse: collapse; table-layout: fixed; margin-top: 3mm; }
col.c-reg { width: 24mm; }
col.c-nome { width: 58mm; }
col.c-grado { width: 14mm; }
col.c-cl { width: 10mm; }
col.c-casa { width: 40mm; }
col.c-bic { width: 18mm; }
col.c-tav { width: 20mm; }
col.c-asp { width: 21mm; }

thead th {
  font-family: "Garamond", serif;
  font-size: 7pt;
  letter-spacing: .08em;
  text-transform: uppercase;
  color: #8a7461;
  text-align: right;
  padding: 0 1.5mm 1.2mm 0;
  border-bottom: 0.5pt solid #d9c8b5;
}
thead th.c-reg, thead th.c-nome, thead th.c-casa { text-align: left; }

tbody tr { height: 4.35mm; }
tr.sezione td {
  height: 6.5mm;
  text-align: center;
  font-size: 7.5pt;
  letter-spacing: .28em;
  text-transform: uppercase;
  color: #7b1113;
}
td { padding: 0 1.5mm 0 0; font-size: 8.6pt; vertical-align: middle; }
td.c-reg { font-style: italic; color: #7b1113; font-size: 8.2pt; }
td.c-nome { font-weight: bold; color: #241c18; }
td.c-grado, td.c-cl { text-align: right; color: #6f5d4e; }
td.c-casa { font-style: italic; color: #7d6a5a; }
td.c-bic, td.c-tav, td.c-asp { text-align: right; color: #7b1113; white-space: nowrap; }
td.prezzovuoto { color: transparent; }

.piede { position: absolute; left: 12mm; right: 12mm; bottom: 7mm; text-align: center;
         font-size: 6pt; font-style: italic; color: #a8927e;
         border-top: 0.4pt solid #d9c8b5; padding-top: 1.5mm; }

.pagina2 { padding: 18mm 20mm; text-align: center; }
.pagina2 .titolo { font-size: 12pt; letter-spacing: .25em; text-transform: uppercase; color: #7b1113; }
.blocchi { margin-top: 14mm; }
blockquote { margin: 0 0 10mm; page-break-inside: avoid; }
blockquote p { margin: 0; font-size: 13pt; font-style: italic; line-height: 1.35; color: #3a2d25; }
blockquote cite { display: block; margin-top: 2mm; font-size: 7pt; font-style: normal;
                  letter-spacing: .16em; text-transform: uppercase; color: #8a7461; }
.chiuso { margin-top: 8mm; font-size: 11pt; font-weight: bold; color: #7b1113; }
"""


def build_html(vini: list[dict]) -> str:
    righe = []
    sezione_corrente = None
    regione_corrente = None

    for v in vini:
        if v["sezione"] != sezione_corrente:
            sezione_corrente = v["sezione"]
            regione_corrente = None
            righe.append(
                '<tr class="sezione"><td colspan="8">'
                + html.escape(sezione_corrente)
                + "</td></tr>"
            )

        reg = html.escape(v["regione"]) if v["regione"] != regione_corrente else ""
        regione_corrente = v["regione"]

        celle_prezzi = []
        for valore, classe in (
            (v["bicchiere"], "c-bic"),
            (v["tavola"], "c-tav"),
            (v["asporto"], "c-asp"),
        ):
            if valore:
                celle_prezzi.append(f'<td class="{classe}">&euro;&nbsp;{html.escape(valore)}</td>')
            else:
                celle_prezzi.append(f'<td class="{classe} prezzovuoto">&nbsp;</td>')

        righe.append(
            "<tr>"
            f'<td class="c-reg">{reg}</td>'
            f'<td class="c-nome">{html.escape(v["nome"])}</td>'
            f'<td class="c-grado">{html.escape(v["gradi"])}</td>'
            f'<td class="c-cl">{html.escape(v["cl"])}</td>'
            f'<td class="c-casa">{html.escape(v["cantina"])}</td>'
            + "".join(celle_prezzi)
            + "</tr>"
        )

    citazioni = [
        ("Il vino è la poesia della terra.", "Mario Soldati (1906 – 1999)"),
        ("A ben riflettere, si può bere il vino per cinque motivi: primo per far festa, poi per colmare la sete, poi per evitare di avere sete dopo, poi per fare onore al buon vino e, infine, per ogni motivo.", "Friedrich Rückert (1788 – 1866)"),
        ("La realtà è un’illusione che si verifica a causa della mancanza di vino.", "Anonimo"),
        ("Una bottiglia di vino contiene più filosofia che tutti i libri del mondo.", "Louis Pasteur"),
        ("La vita è troppo breve per bere vini mediocri.", "Johann Wolfgang von Goethe (1749 – 1832)"),
    ]
    blocchi = "\n".join(
        f'<blockquote><p>&ldquo;{html.escape(t)}&rdquo;</p><cite>{html.escape(a)}</cite></blockquote>'
        for t, a in citazioni
    )

    return f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Lista Vini Enoteca – aggiornata al {DATA_AGG}</title>
<style>{CSS}</style>
</head>
<body>
<section class="page">
  <header class="testata">
    <div class="eyebrow">Enoteca &middot; Osteria dal Penna</div>
    <h1>Lista vini<em>bianchi e rosati</em></h1>
    <div class="agg">Autunno 2026 &middot; aggiornata al {DATA_AGG_LUNGA}</div>
  </header>
  <table>
    <colgroup>
      <col class="c-reg"><col class="c-nome"><col class="c-grado"><col class="c-cl">
      <col class="c-casa"><col class="c-bic"><col class="c-tav"><col class="c-asp">
    </colgroup>
    <thead><tr>
      <th class="c-reg"></th><th class="c-nome"></th><th class="c-grado">&deg;</th>
      <th class="c-cl">cl</th><th class="c-casa">Casa</th>
      <th class="c-bic">Bicchiere</th><th class="c-tav">A Tavola</th><th class="c-asp">Da Asporto</th>
    </tr></thead>
    <tbody>
{chr(10).join(righe)}
    </tbody>
  </table>
  <div class="piede">Selezione e prezzi: lista Autunno 2026 &middot; schede tecniche in compilazione dove non disponibili</div>
</section>

<section class="page pagina2">
  <div class="titolo">Il vino e le parole</div>
  <div class="blocchi">
{blocchi}
    <p class="chiuso">Il medico mi ha detto che il vino è un nemico.<br>
    Gesù ha detto: ama il tuo nemico.<br>
    Il caso è chiuso.</p>
  </div>
</section>
</body>
</html>
"""


def build_pdf() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(OUT_HTML.as_uri())
        page.wait_for_timeout(300)
        page.pdf(
            path=str(OUT_PDF),
            format="A4",
            print_background=True,
            margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
            prefer_css_page_size=True,
        )
        browser.close()

    doc = pymupdf.open(OUT_PDF)
    doc.set_metadata({
        "title": "Lista Vini Enoteca - aggiornata al 27-11-2026",
        "author": "Osteria dal Penna",
        "subject": "Carta dei vini - Autunno 2026",
    })
    doc.saveIncr()
    doc.close()
    print("Creato:", OUT_PDF)


def main() -> None:
    vini = parse_lista(SRC_PDF)
    mancanti = [v["nome"] for v in vini if v["nome"] not in MAPPA_ARCHIVIO]
    if mancanti:
        print("ATTENZIONE: vini senza mappatura esplicita:", mancanti, file=sys.stderr)
        raise SystemExit(1)

    schede, foto = carica_archivio(SRC_XLSX)
    build_excel(vini, schede, foto)

    OUT_HTML.write_text(build_html(vini), encoding="utf-8")
    print("Creato:", OUT_HTML)
    build_pdf()

    print(f"Vini: {len(vini)} | con scheda: {sum(1 for v in vini if MAPPA_ARCHIVIO[v['nome']])} | da compilare: {sum(1 for v in vini if not MAPPA_ARCHIVIO[v['nome']])}")


if __name__ == "__main__":
    main()
