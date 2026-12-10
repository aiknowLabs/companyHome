"""Build the advisor profile page (AdvisorAjeeshSadanand[-light].dc.html) from the Flyx page's
header, footer and page wrapper. Content follows the design in advisor-ajeesh-sadanand.html.
Run: python tools/make_advisor.py   (then rebuild the site)"""
import os, re
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
LI = 'https://www.linkedin.com/in/ajeesh-sadanand/'

T = {
 'dark': dict(src='Flyx.dc.html', sfx='', h='#F1F5FD', body='#C3CFE4', soft='#B7C5DE', mute='#6F82A3', line='#1D2E4E',
              bg='#070E1C', cardbg='linear-gradient(180deg,#0E1B33 0%,#0A1427 100%)', pub='#0A1427',
              ring='0 0 0 4px rgba(45,212,191,.28),0 0 40px rgba(45,212,191,.22)',
              hero='radial-gradient(900px 420px at 80% 0%,rgba(15,42,68,.85) 0%,rgba(7,14,28,0) 70%)',
              quote='linear-gradient(90deg,#5EEAD4,#22D3EE)'),
 'light': dict(src='Flyx-light.dc.html', sfx='-light', h='#0F1B33', body='#3A4A68', soft='#4A5873', mute='#5B6A87', line='#DDE3EE',
              bg='#FFFFFF', cardbg='#FFFFFF', pub='#F6F8FC',
              ring='0 0 0 4px rgba(15,118,110,.2),0 10px 30px rgba(15,27,51,.12)',
              hero='radial-gradient(900px 420px at 80% 0%,rgba(214,232,238,.9) 0%,rgba(255,255,255,0) 70%)',
              quote='linear-gradient(90deg,#0F766E,#0E7490)'),
}

JOURNEY = [
 ('Goldman Sachs', 'Consultant Developer', 'Contributed to the development of technology solutions supporting fixed-income bond business operations.'),
 ('Morgan Stanley', 'Senior Developer', 'Played a role in developing and coordinating global fixed-income technology solutions, including electronic trading platforms and enterprise trading systems.'),
 ('Royal Bank of Canada', 'Director', 'Responsible for supervising algorithmic trading activities and developing trading strategies, combining financial markets knowledge with advanced technology.'),
 ('Tower Research Capital', 'Portfolio Manager', 'Worked in quantitative trading and portfolio management, further strengthening his experience in systematic financial markets.'),
 ('SmartTransfer', 'CTO &amp; Co-Founder', 'Co-founded a financial technology venture focused on facilitating domestic and international peer-to-peer payments through mobile phones and social media applications.'),
 ('SBI Ripple Asia', 'CTO &amp; Director', 'Contributes to technology leadership and next-generation payment infrastructure initiatives using distributed ledger technology for financial institutions and remittance providers.'),
 ('AiKnow Labs', 'Founder', 'Established AiKnow Labs to develop technology-driven solutions in financial technology, artificial intelligence, machine learning and emerging digital technologies.'),
]
EXPERTISE = [
 ('Financial Technology', 'Financial systems, digital banking, payment infrastructure and financial innovation.'),
 ('Algorithmic Trading', 'Electronic trading platforms, algorithmic trading strategies and quantitative trading systems.'),
 ('Financial Engineering', 'Fixed-income technology, trading infrastructure and financial systems development.'),
 ('Artificial Intelligence &amp; Machine Learning', 'Intelligent technology applications, automation and advanced software solutions.'),
 ('Blockchain &amp; Distributed Ledger Technology', 'Digital payment infrastructure, decentralised systems and financial innovation.'),
 ('Technology Leadership', 'Enterprise architecture, software engineering, product development and technology strategy.'),
 ('Entrepreneurship', 'Building technology ventures and transforming innovative ideas into practical solutions.'),
]

