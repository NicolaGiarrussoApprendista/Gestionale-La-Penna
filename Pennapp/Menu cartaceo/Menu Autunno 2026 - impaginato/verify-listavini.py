# -*- coding: utf-8 -*-
"""Verifica del PDF: pagine, testi verbatim, centratura, allineamenti, margini."""
import json, os, re, sys, unicodedata
import pymupdf as fitz
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "Lista Vini Rossi - Osteria dal Penna.pdf")
if not os.path.isabs(PDF):
    PDF = os.path.join(HERE, PDF)
WINES = json.load(open(os.path.join(HERE, ".src", "wines.json"), encoding="utf-8"))
PT2MM = 25.4 / 72
fails = []

doc = fitz.open(PDF)
print(f"pagine: {len(doc)}")
if len(doc) != 2:
    fails.append("numero pagine != 2")
for p in doc:
    r = p.rect
    print(f"  p{p.number+1}: {r.width*PT2MM:.3f} x {r.height*PT2MM:.3f} mm")
    if abs(r.width - 595.276) > 0.6 or abs(r.height - 841.89) > 0.6:
        fails.append(f"formato p{p.number+1} non A4")

def norm(s):
    s = unicodedata.normalize("NFC", s)
    s = s.replace("\u00ad", "").replace("\u2019", "'").replace("\u2018", "'")
    s = re.sub(r"\s+", "", s).lower()
    return s

# ---------------- pagina 1: ogni riga vino ----
page1 = doc[0]
words = page1.get_text("words")
rowlist = []
for w in sorted(words, key=lambda w: (round(w[1], 1), w[0])):
    placed = False
    cy = (w[1] + w[3]) / 2
    for r in rowlist:
        if abs(r[0] - cy) < 1.2:
            r[1].append(w); r[3].append(cy); r[0] = sum(r[3]) / len(r[3])
            placed = True; break
    if not placed:
        rowlist.append([cy, [w], None, [cy]])
rowlist.sort(key=lambda r: r[0])
rows_txt = []
for r in rowlist:
    ws = sorted(r[1], key=lambda w: w[0])
    rows_txt.append((r[0], norm(" ".join(w[4] for w in ws)), ws))
print(f"righe di testo pagina 1: {len(rows_txt)}")

for w in WINES:
    nm = norm(w["name"])
    cands = [r for r in rows_txt if nm in r[1]]
    if not cands:
        fails.append(f"nome non trovato: {w['name']}")
        continue
    # scelgo la riga che contiene tutti i campi (evita i nomi che sono prefisso di altri)
    hit = None
    for r in cands:
        if all(norm(w[k]) in r[1] for k in ("deg", "cl", "casa", "bottle") if w[k]):
            hit = r; break
    if hit is None:
        hit = cands[0]
        fails.append(f"riga incompleta per {w['name']}: {hit[1][:100]!r}")
    for key, lab in (("deg", "gradazione"), ("cl", "cl"), ("casa", "casa"),
                     ("bottle", "bottiglia")):
        o = norm(w[key])
        if o and o not in hit[1]:
            fails.append(f"{lab} non nella riga di {w['name']}: {w[key]!r} -> {hit[1][:90]!r}")

# ---------------- pagina 2 ----
p2 = norm(doc[1].get_text())
PHRASES = [
    "vino", "/vi-no/", "sostantivomaschile",
    "pozionemagicachetrasormalepersoneinesseripiùattraentieleideestupideinideegeniali",
    "ilvinoeleva l'anima e i pensieri; le inquietudini si allontanano dal cuore dell'uomo.".replace(" ", ""),
    "pindaro(518a.c.–438a.c.)",
    "l'acqua è un bene prezioso. non sprecarla!".replace(" ", ""),
    "bevi vino!".replace(" ", ""),
    "mi hanno sempre fatto credere che per essere felice bastasse l'amore, poi ho assaggiato il vino!".replace(" ", ""),
    "la vita è davvero strana: un momento sei felice, un attimo dopo è finito il vino!".replace(" ", ""),
]
for ph in PHRASES:
    if norm(ph) not in p2:
        fails.append(f"testo mancante pagina 2: {ph!r}")

