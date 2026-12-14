"""Build the "How it works" detail page (HowItWorks[-light].dc.html -> how-it-works.html) from the
design in tools/source/pipeline-detail.html, with the site's header, footer and page wrapper (taken
from Flyx.dc.html). Page-specific classes get a "pl-" prefix so they cannot clash with other pages.
Run: python tools/make_how_it_works.py   (then rebuild the site)"""
import os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(ROOT, 'tools', 'source', 'pipeline-detail.html')

RENAME = {'adv': 'pl-layout', 'side': 'pl-side', 'nv': 'pl-nv', 'blk': 'pl-blk', 'pp': 'pl-pp', 'two': 'pl-two',
          'ul': 'pl-ul', 'dt': 'pl-dt', 'code': 'pl-code', 'lab2': 'pl-lab', 'ch': 'pl-ch', 'sm': 'pl-sm'}

T = {
 'dark': dict(src='Flyx.dc.html', sfx='', home='Main.dc.html', h='#F1F5FD', body='#C3CFE4', soft='#B7C5DE', mute='#8A9AB8',
              line='#1D2E4E', codebg='#070E1C', code='#CBD5E8',
              hero='radial-gradient(900px 420px at 80% 0%,rgba(15,42,68,.85) 0%,rgba(7,14,28,0) 70%)'),
 'light': dict(src='Flyx-light.dc.html', sfx='-light', home='Light.dc.html', h='#0F1B33', body='#3A4A68', soft='#4A5873', mute='#5B6A87',
              line='#DDE3EE', codebg='#F3F6FA', code='#1E2B45',
              hero='radial-gradient(900px 420px at 80% 0%,rgba(214,232,238,.9) 0%,rgba(255,255,255,0) 70%)'),
}

def css(c):
    return f'''.pl-layout{{display:grid;gap:48px;grid-template-columns:minmax(0,250px) minmax(0,1fr);align-items:start}}
.pl-side{{position:sticky;top:100px}}
.pl-side a.pl-nv{{display:block;padding:10px 14px;border-left:2px solid {c['line']};color:{c['soft']};font-size:15px}}
.pl-side a.pl-nv:hover{{border-color:var(--accent);color:{c['h']}}}
@media (max-width:959px){{.pl-layout{{grid-template-columns:minmax(0,1fr);gap:24px}}.pl-side{{display:none}}}}
.pl-blk{{scroll-margin-top:100px;margin:0 0 72px}}
.pl-blk h2{{font-size:34px;line-height:1.2;margin:0 0 12px;letter-spacing:-.01em;color:{c['h']}}}
.pl-pp{{font-size:18px;line-height:1.7;color:{c['body']};margin:0 0 22px;max-width:760px}}
.pl-two{{display:grid;gap:20px;grid-template-columns:repeat(auto-fit,minmax(min(300px,100%),1fr))}}
.pl-ul{{margin:0;padding-left:20px;color:{c['soft']};line-height:1.75;font-size:16px}}
.pl-ul li{{margin:0 0 8px}}
.pl-dt{{width:100%;border-collapse:collapse;font-size:14px}}
.pl-dt td{{padding:9px 0;border-bottom:1px solid {c['line']};vertical-align:top;line-height:1.5}}
.pl-dt td:first-child{{color:{c['mute']};width:40%;padding-right:14px}}
.pl-dt td:last-child{{color:{c['h']};font-weight:500}}
.pl-code{{background:{c['codebg']};border:1px solid {c['line']};border-radius:10px;padding:14px 16px;font-family:'JetBrains Mono',monospace;font-size:13px;line-height:1.75;color:{c['code']};overflow-x:auto;margin:0;white-space:pre}}
.card p.pl-lab{{font-family:'JetBrains Mono',monospace;font-size:11px;letter-spacing:.08em;color:{c['mute']};margin:0 0 10px}}
.card h3.pl-ch{{font-size:19px;margin:0 0 14px;color:{c['h']}}}
.pl-sm{{width:100%;border-collapse:collapse;font-size:15px;min-width:640px}}
.pl-sm th{{text-align:left;font-family:'JetBrains Mono',monospace;font-size:12px;letter-spacing:.06em;color:{c['mute']};padding:12px 14px;border-bottom:1px solid {c['line']}}}
.pl-sm td{{padding:14px;border-bottom:1px solid {c['line']};color:{c['body']}}}
.pl-sm td:first-child{{color:{c['h']};font-weight:600}}
.pl-art{{border-radius:12px;overflow:hidden}}
'''

