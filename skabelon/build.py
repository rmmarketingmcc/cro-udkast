#!/usr/bin/env python3
"""Byg et CRO-udkast: <slug>_template.html + billederne i img/ -> én fil med alt indbygget.

Kopieres ind i kunder/<slug>/ og køres derfra:  python3 kunder/<slug>/build.py
  %%IMG:navn%%   -> img/navn.(webp|png|jpg|svg) som data-URI
  %%LIVE:navn%%  -> img/live_navn.jpg (skærmbillede af siden i dag)
Mangler et kundebillede, så brug slot() i skabelonen i stedet for et AI-billede.
"""
import base64, glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
MIME = {".webp": "image/webp", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
MAX_MB = 16


def data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    return f"data:{MIME[ext]};base64," + base64.b64encode(open(path, "rb").read()).decode()


def img(name):
    for ext in (".webp", ".png", ".jpg", ".jpeg", ".svg"):
        p = os.path.join(IMG, name + ext)
        if os.path.exists(p):
            return data_uri(p)
    raise SystemExit(f"mangler billede: img/{name}.* (brug en tom plads: <div class=\"slot\">Jeres eget billede her</div>)")


def slot(text="Jeres eget billede her"):
    """En tom, mærket plads, hvor kundens eget billede skal ind. Aldrig et AI-billede uden kundens skriftlige ja."""
    return f'<div class="slot">{text}</div>'


templates = glob.glob(os.path.join(HERE, "*_template.html"))
if len(templates) != 1:
    raise SystemExit("læg præcis én <slug>_template.html i mappen")
src = templates[0]
slug = os.path.basename(src)[: -len("_template.html")]
html = open(src, encoding="utf-8").read()

left = sorted(set(re.findall(r"\{\{[^}]+\}\}", html)))
if left:
    raise SystemExit("udfyld først: " + ", ".join(left))

html = re.sub(r"%%IMG:([A-Za-z0-9_-]+)%%", lambda m: img(m.group(1)), html)
html = re.sub(r"%%LIVE:([A-Za-z0-9_-]+)%%", lambda m: data_uri(os.path.join(IMG, "live_" + m.group(1) + ".jpg")), html)
assert "%%" not in html, "en %%-pladsholder blev ikke erstattet"

out = os.path.join(HERE, f"{slug}_udkast.html")
open(out, "w", encoding="utf-8").write(html)
mb = os.path.getsize(out) / 1024 / 1024
print(f"skrev {out} ({mb:.2f} MB)")
if mb > MAX_MB:
    raise SystemExit(f"for stor: {mb:.1f} MB, højst {MAX_MB}. Komprimér billederne i img/.")
