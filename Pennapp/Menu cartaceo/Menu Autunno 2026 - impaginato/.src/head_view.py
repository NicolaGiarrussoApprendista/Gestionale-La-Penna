# -*- coding: utf-8 -*-
"""Vista d'insieme della testata (logo + ornamenti) in ASCII, proporzioni reali."""
import sys, os
import numpy as np
import pymupdf as fitz

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "Lista Vini Rossi - Osteria dal Penna (nuovo).pdf")
if not os.path.isabs(PDF):
    PDF = os.path.join(HERE, PDF)
P = 25.4 / 72

def raster(page, x0, y0, x1, y1, step=0.40, aspect=2.0):
    dpi = int(25.4 / step)
    clip = fitz.Rect(x0 / P, y0 / P, x1 / P, y1 / P)
    pix = page.get_pixmap(dpi=dpi, clip=clip, colorspace=fitz.csRGB)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3).astype(int)
    ink = a.mean(2) < 225
    mm = 25.4 / dpi
    sx = max(1, int(round(step / mm)))
    sy = max(1, int(round(step * aspect / mm)))
    rows = []
    for y in range(0, pix.height - sy + 1, sy):
        line = ""
        for x in range(0, pix.width - sx + 1, sx):
            v = ink[y:y + sy, x:x + sx].mean()
            line += " " if v < 0.2 else ("." if v < 0.5 else "#")
        rows.append(line.rstrip())
    w = max(len(r) for r in rows)
    print("+" + "-" * (w + 2) + "+")
    for r in rows:
        print("| " + r.ljust(w) + " |")
    print("+" + "-" * (w + 2) + "+")

d = fitz.open(PDF)
print("TESTATA pagina 1: x 72-138 mm, y 11-34 mm (1 carattere = 0.40 mm)")
raster(d[0], 72.0, 11.0, 138.0, 34.0, step=0.40)
