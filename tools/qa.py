#!/usr/bin/env python3
"""Tjek et færdigt CRO-udkast, før kunden ser det.

    python3 tools/qa.py kunder/kunde/kunde_udkast.html

Åbner udkastet (siden inde i viseren) på 1280 og 390 bredt og melder FEJL ved:
  vandret scroll, ikke præcis én H1, links til "#" eller uden mål, knapper under 48 px på mobil,
  billeder der ikke loader, header over 70 px på mobil, H1 eller første knap uden for første skærm på mobil,
  pop-up-lignende elementer, lange tankestreger, ae/oe/aa hvor der skal stå æ/ø/å,
  dollartegn, eyebrow-etiketter (versaler + spærret skrift), pladsholdere der ikke er udfyldt,
  filen over 16 MB.
Slutter med "qa: alt bestået" eller antal fejl (exit 1).
"""
import os, re, sys
from playwright.sync_api import sync_playwright

LONG_DASH = chr(0x2014)
# kendte stavemåder uden æ/ø/å (et udsnit; listen kan udvides)
AE = re.compile(r"\b(paa|naar|faa|saa|maa|gaa|staa|ogsaa|foer|foerste|hoej|hjaelp\w*|loesning\w*|saerlig\w*|aendr\w*|laes\w*|soeg\w*|koeb\w*|toemr\w*|vaerk\w*|traeng\w*|naerm\w*|oekonomi\w*|moede\w*|droem\w*|kroen\w*|aar|aaret|maaned\w*|haandvaerk\w*|foel\w*|stoerre|stoerst\w*|groen\w*|hoer\w*)\b", re.I)

CHECK_JS = r"""(w) => {
  const out = [];
  const de = document.documentElement;
  if (de.scrollWidth > w + 1) out.push(`vandret scroll: siden er ${de.scrollWidth}px på ${w}px`);
  const h1 = document.querySelectorAll('h1').length;
  if (h1 !== 1) out.push(`${h1} H1 (skal være præcis én)`);
  document.querySelectorAll('a').forEach(a => {
    const h = (a.getAttribute('href') || '').trim();
    if (!h || h === '#') out.push(`link uden mål: "${(a.innerText || '').trim().slice(0, 40)}"`);
  });
  document.querySelectorAll('img').forEach(i => { if (i.complete && i.naturalWidth === 0) out.push(`billede loader ikke: ${i.alt || i.src.slice(0, 40)}`); });
  if (w <= 400) {
    document.querySelectorAll('a.btn,button,[class*=btn],input[type=submit]').forEach(b => {
      const r = b.getBoundingClientRect();
      if (r.height > 0 && r.height < 48 && getComputedStyle(b).display !== 'none') out.push(`knap under 48px høj: "${(b.innerText || b.value || '').trim().slice(0, 30)}" (${Math.round(r.height)}px)`);
    });
    const hd = document.querySelector('header');
    if (hd && hd.getBoundingClientRect().height > 70) out.push(`header ${Math.round(hd.getBoundingClientRect().height)}px på mobil (højst 70)`);
    const h = document.querySelector('h1');
    if (h && h.getBoundingClientRect().bottom > innerHeight) out.push('H1 er ikke i første skærm på mobil');
    const cta = [...document.querySelectorAll('main a.btn, main button, main [class*=btn]')][0];
    if (cta && cta.getBoundingClientRect().top > innerHeight) out.push('første knap er ikke i første skærm på mobil');
  }
  document.querySelectorAll('*').forEach(e => {
    const s = getComputedStyle(e);
    if (s.position === 'fixed' && e.getBoundingClientRect().height > innerHeight * 0.5 && s.display !== 'none')
      out.push(`pop-up-agtigt element (fixed, over halv skærm): <${e.tagName.toLowerCase()} class="${e.className}">`);
    if (s.textTransform === 'uppercase' && parseFloat(s.letterSpacing) > 0.5 && (e.innerText || '').trim().length > 0 && e.children.length === 0)
      out.push(`eyebrow-etiket (versaler + spærret): "${e.innerText.trim().slice(0, 30)}"`);
  });
  return out;
}"""


def main():
    path = os.path.abspath(sys.argv[1])
    fails = []
    raw = open(path, encoding="utf-8").read()
    mb = os.path.getsize(path) / 1024 / 1024
    if mb > 16:
        fails.append(f"filen er {mb:.1f} MB (højst 16)")
    m = re.search(r'<template id="docPage">(.*)</template>', raw, re.S)
    if not m:
        sys.exit('fandt ikke <template id="docPage"> i filen')
    inner = "<!doctype html>" + m.group(1)
    text = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", inner, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", re.sub(r"data:[^\"')]+", "", text))
    if LONG_DASH in raw:
        fails.append("lang tankestreg i teksten (brug komma eller punktum)")
    if re.search(r"\$\s?\d|\d\s?\$|USD", text):
        fails.append("dollar i teksten (brug kroner)")
    for w in sorted(set(AE.findall(text))):
        fails.append(f"ae/oe/aa i stedet for æ/ø/å: {w}")
    for ph in sorted(set(re.findall(r"\{\{[^}]+\}\}|%%[A-Z]+:[^%]+%%", raw))):
        fails.append(f"pladsholder ikke udfyldt: {ph}")
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w in (1280, 390):
            ctx = b.new_context(viewport={"width": w, "height": 800 if w > 400 else 844})
            pg = ctx.new_page()
            pg.set_content(inner, wait_until="load")
            pg.evaluate("document.body.classList.add('embedded')")  # som inde i viseren
            pg.wait_for_timeout(500)
            fails += [f"{w}px: {f}" for f in pg.evaluate(CHECK_JS, w)]
            ctx.close()
        b.close()
    seen = []
    for f in fails:
        if f not in seen:
            seen.append(f)
            print("FEJL", f)
    print(f"qa: {len(seen)} fejl" if seen else "qa: alt bestået")
    sys.exit(1 if seen else 0)


if __name__ == "__main__":
    main()
