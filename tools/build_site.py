"""
Build the static website in site/ from the design files (*.dc.html).

    python tools/build_site.py

The .dc.html files stay the design source. This script:
  - turns each page into a plain HTML file with lowercase names (Main -> index.html,
    Light -> index-light.html, SmartTransfer-light -> smart-transfer-light.html)
  - merges each theme's <style> blocks into css/site-dark.css and css/site-light.css
  - moves the page background and embedded photos out into images/
  - replaces the design-canvas script with js/main.js, and for pages with the
    payoff calculator, js/dc-lite.js + js/payoff-calculator.js
  - copies vendor/google-fonts and images/ (product and blog images, og-image.png)
  - adds the mobile menu markup, 404.html, robots.txt, sitemap.xml, site.webmanifest,
    .htaccess, canonical links and social sharing tags (domain: SITE_URL below)
Hand-written files in site/ (js/dc-lite.js, js/main.js) are left alone.
Logos and icons live in images/brand/ (see tools/brand/); favicon.ico and apple-touch-icon.png are
copied from there to the site root. images/og-image.png is rendered from tools/brand/og-image.html.
"""
import base64
import hashlib
import html
import json
import os
import re
import shutil
import sys
import urllib.parse
from datetime import date

# The live address of the website (no trailing slash). Used for canonical links,
# social sharing tags, robots.txt and sitemap.xml. Change it here if the domain differs.
SITE_URL = 'https://aiknow.in'
SITE_NAME = 'AiKnow Labs'
DEFAULT_DESC = 'AiKnow Labs builds trading systems, quantitative research and fintech products.'
OG_IMAGE = 'images/og-image.png'  # 1200x630 sharing image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')

ACCENT = {'dark': '#2DD4BF', 'light': '#0F766E'}
BASE_BG = {'dark': '#070E1C', 'light': '#FFFFFF'}
FONTS_HREF = 'vendor/google-fonts/fonts.css'
PHOTO_NAMES = {  # alt text start -> file name
    'Illustrative trading desk': 'trading-desk.jpg',
    'Illustrative network of glowing nodes': 'network-nodes.jpg',
}


MENU_COLORS = {
    'dark': {'NAVC': '#B7C5DE', 'ACTIVE': '#F1F5FD', 'INK': '#E8EEFA', 'PANEL': '#070E1C', 'LINE': '#15233E',
             'BTNLINE': '#2C4062', 'SHADOW': '0 24px 40px rgba(0,0,0,.5)'},
    'light': {'NAVC': '#3A4A68', 'ACTIVE': '#0F1B33', 'INK': '#0F1B33', 'PANEL': '#FFFFFF', 'LINE': '#E3E8F2',
              'BTNLINE': '#C5CFE0', 'SHADOW': '0 24px 40px rgba(15,27,51,.12)'},
}

MENU_CSS = """
/* ---- header navigation and mobile menu (added by tools/build_site.py) ---- */
.hdr{flex-wrap:nowrap!important}
.site-nav{display:flex;flex-wrap:wrap;gap:24px;font-size:15px;color:NAVC}
.site-nav a[aria-current=page]{color:ACTIVE;border-bottom:2px solid var(--accent);padding-bottom:4px}
.hdr-cta{display:flex;align-items:center;gap:20px;flex:none}
.menu-btn,.site-nav .nav-cta{display:none}
@media (max-width:1199px){.hdr .tag{display:none}}
@media (max-width:959px){
.menu-btn{display:inline-flex;flex-direction:column;justify-content:center;gap:5px;width:44px;height:44px;padding:0 11px;margin-left:auto;background:none;border:1px solid BTNLINE;border-radius:10px;cursor:pointer;box-sizing:border-box}
.menu-btn span{display:block;height:2px;border-radius:1px;background:INK;transition:transform .25s ease,opacity .2s ease}
.site-header.open .menu-btn span:nth-child(1){transform:translateY(7px) rotate(45deg)}
.site-header.open .menu-btn span:nth-child(2){opacity:0}
.site-header.open .menu-btn span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}
.hdr-cta{display:none}
.site-nav{display:none;position:absolute;left:0;right:0;top:100%;flex-direction:column;flex-wrap:nowrap;gap:0;padding:4px 24px 24px;background:PANEL;border-bottom:1px solid LINE;box-shadow:SHADOW;font-size:17px;max-height:calc(100vh - 76px);max-height:calc(100dvh - 76px);overflow-y:auto;box-sizing:border-box}
.site-header.open .site-nav{display:flex}
.site-nav a{display:block;padding:15px 0;border-bottom:1px solid LINE}
.site-nav a[aria-current=page]{padding-bottom:15px;border-bottom:1px solid LINE;box-shadow:inset 3px 0 0 var(--accent);padding-left:14px}
.site-nav .nav-cta{display:inline-flex;justify-content:center;margin-top:22px;padding:0 26px;border-bottom:0}
}
@media (prefers-reduced-motion:reduce){.menu-btn span{transition:none}}
"""

