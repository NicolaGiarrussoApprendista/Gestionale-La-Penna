# -*- coding: utf-8 -*-
"""Genera lista-vini.html dal JSON estratto dal .docx (testi verbatim)."""
import json, html, io, os

HERE = os.path.dirname(os.path.abspath(__file__))
WINES = json.load(open(os.path.join(HERE, ".src", "wines.json"), encoding="utf-8"))

POUR = """      <svg class="orn pour{suffix}" viewBox="117 27 139 177" aria-hidden="true">
        <g transform="translate(177.1,54.3) rotate(102) scale(1.22) translate(-20,-50)">
          <path fill="#B41C4B" d="M15.4 3.5H24.6V13.2C24.6 17.4 25 20.6 26.4 23.8C28.8 29 32 33.6 32 41.2V92.4C32 95 30.4 96.6 27.8 96.6H12.2C9.6 96.6 8 95 8 92.4V41.2C8 33.6 11.2 29 13.6 23.8C15 20.6 15.4 17.4 15.4 13.2Z"/>
          <rect fill="#E4829D" x="15.6" y="3.6" width="8.8" height="9"/>
          <rect fill="#FBF7EC" x="15.6" y="12.9" width="8.8" height="1.2"/>
          <rect fill="#FBF7EC" x="10.8" y="55" width="18.4" height="20" rx="1.2"/>
          <rect fill="#E4829D" x="13.2" y="59.6" width="13.6" height="1.4"/>
          <rect fill="#E4829D" x="13.2" y="63.6" width="13.6" height="1.4"/>
          <rect fill="#E4829D" x="13.2" y="67.6" width="8.4" height="1.4"/>
        </g>
        <path fill="none" stroke="#B41C4B" stroke-width="3.4" stroke-linecap="round"
              d="M232.6 69C233.8 77 232 83 232.1 90"/>
        <g transform="translate(212,86) scale(1.35) translate(-3.5,-3.5)">
          <path fill="#B41C4B" d="M5 7.2Q5 4.6 7.6 4.6H32.4Q35 4.6 35 7.2C35 26 29.4 45 20 45C10.6 45 5 26 5 7.2Z"/>
          <path fill="#E4829D" d="M8.2 22.8C9.6 25.7 14 27.7 20 27.7C26 27.7 30.4 25.7 31.8 22.8C31.4 33.4 26.6 42.4 20 42.4C13.4 42.4 8.6 33.4 8.2 22.8Z"/>
          <rect fill="#B41C4B" x="18.6" y="43" width="2.8" height="36"/>
          <ellipse fill="#B41C4B" cx="20" cy="84" rx="11.5" ry="5.5"/>
        </g>
      </svg>"""

DEFS = (POUR.format(suffix="") +
        '\n      <img class="brand-logo" src="logo-src/logo.png" alt="Osteria dal Penna">\n' +
        POUR.format(suffix=" mirror"))

MAST = """  <header class="masthead">
    <div class="brand-lockup">
%s
    </div>
    <div class="brand-rule"></div>
    <div class="season">Men&ugrave; d&rsquo;Autunno 2026</div>
  </header>""" % DEFS

rows = []
prev = None
for w in WINES:
    new_group = w["region"] != prev
    prev = w["region"]
    cls = "row first" if new_group else "row"
    rows.append(
        f'      <div class="{cls}">'
        f'<span class="reg">{html.escape(w["region"]) if new_group else ""}</span>'
        f'<span class="nome">{html.escape(w["name"])}</span>'
        f'<span class="deg">{html.escape(w["deg"])}</span>'
        f'<span class="cl">{html.escape(w["cl"])}</span>'
        f'<span class="casa">{html.escape(w["casa"])}</span>'
        f'<span class="glass">{html.escape(w["glass"])}</span>'
        f'<span class="bottle">{html.escape(w["bottle"])}</span>'
        f'</div>'
    )
ROWS = "\n".join(rows)

