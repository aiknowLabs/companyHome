"""Put the hero network layer drawn by make_network.py into Main.dc.html and Light.dc.html.

The network gets its own SVG placed after the hero's left-side shading overlay, so it shows
across the full width (the candles stay underneath the shading).
Run: python tools/brand/apply_network.py   (then rebuild the site)"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_network import build
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OPEN = ('<svg class="mk nn-layer" viewBox="0 0 1440 720" preserveAspectRatio="xMidYMid slice" aria-hidden="true" '
        'style="position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:0">')
for name, theme in (('Main.dc.html', 'dark'), ('Light.dc.html', 'light')):
    p = os.path.join(ROOT, name)
    s = open(p, encoding='utf-8').read()
    a = s.index('<section')
    # remove older versions: inside the background svg, or a previous separate layer
    s = s[:a] + re.sub(r'<svg class="mk nn-layer".*?</svg>', '', s[a:], count=1, flags=re.S)
    end = s.index('</svg>', a)
    seg = s[a:end]
    m = re.search(r'<g class="nn".*$|<g transform="translate\(620 130\) scale\(1\.1\)">.*$', seg, re.S)
    if m:
        s = s[:a + m.start()] + s[end:]
    end = s.index('</svg>', a) + 6
    ov = re.match(r'\s*<div style="position:absolute;left:0;top:0;width:100%;height:100%;pointer-events:none;z-index:0;background:linear-gradient\(90deg[^"]*"></div>', s[end:])
    if not ov:
        sys.exit(name + ': hero overlay not found')
    at = end + ov.end()
    s = s[:at] + '\n' + OPEN + build(theme) + '</svg>' + s[at:]
    open(p, 'w', encoding='utf-8', newline='').write(s)
    print(name, 'updated')