def css(c):
    return f'''.ap-layout{{display:grid;gap:48px;grid-template-columns:minmax(0,250px) minmax(0,1fr);align-items:start}}
.ap-side{{position:sticky;top:100px}}
.ap-side a{{display:block;padding:9px 14px;border-left:2px solid {c['line']};color:{c['soft']};font-size:15px}}
.ap-side a:hover{{border-color:var(--accent);color:{c['h']}}}
@media (max-width:959px){{.ap-layout{{grid-template-columns:minmax(0,1fr);gap:24px}}.ap-side{{display:none}}}}
.ap-photo{{width:120px;height:120px;border-radius:50%;overflow:hidden;flex:none;box-shadow:{c['ring']}}}
.ap-photo img{{width:100%;height:100%;object-fit:cover;display:block;transform:scale(1.16)}}
.ap-quote{{margin:28px 0 24px;font-size:22px;line-height:1.5;max-width:820px;font-weight:600;background:{c['quote']};-webkit-background-clip:text;background-clip:text;color:transparent}}
.ap-blk{{scroll-margin-top:100px;margin:0 0 64px}}
.ap-blk h2{{font-size:30px;line-height:1.2;margin:0 0 20px;letter-spacing:-.01em;color:{c['h']}}}
.ap-pp{{font-size:17px;line-height:1.75;color:{c['body']};margin:0 0 18px}}
.ap-tl{{position:relative;margin:0;padding:0 0 0 30px;list-style:none}}
.ap-tl:before{{content:"";position:absolute;left:7px;top:8px;bottom:8px;width:2px;background:linear-gradient(var(--accent),{c['line']})}}
.ap-tl li{{position:relative;margin:0 0 18px;padding:18px 20px;background:{c['cardbg']};border:1px solid {c['line']};border-radius:14px}}
.ap-tl li:before{{content:"";position:absolute;left:-30px;top:24px;width:14px;height:14px;border-radius:50%;background:{c['bg']};border:2px solid var(--accent)}}
.ap-tl .co{{display:block;font-weight:700;color:{c['h']};font-size:19px}}
.ap-tl .ro{{display:block;font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.05em;color:var(--accent);margin:4px 0 10px}}
.ap-tl p{{margin:0;font-size:16px;line-height:1.65;color:{c['body']}}}
.ap-pubs{{list-style:none;margin:0 0 18px;padding:0;display:grid;gap:12px}}
.ap-pubs li{{padding:16px 20px;border:1px solid {c['line']};border-radius:12px;background:{c['pub']};color:{c['h']};font-weight:600}}
@media (max-width:700px){{.ap-photo{{width:96px;height:96px}}.ap-quote{{font-size:19px}}}}
'''

