# Renders the Plozzle icons (the "rising p") into every size fork/brand/ needs.
# Requires Chromium and ImageMagick: python3 fork/icon-source/render.py, then copy
# out/*.png over the matching files under fork/brand/.
import subprocess, pathlib, sys
OUT = pathlib.Path("out"); OUT.mkdir(exist_ok=True)
CHROME = "/Applications/Chromium.app/Contents/MacOS/Chromium"
BG_STOPS = '<stop offset="0" stop-color="#1b1745"/><stop offset="1" stop-color="#0a0c1c"/>'
FG_STOPS = '<stop offset="0" stop-color="#5ee7ff"/><stop offset="1" stop-color="#b98bff"/>'

def symbol(cx, cy, s):
    """The rising p, designed on a 400x240 canvas centred at (200,124); s scales it."""
    return f'''<g transform="translate({cx} {cy}) scale({s}) translate(-200 -124)">
  <linearGradient id="fg" gradientUnits="userSpaceOnUse" x1="110" y1="215" x2="290" y2="30">{FG_STOPS}</linearGradient>
  <g fill="none" stroke="url(#fg)" stroke-linecap="round">
    <path d="M250.8 104.4 A62 62 0 0 0 149.2 104.4" stroke-width="10" opacity=".9"/>
    <path d="M268.8 91.8 A84 84 0 0 0 131.2 91.8" stroke-width="10" opacity=".6"/>
    <path d="M286.8 79.2 A106 106 0 0 0 113.2 79.2" stroke-width="10" opacity=".35"/>
    <circle cx="200" cy="140" r="30" stroke-width="20"/>
    <path d="M170 110 V205" stroke-width="20"/>
  </g></g>'''

def back(w, h):
    return f'''<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">{BG_STOPS}</linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#3b2f8f" stop-opacity=".55"/><stop offset="1" stop-color="#3b2f8f" stop-opacity="0"/></radialGradient>
<rect width="{w}" height="{h}" fill="url(#bg)"/>
<ellipse cx="{w/2}" cy="{h/2}" rx="{w*0.42}" ry="{h*0.55}" fill="url(#glow)"/>'''

def page(w, h, body, transparent=False):
    bg = "transparent" if transparent else "#000"
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@900&display=block" rel="stylesheet">
<style>html,body{{margin:0;background:{bg};overflow:hidden}}svg{{display:block}}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg></body></html>'''

def render(name, w, h, body, scale=1, transparent=False):
    html = OUT / f"{name}.html"
    html.write_text(page(w, h, body, transparent))
    png = OUT / f"{name}.png"
    args = [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--window-size={w},{h + 400}",
            f"--force-device-scale-factor={scale}", "--virtual-time-budget=4000", f"--screenshot={png.resolve()}"]
    if transparent: args.append("--default-background-color=00000000")
    subprocess.run(args + [f"file://{html.resolve()}"], check=True, capture_output=True)
    # Headless Chromium's viewport is shorter than its window, so render tall and crop.
    subprocess.run(["magick", str(png), "-crop", f"{w*scale}x{h*scale}+0+0", "+repage", str(png)], check=True)

def wordmark(x, y, size):
    return f'''<text x="{x}" y="{y}" font-family="Nunito" font-weight="900" font-size="{size}" fill="#f2f0ff">plozzle</text>'''

S = 0.86  # keeps the symbol inside the tvOS parallax safe area
for scale, sfx in ((1, "1x"), (2, "2x")):
    render(f"tv-back@{sfx}", 400, 240, back(400, 240), scale)
    render(f"tv-front@{sfx}", 400, 240, symbol(200, 124, S), scale, transparent=True)
render("store-back", 1280, 768, back(1280, 768))
render("store-front", 1280, 768, f'<g transform="scale(3.2)">{symbol(200, 124, S)}</g>', transparent=True)
render("preview", 400, 240, back(400, 240) + symbol(200, 124, S))

# Top Shelf: symbol and wordmark side by side, centred.
for w, name in ((1920, "top"), (2320, "wide")):
    group_w = 300 + 40 + 560   # symbol, gap, wordmark at 200px
    x0 = (w - group_w) / 2
    body = back(w, 720) + symbol(x0 + 150, 372, 2.0) + wordmark(x0 + 340, 432, 200)
    for scale, sfx in ((1, "1x"), (2, "2x")):
        render(f"{name}@{sfx}", w, 720, body, scale)

# iOS: full square; the system rounds the corners.
render("ios", 1024, 1024, back(1024, 1024) + f'<g transform="scale(2.56)">{symbol(200, 200, 1.25)}</g>')
