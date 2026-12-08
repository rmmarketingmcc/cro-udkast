#!/usr/bin/env python3
"""Hent en side, som den ser ud i dag: skærmbilleder, tekst, farver og skrifter.

    python3 tools/live.py https://kunde.dk/side/ kunder/kunde --navn side

Skriver:
  img/live_<navn>_desktop.jpg  (1280 bred, hele siden)
  img/live_<navn>_mobile.jpg   (390 bred, iPhone-agent)
  src/<navn>.txt               (sidens synlige tekst)
  src/look.json                (farver og skrifter læst af siden, til kundens look)
Animationer fryses og cookiebannere skjules, så skærmbillederne viser den rigtige side.
Kræver: pip install playwright && playwright install chromium
"""
import argparse, json, os
from playwright.sync_api import sync_playwright

FREEZE = """*,*::before,*::after{animation:none!important;transition:none!important;opacity:1!important}
[id*=cookie],[class*=cookie],[id*=consent],[class*=consent],#CybotCookiebotDialog,#coiOverlay,.cky-consent-container{display:none!important}
html,body{overflow:visible!important}"""

# Luk cookiebanneret: klik et "afvis/kun nødvendige"-valg, ellers skjul alt fast lag, der nævner cookies.
CONSENT_JS = r"""() => {
  // afvis først, så vi ikke giver et falsk samtykke i kundens statistik
  const reject = /^(afvis( alle)?|kun nødvendige|tillad kun nødvendige|tillad kun valgte|reject all|only necessary)$/i;
  const btns = [...document.querySelectorAll('button,a,[role=button]')].filter(b => b.offsetParent !== null);
  const hit = btns.find(b => reject.test((b.innerText || '').trim()));
  if (hit) hit.click();
  for (const e of document.querySelectorAll('body *')) {
    const s = getComputedStyle(e);
    if ((s.position === 'fixed' || s.position === 'sticky') && /cookie|samtykke|consent/i.test(e.innerText || '')) {
      const r = e.getBoundingClientRect();
      if (r.height * r.width > innerWidth * innerHeight * 0.15) e.style.setProperty('display', 'none', 'important');
    }
  }
  document.documentElement.style.overflow = 'visible'; document.body.style.overflow = 'visible';
}"""

LOOK_JS = """() => {
  const pick = sel => { const e = document.querySelector(sel); if (!e) return null;
    const s = getComputedStyle(e); return {font: s.fontFamily, size: s.fontSize, weight: s.fontWeight, color: s.color, bg: s.backgroundColor}; };
  const count = {};
  document.querySelectorAll('a,button,h1,h2,h3,[class*=btn],[class*=button]').forEach(e => {
    const s = getComputedStyle(e); [s.backgroundColor, s.color].forEach(c => { if (c && !/rgba\\(0, 0, 0, 0\\)/.test(c)) count[c] = (count[c] || 0) + 1; });
  });
  return {body: pick('body'), h1: pick('h1'), h2: pick('h2'), button: pick('a[class*=btn],button,[class*=button]'),
          colors: Object.entries(count).sort((a, b) => b[1] - a[1]).slice(0, 8).map(x => x[0])};
}"""


def shoot(browser, url, width, path, mobile=False):
    ua = ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) "
          "Version/17.0 Mobile/15E148 Safari/604.1") if mobile else None
    ctx = browser.new_context(viewport={"width": width, "height": 900}, user_agent=ua,
                              device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
    page = ctx.new_page()
    page.goto(url, wait_until="networkidle", timeout=60000)
    page.add_style_tag(content=FREEZE)
    page.wait_for_timeout(1200)
    page.evaluate(CONSENT_JS)
    page.wait_for_timeout(600)
    page.evaluate(CONSENT_JS)
    # scroll ned og op, så billeder med lazy-load kommer med
    page.evaluate("async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); }")
    page.wait_for_timeout(800)
    page.screenshot(path=path, full_page=True, type="jpeg", quality=72)
    text = page.inner_text("body")
    look = page.evaluate(LOOK_JS)
    ctx.close()
    return text, look


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("folder")
    ap.add_argument("--navn", default="side")
    a = ap.parse_args()
    for sub in ("img", "src", "src/backend"):
        os.makedirs(os.path.join(a.folder, sub), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        text, look = shoot(b, a.url, 1280, os.path.join(a.folder, "img", f"live_{a.navn}_desktop.jpg"))
        shoot(b, a.url, 390, os.path.join(a.folder, "img", f"live_{a.navn}_mobile.jpg"), mobile=True)
        b.close()
    open(os.path.join(a.folder, "src", f"{a.navn}.txt"), "w", encoding="utf-8").write(f"{a.url}\n\n{text}")
    json.dump({"url": a.url, **look}, open(os.path.join(a.folder, "src", "look.json"), "w"), indent=1, ensure_ascii=False)
    print(f"hentet {a.url}: img/live_{a.navn}_desktop.jpg, _mobile.jpg, src/{a.navn}.txt, src/look.json")


if __name__ == "__main__":
    main()
