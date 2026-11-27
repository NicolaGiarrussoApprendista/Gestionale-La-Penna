"""Genera la lista vini dell'Enoteca (Autunno 2026) in PDF, A4 stampabile.

Uso:  python genera_lista_vini.py

Stessa impostazione grafica della lista vini dell'Osteria (carta avorio,
acquerello della bottiglia che versa nel calice, bordeaux #943634), ma con
un'impaginazione piu' ariosa e qualche segno curvo in piu'.
"""

from pathlib import Path
import html
import sys

BASE = Path(__file__).parent
OUTPUT_HTML = BASE / "lista-vini-enoteca-autunno-2026.html"
OUTPUT_PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "Lista Vini Enoteca Autunno 2026.pdf"

# --------------------------------------------------------------------------
# Dati: (nome, gradazione, cl, cantina, bicchiere, asporto)
# --------------------------------------------------------------------------

PAGINA_1 = [
    ("Bianchi fermi", [
        ("Alsace", [
            ("Pinot blanc d’Alsace", "13,5°", "75", "Rolly Gasmann", "", "18,00"),
        ]),
        ("Trentino", [
            ("Pfefferer", "13,5°", "75", "Colterenzio", "5,00", "12,00"),
            ("Gewurtztraminer Base", "13°", "75", "Colterenzio", "6,00", "16,00"),
            ("Chardonnay Altkirch", "13°", "75", "Colterenzio", "", "14,00"),
            ("Pinot Bianco Berg", "13°", "75", "Colterenzio", "", "20,00"),
            ("Pfefferer Sun", "12,5°", "75", "Colterenzio", "", "9,00"),
            ("Gewurztraminer Ris. Perelise", "14°", "75", "Colterenzio", "", "17,00"),
            ("Moscato bianco Ris. Sand", "13°", "75", "Colterenzio", "", "16,00"),
            ("Sauvignon la Foa", "14°", "75", "Colterenzio", "", "30,00"),
        ]),
        ("Friuli", [
            ("Ribolla gialla", "12°", "75", "Specogna", "", "15,00"),
        ]),
        ("Lombardia", [
            ("Lugana Eufrasia", "13°", "75", "Sgreva", "4,50", "9,00"),
            ("Lugana Sirmio", "13,5°", "75", "Sgreva", "", "13,00"),
            ("Lugana", "12,5°", "75", "Ottella", "", "17,00"),
            ("Lugana Le Crete", "13°", "75", "Ottella", "", "18,00"),
            ("Riesling", "12,5°", "75", "Tenute del Garda", "", "16,00"),
            ("Chardonnay del Garda D’Alloro", "13°", "75", "Tenuta Maddalena", "5,00", "11,00"),
            ("Chardonnay Bio Amphora", "13,5°", "75", "Tenuta Maddalena", "", "23,00"),
            ("Torre d’orti Garda Doc", "13°", "75", "Cavalchina", "", "11,00"),
        ]),
        ("Veneto", [
            ("Custoza Superiore Amedeo", "13,5°", "75", "Cavalchina", "", "13,00"),
        ]),
        ("Toscana", [
            ("Se di Bio (Candia)", "12,5°", "75", "Marco Verona", "", "25,00"),
            ("Per Medé Bio (Candia)", "13,5°", "75", "Marco Verona", "", "30,00"),
        ]),
        ("Umbria", [
            ("La Randa", "13°", "75", "Cesarini Sartori", "", "13,00"),
            ("Olmobuco", "13°", "75", "Cesarini Sartori", "", "14,00"),
        ]),
        ("Marche", [
            ("Verdicchio di jesi", "13°", "75", "Montecappone", "", "14,00"),
        ]),
    ]),
    ("Bolle italiane e poi francesi", [
        ("Alto Adige", [
            ("Premiere brut", "12,5°", "75", "Villa Rinaldi", "", "31,50"),
            ("Imperiale brut", "12,5°", "75", "Villa Rinaldi", "", "43,00"),
            ("Rosè rosa brut", "12,5°", "75", "Villa Rinaldi", "", "47,00"),
            ("Res. Supreme extra brut", "12,5°", "75", "Villa Rinaldi", "", "87,00"),
        ]),
        ("Piemonte", [
            ("Metodo classico rosato (Nebbiolo)", "12°", "75", "La Piemontina", "", "25,00"),
        ]),
        ("Lombardia", [
            ("Metodo classico Tempesta", "12,5°", "75", "Tenuta Maddalena", "", "18,00"),
            ("Franciacorta Dosaggio Zero 61 Nature", "12,5°", "75", "Berlucchi", "", "33,00"),
            ("Franciacorta 61 Saten", "12,5°", "75", "Berlucchi", "7,00", "24,00"),
            ("Franciacorta 61 Rosé", "12,5°", "75", "Berlucchi", "7,00", "24,00"),
            ("Franciacorta 61 Extra Brut", "12,5°", "75", "Berlucchi", "", "21,00"),
            ("Franciacorta Cuvee Royal Brut", "12,5°", "75", "Marchese Antinori", "", "31,00"),
            ("Franciacorta Dosaggio zero 2015", "12,5°", "75", "Lo sparviere", "", "40,00"),
            ("Desiderio Brut Rosè", "12,5°", "75", "Sgreva", "", "12,00"),
        ]),
        ("Veneto", [
            ("Prosecco DOCG Tittoni", "11,5°", "75", "Tordera", "5,00", "11,00"),
            ("Metodo classico Durello", "11,5°", "75", "Le Guaite di Noemi", "", "22,00"),
        ]),
        ("Francia", [
            ("Champagne Gran Brut", "12°", "75", "Perrier-Jouet", "", "65,00"),
            ("Champagne Premier cru brut Rosé", "12°", "75", "Autréau", "", "35,00"),
            ("Champagne Blanc de blancs", "12°", "75", "Franck Bonville", "", "55,00"),
            ("Champagne Blanc de noir", "12°", "75", "Deveaux", "", "50,00"),
        ]),
    ]),
    ("Rosati fermi", [
        ("Lombardia", [
            ("Chiaretto Rosabel", "12,5°", "75", "Sgreva", "4,50", "9,00"),
            ("Valtènesi Riviera del Garda DOC", "12,5°", "75", "Tenute del Garda", "", "14,00"),
            ("L’aura", "13°", "75", "Botticino", "", "17,00"),
            ("Pfefferer Pink", "12,5°", "75", "Colterenzio", "", "12,00"),
        ]),
    ]),
]