PAGE_404_MAIN = """
<section style="background:radial-gradient(900px 420px at 80% 0%,rgba(15,42,68,.85) 0%,rgba(7,14,28,0) 70%)"><div class="wrap fxs" style="padding-top:96px;padding-bottom:120px">
<p class="eyebrow">Error 404</p>
<h1 style="font-size:48px;line-height:1.1;margin:0 0 18px;letter-spacing:-.02em;color:#F1F5FD;max-width:860px">This page doesn't exist.</h1>
<p class="lead">The link may be broken, or the page may have moved. Try one of these instead.</p>
<div style="display:flex;flex-wrap:wrap;gap:14px"><a class="btn pri" href="index.html">Go to the home page</a><a class="btn sec2" href="contact.html">Contact us</a></div>
<p class="tag" style="margin:40px 0 0"><a href="trading.html" style="color:#B7C5DE">Trading</a> · <a href="platforms.html" style="color:#B7C5DE">Algo Platforms</a> · <a href="products.html" style="color:#B7C5DE">Products</a> · <a href="market-analysis.html" style="color:#B7C5DE">Market Analysis</a></p>
</div></section>
"""


def mobile_header(body, dc_name, page_name, theme):
    """Add the menu button, a mobile call-to-action and classes the menu CSS/JS rely on."""
    m = re.search(r'<header style="[^"]*">.*?</header>', body, re.S)
    if not m:
        sys.exit('%s: no <header>' % dc_name)
    h = m.group(0)
    h = h.replace('<header style=', '<header class="site-header" style=', 1)
    h = re.sub(r'<div class="wrap" style="display:flex;flex-wrap:wrap;', '<div class="wrap hdr" style="display:flex;', h, count=1)
    if 'class="wrap hdr"' not in h:
        sys.exit('%s: unexpected header layout' % dc_name)
    # nav: inline style -> class; active link inline style -> aria-current
    h = re.sub(r'<nav style="[^"]*">', '<nav class="site-nav" id="site-nav" aria-label="Main">', h, count=1)
    h = re.sub(r'<a href="([^"]+)" style="color:#[0-9A-Fa-f]+;border-bottom:2px solid var\(--accent\);padding-bottom:4px">',
               r'<a href="\1" aria-current="page">', h)
    contact = 'contact-light.html' if theme == 'light' else 'contact.html'
    nav_end = h.index('</nav>')
    wrap_end = h.rindex('</div>')  # closes .wrap.hdr
    cta = h[nav_end + len('</nav>'):wrap_end].strip()
    if 'Talk to us' not in cta:
        sys.exit('%s: header call-to-action not found' % dc_name)
    if cta.startswith('<div style='):
        cta = re.sub(r'^<div style="[^"]*">', '<div class="hdr-cta">', cta)
    else:
        cta = '<div class="hdr-cta">' + cta + '</div>'
    button = ('<button class="menu-btn" type="button" aria-controls="site-nav" aria-expanded="false" '
              'aria-label="Open menu"><span></span><span></span><span></span></button>')
    h = (h[:nav_end] + '<a class="btn pri nav-cta" href="%s">Talk to us</a></nav>' % contact +
         cta + button + h[wrap_end:])
    return body[:m.start()] + h + body[m.end():]


