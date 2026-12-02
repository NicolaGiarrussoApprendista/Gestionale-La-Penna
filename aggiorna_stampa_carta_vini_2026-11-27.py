"""Aggiorna il foglio STAMPA della Carta dei Vini usando solo i due PDF 2026.

Fonti:
  - Lista Vini con Enoteca Autunno 2026 Pag1 .pdf (bianchi, bolle, rosati)
  - Lista Vini con Enoteca primavera 2026 Pag2 .pdf (rossi)
  - Carta dei Vini 26-02-25.xlsx (schede tecniche e foto etichetta)

Output su Desktop:
  - Carta dei Vini AGGIORNATA 27-11-2026 STAMPA.xlsx

Il foglio STAMPA viene ricostruito mantenendo il template originale (card da
30 righe, merge, stili, formule VLOOKUP e immagini). Le schede tecniche non
presenti in archivio restano vuote.
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile

import openpyxl
import pymupdf
from lxml import etree

DESKTOP = Path(r"C:\Users\Nicola\Desktop")
SRC_AUTUNNO = DESKTOP / "Lista Vini con Enoteca Autunno 2026 Pag1 .pdf"
SRC_PRIMAVERA = DESKTOP / "Lista Vini con Enoteca primavera 2026 Pag2 .pdf"
SRC_XLSX = DESKTOP / "Carta dei Vini 26-02-25.xlsx"
OUT_XLSX = DESKTOP / "Carta dei Vini AGGIORNATA 27-11-2026 STAMPA.xlsx"

# ---------------------------------------------------------------------------
# Costanti e utility
# ---------------------------------------------------------------------------

SEZIONI = (
    "Bianchi fermi",
    "Bolle italiane e poi francesi",
    "Rosati fermi",
    "Rossi",
)
SEZIONE_LABEL = {
    "Bianchi fermi": "I VINI BIANCHI",
    "Bolle italiane e poi francesi": "LE BOLLE ITALIANE E FRANCESI",
    "Rosati fermi": "I ROSATI",
    "Rossi": "I ROSSI",
}

# Nord -> sud, poi estero.
ORDINE_REGIONI = [
    "Piemonte", "Lombardia", "Trentino", "Alto Adige", "Veneto", "Friuli",
    "Toscana", "Umbria", "Marche", "Lazio", "Abruzzo", "Campania", "Puglia",
    "Sicilia", "Alsace", "Francia",
]
REGIONE_LABEL = {
    "Piemonte": "DAL PIEMONTE",
    "Lombardia": "DALLA LOMBARDIA",
    "Trentino": "DAL TRENTINO",
    "Alto Adige": "DALL'ALTO ADIGE",
    "Veneto": "DAL VENETO",
    "Friuli": "DAL FRIULI VENEZIA GIULIA",
    "Toscana": "DALLA TOSCANA",
    "Umbria": "DALL'UMBRIA",
    "Marche": "DALLE MARCHE",
    "Lazio": "DAL LAZIO",
    "Abruzzo": "DALL'ABRUZZO",
    "Campania": "DALLA CAMPANIA",
    "Puglia": "DALLA PUGLIA",
    "Sicilia": "DALLA SICILIA",
    "Alsace": "DALL'ALSACE",
    "Francia": "DALLA FRANCIA",
}

ARCH_COLS = {
    "anno": 9,           # I
    "denominazione": 10, # J
    "vitigno": 11,       # K
    "alcohol": 12,       # L
    "temperatura": 13,   # M
    "colore": 14,        # N
    "profumo": 15,       # O
    "gusto": 16,         # P
    "abbinamenti": 17,   # Q
    "descrizione": 18,   # R
}

# Riga del foglio "vini" -> scheda tecnica. None = da compilare.
MAPPA_AUTUNNO: dict[str, int | None] = {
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

MAPPA_PRIMAVERA: dict[str, int | None] = {
    "Pinot Nero base": 104,
    "Pinot Nero Ris. St Daniel": 105,
    "Pinot Nero Ris. La Fòa": 106,
    "Lagrein Ris. Mantsch": 107,
    "Lagrein Ris. Gries": 108,
    "Barolo Castelletto 2018": 110,
    "Langhe Nebbiolo": 111,
    "Barbera D’Alba Superiore": 112,
    "Tinianum": 113,
    "Campo Sireso": 114,
    "Amarone della Volta": 116,
    "Amarone di Noemi 2013": 119,
    "Valpolicella Superiore 2014": 118,
    "Ripasso Superiore 2013": 121,
    "Valpolicella Thano 2018": 117,
    "Recioto Torre D’orti 2019": 122,
    "Rosso Verona Torre D’Orti": 123,
    "Ripasso Torre D’Orti": 124,
    "Amarone Torre D’Orti 2021": 125,
    "Amarone Brolo Camozzini 2017": 126,
    "Amarone classico 2021": None,
    "Amarone Jago 2017": None,
    "Etereo": 128,
    "Suono di Gong": 127,
    "Garda Merlot Faial 2018": 103,
    "Cabernet Alto Mincio La Pietra": 129,
    "Garda Merlot Il Cervo": 130,
    "Rosso Alto Mincio Piume Rosse": 131,
    "Botticino Ulivi": 134,
    "Botticino Pia del la Tesa": 133,
    "Botticino Gobbio": 132,
    "Garda Groppello Lucone": 135,
    "Bolgheri Ruit Hora": 137,
    "Bolgheri Superiore": 136,
    "Rosso di Montalcino": None,
    "Brunello di Montalcino": 139,
    "Chianti classico": 140,
    "Grottaia": 142,
    "Tellus": 145,
    "Montiano 2018": 146,
    "Montepulciano La Regia specula": 147,
    "Rosso Bastardo": None,
    "Benozzo": None,
    "Sagrantino di Montefalco Villarode": None,
    "Sagrantino di Montefalco 2003": None,
    "Merlò": None,
    "Primitivo Mammamè": 155,
    "Aglianico Riserva Sannio Arcano": None,
    "Nero d’Avola base Feud’O Rosso": 157,
    "Etna Rosso Superiore Tifeo": 156,
    "Nero d’Avola riserva Duvanera": 159,
}
MAPPA_ARCHIVIO = {**MAPPA_AUTUNNO, **MAPPA_PRIMAVERA}


def norm(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def pulisci(value: object) -> str:
    if value is None:
        return ""
    text = str(value).replace("\r", " ").replace("\n", " ")
    return re.sub(r"\s+", " ", text).strip()


def price(value: str) -> float | None:
    value = pulisci(value).replace("€", "").replace(" ", "")
    if not value:
        return None
    try:
        return float(value.replace(".", "").replace(",", "."))
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Parsing PDF
# ---------------------------------------------------------------------------


def righe_pdf(pagina) -> list[tuple[float, list[tuple[float, str]]]]:
    parole = sorted(pagina.get_text("words"), key=lambda w: w[1])
    righe: list[tuple[float, list[tuple[float, str]]]] = []
    for x0, y0, _x1, _y1, testo in (w[:5] for w in parole):
        if righe and abs(y0 - righe[-1][0]) <= 3.0:
            righe[-1][1].append((x0, testo))
        else:
            righe.append((y0, [(x0, testo)]))
    return righe


def colonna(items: list[tuple[float, str]], lo: float, hi: float) -> str:
    return " ".join(t for x, t in sorted(items) if lo <= x < hi).strip()


def parse_autunno(path: Path) -> list[dict]:
    pagina = pymupdf.open(path)[0]
    vini: list[dict] = []
    sezione = None
    regione = None
    sezioni_trovate = set()
    for _y, items in righe_pdf(pagina):
        etichetta_sezione = colonna(items, 60, 290)
        if etichetta_sezione in SEZIONI[:3] and not colonna(items, 290, 595):
            sezione = etichetta_sezione
            sezioni_trovate.add(sezione)
            regione = None
            continue

        nome = colonna(items, 80, 290)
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
    if sezioni_trovate != set(SEZIONI[:3]):
        raise RuntimeError(f"Sezioni autunno non complete: {sezioni_trovate}")
    return vini


def parse_primavera(path: Path) -> list[dict]:
    pagina = pymupdf.open(path)[0]
    vini: list[dict] = []
    regione = None
    for _y, items in righe_pdf(pagina):
        nome = colonna(items, 90, 285)
        if not nome:
            continue
        reg = colonna(items, 0, 90)
        if reg:
            regione = reg
        gradi = colonna(items, 285, 320)
        cl = colonna(items, 320, 342)
        cantina = colonna(items, 342, 440)
        if not (gradi and cl and cantina):
            continue
        vini.append({
            "sezione": "Rossi",
            "regione": regione,
            "nome": nome,
            "gradi": gradi,
            "cl": cl,
            "cantina": cantina,
            "bicchiere": colonna(items, 440, 485).replace("€", "").strip(),
            "tavola": colonna(items, 485, 540).replace("€", "").strip(),  # Bottiglia -> A tavola
            "asporto": colonna(items, 540, 600).replace("€", "").strip(),
        })
    return vini


# ---------------------------------------------------------------------------
# Archivio: schede tecniche e immagini
# ---------------------------------------------------------------------------

NS_MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
NS_REL_DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_XDR = "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
Q = lambda ns, tag: f"{{{ns}}}{tag}"


def carica_schede(path: Path) -> dict[int, dict]:
    wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
    ws = wb["vini"]
    schede: dict[int, dict] = {}
    for riga in range(1, ws.max_row + 1):
        if not ws.cell(riga, 5).value:
            continue
        schede[riga] = {
            chiave: ws.cell(riga, idx).value for chiave, idx in ARCH_COLS.items()
        }
    wb.close()
    return schede


def carica_immagini_zip(path: Path) -> dict[int, tuple[str, int, int]]:
    """Riga del foglio vini -> (media target, ext cx, ext cy)."""
    with ZipFile(path) as z:
        root = etree.fromstring(z.read("xl/drawings/drawing2.xml"))
        rels_root = etree.fromstring(z.read("xl/drawings/_rels/drawing2.xml.rels"))
    rels = {r.get("Id"): r.get("Target") for r in rels_root}
    risultato: dict[int, tuple[str, int, int]] = {}
    for anchor in root.findall(Q(NS_XDR, "twoCellAnchor")):
        row_el = anchor.find(f"{Q(NS_XDR, 'from')}/{Q(NS_XDR, 'row')}")
        blip = anchor.find(f".//{Q(NS_A, 'blip')}")
        ext = anchor.find(f".//{Q(NS_A, 'ext')}[@cx]")
        if row_el is None or blip is None or ext is None:
            continue
        rid = blip.get(Q(NS_R, "embed"))
        target = rels.get(rid)
        if not target:
            continue
        if ext.get("cx") is None or ext.get("cy") is None:
            continue
        riga = int(row_el.text) + 1
        if riga not in risultato:
            risultato[riga] = (target, int(ext.get("cx")), int(ext.get("cy")))
    return risultato


# ---------------------------------------------------------------------------
# Costruzione vini aggregati
# ---------------------------------------------------------------------------


def costruisci_vini(schede: dict[int, dict]) -> list[dict]:
    autunno = parse_autunno(SRC_AUTUNNO)
    primavera = parse_primavera(SRC_PRIMAVERA)
    vini = autunno + primavera

    # Rimuove eventuali duplicati (non dovrebbero esserci tra bianchi e rossi).
    visti: set[tuple[str, str, str]] = set()
    unici: list[dict] = []
    for v in vini:
        chiave = (v["sezione"], norm(v["nome"]), norm(v["cantina"]))
        if chiave in visti:
            continue
        visti.add(chiave)
        unici.append(v)

    indice_sezione = {s: i for i, s in enumerate(SEZIONI)}
    indice_regione = {r: i for i, r in enumerate(ORDINE_REGIONI)}
    # Sort stabile: dentro la stessa regione resta l'ordine del PDF.
    unici.sort(key=lambda v: (
        indice_sezione.get(v["sezione"], 99),
        indice_regione.get(v["regione"], 98),
    ))

    mancanti = [v["nome"] for v in unici if v["nome"] not in MAPPA_ARCHIVIO]
    if mancanti:
        raise RuntimeError(f"Vini senza mappatura archivio: {mancanti}")

    for i, v in enumerate(unici):
        riga = MAPPA_ARCHIVIO[v["nome"]]
        scheda = schede.get(riga, {}) if riga else {}
        v["riga_archivio"] = riga
        v["osteria"] = price(v["tavola"])
        v["enoteca"] = price(v["asporto"])
        v["codice"] = i + 1
        v["etichetta_sezione"] = (
            SEZIONE_LABEL[v["sezione"]]
            if i == 0 or v["sezione"] != unici[i - 1]["sezione"] else ""
        )
        v["etichetta_regione"] = (
            REGIONE_LABEL.get(v["regione"], v["regione"].upper())
            if i == 0 or v["regione"] != unici[i - 1]["regione"] else ""
        )
        for chiave in ARCH_COLS:
            v[chiave] = scheda.get(chiave)
    return unici


# ---------------------------------------------------------------------------
# XML helpers
# ---------------------------------------------------------------------------


def cell_ref_parts(ref: str) -> tuple[str, int]:
    m = re.match(r"^([A-Z]+)(\d+)$", ref)
    if not m:
        raise ValueError(f"Riferimento cella non valido: {ref}")
    return m.group(1), int(m.group(2))


def cella(row_el, col: str, new_row: int):
    ref = f"{col}{new_row}"
    for c in row_el.findall(Q(NS_MAIN, "c")):
        if c.get("r") == ref:
            return c
    return None


def set_valore_cella(row_el, col: str, new_row: int, valore) -> None:
    c = cella(row_el, col, new_row)
    if c is None:
        return
    # Conserva eventuali formule: vengono aggiornate solo le celle con valore
    # calcolato (il foglio STAMPA resta collegato al foglio "vini").
    for child in list(c):
        if child.tag in (Q(NS_MAIN, "v"), Q(NS_MAIN, "is")):
            c.remove(child)
    if valore is None or valore == "":
        # Mantiene il tipo stringa per le celle che lo avevano, così Excel
        # non interpreta una formula a risultato vuoto come numero.
        c.attrib.pop("t", None)
        v = etree.SubElement(c, Q(NS_MAIN, "v"))
        v.text = ""
        return
    if isinstance(valore, (int, float)) and not isinstance(valore, bool):
        c.attrib.pop("t", None)
        v = etree.SubElement(c, Q(NS_MAIN, "v"))
        v.text = repr(valore) if isinstance(valore, float) else str(valore)
    else:
        c.set("t", "str")
        v = etree.SubElement(c, Q(NS_MAIN, "v"))
        v.text = pulisci(valore)


def rebase_row(row_el, old_row: int, new_row: int, code: int | None) -> None:
    row_el.set("r", str(new_row))
    for c in row_el.findall(Q(NS_MAIN, "c")):
        col, _old = cell_ref_parts(c.get("r"))
        c.set("r", f"{col}{new_row}")
        for f in c.findall(Q(NS_MAIN, "f")):
            # Evita shared formula rotte tra righe clonate.
            for attr in ("t", "ref", "si"):
                f.attrib.pop(attr, None)
            if f.text:
                f.text = re.sub(rf"(?<![\w$]){old_row}(?![\w$])", str(new_row), f.text)
        if col == "A":
            for f in c.findall(Q(NS_MAIN, "f")):
                c.remove(f)
            for v in c.findall(Q(NS_MAIN, "v")):
                c.remove(v)
            if code is None:
                set_valore_cella(row_el, "A", new_row, None)
            else:
                set_valore_cella(row_el, "A", new_row, code)


def remove_cells(row_el, cols: set[str], new_row: int) -> None:
    for c in list(row_el.findall(Q(NS_MAIN, "c"))):
        col, _ = cell_ref_parts(c.get("r"))
        if col in cols:
            row_el.remove(c)


def set_valore_statico(row_el, col: str, new_row: int, valore) -> None:
    """Imposta un valore fisso, eliminando la formula VLOOKUP della cella."""
    c = cella(row_el, col, new_row)
    if c is not None:
        for f in c.findall(Q(NS_MAIN, "f")):
            c.remove(f)
    set_valore_cella(row_el, col, new_row, valore)


# Mappa offset della card (1-based) -> (colonna, chiave vino)
DYNAMIC_STAMPA: dict[int, dict[str, str]] = {
    1: {"C": "etichetta_sezione"},
    2: {"C": "etichetta_regione"},
    3: {"H": "nome", "Q": "enoteca"},
    4: {"H": "cantina"},
    5: {"K": "anno"},
    6: {"L": "denominazione"},
    7: {"K": "vitigno"},
    8: {"K": "alcohol"},
    9: {"N": "temperatura"},
    10: {"K": "colore"},
    11: {"G": "profumo"},
    12: {"F": "gusto"},
    13: {"I": "abbinamenti"},
    15: {"C": "descrizione"},
    16: {"C": "etichetta_regione"},
    17: {"H": "nome", "Q": "enoteca"},
    18: {"H": "cantina"},
    19: {"K": "anno"},
    20: {"L": "denominazione"},
    21: {"K": "vitigno"},
    22: {"K": "alcohol"},
    23: {"N": "temperatura"},
    24: {"K": "colore"},
    25: {"G": "profumo"},
    26: {"F": "gusto"},
    27: {"I": "abbinamenti"},
    29: {"C": "descrizione"},
}


def build_stampa_xml(original: bytes, vini: list[dict]) -> tuple[bytes, list[int]]:
    root = etree.fromstring(original)
    sheet_data = root.find(Q(NS_MAIN, "sheetData"))
    templates = {
        int(r.get("r")): r for r in sheet_data.findall(Q(NS_MAIN, "row"))
        if 1 <= int(r.get("r")) <= 30
    }
    new_sheet_data = etree.Element(Q(NS_MAIN, "sheetData"))
    generated_rows: list[int] = []

    num_pairs = (len(vini) + 1) // 2
    for pair in range(num_pairs):
        base = pair * 30 + 1
        wine1 = vini[2 * pair] if 2 * pair < len(vini) else None
        wine2 = vini[2 * pair + 1] if 2 * pair + 1 < len(vini) else None

        for offset in range(1, 31):
            wine = wine1 if offset <= 15 else wine2
            if offset == 30:
                wine = None
            if wine is None and offset not in (30,):
                continue
            template = templates[offset]
            new_row = base + offset - 1
            row = deepcopy(template)
            rebase_row(row, offset, new_row, wine["codice"] if wine else None)

            # Le impostazioni globali ENOTECA/OSTERIA restano solo nella prima card.
            if pair > 0 or offset > 2:
                remove_cells(row, {"S", "AM", "AN"}, new_row)

            if offset == 30:
                set_valore_cella(row, "C", new_row, pair + 1)
            else:
                # Quando una sezione inizia nella seconda card della coppia,
                # non esiste una riga dedicata all'intestazione di sezione:
                # viene usata la riga della regione (offset 16) e la regione
                # viene spostata nella prima riga utile della card (offset 17).
                seconda_card = offset >= 16
                nuova_sezione = bool(wine.get("etichetta_sezione"))
                if seconda_card and nuova_sezione and offset in (16, 17):
                    if offset == 16:
                        set_valore_statico(row, "C", new_row, wine["etichetta_sezione"])
                    else:
                        set_valore_cella(row, "H", new_row, wine["nome"])
                        set_valore_cella(row, "Q", new_row, wine["enoteca"])
                        set_valore_statico(row, "C", new_row, wine["etichetta_regione"])
                else:
                    for col, chiave in DYNAMIC_STAMPA.get(offset, {}).items():
                        set_valore_cella(row, col, new_row, wine.get(chiave))

            new_sheet_data.append(row)
            generated_rows.append(new_row)

    sheet_data.getparent().replace(sheet_data, new_sheet_data)

    # Merge: ricalca il template di ciascuna coppia di card.
    merge_parent = root.find(Q(NS_MAIN, "mergeCells"))
    if merge_parent is not None:
        for m in list(merge_parent):
            merge_parent.remove(m)
        template_merges = []
        with ZipFile(SRC_XLSX) as z:
            old_root = etree.fromstring(z.read("xl/worksheets/sheet1.xml"))
            old_merges = old_root.find(Q(NS_MAIN, "mergeCells"))
            if old_merges is not None:
                for m in old_merges:
                    c1, r1 = cell_ref_parts(m.get("ref").split(":")[0])
                    c2, r2 = cell_ref_parts(m.get("ref").split(":")[1])
                    if 1 <= r1 <= 30 and 1 <= r2 <= 30:
                        template_merges.append((c1, r1, c2, r2))
        existenti = set(generated_rows)
        for pair in range(num_pairs):
            shift = pair * 30
            for c1, r1, c2, r2 in template_merges:
                nr1, nr2 = r1 + shift, r2 + shift
                if nr1 in existenti and nr2 in existenti:
                    m = etree.SubElement(merge_parent, Q(NS_MAIN, "mergeCell"))
                    m.set("ref", f"{c1}{nr1}:{c2}{nr2}")
        merge_parent.set("count", str(len(merge_parent)))

    max_row = max(generated_rows) if generated_rows else 1
    dim = root.find(Q(NS_MAIN, "dimension"))
    if dim is not None:
        dim.set("ref", f"A1:AN{max_row}")
    view = root.find(f"{Q(NS_MAIN, 'sheetViews')}/{Q(NS_MAIN, 'sheetView')}")
    if view is not None:
        view.set("topLeftCell", "A1")
        sel = view.find(Q(NS_MAIN, "selection"))
        if sel is not None:
            sel.set("activeCell", "A1")
            sel.set("sqref", "A1")

    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True), generated_rows


def build_vini_xml(original: bytes, vini: list[dict]) -> bytes:
    root = etree.fromstring(original)
    sheet_data = root.find(Q(NS_MAIN, "sheetData"))
    template = next(
        r for r in sheet_data.findall(Q(NS_MAIN, "row")) if r.get("r") == "3"
    )
    new_sheet_data = etree.Element(Q(NS_MAIN, "sheetData"))
    for r in sheet_data.findall(Q(NS_MAIN, "row"))[:2]:
        new_sheet_data.append(deepcopy(r))

    for i, v in enumerate(vini, 1):
        new_row = i + 2
        row = deepcopy(template)
        rebase_row(row, 3, new_row, i)
        valori = {
            "A": i,
            "B": i,
            "C": v["etichetta_sezione"],
            "D": v["etichetta_regione"],
            "E": v["nome"],
            "F": v["cantina"],
            "G": v["osteria"],
            "H": v["enoteca"],
            "I": v["anno"],
            "J": v["denominazione"],
            "K": v["vitigno"],
            "L": v["alcohol"],
            "M": v["temperatura"],
            "N": v["colore"],
            "O": v["profumo"],
            "P": v["gusto"],
            "Q": v["abbinamenti"],
            "R": v["descrizione"],
        }
        for col, valore in valori.items():
            set_valore_cella(row, col, new_row, valore)
        new_sheet_data.append(row)

    sheet_data.getparent().replace(sheet_data, new_sheet_data)
    dim = root.find(Q(NS_MAIN, "dimension"))
    if dim is not None:
        dim.set("ref", f"A1:S{len(vini) + 2}")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


# ---------------------------------------------------------------------------
# Drawing XML (immagini), con supporto EMF preservato
# ---------------------------------------------------------------------------


def nuove_rels(targets: list[str]) -> bytes:
    root = etree.Element(Q(NS_PKG_REL, "Relationships"), nsmap={None: NS_PKG_REL})
    for i, target in enumerate(targets, 1):
        rel = etree.SubElement(root, Q(NS_PKG_REL, "Relationship"))
        rel.set("Id", f"rId{i}")
        rel.set(
            "Type",
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
        )
        rel.set("Target", target)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def aggiungi_anchor(
    root,
    rid: str,
    col: int,
    row0: int,
    cx: int,
    cy: int,
    ident: int,
) -> None:
    anchor = etree.SubElement(root, Q(NS_XDR, "oneCellAnchor"))
    frm = etree.SubElement(anchor, Q(NS_XDR, "from"))
    for tag, value in (
        ("col", col), ("colOff", 180000), ("row", row0), ("rowOff", 60000)
    ):
        el = etree.SubElement(frm, Q(NS_XDR, tag))
        el.text = str(value)
    ext_el = etree.SubElement(anchor, Q(NS_XDR, "ext"))
    ext_el.set("cx", str(cx))
    ext_el.set("cy", str(cy))

    pic = etree.SubElement(anchor, Q(NS_XDR, "pic"))
    nv = etree.SubElement(pic, Q(NS_XDR, "nvPicPr"))
    cnv = etree.SubElement(nv, Q(NS_XDR, "cNvPr"))
    cnv.set("id", str(ident))
    cnv.set("name", f"Etichetta {ident}")
    etree.SubElement(nv, Q(NS_XDR, "cNvPicPr"))
    blip_fill = etree.SubElement(pic, Q(NS_XDR, "blipFill"))
    blip = etree.SubElement(blip_fill, Q(NS_A, "blip"))
    blip.set(Q(NS_R, "embed"), rid)
    blip.set("cstate", "print")
    stretch = etree.SubElement(blip_fill, Q(NS_A, "stretch"))
    etree.SubElement(stretch, Q(NS_A, "fillRect"))
    sp_pr = etree.SubElement(pic, Q(NS_XDR, "spPr"))
    xfrm = etree.SubElement(sp_pr, Q(NS_A, "xfrm"))
    off = etree.SubElement(xfrm, Q(NS_A, "off"))
    off.set("x", "0")
    off.set("y", "0")
    ext2 = etree.SubElement(xfrm, Q(NS_A, "ext"))
    ext2.set("cx", str(cx))
    ext2.set("cy", str(cy))
    geom = etree.SubElement(sp_pr, Q(NS_A, "prstGeom"))
    geom.set("prst", "rect")
    etree.SubElement(geom, Q(NS_A, "avLst"))
    etree.SubElement(anchor, Q(NS_XDR, "clientData"))


def build_drawings(
    vini: list[dict], immagini: dict[int, tuple[str, int, int]]
) -> tuple[bytes, bytes, bytes, bytes]:
    targets1: list[str] = []
    targets2: list[str] = []
    rid1: dict[str, str] = {}
    rid2: dict[str, str] = {}

    def registra(target: str, map_rid: dict[str, str], targets: list[str]) -> str:
        if target not in map_rid:
            map_rid[target] = f"rId{len(targets) + 1}"
            targets.append(target)
        return map_rid[target]

    root1 = etree.Element(Q(NS_XDR, "wsDr"), nsmap={"xdr": NS_XDR, "a": NS_A})
    root2 = etree.Element(Q(NS_XDR, "wsDr"), nsmap={"xdr": NS_XDR, "a": NS_A})

    MAX_W, MAX_H = 650000, 2100000
    ident = 2
    used_stampa: set[tuple[str, int, int]] = set()
    for idx, v in enumerate(vini):
        riga = v["riga_archivio"]
        img = immagini.get(riga) if riga else None
        if not img:
            continue
        target, cx, cy = img
        factor = min(MAX_W / max(cx, 1), MAX_H / max(cy, 1))
        w, h = int(cx * factor), int(cy * factor)
        pair = idx // 2
        row0 = pair * 30 + (2 if idx % 2 == 0 else 16)
        rid = registra(target, rid1, targets1)
        aggiungi_anchor(root1, rid, 2, row0, w, h, ident)
        ident += 1
        used_stampa.add((target, w, h))

        ridv = registra(target, rid2, targets2)
        aggiungi_anchor(root2, ridv, 18, idx + 2, cx, cy, ident)
        ident += 1

    drawing1 = etree.tostring(root1, xml_declaration=True, encoding="UTF-8", standalone=True)
    drawing2 = etree.tostring(root2, xml_declaration=True, encoding="UTF-8", standalone=True)
    return drawing1, nuove_rels(targets1), drawing2, nuove_rels(targets2)


def build_workbook_xml(original: bytes) -> bytes:
    root = etree.fromstring(original)
    calc = root.find(Q(NS_MAIN, "calcPr"))
    if calc is not None:
        calc.set("fullCalcOnLoad", "1")
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    schede = carica_schede(SRC_XLSX)
    immagini = carica_immagini_zip(SRC_XLSX)
    vini = costruisci_vini(schede)

    with ZipFile(SRC_XLSX) as z:
        stampa_xml, _righe = build_stampa_xml(z.read("xl/worksheets/sheet1.xml"), vini)
        vini_xml = build_vini_xml(z.read("xl/worksheets/sheet2.xml"), vini)
        d1, d1rels, d2, d2rels = build_drawings(vini, immagini)
        wb_xml = build_workbook_xml(z.read("xl/workbook.xml"))

        sostituzioni = {
            "xl/worksheets/sheet1.xml": stampa_xml,
            "xl/worksheets/sheet2.xml": vini_xml,
            "xl/drawings/drawing1.xml": d1,
            "xl/drawings/_rels/drawing1.xml.rels": d1rels,
            "xl/drawings/drawing2.xml": d2,
            "xl/drawings/_rels/drawing2.xml.rels": d2rels,
            "xl/workbook.xml": wb_xml,
        }

        with ZipFile(OUT_XLSX, "w") as out:
            for item in z.infolist():
                out.writestr(item, sostituzioni.get(item.filename, z.read(item.filename)))

    con_scheda = sum(1 for v in vini if v["riga_archivio"])
    con_foto = sum(1 for v in vini if v["riga_archivio"] and v["riga_archivio"] in immagini)
    print(f"Salvato: {OUT_XLSX}")
    print(
        f"Etichette: {len(vini)} | schede tecniche: {con_scheda} | "
        f"da compilare: {len(vini) - con_scheda} | foto: {con_foto}"
    )


if __name__ == "__main__":
    main()