PAGINA_2 = [
    ("", [
        ("Trentino", [
            ("Pinot Nero base", "13,5°", "75", "Colterenzio", "", "15,00"),
            ("Pinot Nero Ris. St Daniel", "13,5°", "75", "Colterenzio", "", "21,00"),
            ("Pinot Nero Ris. La Fòa", "14°", "75", "Colterenzio", "", "39,00"),
            ("Lagrein Ris. Mantsch", "13°", "75", "Colterenzio", "", "21,00"),
            ("Lagrein Ris. Gries", "13,5°", "75", "Colterenzio", "", "34,00"),
        ]),
        ("Piemonte", [
            ("Barolo Castelletto 2018", "14,5°", "75", "Forte Masso", "", "38,00"),
            ("Langhe Nebbiolo", "14,0°", "75", "Forte Masso", "", "17,00"),
            ("Barbera D’Alba Superiore", "14,5°", "75", "Forte Masso", "", "18,00"),
        ]),
        ("Friuli", [
            ("Tinianum", "13°", "75", "Villa Vitas", "", "28,00"),
        ]),
        ("Veneto", [
            ("Campo Sireso", "14°", "75", "Ottella", "", "20,00"),
            ("Amarone della Volta", "16°", "75", "Ripa della Volta", "", "65,00"),
            ("Amarone di Noemi 2013", "17°", "75", "Le Guaite di Noemi", "", "60,00"),
            ("Valpolicella Superiore 2014", "15°", "75", "Le Guaite di Noemi", "", "29,00"),
            ("Ripasso Superiore 2013", "15,5°", "75", "Le Guaite di Noemi", "", "36,00"),
            ("Valpolicella Thano 2018", "12°", "75", "Le Guaite di Noemi", "", "20,00"),
            ("Recioto Torre D’orti 2019", "16°", "50", "Cavalchina", "", "36,00"),
            ("Rosso Verona Torre D’Orti", "14,5°", "75", "Cavalchina", "4,50", "9,00"),
            ("Ripasso Torre D’Orti", "14,5°", "75", "Cavalchina", "6,00", "13,50"),
            ("Amarone Torre D’Orti 2021", "16,5°", "75", "Cavalchina", "", "34,00"),
            ("Amarone Brolo Camozzini 2017", "17,5°", "75", "Cavalchina", "", "90,00"),
            ("Amarone classico 2021", "15,5°", "75", "Domini Veneti", "", "40,00"),
            ("Amarone Jago 2017", "16,5°", "75", "Domini Veneti", "", "65,00"),
        ]),
        ("Lombardia", [
            ("Etereo", "13°", "75", "Sgreva", "", "9,00"),
            ("Suono di Gong", "13°", "75", "Sgreva", "5,50", "16,00"),
            ("Garda Merlot Faial 2018", "16,5°", "75", "Prendina", "", "28,00"),
            ("Cabernet Alto Mincio La Pietra", "14°", "75", "Tenuta Maddalena", "", "18,00"),
            ("Garda Merlot Il Cervo", "13,5°", "75", "Tenuta Maddalena", "", "16,00"),
            ("Rosso Alto Mincio Piume Rosse", "14,5°", "75", "Tenute Maddalena", "", "44,00"),
            ("Botticino Ulivi", "13°", "75", "Noventa", "", "17,00"),
            ("Botticino Pia del la Tesa", "13,5°", "75", "Noventa", "", "28,00"),
            ("Botticino Gobbio", "13,5°", "75", "Noventa", "", "40,00"),
            ("Garda Groppello Lucone", "12,5°", "75", "Tenute del Garda", "", "15,00"),
        ]),
        ("Toscana", [
            ("Bolgheri Ruit Hora", "14,5°", "75", "Caccia al Piano", "7,50", "24,00"),
            ("Bolgheri Superiore", "14,5°", "75", "Caccia al Piano", "", "70,00"),
            ("Rosso di Montalcino", "14°", "75", "Lambardi", "", "25,00"),
            ("Brunello di Montalcino", "14,5°", "75", "Lambardi", "", "59,00"),
            ("Chianti classico", "14°", "75", "Castello di Radda", "6,00", "17,00"),
            ("Grottaia", "13,5°", "75", "Caccia al Piano", "", "16,00"),
        ]),
        ("Lazio", [
            ("Tellus", "14°", "75", "Cotarella", "", "13,00"),
            ("Montiano 2018", "14,5°", "75", "Cotarella", "", "55,00"),
        ]),
        ("Abruzzo", [
            ("Montepulciano La Regia specula", "13,5°", "75", "Orlando Pucci Ponn", "", "12,00"),
        ]),
        ("Umbria", [
            ("Rosso Bastardo", "13,5°", "75", "Cesarini Sartori", "", "13,00"),
            ("Benozzo", "14°", "75", "Cesarini Sartori", "", "17,00"),
            ("Sagrantino di Montefalco Villarode", "15°", "75", "Cesarini Sartori", "", "24,00"),
            ("Sagrantino di Montefalco 2003", "13,5°", "75", "Cesarini Sartori", "", "85,00"),
            ("Merlò", "14°", "75", "Cesarini Sartori", "", "23,00"),
        ]),
        ("Puglia", [
            ("Primitivo Mammamè", "15°", "75", "Mastronardi", "", "19,00"),
        ]),
        ("Campania", [
            ("Aglianico Riserva Sannio Arcano", "14°", "75", "Terre Stregate", "", "31,00"),
        ]),
        ("Sicilia", [
            ("Nero d’Avola base Feud’O Rosso", "13,5°", "75", "Gambino", "", "14,00"),
            ("Etna Rosso Superiore Tifeo", "13,5°", "75", "Gambino", "", "19,00"),
            ("Nero d’Avola riserva Duvanera", "14,5°", "75", "Gambino", "", "18,00"),
        ]),
    ]),
]