# If the page was opened without its folders (e.g. straight from inside a zip), the stylesheet
# never loads and the page looks broken. Say so plainly instead.
MISSING_FILES_NOTICE = (
    "<script>addEventListener('load',function(){"
    "var c=getComputedStyle(document.documentElement).backgroundColor;"
    "if(c&&c!=='rgba(0, 0, 0, 0)'&&c!=='transparent')return;"
    "var d=document.createElement('div');"
    "d.setAttribute('style','position:sticky;top:0;z-index:9999;padding:14px 18px;background:#B91C1C;color:#fff;"
    "font:600 15px/1.5 system-ui,sans-serif;text-align:center');"
    "d.textContent='This page was opened without its files (css, images, vendor folders). '+"
    "'If you got a zip: right-click it, choose Extract All, then open index.html from the extracted folder. '+"
    "'Otherwise make sure the whole site folder was copied.';"
    "document.body.insertBefore(d,document.body.firstChild)});</script>")

HOW_TO_OPEN = """AiKnow Labs website - how to open it
=====================================

1. If you received a zip: right-click it > Extract All. Do not open the pages from
   inside the zip window - Windows then copies only that one file, and the page
   shows up without styles, fonts or logos.
2. Open index.html (dark theme) or index-light.html (light theme) from the
   extracted folder. Keep every file and folder together:
   css/  js/  images/  vendor/  and the .html files.
3. Better preview (works exactly like the live site, including the 404 page):
   open a terminal in this folder and run
       python -m http.server 8000
   then visit http://localhost:8000

To publish: upload the whole contents of this folder to the web host's root
(Netlify, Cloudflare Pages, GitHub Pages or any Apache/Nginx host).
"""


def render_page(title, desc, theme, scripts, body, canonical, noindex=False):
    meta = []
    if noindex:
        meta.append('<meta name="robots" content="noindex">')
    if canonical is not None:
        url = '%s/%s' % (SITE_URL, canonical)
        meta += [
            '<link rel="canonical" href="%s">' % url,
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="%s">' % SITE_NAME,
            '<meta property="og:locale" content="en_IN">',
            '<meta property="og:title" content="%s">' % html.escape(title),
            '<meta property="og:description" content="%s">' % html.escape(desc, quote=True),
            '<meta property="og:url" content="%s">' % url,
            '<meta property="og:image" content="%s/%s">' % (SITE_URL, OG_IMAGE),
            '<meta property="og:image:width" content="1200">',
            '<meta property="og:image:height" content="630">',
            '<meta name="twitter:card" content="summary_large_image">',
        ]
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n'
        '<meta name="description" content="%s">\n'
        '%s\n'
        '<meta name="theme-color" content="%s">\n'
        '<link rel="icon" href="favicon.ico" sizes="32x32 48x48">\n'
        '<link rel="icon" href="images/brand/icon-192.png" type="image/png" sizes="192x192">\n'
        '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
        '<link rel="manifest" href="site.webmanifest">\n'
        '<link rel="preload" href="vendor/google-fonts/inter/inter-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
        '<link rel="stylesheet" href="%s">\n'
        '<link rel="stylesheet" href="css/site-%s.css">\n'
        '%s\n'
        '%s\n'
        '</head>\n<body>\n%s\n</body>\n</html>\n'
    ) % (html.escape(title), html.escape(desc, quote=True), '\n'.join(meta), BASE_BG[theme], FONTS_HREF, theme,
         '\n'.join('<script src="%s" defer></script>' % x for x in scripts), MISSING_FILES_NOTICE, body)