def rename_classes(html):
    def fix(m):
        return 'class="%s"' % ' '.join(RENAME.get(k, k) for k in m.group(1).split())
    return re.sub(r'class="([^"]*)"', fix, html)

src = open(SRC, encoding='utf-8').read()
content = src[src.index('</header>') + len('</header>'):src.index('<footer')].strip()
content = content.replace('url(#glresX)', 'url(#glresearch)')
content = rename_classes(content)
# graphic panels are dark illustrations in both themes; mark them so they never zoom on hover
content = content.replace('<div class="card" style="padding:0;overflow:hidden;margin:0 0 20px">',
                          '<div class="card still pl-art" style="padding:0;overflow:hidden;margin:0 0 20px">')
content = content.replace('<div class="card" style="padding:8px 8px 0;overflow-x:auto">',
                          '<div class="card still" style="padding:8px 8px 0;overflow-x:auto">')
content = content.replace('<div class="card">', '<div class="card still">')
assert content.count('<section') == 2, 'expected hero + content sections'

for theme, c in T.items():
    body = content
    hero_old = re.search(r'<section style="background:radial-gradient\([^"]*\)">', body).group(0)
    body = body.replace(hero_old, '<section style="background:%s">' % c['hero'], 1)
    body = body.replace('<p class="tag" style="margin:0 0 18px">AiKnow Labs / Algo platforms / Pipeline</p>',
        '<p class="tag" style="margin:0 0 18px"><a href="%s" style="color:%s">Home</a> / <a href="Platforms%s.dc.html" style="color:%s">Algo Platforms</a> / How it works</p>'
        % (c['home'], c['soft'], c['sfx'], c['soft']), 1)
    body = body.replace('color:#F1F5FD;max-width:860px', 'color:%s;max-width:860px' % c['h'])
    if theme == 'light':
        body = body.replace('<span style="color:#8A9AB8">→</span>', '<span style="color:#5B6A87">→</span>')
        body = body.replace('color:#8A9AB8;max-width:760px', 'color:#5B6A87;max-width:760px')
    # closing call to action
    body += ('\n<section><div class="wrap sec" style="padding-top:0"><div class="card still" style="text-align:center;padding:48px 28px">'
             '<h3 style="font-size:28px;margin-bottom:12px">See it on our platforms</h3>'
             '<p style="max-width:560px;margin:0 auto 24px">Explore the platforms built on this pipeline, or talk to us about how it works.</p>'
             '<div style="display:flex;flex-wrap:wrap;gap:14px;justify-content:center">'
             f'<a class="btn pri" href="Platforms{c["sfx"]}.dc.html">Explore platforms</a><a class="btn sec2" href="{c["home"]}">Back to home</a></div></div></div></section>')
    s = open(os.path.join(ROOT, c['src']), encoding='utf-8').read()
    s = s.replace('<title>Flyx | AiKnow Labs</title>', '<title>How it works | AiKnow Labs</title>')
    s = s.replace('</style>', css(c) + '</style>', 1)
    m = re.search(r'<a href="(Products[^"]*)" style="([^"]*)">Products</a>', s)
    s = s.replace(m.group(0), '<a href="%s">Products</a>' % m.group(1), 1)
    s = s.replace('<a href="Platforms%s.dc.html">Algo Platforms</a>' % c['sfx'],
                  '<a href="Platforms%s.dc.html" style="%s">Algo Platforms</a>' % (c['sfx'], m.group(2)), 1)
    a = s.index('</header>') + len('</header>')
    b = s.index('<footer')
    s = s[:a] + '\n' + body + '\n' + s[b:]
    s = re.sub(r'"\$preview":\{"width":1440,"height":\d+\}', '"$preview":{"width":1440,"height":7200}', s)
    out = 'HowItWorks%s.dc.html' % c['sfx']
    open(os.path.join(ROOT, out), 'w', encoding='utf-8', newline='').write(s)
    print(out, 'written')