CITAZIONI = {
    1: ("Il vino è la poesia della terra.", "Mario Soldati"),
    2: ("La vita è troppo breve per bere vini mediocri.", "Johann Wolfgang von Goethe"),
}


# --------------------------------------------------------------------------
# Impaginazione
# --------------------------------------------------------------------------

def prezzo(valore):
    if not valore:
        return ""
    return f'<span class="e">€</span>&nbsp;{valore}'


def righe(titolo_sezione, regioni):
    out = []
    if titolo_sezione:
        out.append(
            '<tr class="sec"><td colspan="7"><div class="secwrap">'
            f'<div class="seclabel">{html.escape(titolo_sezione)}</div>'
            '<svg class="wave" viewBox="0 0 600 12" preserveAspectRatio="none" '
            'aria-hidden="true"><path d="M0 6 C 50 0, 100 12, 150 6 C 200 0, 250 12, 300 6 '
            'C 350 0, 400 12, 450 6 C 500 0, 550 12, 600 6" '
            'fill="none" stroke="#c9a98f" stroke-width="0.6" '
            'vector-effect="non-scaling-stroke"/>'
            '<circle cx="1.6" cy="6" r="1.4" fill="#943634" opacity=".45"/>'
            '<circle cx="598.4" cy="6" r="1.4" fill="#943634" opacity=".45"/>'
            "</svg>"
            "</div></td></tr>"
        )
    for regione, vini in regioni:
        for i, (nome, gradi, cl, cantina, bicchiere, asporto) in enumerate(vini):
            reg = f'<span class="reg">{html.escape(regione)}</span>' if i == 0 else ""
            out.append(
                "<tr>"
                f'<td class="c-reg">{reg}</td>'
                f'<td class="c-nm">{html.escape(nome)}</td>'
                f'<td class="c-deg">{gradi}</td>'
                f'<td class="c-cl">{cl}</td>'
                f'<td class="c-casa">{html.escape(cantina)}</td>'
                f'<td class="c-bic">{prezzo(bicchiere)}</td>'
                f'<td class="c-asp">{prezzo(asporto)}</td>'
                "</tr>"
            )
    return "\n".join(out)


