#!/usr/bin/env python3
"""Builds getheed.co from the app's own legal text.

The privacy policy and terms come from ~/Soma/Soma/Screens/LegalScreens.swift (SomaLegal), so the
site always says what the app says. Run `python3 build.py`, then commit and push.
"""
import html, re, pathlib

ROOT = pathlib.Path(__file__).parent
SWIFT = pathlib.Path.home() / "Soma/Soma/Screens/LegalScreens.swift"
EMAIL = "hello@getheed.co"

src = SWIFT.read_text()
updated = re.search(r'static let updated = "([^"]+)"', src).group(1)

def sections(name):
    block = re.search(rf"static let {name}: \[\(String, String\)\] = \[(.*?)\n    \]", src, re.S).group(1)
    pairs = re.findall(r'\(\s*"((?:[^"\\]|\\.)*)",\s*"((?:[^"\\]|\\.)*)"\s*\)', block, re.S)
    return [(a.replace('\\"', '"'), b.replace('\\"', '"')) for a, b in pairs]

def page(title, body, desc, depth=0):
    up = "../" * depth
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#09090b">
<link rel="icon" href="{up}assets/icon-180.png">
<link rel="apple-touch-icon" href="{up}assets/icon-180.png">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="https://getheed.co/assets/mark.png">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
{body}
<footer>
  <nav><a href="{up}">Heed</a><a href="{up}privacy/">Privacy</a><a href="{up}terms/">Terms</a><a href="mailto:{EMAIL}">Contact</a></nav>
</footer>
</body>
</html>
"""

def doc(title, items, desc, extra=""):
    secs = "\n".join(
        f"<section><h2>{html.escape(h)}</h2><p>{html.escape(p)}</p></section>" for h, p in items)
    body = f"""<main class="doc">
  <a class="back" href="../">Heed</a>
  <h1>{title}</h1>
  <p class="updated">Updated {updated}</p>
  {secs}
  {extra}
  <p class="contact">Questions, or a copy of your data: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</main>"""
    return page(f"{title} · Heed", body, desc, depth=1)

JOIN = f"mailto:{EMAIL}?subject=Heed%20early%20access"
ICONS = {
    "lock": '<rect x="5" y="11" width="14" height="10" rx="3"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "swap": '<path d="M4 8h13l-3-3M20 16H7l3 3"/>',
    "people": '<circle cx="9" cy="9" r="3"/><circle cx="17" cy="10" r="2.4"/><path d="M3.5 19c.8-3 3-4.5 5.5-4.5s4.7 1.5 5.5 4.5M15 15c2.6-.4 4.8.8 5.5 3.5"/>',
    "eye": '<path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z"/><circle cx="12" cy="12" r="3"/>',
}
IDEAS = [  # OBBrand's four ideas, in onboarding's colours
    ("session", "lock", "Sessions", "Lock the apps that pull you in, on a schedule or for a set time. Breaks are allowed. Ending early takes a breath first."),
    ("awareness", "eye", "Awareness", "One number from 0 to 100 for how much of today went the way you meant it to. Kind on bad days."),
    ("swap", "swap", "Swaps", "When the urge hits, do something small instead: breathe, a quick game of chess, a page of a good book."),
    ("event", "people", "Events", "Real things happening near you, on a map. The time you win back goes somewhere."),
]
cards = "\n".join(
    f'''<article class="idea {k}"><div class="glyph"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[i]}</svg></div>
      <h3>{t}</h3><p>{d}</p></article>''' for k, i, t, d in IDEAS)
BANDS = [  # SomaScoreBand: headline, a score inside its range, the sky's hue turn
    ("Tomorrow's a reset", 12, "hue-rotate(74deg) saturate(.8)"), ("Pulled in a lot", 31, "hue-rotate(44deg) saturate(.85)"),
    ("A mixed one", 52, "hue-rotate(4deg)"), ("Steady day", 74, "hue-rotate(314deg) saturate(.8)"),
    ("Feeling sharp", 91, "hue-rotate(229deg) saturate(.6) brightness(.95)")]
chips = "\n".join(
    f'<button type="button" class="chip" data-score="{s}" data-sky="{h}" aria-pressed="{"true" if s == 74 else "false"}">'
    f'<i style="filter:{h}"></i>{n}</button>' for n, s, h in BANDS)

home = f"""<header class="top">
  <a class="brand" href="./"><span class="appicon"><img src="assets/icon-180.png" alt="" width="28" height="28"></span>Heed</a>
  <a class="pill" href="{JOIN}">Get early access</a>