def out_name(dc_name):
    base = dc_name[:-len('.dc.html')]
    light = base.endswith('-light')
    if light:
        base = base[:-len('-light')]
    if base == 'Main':
        return 'index.html'
    if base == 'Light':
        return 'index-light.html'
    slug = re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Za-z])(?=\d)', '-', base).lower()
    slug = slug.replace('i-vahini', 'ivahini')
    return slug + ('-light' if light else '') + '.html'


def theme_of(dc_name):
    return 'light' if (dc_name.endswith('-light.dc.html') or dc_name == 'Light.dc.html') else 'dark'


def match_close(s, start, tag='div'):
    """Index just past the tag that opens at s[start], counting nesting."""
    depth = 0
    for m in re.compile(r'<(/?)%s\b[^>]*>' % tag).finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError('unclosed <%s> at %d' % (tag, start))


def merge_css(blocks):
    """Union of rule lines, keeping order; a line missing from the first block goes after its predecessor."""
    blocks = sorted(blocks, key=len, reverse=True)
    result = blocks[0].strip().split('\n')
    for b in blocks[1:]:
        lines = b.strip().split('\n')
        for i, line in enumerate(lines):
            if line in result:
                continue
            prev = lines[i - 1] if i else None
            pos = result.index(prev) + 1 if prev in result else 0
            result.insert(pos, line)
    return '\n'.join(result) + '\n'