def pagina(numero, titolo, sottotitolo, sezioni, citazione):
    testo, autore = citazione
    corpo = corpo_sezioni(sezioni)
    return f"""
<section class="page p{numero}">
  <img class="acquerello" src="acquerello-vino.png" alt="Osteria dal Penna">

  <div class="marchio" aria-hidden="true">
    <span>Osteria</span><span>dal</span><span>Penna</span>
  </div>

  <svg class="tralcio" viewBox="0 0 14 200" aria-hidden="true">
    <path d="M7 0 C 1.8 16, 12.2 32, 7 48 C 1.8 64, 12.2 80, 7 96
             C 1.8 112, 12.2 128, 7 144 C 1.8 160, 12.2 176, 7 200"
          fill="none" stroke="#943634" stroke-width="0.45" stroke-linecap="round"/>
    <g fill="#943634" opacity=".85">
      <ellipse cx="10.8" cy="32" rx="2.1" ry="0.85" transform="rotate(-32 10.8 32)"/>
      <ellipse cx="3.2" cy="80" rx="2.1" ry="0.85" transform="rotate(32 3.2 80)"/>
      <ellipse cx="10.8" cy="128" rx="2.1" ry="0.85" transform="rotate(-32 10.8 128)"/>
      <ellipse cx="3.2" cy="176" rx="2.1" ry="0.85" transform="rotate(32 3.2 176)"/>
    </g>
  </svg>

  <header class="testata">
    <div class="occhiello">Enoteca</div>
    <h1>{titolo}<em>{sottotitolo}</em></h1>
    <div class="sotto">Autunno 2026</div>
    <svg class="ghirigori" viewBox="0 0 320 26" aria-hidden="true">
      <path d="M2 15 C 32 2, 62 24, 92 13 C 122 2, 152 24, 182 13
               C 212 2, 242 24, 272 13 C 294 5, 308 8, 318 12"
            fill="none" stroke="#943634" stroke-width="0.8" stroke-linecap="round"/>
      <circle cx="318" cy="12" r="1.5" fill="#943634"/>
      <circle cx="310" cy="8" r="0.9" fill="#943634" opacity=".55"/>
    </svg>
  </header>

  <div class="corpo">
    <table>
      <colgroup>
        <col class="w-reg"><col class="w-nm"><col class="w-deg"><col class="w-cl">
        <col class="w-casa"><col class="w-bic"><col class="w-asp">
      </colgroup>
      <thead>
        <tr>
          <th class="c-reg"></th>
          <th class="c-nm"></th>
          <th class="c-deg">&deg;</th>
          <th class="c-cl">cl</th>
          <th class="c-casa">Casa</th>
          <th class="c-bic">Bicchiere</th>
          <th class="c-asp">Asporto</th>
        </tr>
      </thead>
      <tbody>
{corpo}
      </tbody>
    </table>
  </div>

  <footer class="piede">
    <svg class="onda" viewBox="0 0 420 14" aria-hidden="true">
      <path d="M0 7 C 35 0, 70 14, 105 7 C 140 0, 175 14, 210 7
               C 245 0, 280 14, 315 7 C 350 0, 385 14, 420 7"
            fill="none" stroke="#c9a98f" stroke-width="0.7"
            vector-effect="non-scaling-stroke"/>
      <circle cx="210" cy="7" r="1.6" fill="#943634"/>
    </svg>
    <p class="cit">&ldquo;{testo}&rdquo;<span class="autore">{autore}</span></p>
  </footer>

  <div class="numero">{numero}</div>
</section>
"""