def content(c, sfx):
    team = f'Team{sfx}.dc.html'
    home = 'Main.dc.html' if not sfx else 'Light.dc.html'
    li = f'href="{LI}" target="_blank" rel="noopener"'
    tl = ''.join(f'<li><span class="co">{a}</span><span class="ro">{b}</span><p>{d}</p></li>' for a, b, d in JOURNEY)
    ex = ''.join(f'<div class="card"><h3 style="font-size:18px">{a}</h3><p>{b}</p></div>' for a, b in EXPERTISE)
    nav = ''.join(f'<a href="#{i}">{t}</a>' for i, t in [('about', 'About'), ('journey', 'Professional Journey'), ('expertise', 'Areas of Expertise'), ('vision', 'Vision &amp; Philosophy'), ('publications', 'Thought Leadership &amp; Publications'), ('beyond', 'Beyond Technology'), ('connect', 'Connect')])
    pp = lambda *ps: ''.join(f'<p class="ap-pp">{p}</p>' for p in ps)
    return (
f'''<section style="background:{c['hero']}"><div class="wrap fxs" style="padding-top:56px;padding-bottom:40px"><p class="tag" style="margin:0 0 22px"><a href="{home}" style="color:{c['soft']}">Home</a> / <a href="{team}" style="color:{c['soft']}">Team</a> / Ajeesh Sadanand</p><div style="display:flex;flex-wrap:wrap;gap:28px;align-items:center"><div class="ap-photo"><img src="images/team/ajeesh-sadanand.jpg" alt="Ajeesh Sadanand" width="416" height="416"></div><div style="min-width:240px;flex:1"><p class="eyebrow" style="margin-bottom:8px">Advisory board</p><h1 style="font-size:46px;line-height:1.1;margin:0 0 10px;letter-spacing:-.02em;color:{c['h']}">Ajeesh Sadanand</h1><p class="lead" style="margin:0;font-size:18px;max-width:none">Advisor · Technology Leader | FinTech Innovator | Algorithmic Trading &amp; AI Specialist</p></div></div><p class="ap-quote">Engineering the Future of Finance Through Technology and Innovation</p><div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn pri" {li}>Connect on LinkedIn</a><a class="btn sec2" href="{team}">Back to team</a></div></div></section>'''
f'''<section><div class="wrap" style="padding-top:24px;padding-bottom:72px"><div class="ap-layout"><aside class="ap-side" aria-label="On this page"><p class="tag" style="margin:0 0 12px">ON THIS PAGE</p><nav>{nav}</nav></aside><div style="min-width:0">'''
f'''<div class="ap-blk" id="about"><h2>About Ajeesh</h2>''' + pp(
'Ajeesh Sadanand is a technology leader, financial markets professional and entrepreneur with over two decades of international experience spanning investment banking, algorithmic trading, financial technology, digital payments and emerging technologies.',
'Throughout his career, Ajeesh has worked with globally recognised financial institutions, including Goldman Sachs, Morgan Stanley, Royal Bank of Canada and Tower Research Capital, gaining extensive experience in financial engineering, electronic trading platforms, algorithmic trading strategies and quantitative financial systems.',
'His professional journey reflects a distinctive combination of financial markets expertise, engineering capabilities and entrepreneurial vision.',
'Currently, he serves as CTO and Director at SBI Ripple Asia, contributing to technology initiatives in next-generation financial payment infrastructure powered by distributed ledger technology.',
'He is also the Founder of AiKnow Labs, where he focuses on developing innovative technology solutions across financial technology, artificial intelligence, machine learning and customised software platforms.') + '</div>'
f'''<div class="ap-blk" id="journey"><h2>Professional Journey</h2><ul class="ap-tl">{tl}</ul></div>'''
f'''<div class="ap-blk" id="expertise"><h2>Areas of Expertise</h2><div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(250px,1fr))">{ex}</div></div>'''
f'''<div class="ap-blk" id="vision"><h2>Vision &amp; Philosophy</h2>''' + pp(
'Ajeesh believes that the future of finance and business will be shaped by the convergence of financial intelligence, engineering excellence and emerging technologies.',
'His professional vision is centred on building intelligent, secure, scalable and technology-driven solutions that address real-world challenges.',
'By combining experience from global financial institutions with entrepreneurial thinking, he continues to explore opportunities at the intersection of finance, artificial intelligence, automation and digital infrastructure.') + '</div>'
f'''<div class="ap-blk" id="publications"><h2>Thought Leadership &amp; Publications</h2>''' + pp('Ajeesh has also explored the transformative potential of blockchain technology through articles addressing:') +
'<ul class="ap-pubs"><li>Blockchain-enabled Supply Chain Solutions</li><li>Blockchain Linked Digital Identity</li></ul>' + pp(
'These publications reflect his interest in applying emerging technologies to improve transparency, security, trust and efficiency across industries.') + '</div>'
f'''<div class="ap-blk" id="beyond"><h2>Beyond Technology</h2>''' + pp(
'His professional journey represents perseverance, continuous learning and the ambition to build meaningful technology solutions with global relevance.',
'From developing financial systems for international investment banks to exploring next-generation payment infrastructure and building technology ventures, Ajeesh&#39;s journey demonstrates a commitment to innovation and long-term impact.') + '</div>'
f'''<div class="ap-blk" id="connect" style="margin-bottom:0"><h2>Connect</h2><div class="card still" style="padding:32px"><h3 style="font-size:24px">Ajeesh Sadanand</h3><p style="margin:6px 0 16px">Technology Leader | Entrepreneur | FinTech Innovator</p><p style="margin-bottom:18px">LinkedIn: <a {li} style="color:var(--accent);font-weight:600;word-break:break-all">{LI}</a></p><div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn pri" {li}>Connect on LinkedIn</a><a class="btn sec2" href="{team}">Back to team</a></div></div></div>'''
'</div></div></div></section>')

for theme, c in T.items():
    s = open(os.path.join(ROOT, c['src']), encoding='utf-8').read()
    s = s.replace('<title>Flyx | AiKnow Labs</title>', '<title>Ajeesh Sadanand | Advisor | AiKnow Labs</title>')
    s = s.replace('</style>', css(c) + '</style>', 1)
    # nav: Team active instead of Products
    m = re.search(r'<a href="(Products[^"]*)" style="([^"]*)">Products</a>', s)
    s = s.replace(m.group(0), '<a href="%s">Products</a>' % m.group(1), 1)
    s = s.replace('<a href="Team%s.dc.html">Team</a>' % c['sfx'], '<a href="Team%s.dc.html" style="%s">Team</a>' % (c['sfx'], m.group(2)), 1)
    a = s.index('</header>') + len('</header>')
    b = s.index('<footer')
    s = s[:a] + '\n' + content(c, c['sfx']) + '\n' + s[b:]
    s = re.sub(r'"\$preview":\{"width":1440,"height":\d+\}', '"$preview":{"width":1440,"height":4600}', s)
    out = 'AdvisorAjeeshSadanand%s.dc.html' % c['sfx']
    open(os.path.join(ROOT, out), 'w', encoding='utf-8', newline='').write(s)
    print(out, 'written')