def write(path, data, binary=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if binary:
        open(path, 'wb').write(data)
    else:
        open(path, 'w', encoding='utf-8', newline='\n').write(data)


def first_text(s, pattern):
    m = re.search(pattern, s, re.S)
    if not m:
        return ''
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip()


def main():
    dc_files = sorted(f for f in os.listdir(ROOT) if f.endswith('.dc.html'))
    names = {f: out_name(f) for f in dc_files}
    css_blocks = {'dark': [], 'light': []}
    wrapper_css = {}
    calc_script = None
    photos = {}
    report = []
    sitemap = []
    page_404_source = None

    for f in dc_files:
        theme = theme_of(f)
        s = open(os.path.join(ROOT, f), encoding='utf-8').read()

        title = re.search(r'<title>(.*?)</title>', s, re.S).group(1).strip()
        helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
        css_blocks[theme].append(re.search(r'<style>(.*?)</style>', helmet, re.S).group(1))
        dc_script = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S).group(1)

        body = s[s.index('</helmet>') + len('</helmet>'):s.index('</x-dc>')].strip()

        # page wrapper: inline style -> .page class in the theme css
        wm = re.match(r'<div style="([^"]*)">', body)
        style = wm.group(1).replace('{{accent}}', ACCENT[theme])
        bg = re.search(r"url\('data:image/svg\+xml,([^']+)'\)", style)
        svg = urllib.parse.unquote(bg.group(1))
        write(os.path.join(SITE, 'images', 'bg-%s.svg' % theme), svg)
        style = style.replace(bg.group(0), 'url(../images/bg-%s.svg)' % theme)
        decls = ';'.join(d.strip() for d in style.split(';') if d.strip())
        wrapper_css.setdefault(theme, decls)
        if wrapper_css[theme] != decls:
            sys.exit('%s: page wrapper style differs from other %s pages' % (f, theme))
        body = '<div class="page">' + body[wm.end():]

        # embedded photos -> images/*.jpg
        def photo(m):
            attrs_before, data, attrs_after = m.group(1), m.group(2), m.group(3)
            alt = re.search(r'alt="([^"]*)"', attrs_before + attrs_after)
            alt = alt.group(1) if alt else ''
            name = next((n for k, n in PHOTO_NAMES.items() if alt.startswith(k)), None)
            if not name:
                name = 'photo-%s.jpg' % hashlib.md5(data.encode()).hexdigest()[:8]
            if name not in photos:
                photos[name] = base64.b64decode(data.split(',', 1)[1])
                write(os.path.join(SITE, 'images', name), photos[name], binary=True)
            return '<img%ssrc="images/%s"%s>' % (attrs_before, name, attrs_after)
        body = re.sub(r'<img([^>]*?)src="(data:image/jpeg;base64,[^"]+)"([^>]*)>', photo, body)

        # image-slot error handler moves to js/main.js
        body = body.replace(' onerror="this.style.display=\'none\'"', '')

        # payoff calculator -> <template> run by js/dc-lite.js
        has_calc = 'Payoff calculator</p>' in body
        if has_calc:
            if calc_script is None:
                calc_script = dc_script
            elif re.sub(r"this\.props\.accent \|\| '#\w+'", '', calc_script) != \
                    re.sub(r"this\.props\.accent \|\| '#\w+'", '', dc_script):
                sys.exit('%s: calculator script differs from the other pages' % f)
            p = body.index('Payoff calculator</p>')
            g = body.index('<div style="display:grid;gap:36px', p)
            end = match_close(body, g)
            open_tag = re.match(r'<div[^>]*>', body[g:]).group(0)
            inner = body[g + len(open_tag):end - len('</div>')]
            mount = (open_tag[:-1] + ' data-payoff-calculator data-accent="%s">' % ACCENT[theme] +
                     '<template>' + inner + '</template>'
                     '<noscript><p>Turn on JavaScript to use the payoff calculator.</p></noscript></div>')
            body = body[:g] + mount + body[end:]

        body = body.replace('{{accent}}', ACCENT[theme])
        outside = re.sub(r'<template>.*?</template>', '', body, flags=re.S)
        if '{{' in outside or '<sc-' in outside:
            sys.exit('%s: template syntax left outside the calculator' % f)

        # links between pages
        def link(m):
            target, anchor = m.group(1), m.group(2) or ''
            return 'href="%s%s"' % (names.get(target, target), anchor)
        body = re.sub(r'href="([\w-]+\.dc\.html)(#[^"]*)?"', link, body)
        if '.dc.html' in body:
            sys.exit('%s: link to a .dc.html file left' % f)

        body = mobile_header(body, f, names[f], theme)

        desc = first_text(body, r'<p class="lead"[^>]*>(.*?)</p>') or DEFAULT_DESC
        scripts = ['js/main.js']
        if has_calc:
            scripts = ['js/dc-lite.js', 'js/payoff-calculator.js'] + scripts

        # light pages repeat the dark pages' content, so search engines are pointed at the dark page
        canonical = names[f].replace('-light.html', '.html').replace('index.html', '')
        write(os.path.join(SITE, names[f]), render_page(title, desc, theme, scripts, body, canonical))
        if theme == 'dark':
            sitemap.append(canonical)
            if names[f] == 'risk.html':
                page_404_source = body
        report.append('%-28s -> %s%s' % (f, names[f], '  (calculator)' if has_calc else ''))

    # theme stylesheets
    for theme, blocks in css_blocks.items():
        css = merge_css(blocks)
        css = css.replace('@import', '/* @import */')
        head = ('/* AiKnow Labs - %s theme. Generated by tools/build_site.py from the .dc.html design files. */\n'
                'html{background:%s}\n.page{%s}\n'
                '/* hidden hover pop-ups and decorations must not widen the page on phones; clip keeps the sticky header working */\n'
                '.page{overflow-x:clip}\n' % (theme, BASE_BG[theme], wrapper_css[theme]))
        # .sec{padding:88px 0} cancels .wrap's side padding, so on narrow screens text touched the edge
        css += '@media (max-width:1247px){.wrap.sec{padding-left:24px;padding-right:24px}}\n'
        menu = MENU_CSS
        for k, v in MENU_COLORS[theme].items():
            menu = menu.replace(k, v)
        write(os.path.join(SITE, 'css', 'site-%s.css' % theme), head + css + menu)

    # 404 page: header and footer from the risk page, links made absolute so it works at any URL depth
    if page_404_source:
        body = re.sub(r'(<header.*?</header>).*?(<footer)', lambda m: m.group(1) + PAGE_404_MAIN + m.group(2),
                      page_404_source, count=1, flags=re.S)
        body = body.replace(' aria-current="page"', '')
        page = render_page('Page not found | AiKnow Labs', 'The page you were looking for does not exist.',
                           'dark', ['js/main.js'], body, None, noindex=True)
        # A host serves 404.html at whatever address was requested (e.g. /a/b/c), where relative links
        # would break. On a web server, <base href="/"> makes every relative link start at the site root;
        # opened from disk (file://) the base is skipped so the files next to 404.html are used.
        page = page.replace('<head>\n<meta charset="utf-8">\n',
                            '<head>\n<meta charset="utf-8">\n'
                            '<script>if (location.protocol !== "file:") document.write(\'<base href="/">\');</script>\n', 1)
        if '<base href' not in page:
            sys.exit('404.html: could not add the base script')
        write(os.path.join(SITE, '404.html'), page)

    # domain files
    write(os.path.join(SITE, 'HOW-TO-OPEN.txt'), HOW_TO_OPEN.replace('\n', '\r\n'))
    # GitHub Pages: custom domain, and serve files as they are (no Jekyll processing)
    write(os.path.join(SITE, 'CNAME'), urllib.parse.urlparse(SITE_URL).netloc + '\n')
    write(os.path.join(SITE, '.nojekyll'), '')
    write(os.path.join(SITE, 'robots.txt'),
          'User-agent: *\nAllow: /\nDisallow: /404.html\n\nSitemap: %s/sitemap.xml\n' % SITE_URL)
    urls = ''.join('  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n' % (SITE_URL, u, date.today().isoformat())
                   for u in sorted(sitemap, key=lambda u: (u != '', u)))
    write(os.path.join(SITE, 'sitemap.xml'),
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
    write(os.path.join(SITE, 'site.webmanifest'), json.dumps({
        'name': 'AiKnow Labs', 'short_name': 'AiKnow Labs', 'start_url': '/', 'display': 'browser',
        'background_color': BASE_BG['dark'], 'theme_color': BASE_BG['dark'],
        'icons': [{'src': '/images/brand/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                  {'src': '/images/brand/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}, indent=2) + '\n')
    write(os.path.join(SITE, '.htaccess'),
          '# Apache hosts: show the custom 404 page. Other hosts (Netlify, GitHub Pages, Cloudflare Pages) use 404.html automatically.\n'
          'ErrorDocument 404 /404.html\n')

    # calculator component: the design file's class, run by dc-lite.js
    if calc_script:
        js = ('/* Payoff calculator. The Component class is taken unchanged from the design files;\n'
              '   js/dc-lite.js renders its template (the <template> inside [data-payoff-calculator]). */\n'
              '(function () {\n\'use strict\';\n' + calc_script.strip() + '\n\n'
              "DCLite.mountAll('[data-payoff-calculator]', Component);\n})();\n")
        write(os.path.join(SITE, 'js', 'payoff-calculator.js'), js)

    # assets
    for sub in ('vendor', 'images'):
        src = os.path.join(ROOT, sub)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(SITE, sub), dirs_exist_ok=True)
    for sub in ('images/products', 'images/blog'):
        os.makedirs(os.path.join(SITE, sub), exist_ok=True)
    # browsers ask for these two at the site root
    for name in ('favicon.ico', 'apple-touch-icon.png'):
        shutil.copyfile(os.path.join(ROOT, 'images', 'brand', name), os.path.join(SITE, name))

    # one file to share: the whole site/ folder, so nothing gets separated from the pages
    import zipfile
    with zipfile.ZipFile(os.path.join(ROOT, 'aiknow-site.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for d, _, fs in os.walk(SITE):
            for f in fs:
                z.write(os.path.join(d, f), os.path.join('aiknow-site', os.path.relpath(os.path.join(d, f), SITE)))

    print('\n'.join(report))
    print('photos:', ', '.join(sorted(photos)))


if __name__ == '__main__':
    main()