def corpo_sezioni(sezioni):
    """Le sezioni possono essere piu' di una: le concateno in un unico tbody."""
    return "\n".join(righe(titolo, regioni) for titolo, regioni in sezioni)


CSS = """
@page { size: 210mm 297mm; margin: 0; }

* { box-sizing: border-box; }

html, body { margin: 0; padding: 0; }

body {
  font-family: "Garamond", "Book Antiqua", serif;
  color: #2a211c;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}

.page {
  position: relative;
  width: 210mm;
  height: 297mm;
  overflow: hidden;
  /* sfondo identico su entrambe le facciate */
  background: #f7efe2;
  page-break-after: always;
  break-after: page;
}
.page:last-child { page-break-after: auto; break-after: auto; }

/* ---- acquerello ---- */
.acquerello {
  position: absolute;
  left: 3mm;
  top: 1mm;
  width: 56mm;
  opacity: .92;
}

/* ---- marchio ---- */
.marchio {
  position: absolute;
  left: 12mm;
  top: 24mm;
  width: 57mm;
  text-align: center;
  font-family: "Bernard MT Condensed", "Book Antiqua", serif;
  font-size: 25pt;
  line-height: 1.03;
  letter-spacing: .03em;
  text-transform: uppercase;
  color: #9a9b9b;
}
.marchio span { display: block; }

/* ---- tralcio ---- */
.tralcio {
  position: absolute;
  left: 1.5mm;
  top: 72mm;
  width: 12mm;
  height: 200mm;
  opacity: .75;
}

/* ---- testata ---- */
.testata {
  position: absolute;
  left: 80mm;
  right: 12mm;
  top: 11mm;
  text-align: right;
}
.occhiello {
  font-family: "Garamond", serif;
  font-size: 5pt;
  letter-spacing: .30em;
  text-transform: uppercase;
  color: #8a7461;
}
h1 {
  margin: 3.2mm 0 0;
  font-family: "Baskerville Old Face", serif;
  font-weight: normal;
  font-size: 16pt;
  line-height: 1.06;
  color: #943634;
  letter-spacing: .005em;
}
h1 em {
  display: block;
  font-style: italic;
  font-size: 18pt;
}
.sotto {
  margin-top: 2.8mm;
  font-family: "Garamond", serif;
  font-style: italic;
  font-size: 6.5pt;
  letter-spacing: .16em;
  color: #8a7461;
}
.ghirigori {
  display: block;
  width: 60mm;
  height: 4mm;
  margin: 1.8mm 0 0 auto;
}

/* ---- tabella ---- */
.corpo {
  position: absolute;
  left: 12mm;
  top: 56mm;
  width: 186mm;
}

table {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
}
.w-reg  { width: 25mm; }
.w-nm   { width: 68mm; }
.w-deg  { width: 11mm; }
.w-cl   { width: 8mm; }
.w-casa { width: 36mm; }
.w-bic  { width: 18mm; }
.w-asp  { width: 20mm; }

th, td {
  padding: 0;
  font-weight: normal;
  vertical-align: middle;
  line-height: 1;
}

thead th {
  font-family: "Garamond", serif;
  font-size: 6pt;
  letter-spacing: .10em;
  text-transform: uppercase;
  color: #a08a76;
  padding-bottom: 1.4mm;
  border-bottom: 0.4pt solid #dccab4;
}
thead th.c-bic, thead th.c-asp { color: #943634; }
thead th.c-deg, thead th.c-cl {
  font-size: 5.4pt;
  letter-spacing: .04em;
  text-transform: none;
}
thead th.c-deg { padding-right: 1.4mm; }
thead th.c-cl { padding-right: 2.2mm; }
thead th.c-casa { padding-left: 2.4mm; }
thead th.c-bic { padding-right: 3.2mm; }

tbody tr { height: 4.20mm; }
.p2 tbody tr { height: 4.20mm; }

.c-reg  { text-align: left; }
.c-nm   { text-align: left; }
.c-deg  { text-align: right; padding-right: 1.4mm; }
.c-cl   { text-align: right; padding-right: 2.2mm; }
.c-casa { text-align: left; padding-left: 2.4mm; }
.c-bic  { text-align: right; padding-right: 3.2mm; }
.c-asp  { text-align: right; }

td.c-nm {
  font-size: 9.5pt;
  font-weight: bold;
  letter-spacing: .008em;
  color: #241c18;
}
td.c-deg, td.c-cl {
  font-size: 8.7pt;
  color: #6f5d4e;
}
td.c-casa {
  font-style: italic;
  font-size: 9pt;
  letter-spacing: .015em;
  color: #7d6a5a;
}
td.c-bic, td.c-asp {
  font-family: "Garamond", serif;
  font-size: 9.3pt;
  font-weight: normal;
  color: #943634;
}
.e { font-size: .84em; opacity: .85; }

.reg {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  left: 0;
  white-space: nowrap;
  font-family: "Garamond", serif;
  font-style: italic;
  font-size: 10.2pt;
  line-height: 1;
  color: #943634;
  letter-spacing: .01em;
}
td.c-reg { position: relative; }

/* ---- separatori di sezione ---- */
tr.sec { height: 6mm; }
tr.sec td { padding: 0; }
.secwrap {
  height: 6mm;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}
.seclabel {
  font-family: "Baskerville Old Face", serif;
  font-size: 7pt;
  line-height: 1;
  letter-spacing: .30em;
  margin-right: -.30em;
  text-transform: uppercase;
  color: #943634;
}
.secwrap .wave {
  display: block;
  width: 100%;
  height: 2mm;
  margin-top: .4mm;
}

/* ---- piede ---- */
.piede {
  position: absolute;
  left: 32mm;
  right: 32mm;
  bottom: 9mm;
  text-align: center;
}
.piede .onda { display: block; width: 100%; height: 4mm; }
.cit {
  margin: 1.4mm 0 0;
  font-style: italic;
  font-size: 6.6pt;
  color: #8a7461;
  letter-spacing: .015em;
}
.autore {
  display: block;
  margin-top: .8mm;
  font-size: 5.4pt;
  font-style: normal;
  letter-spacing: .18em;
  text-transform: uppercase;
  color: #a8927e;
}

.numero {
  position: absolute;
  right: 12mm;
  bottom: 6mm;
  font-family: "Garamond", serif;
  font-style: italic;
  font-size: 6pt;
  color: #b09a86;
}
"""


