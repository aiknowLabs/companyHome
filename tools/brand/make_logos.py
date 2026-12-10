"""Make logo variants from images/brand/logo.png (navy #19174D + green #16A24A, transparent).

  images/brand/logo-white.png  navy turned white, for dark backgrounds
  images/brand/mark.png        the circle + "Ai" mark only (left part of the logo)

Run: python tools/brand/make_logos.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from png import read_png, write_png

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BRAND = os.path.join(ROOT, 'images', 'brand')
w, h, rows = read_png(os.path.join(BRAND, 'logo.png'))

white = []
for r in rows:
    r = bytearray(r)
    for x in range(w):
        R, G, B, A = r[4*x:4*x+4]
        if A and not (G > R + 40 and G > B + 20):  # everything that is not green -> white
            r[4*x:4*x+3] = b'\xff\xff\xff'
    white.append(r)
write_png(os.path.join(BRAND, 'logo-white.png'), w, h, white)

# mark: columns up to the empty gap before "know"
fill = [any(rows[y][4*x+3] > 20 for y in range(h)) for x in range(w)]
end = next(x for x in range(120, w) if not any(fill[x:x+3]))
start = fill.index(True)
ys = [y for y in range(h) if any(rows[y][4*x+3] > 20 for x in range(start, end))]
top, bot = ys[0], ys[-1] + 1
side = max(end - start, bot - top)
mark = []
for y in range(side):
    line = bytearray(side * 4)
    sy = top + y - (side - (bot - top)) // 2
    if 0 <= sy < h:
        line[:(end - start) * 4] = rows[sy][start*4:end*4]
    mark.append(line)
write_png(os.path.join(BRAND, 'mark.png'), side, side, mark)
print('logo-white.png %dx%d, mark.png %dx%d (cols %d-%d, rows %d-%d)' % (w, h, side, side, start, end, top, bot))
