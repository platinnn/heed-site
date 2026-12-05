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

home = f"""<main class="home">
  <div class="mark"><img src="assets/mark.png" alt="A phone with an orange sticker over its camera" width="1000" height="1000"></div>
  <h1>Heed</h1>
  <p class="lede">Spend more of the day off your phone.</p>
  <ul class="three">
    <li><b>Block</b> distracting apps for a set time.</li>
    <li><b>Notice</b> how the day went, from 0 to 100.</li>
    <li><b>Go</b> to real things happening near you.</li>
  </ul>
  <p class="soon">Coming soon to the App Store.</p>
  <a class="button" href="mailto:{EMAIL}?subject=Heed%20early%20access">Get early access</a>
</main>"""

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