# ---------------- centratura orizzontale dei blocchi ----------------
for pno, p in enumerate(doc, 1):
    W = p.rect.width
    print(f"-- pagina {pno}: centratura blocchi (scarto centro, mm)")
    for b in p.get_text("dict")["blocks"]:
        if b["type"] != 0: continue
        txt = " ".join(s["text"] for l in b["lines"] for s in l["spans"]).strip()
        if not txt: continue
        if pno == 1 and ("BICCHIERE" in txt.upper().replace(" ", "") or txt.upper().replace(" ", "").startswith("°CL")):
            continue  # riga di intestazione colonne: allineata a sinistra per scelta
        r = fitz.Rect(b["bbox"])
        shift = ((r.x0 + r.x1) / 2 - W / 2) * PT2MM
        # tolleranza: tracking residuo
        if abs(shift) > 0.5:
            fails.append(f"p{pno} blocco fuori asse {shift:+.2f} mm: {txt[:50]!r}")
        print(f"   {shift:+6.2f}  {txt[:60]!r}")

# ---------------- cornice: geometria vettoriale ----------------
for pno, p in enumerate(doc, 1):
    W, H = p.rect.width, p.rect.height
    # solo i tratti (le campiture carta a tutta pagina non sono cornici)
    rects = [d["rect"] for d in p.get_drawings()
             if d.get("color") and d["rect"].width * PT2MM > 190]
    print(f"-- pagina {pno}: cornici vettoriali")
    if len(rects) != 2:
        fails.append(f"p{pno}: {len(rects)} cornici (attese 2)")
    for r in rects:
        print(f"   x {r.x0*PT2MM:7.3f}-{r.x1*PT2MM:7.3f}  y {r.y0*PT2MM:7.3f}-{r.y1*PT2MM:7.3f}"
              f"  (margini {r.x0*PT2MM:.3f} / {(W-r.x1)*PT2MM:.3f}  |  {(H-r.y1)*PT2MM:.3f})")
        if abs(r.x0 - (W - r.x1)) > 0.02 or abs(r.y0 - (H - r.y1)) > 0.02:
            fails.append(f"p{pno} cornice asimmetrica: x0={r.x0*PT2MM:.3f} dx={ (W-r.x1)*PT2MM:.3f}"
                         f" y0={r.y0*PT2MM:.3f} dy={(H-r.y1)*PT2MM:.3f}")

# ---------------- allineamenti colonne (destre prezzi) ----------------
def right_edges(p):
    out = []
    for w in p.get_text("words"):
        out.append((w[3], w[2], w[4]))
    return out

# ---------------- margini / inchiostro ----------------
for pno, p in enumerate(doc, 1):
    pix = p.get_pixmap(dpi=200, colorspace=fitz.csRGB)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype(int)
    paper = np.array([251, 247, 236])
    ink = (np.abs(a - paper).sum(2) > 24)
    ys, xs = np.where(ink)
    mm = 25.4 / 200
    L, R = xs.min()*mm, (pix.width-1-xs.max())*mm
    T, B = ys.min()*mm, (pix.height-1-ys.max())*mm
    print(f"-- inchiostro p{pno}: margini L={L:.2f} R={R:.2f} T={T:.2f} B={B:.2f} mm")
    if abs(L-R) > 0.3: fails.append(f"p{pno} cornice non centrata: L={L:.2f} R={R:.2f}")
    if abs(T-B) > 0.3: fails.append(f"p{pno} cornice non centrata: T={T:.2f} B={B:.2f}")

fonts = sorted({(f[3], f[1]) for p in doc for f in p.get_fonts()})
print("font incorporati:", fonts)
for name, _ in fonts:
    if not any(k in name for k in ("Cormorant", "EBGaramond")):
        fails.append(f"font inatteso: {name}")

print()
if fails:
    print(f"PROBLEMI ({len(fails)}):")
    for f in fails[:40]: print("  -", f)
    sys.exit(1)
print("OK: nessun problema rilevato")