DOC = r"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<title>Osteria dal Penna &mdash; Lista Vini Rossi</title>
<link rel="stylesheet" href="fonts2.css">
<style>
  :root{
    --paper:#FBF7EC;
    --ink:#241F1B;
    --muted:#6B6055;
    --gold:#A98A54;
    --wine:#6B2230;
    --hair:rgba(60,50,40,.30);
  }
  *{box-sizing:border-box}
  html,body{margin:0;padding:0;background:#e8e2d6}
  body{font-family:'EB Garamond',Georgia,serif;color:var(--ink);
       -webkit-font-smoothing:antialiased;font-variant-ligatures:common-ligatures}
  .page{
    position:relative;
    width:210mm;height:297mm;
    background:var(--paper);
    overflow:hidden;
    display:flex;flex-direction:column;
    padding:11.6mm 12mm 12mm;
  }
  @media screen{ .page + .page{margin-top:10mm} }
  /* La doppia cornice oro non è disegnata qui: viene tracciata nel PDF
     dallo script render-listavini.py, a coordinate esatte, così da
     risultare perfettamente centrata sulla pagina A4 (i bordi CSS
     verrebbero agganciati al pixel e spostati di ~0,13 mm). */

  /* ---------- testata ---------- */
  .masthead{text-align:center;margin:0 0 0}
  .brand-lockup{position:relative;line-height:0}
  .brand-lockup .brand-logo{
    display:block;width:24mm;height:auto;margin:0 auto;
    position:relative;z-index:1;
  }
  .orn{position:absolute;bottom:0;display:block}
  .orn.pour{width:13.9mm;height:17.7mm;right:calc(50% + 15.5mm)}
  .orn.pour.mirror{right:auto;left:calc(50% + 15.5mm);transform:scaleX(-1)}
  .brand-rule{
    width:37.4mm;height:0;margin:2.9mm auto 0;
    border-top:0.6pt solid var(--gold);
    position:relative;
  }
  .brand-rule::after{
    content:"";position:absolute;left:50%;top:-1.4pt;
    width:2.86mm;height:2.86mm;margin-left:-1.43mm;
    border:0.5pt solid var(--gold);background:var(--paper);
    transform:rotate(45deg);
  }
  .season{
    font:italic 400 9.24pt/1 'Cormorant Garamond',serif;
    letter-spacing:.16em;color:var(--muted);
    margin:3.1mm 0 0;text-indent:.16em;
  }

  h1.facciata{
    font:500 23pt/1 'Cormorant Garamond',serif;
    letter-spacing:.09em;text-align:center;
    color:var(--wine);
    margin:5.4mm 0 0;text-transform:uppercase;text-indent:.09em;
  }

  /* ---------- tabella ---------- */
  .table{
    margin:6.2mm 0 6.4mm;
    display:flex;flex-direction:column;
    flex:1 1 auto;
  }
  .thead{
    display:grid;
    grid-template-columns:{COLS};
    column-gap:0;
    align-items:end;
    padding:0 0 1.55mm;
    border-bottom:0.5pt solid rgba(169,138,84,.62);
  }
  .thead span{
    font:600 6.9pt/1 'EB Garamond',serif;
    letter-spacing:.16em;text-transform:uppercase;
    color:var(--wine);
  }
  .thead .deg,.thead .cl,.thead .glass,.thead .bottle{text-align:right}
  .thead .cl{letter-spacing:.14em;padding-right:1.6mm;margin-right:-.14em}
  .thead .glass,.thead .bottle{margin-right:-.16em}
  .thead .deg{letter-spacing:.06em}
  .thead .casa{padding-left:2.2mm}
  .thead .glass{padding-right:2.6mm}

  .rows{display:flex;flex-direction:column;flex:1 1 auto}
  .row{
    display:grid;
    grid-template-columns:{COLS};
    column-gap:0;align-items:baseline;
    flex:1 1 0;
    min-height:3.35mm;
  }
  .row.first{border-top:0.35pt solid rgba(169,138,84,.30)}
  .row.first .reg,.row.first .nome{padding-top:0.75mm}
  .reg{
    font:500 7.05pt/1 'EB Garamond',serif;
    letter-spacing:.155em;text-transform:uppercase;
    color:var(--wine);
  }
  .reg{white-space:nowrap}
  .nome{
    font:600 9.15pt/1.06 'Cormorant Garamond',serif;
    letter-spacing:.004em;
    padding-right:2.4mm;
  }
  .deg,.cl{
    font:italic 400 7.5pt/1 'EB Garamond',serif;
    color:var(--muted);text-align:right;
  }
  .cl{padding-right:1.6mm}
  .casa{
    font:italic 400 7.7pt/1 'EB Garamond',serif;
    color:var(--muted);
    padding-left:2.2mm;padding-right:2mm;
  }
  .glass,.bottle{
    font:500 8.55pt/1 'Cormorant Garamond',serif;
    font-variant-numeric:oldstyle-nums;
    text-align:right;white-space:nowrap;
  }
  .glass{color:var(--muted);padding-right:2.6mm}

  /* ---------- piede ---------- */
  .page-no{
    position:absolute;bottom:8.9mm;left:0;right:0;
    text-align:center;
    font:400 6.6pt/1 'EB Garamond',serif;
    letter-spacing:.3em;color:rgba(107,96,85,.65);text-indent:.3em;
  }

  /* ---------- pagina II ---------- */
  .phrases{
    flex:1 1 auto;display:flex;flex-direction:column;
    justify-content:center;text-align:center;
    padding:0 6mm 4mm;
  }
  .entry-word{
    font:500 41pt/1 'Cormorant Garamond',serif;
    letter-spacing:.05em;color:var(--wine);text-indent:.05em;
    margin:0;
  }
  .entry-gram{
    font:italic 400 8.7pt/1 'EB Garamond',serif;
    color:var(--muted);letter-spacing:.12em;
    margin:3.4mm 0 0;display:flex;justify-content:center;gap:3.2mm;
  }
  .entry-gram span:last-child{margin-right:-.12em}
  .entry-def{
    font:italic 400 15.2pt/1.34 'Cormorant Garamond',serif;
    color:var(--ink);
    margin:5.2mm auto 0;max-width:132mm;
    text-wrap:balance;
  }
  .rule{
    width:26mm;height:0;margin:8.4mm auto 0;
    border-top:0.5pt solid rgba(169,138,84,.7);
    position:relative;
  }
  .rule::after{
    content:"";position:absolute;left:50%;top:-1.2pt;
    width:2.2mm;height:2.2mm;margin-left:-1.1mm;
    border:0.45pt solid var(--gold);background:var(--paper);
    transform:rotate(45deg);
  }
  .quote{
    font:italic 400 13.4pt/1.42 'Cormorant Garamond',serif;
    color:var(--ink);
    margin:8.4mm auto 0;max-width:136mm;
    text-wrap:balance;
  }
  .quote.tight{margin-top:7.6mm}
  .attr{
    font:400 7.3pt/1 'EB Garamond',serif;
    letter-spacing:.17em;text-transform:uppercase;text-indent:.17em;
    color:var(--muted);
    margin:3.3mm 0 0;
  }
  .punch{
    font:500 12.4pt/1.3 'Cormorant Garamond',serif;
    letter-spacing:.19em;text-transform:uppercase;text-indent:.19em;
    color:var(--wine);
    margin:7.2mm 0 0;
  }
  .sep{
    color:var(--gold);
    font-size:5.4pt;letter-spacing:0;
    margin:7.4mm 0 0;line-height:1;
  }
  .wpgn{
    font:italic 400 15.6pt/1.36 'Cormorant Garamond',serif;
    color:var(--ink);
    margin:7.4mm auto 0;max-width:140mm;
    text-wrap:balance;
  }
  .endmark{
    margin:8.2mm auto 0;display:flex;align-items:center;justify-content:center;gap:2.6mm;
  }
  .endmark i{display:block;width:12mm;height:0;border-top:0.4pt solid rgba(169,138,84,.6)}
  .endmark b{display:block;width:1.8mm;height:1.8mm;border:0.45pt solid var(--gold);transform:rotate(45deg)}

  @media print{
    html,body{background:var(--paper)}
    .page{margin:0 !important;break-after:page;page-break-after:always}
    .page:last-child{break-after:auto;page-break-after:auto}
    *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
  }
  @page{size:210mm 297mm;margin:0}
</style>
</head>
<body>

<!-- ================= PAGINA I &mdash; LISTA VINI ================= -->
<section class="page" id="vini">
__MAST__
  <h1 class="facciata">Lista Vini Rossi</h1>

  <div class="table">
    <div class="thead">
      <span class="reg"></span><span class="nome"></span><span class="deg">&deg;</span><span class="cl">cl</span><span class="casa">Casa</span><span class="glass">Bicchiere</span><span class="bottle">Bottiglia</span>
    </div>
    <div class="rows">
__ROWS__
    </div>
  </div>

  <div class="page-no">I</div>
</section>

<!-- ================= PAGINA II &mdash; FRASI ================= -->
<section class="page" id="frasi">
__MAST__
  <div class="phrases">
    <p class="entry-word">Vino</p>
    <p class="entry-gram"><span>/vi-no/</span><span>sostantivo maschile</span></p>
    <p class="entry-def">&ldquo;Pozione magica che trasorma le persone in esseri pi&ugrave; attraenti e le idee stupide in idee geniali&rdquo;</p>

    <div class="rule"></div>

    <p class="quote">Il Vino eleva l&rsquo;anima e i pensieri; le inquietudini si allontanano dal cuore dell&rsquo;uomo.</p>
    <p class="attr">Pindaro (518 A.C. &ndash; 438 A.C.)</p>

    <p class="sep">&#9670;</p>

    <p class="wpgn">L&rsquo;Acqua &egrave; un bene prezioso. Non sprecarla!</p>
    <p class="punch">Bevi Vino!</p>

    <p class="sep">&#9670;</p>

    <p class="quote tight">Mi hanno sempre fatto credere che per essere felice bastasse l&rsquo;amore, poi ho assaggiato il Vino!</p>

    <p class="sep">&#9670;</p>

    <p class="quote tight">La vita &egrave; davvero strana: un momento sei felice, un attimo dopo &egrave; finito il Vino!</p>

    <div class="endmark"><i></i><b></b><i></i></div>
  </div>

  <div class="page-no">II</div>
</section>

</body>
</html>
"""

COLS = "23mm 65mm 10.5mm 8mm 36.5mm 21.5mm 21.5mm"
DOC = DOC.replace("{COLS}", COLS).replace("{HEAD_GRID}", "")
DOC = DOC.replace("__MAST__", MAST).replace("__ROWS__", ROWS)

open(os.path.join(HERE, "lista-vini.html"), "w", encoding="utf-8").write(DOC)
print("scritto lista-vini.html")