</header>
<main class="home">
  <section class="hero">
    <div class="sky" id="sky" style="filter:hue-rotate(314deg) saturate(.8)"></div>
    <div class="hero-in">
      <h1>Spend more of the day off your phone.</h1>
      <p class="lede">Heed blocks the apps that pull you in, shows how the day really went, and points you at something better to do.</p>
      <a class="button" href="{JOIN}">Get early access</a>
      <p class="soon">Coming soon to the App Store.</p>
    </div>
    <figure class="gauge" aria-label="An example day: awareness 74, steady day">
      <svg viewBox="0 0 300 220" aria-hidden="true">
        <path class="track" d="M 46.08 190 A 120 120 0 1 1 253.92 190"/>
        <path class="fill" id="arc" pathLength="100" d="M 46.08 190 A 120 120 0 1 1 253.92 190" style="stroke-dashoffset:26"/>
        <circle class="bead" id="bead" r="11" cx="0" cy="0"/>
      </svg>
      <figcaption><b id="score">74</b><span id="band">Steady day</span></figcaption>
    </figure>
    <div class="try">
      <p>Your score colours the whole day. Try one:</p>
      <div class="chips" role="group" aria-label="Try a day">{chips}</div>
    </div>
  </section>

  <section class="ideas">
    <h2>Four simple ideas</h2>
    <div class="grid">{cards}</div>
  </section>

  <section class="mark-row">
    <img src="assets/mark.png" alt="A phone with an orange sticker over its camera" width="1000" height="1000" loading="lazy">
    <div>
      <h2>Your data stays yours</h2>
      <p>Your Screen Time never leaves your iPhone. No ads, nothing sold, no tracking across other apps.</p>
      <a class="link" href="privacy/">Read the privacy policy</a>
    </div>
  </section>

  <section class="end">
    <h2>Be first to try it</h2>
    <p>Heed is almost ready for iPhone. Write to us and we'll let you know the day it's out.</p>
    <a class="button" href="{JOIN}">Get early access</a>
  </section>
</main>
<script>
(() => {{
  const arc = document.getElementById('arc'), bead = document.getElementById('bead');
  const sky = document.getElementById('sky'), score = document.getElementById('score'), band = document.getElementById('band');
  const len = arc.getTotalLength();
  let shown = 74, raf = 0;
  const place = v => {{
    arc.style.strokeDashoffset = 100 - v;
    const p = arc.getPointAtLength(len * v / 100);
    bead.setAttribute('cx', p.x); bead.setAttribute('cy', p.y);
    score.textContent = Math.round(v);
  }};
  place(shown);
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const go = (to) => {{
    cancelAnimationFrame(raf);
    const from = shown, t0 = performance.now(), d = still ? 0 : 700;
    const step = now => {{
      const k = d ? Math.min(1, (now - t0) / d) : 1, e = 1 - Math.pow(1 - k, 3);
      shown = from + (to - from) * e; place(shown);
      if (k < 1) raf = requestAnimationFrame(step);
    }};
    raf = requestAnimationFrame(step);
  }};
  document.querySelectorAll('.chip').forEach(c => c.addEventListener('click', () => {{
    document.querySelectorAll('.chip').forEach(o => o.setAttribute('aria-pressed', o === c));
    sky.style.filter = c.dataset.sky;
    band.textContent = c.textContent.trim();
    document.querySelector('.gauge').setAttribute('aria-label', `An example day: awareness ${{c.dataset.score}}, ${{band.textContent}}`);
    go(+c.dataset.score);
  }}));
}})();
</script>"""

(ROOT / "index.html").write_text(page("Heed", home, "Heed helps you notice how you use your phone and spend more of the day off it."))
for name, title, desc, extra in [
    ("privacy", "Privacy policy", "What Heed keeps, where, and who can see it.", ""),
    ("terms", "Terms of service", "The rules for using Heed.",
     '<p class="licence"><a href="../assets/Allo-OFL.txt">Read the Allo licence</a></p>'),
]:
    (ROOT / name).mkdir(exist_ok=True)
    (ROOT / name / "index.html").write_text(doc(title, sections(name), desc, extra))
(ROOT / "CNAME").write_text("getheed.co\n")
(ROOT / ".nojekyll").write_text("")
print("built, updated", updated)