def build_html():
    p1 = pagina(1, "Lista vini ", "bianchi e rosati", PAGINA_1, CITAZIONI[1])
    p2 = pagina(2, "Lista vini ", "rossi", PAGINA_2, CITAZIONI[2])
    doc = f"""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Lista Vini Enoteca &mdash; Autunno 2026</title>
<style>{CSS}</style>
</head>
<body>
{p1}
{p2}
</body>
</html>
"""
    OUTPUT_HTML.write_text(doc, encoding="utf-8")
    print("Creato:", OUTPUT_HTML)


def build_pdf():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(OUTPUT_HTML.as_uri())
        page.wait_for_timeout(400)
        page.pdf(
            path=str(OUTPUT_PDF),
            width="210mm",
            height="297mm",
            print_background=True,
            margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
            prefer_css_page_size=True,
        )
        browser.close()

    # metadati del PDF
    import pymupdf

    doc = pymupdf.open(OUTPUT_PDF)
    doc.set_metadata({
        "title": "Lista Vini Enoteca - Autunno 2026",
        "author": "Osteria dal Penna",
        "subject": "Carta dei vini - Enoteca",
    })
    doc.saveIncr()
    doc.close()
    print("Creato:", OUTPUT_PDF)


if __name__ == "__main__":
    build_html()
    build_pdf()
