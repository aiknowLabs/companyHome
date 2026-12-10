"""Draw the neural-network layer used in the home page hero background (Main/Light.dc.html).

Prints an SVG <g> for the hero's 1440x720 viewBox. Usage:
    python tools/brand/make_network.py dark|light
The build does not run this; tools/brand/apply_network.py puts the result into the design files.
"""
import random, sys

THEMES = {
    'dark':  dict(edge='#5EEAD4', node='#99F6E4', core='#F0FDFA', halo='#2DD4BF', pulse='#CCFBF1', alt='#A5B4FC',
                  edge_op=(.1, .24), group_op=.75),
    'light': dict(edge='#0F766E', node='#0F766E', core='#FFFFFF', halo='#14B8A6', pulse='#0D9488', alt='#6366F1',
                  edge_op=(.1, .22), group_op=.8),
}
# full width, like the candle layers: x, node count
LAYERS = [(-20, 4), (125, 5), (270, 4), (415, 6), (560, 5), (705, 6), (850, 5), (995, 6), (1140, 5), (1285, 6), (1460, 4)]
TOP, BOTTOM = 165, 575
FADE_END = 900   # fully visible from here to the right edge

def fade(x):
    """Opacity factor by x: almost nothing at the left edge, easing in to full strength at FADE_END."""
    t = min(1.0, max(0.0, x) / FADE_END)
    t = t * t * (3 - 2 * t)          # smoothstep
    return 0.03 + 0.97 * t * t


# soft focus toward the left: (right edge of band, blur in px); right of the last band stays sharp
BLUR_BANDS = [(360, 4.0), (620, 2.6), (880, 1.3)]


def band(x):
    for i, (edge, _) in enumerate(BLUR_BANDS):
        if x < edge:
            return i
    return len(BLUR_BANDS)


def build(theme):
    c = THEMES[theme]
    rnd = random.Random(7)
    cols = []
    for x, n in LAYERS:
        span = min((BOTTOM - TOP) * (0.5 + 0.09 * n), BOTTOM - TOP)
        mid = (TOP + BOTTOM) / 2 + rnd.uniform(-14, 14)
        ys = [mid - span / 2 + span * i / (n - 1) + rnd.uniform(-9, 9) for i in range(n)] if n > 1 else [mid]
        cols.append([(x + rnd.uniform(-6, 6), y) for y in ys])

    def curve(a, b):
        dx = (b[0] - a[0]) * 0.5
        return 'M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f' % (a[0], a[1], a[0] + dx, a[1], b[0] - dx, b[1], b[0], b[1])

    nb = len(BLUR_BANDS) + 1
    edge_b = [[] for _ in range(nb)]
    node_b = [[] for _ in range(nb)]
    out = ['<g class="nn" opacity="%s">' % c['group_op']]
    out.append('<defs>' + ''.join(
        '<filter id="nnb%d" filterUnits="userSpaceOnUse" x="-200" y="0" width="1840" height="720">'
        '<feGaussianBlur stdDeviation="%.1f"/></filter>' % (i, sd) for i, (_, sd) in enumerate(BLUR_BANDS)) + '</defs>')
    for L in range(len(cols) - 1):
        for a in cols[L]:
            for b in cols[L + 1]:
                mx = (a[0] + b[0]) / 2
                edge_b[band(mx)].append('<path d="%s" opacity="%.2f"/>' % (curve(a, b), rnd.uniform(*c['edge_op']) * fade(mx)))

    # signals travelling layer to layer along chained edges
    out.append('<g>')
    for k in range(14):
        start = 4 + k % 3
        a = rnd.choice(cols[start])
        route = []
        for L in range(start + 1, len(cols)):
            b = rnd.choice(cols[L])
            route.append(curve(a, b)[0 if not route else None:])
            a = b
        path = route[0] + ''.join(r.replace('M', 'L', 1) for r in route[1:])
        colour = c['alt'] if k % 4 == 3 else c['pulse']
        dur, begin = rnd.uniform(14, 20), -rnd.uniform(0, 20)
        out.append('<g><animateMotion dur="%.1fs" begin="%.1fs" repeatCount="indefinite" path="%s"/>'
                   '<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.85;1" dur="%.1fs" begin="%.1fs" repeatCount="indefinite"/>'
                   '<circle r="7" fill="%s" opacity=".22"/><circle r="2.6" fill="%s"/></g>'
                   % (dur, begin, path, dur, begin, colour, colour))
    out.append('</g>')

    # nodes: soft glow + solid dot; about half breathe
    for L, col in enumerate(cols):
        for i, (x, y) in enumerate(col):
            r = 4.2 if L in (0, len(cols) - 1) else 3.6
            breathe = rnd.random() < .5
            anim = ('<animate attributeName="opacity" values=".08;.3;.08" dur="%.1fs" begin="-%.1fs" repeatCount="indefinite"/>'
                    % (rnd.uniform(3, 6), rnd.uniform(0, 5))) if breathe else ''
            nd = node_b[band(x)]
            nd.append('<g opacity="%.2f">' % fade(x))
            nd.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".14">%s</circle>' % (x, y, r * 3, c['halo'], anim))
            nd.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, r, c['node']))
            nd.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".9"/>' % (x, y, r * 0.38, c['core']))
            nd.append('</g>')
    for i in range(nb):
        filt = ' filter="url(#nnb%d)"' % i if i < len(BLUR_BANDS) else ''
        out.append('<g%s><g fill="none" stroke="%s" stroke-width="1">%s</g>%s</g>'
                   % (filt, c['edge'], ''.join(edge_b[i]), ''.join(node_b[i])))
    out.append('</g>')
    return ''.join(out)


if __name__ == '__main__':
    print(build(sys.argv[1] if len(sys.argv) > 1 else 'dark'))
