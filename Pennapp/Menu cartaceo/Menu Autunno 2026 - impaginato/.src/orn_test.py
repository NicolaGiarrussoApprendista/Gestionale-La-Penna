# -*- coding: utf-8 -*-
"""Bozza ornamento: bottiglia coricata che versa nel bicchiere (test visivo)."""
import os, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))

BOTTLE = """
  <g transform="translate({bx},{by}) rotate({rot}) scale({s}) translate(-20,-50)">
    <path fill="#B41C4B" d="M15.4 3.5H24.6V13.2C24.6 17.4 25 20.6 26.4 23.8C28.8 29 32 33.6 32 41.2V92.4C32 95 30.4 96.6 27.8 96.6H12.2C9.6 96.6 8 95 8 92.4V41.2C8 33.6 11.2 29 13.6 23.8C15 20.6 15.4 17.4 15.4 13.2Z"/>
    <rect fill="#E4829D" x="15.6" y="3.6" width="8.8" height="9"/>
    <rect fill="#FBF7EC" x="15.6" y="12.9" width="8.8" height="1.2"/>
    <rect fill="#FBF7EC" x="10.8" y="55" width="18.4" height="20" rx="1.2"/>
    <rect fill="#E4829D" x="13.2" y="59.6" width="13.6" height="1.4"/>
    <rect fill="#E4829D" x="13.2" y="63.6" width="13.6" height="1.4"/>
    <rect fill="#E4829D" x="13.2" y="67.6" width="8.4" height="1.4"/>
  </g>"""

GLASS = """
  <g transform="translate({gx},{gy}) scale({gs}) translate(-3.5,-3.5)">
    <path fill="#B41C4B" d="M5 7.2Q5 4.6 7.6 4.6H32.4Q35 4.6 35 7.2C35 26 29.4 45 20 45C10.6 45 5 26 5 7.2Z"/>
    <path fill="#E4829D" d="M8.2 22.8C9.6 25.7 14 27.7 20 27.7C26 27.7 30.4 25.7 31.8 22.8C31.4 33.4 26.6 42.4 20 42.4C13.4 42.4 8.6 33.4 8.2 22.8Z"/>
    <rect fill="#B41C4B" x="18.6" y="43" width="2.8" height="36"/>
    <ellipse fill="#B41C4B" cx="20" cy="84" rx="11.5" ry="5.5"/>
  </g>"""

P = dict(bx=177.1, by=54.3, rot=102, s=1.22, gx=212, gy=86, gs=1.35,
         sx=232.6, sy=69.0, sw=3.4)

def svg(p):
    st = ('<path fill="none" stroke="#B41C4B" stroke-width="%.1f" stroke-linecap="round" '
          'd="M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f"/>' % (
              p["sw"], p["sx"], p["sy"],
              p["sx"] + 1.2, p["sy"] + 8,
              p["sx"] - 0.6, p["sy"] + 14,
              p["sx"] - 0.5, p["sy"] + 21))
    body = (BOTTLE.format(bx=p["bx"], by=p["by"], rot=p["rot"], s=p["s"]) + st +
            GLASS.format(gx=p["gx"], gy=p["gy"], gs=p["gs"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="800" height="800">'
            '<rect width="400" height="400" fill="#FBF7EC"/>' + body + '</svg>')

html = "<!doctype html><meta charset='utf-8'><body style='margin:0'>" + svg(P) + "</body>"
f = os.path.join(HERE, "orn-test.html")
open(f, "w", encoding="utf-8").write(html)

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 800, "height": 800}, device_scale_factor=2)
    pg.goto("file:///" + f.replace("\\", "/"))
    pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(HERE, "orn-test.png"))
    b.close()

a = np.array(Image.open(os.path.join(HERE, "orn-test.png")).convert("RGB")).astype(int)
ruby = np.array([180, 28, 75]); pink = np.array([228, 130, 157])
is_r = np.abs(a - ruby).sum(2) < 90
is_p = (np.abs(a - pink).sum(2) < 90) & ~is_r
ink = is_r | is_p
ys, xs = np.where(ink)
u = 4.0  # px per unità (800px / 400unità * dsf 2)
print("bbox unità: %.1f,%.1f -> %.1f,%.1f  W=%.1f H=%.1f" % (
    xs.min()/u, ys.min()/u, xs.max()/u, ys.max()/u,
    (xs.max()-xs.min()+1)/u, (ys.max()-ys.min()+1)/u))

step = 4
rows = []
for y in range(ys.min(), ys.max()+1, step):
    line = ""
    for x in range(xs.min(), xs.max()+1, step):
        r = is_r[y:y+step, x:x+step].mean(); pk = is_p[y:y+step, x:x+step].mean()
        line += "#" if r > .55 else ("+" if r > .25 else ("o" if pk > .4 else " "))
    rows.append(line.rstrip())
print("+" + "-" * (len(rows[0]) + 2) + "+")
for r in rows: print("| " + r + " |")
print("+" + "-" * (len(rows[0]) + 2) + "+")
