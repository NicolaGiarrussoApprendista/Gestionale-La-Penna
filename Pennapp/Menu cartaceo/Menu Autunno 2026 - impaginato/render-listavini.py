# -*- coding: utf-8 -*-
"""Render + verifica geometrica del PDF A4 (2 pagine)."""
import json, os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "lista-vini.html")
PDF = os.path.join(HERE, "Lista Vini Rossi - Osteria dal Penna.pdf")
RAW = os.path.join(HERE, ".src", "raw.pdf")
MM = 96 / 25.4  # px per mm a 96dpi

JS = r"""
() => {
  const mm = %f;
  const pg = [...document.querySelectorAll('.page')];
  return pg.map(p => {
    const pr = p.getBoundingClientRect();
    const box = el => el ? (r => ({l:(r.left-pr.left)/mm, r:(r.right-pr.left)/mm, t:(r.top-pr.top)/mm, b:(r.bottom-pr.top)/mm, w:r.width/mm, h:r.height/mm}))(el.getBoundingClientRect()) : null;
    const rows = [...p.querySelectorAll('.row')].map(r => {
      const b = r.getBoundingClientRect();
      return {h:b.height/mm, t:(b.top-pr.top)/mm,
              cells:[...r.children].map(c=>({cls:c.className.split(' ')[0], over:c.scrollWidth-c.clientWidth, txt:c.textContent}))};
    });
    const kids = t => [...t.children].map(c=>({cls:c.className, ...box(c)}));
    return {
      i: pg.indexOf(p)+1,
      pageOver: [p.scrollWidth-p.clientWidth, p.scrollHeight-p.clientHeight],
      head: box(p.querySelector('.masthead')),
      title: box(p.querySelector('h1')),
      table: box(p.querySelector('.table')),
      thead: box(p.querySelector('.thead')),
      rowsBox: box(p.querySelector('.rows')),
      pageno: box(p.querySelector('.page-no')),
      phrases: box(p.querySelector('.phrases')),
      logo: box(p.querySelector('.brand-logo')),
      orn: [...p.querySelectorAll('.orn')].map(o => ({cls: o.getAttribute('class'), ...box(o)})),
      blocks: p.querySelector('.phrases') ? kids(p.querySelector('.phrases')) : [],
      headCells: [...p.querySelectorAll('.thead span')].map(s=>({cls:s.className, over:s.scrollWidth-s.clientWidth, w:s.getBoundingClientRect().width/mm, txt:s.textContent})),
      minRow: rows.length? Math.min(...rows.map(r=>r.h)) : null,
      maxRow: rows.length? Math.max(...rows.map(r=>r.h)) : null,
      overflows: rows.flatMap((r,ix)=>r.cells.filter(c=>c.over>0.5).map(c=>({row:ix, cls:c.cls, over:+c.over.toFixed(1), txt:c.txt}))),
    };
  });
}
""" % MM

def fmt(b):
    return f"L={b['l']:7.2f} R={b['r']:7.2f} margini {b['l']:5.2f}/{209.999-b['r']:5.2f}  T={b['t']:7.2f} B={b['b']:7.2f} h={b['h']:6.2f}"

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width": 1200, "height": 1400}, device_scale_factor=2)
    page.goto("file:///" + SRC.replace("\\", "/"))
    page.wait_for_timeout(500)
    page.evaluate("document.fonts.ready.then(()=>1)")
    page.wait_for_timeout(500)
    data = page.evaluate(JS)
    for d in data:
        print(f"=== pagina {d['i']}   overflow={d['pageOver']}")
        for k in ("head", "title", "table", "thead", "rowsBox", "pageno", "phrases"):
            if d.get(k):
                print(f"  {k:8} {fmt(d[k])}")
        if d.get("logo"):
            print(f"  logo     {fmt(d['logo'])}")
        for o in d.get("orn") or []:
            print(f"  {o['cls']:16} {fmt(o)}")
        if d["minRow"]:
            print(f"  righe {len(d['overflows'])} overflow; min {d['minRow']:.2f} max {d['maxRow']:.2f} mm")
        print("  header overflow:", [h for h in d["headCells"] if h["over"] > 0.5])
        print("  celle overflow:", d["overflows"][:6])
        if d["blocks"]:
            print("  blocchi pagina II:")
            for b in d["blocks"]:
                print(f"    {b['cls']:12} {fmt(b)}")
    with open(os.path.join(HERE, ".src", "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    page.pdf(path=RAW, format="A4", print_background=True,
             margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
             prefer_css_page_size=True)
    page.screenshot(path=os.path.join(HERE, ".src", "anteprima-vini.png"), full_page=True)
    browser.close()

# --- normalizzazione A4: contenuto 1:1 e doppia cornice a coordinate esatte ---
import pymupdf as fitz
AW, AH = 595.276, 841.89          # 210 x 297 mm in punti
PT2MM = 25.4 / 72
PAPER = (251 / 255, 247 / 255, 236 / 255)
GOLD = (169 / 255, 138 / 255, 84 / 255)
# (rientro in mm, spessore in pt, opacità) delle due cornici
FRAMES = ((7.0, 0.75, 0.749), (8.6, 0.75, 0.451))

def draw_frames(page):
    for inset_mm, w_pt, op in FRAMES:
        d = inset_mm * 72 / 25.4
        sh = page.new_shape()
        sh.draw_rect(fitz.Rect(d, d, AW - d, AH - d))
        sh.finish(color=GOLD, width=w_pt, stroke_opacity=op, closePath=True)
        sh.commit()

src = fitz.open(RAW)
out = fitz.open()
for p in src:
    np_ = out.new_page(width=AW, height=AH)
    np_.draw_rect(np_.rect, color=None, fill=PAPER, width=0)
    # il contenuto HTML è già impaginato su una tela di 210 mm con margini
    # simmetrici: si inserisce 1:1 in (0,0), senza traslazioni né scalature.
    np_.show_pdf_page(fitz.Rect(0, 0, p.rect.width, p.rect.height), src, p.number,
                      keep_proportion=True, clip=p.rect)
    draw_frames(np_)
out.set_metadata({"title": "Osteria dal Penna - Lista Vini Rossi",
                  "author": "Osteria dal Penna", "subject": "Carta dei vini - Autunno 2026"})
tmp = os.path.join(HERE, ".src", "_out.pdf")
out.save(tmp, garbage=4, deflate=True)
for p in out:
    fr = [d["rect"] for d in p.get_drawings()
          if d.get("color") and 190 < d["rect"].width * PT2MM < 205]
    for r in fr:
        print(f"  p{p.number+1} cornice: L={r.x0*PT2MM:.4f} R={(p.rect.width-r.x1)*PT2MM:.4f}"
              f"  T={r.y0*PT2MM:.4f} B={(p.rect.height-r.y1)*PT2MM:.4f} mm")
out.close(); src.close()

# se il PDF è aperto in un lettore, non si può sovrascrivere: salvo a fianco
try:
    os.replace(tmp, PDF)
except PermissionError:
    alt = PDF.replace(".pdf", " (nuovo).pdf")
    os.replace(tmp, alt)
    PDF = alt
    print("!! Il PDF era aperto in un altro programma: salvato come")
    print("   " + alt)
    print("   Chiudi il vecchio file e rinomina questo, oppure rilancia lo script.")
print("PDF:", PDF, os.path.getsize(PDF), "byte")
