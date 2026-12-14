# AiKnow Labs website mockup

Design source for the AiKnow Labs website redesign (dark colour theme and light theme).

## Contents
- Main.dc.html  - Home (dark)          | Light.dc.html - Home (light)
- Trading, Platforms, Products, IVahini, SmartTransfer, Flyx, Team, Careers, Contact, MarketAnalysis 1-3, Risk, Legal (dark pages)
- The same pages with a -light suffix (light pages)
- canvas.json - the canvas layout (page groups, frame sizes, order)
- images/ - logo, icons, product and team photos (source copies; the build copies them into site/)
- vendor/ - self-hosted Google Fonts
- tools/ - build_site.py (builds site/), make_advisor.py (advisor page), brand/ (logo, icon and hero network scripts)
- site/ - the built website, ready to upload (rebuild it with `python tools/build_site.py`)

aiknow-site.zip (the zip to share with the team) is rebuilt with the site and is listed in .gitignore, so it is not committed.

## Website build (site/)
site/ is a plain static website built from the .dc.html design files. It opens in any browser and can be uploaded to any web host.
Rebuild it after changing a design file (or after adding product/article images to images/):

    python tools/build_site.py

- Pages: index.html (home), trading.html, platforms.html, products.html, ivahini.html, smart-transfer.html, flyx.html, team.html,
  careers.html, contact.html, market-analysis.html, market-analysis-2..3.html, risk.html, legal.html, and a -light version of each (index-light.html for the light home).
- css/site-dark.css, css/site-light.css - each theme's styles, merged from the design files' <style> blocks.
- js/main.js - shared behaviour (image placeholders). js/dc-lite.js + js/payoff-calculator.js - the payoff calculator
  (home and trading pages); the calculator logic is the design file's own code, run by dc-lite.js.
- images/ - page backgrounds and photos taken out of the design files; product and blog images go in images/products and images/blog.
- vendor/google-fonts - self-hosted fonts. favicon.ico, apple-touch-icon.png - site icons (copied from images/brand).
- Mobile menu: below 960px wide the navigation folds into a menu button (markup added by the build, behaviour in js/main.js).
- 404.html: custom "page not found" page with root-relative links, so it works at any address. .htaccess points Apache to it;
  Netlify, GitHub Pages and Cloudflare Pages use 404.html automatically.
- Domain: SITE_URL in tools/build_site.py (now https://aiknow.in). It is used for canonical links, social sharing tags
  (Open Graph / Twitter, image images/og-image.png), robots.txt and sitemap.xml. The light pages point search engines to the
  matching dark page, and only the dark pages are in the sitemap. Change SITE_URL and rebuild if the domain is different
  (for example https://www.aiknow.in).
- Logo and icons (source: images/brand/):
  - logo.png - original logo (navy + green), used in the header of light pages.
  - logo-white.png - navy turned white, used in the header of dark pages and in every footer. mark.png - the circle mark alone.
    Both are made from logo.png by `python tools/brand/make_logos.py`; rerun it if you replace logo.png.
  - mini-logo.jpeg - the high-resolution mark; favicon.ico (32+48), apple-touch-icon.png (180), icon-192.png and icon-512.png
    are rendered from it through tools/brand/icon.html with headless Chrome (window size = icon size; add #full for no rounded corners).
  - The sharing image images/og-image.png is rendered from tools/brand/og-image.html (1200x630).
Sharing: the build also writes aiknow-site.zip (the whole site/ folder). Send that zip, and tell people to Extract All before
opening index.html - opening a page from inside the zip shows it without styles (the page then shows a red warning). See site/HOW-TO-OPEN.txt.
Hand-edited files the build does not overwrite: js/dc-lite.js, js/main.js. Everything else in site/ is regenerated.

## How to use
These are Design Component files (.dc.html). They reference ./support.js, which belongs to the design canvas and is not included,
so they will not run as a plain website when opened directly in a browser. Open them in the Claude design canvas, or give them
to a developer as the reference for the final build (layout, copy, colours, animations and the payoff calculator logic).

## Look and feel
- Dark: navy #070E1C, teal #2DD4BF, cyan #22D3EE, indigo accents. Light: white / #F7F9FC, teal #0F766E, navy #0F1B33.
- Fonts: Inter (text) and JetBrains Mono (labels and numbers), self-hosted in vendor/google-fonts (no request to Google).
  Every page loads vendor/google-fonts/fonts.css, which serves Inter 400/500/600/700 (one variable file per script subset)
  and JetBrains Mono 500 as woff2. Browsers only download the subsets a page uses (normally just the latin files).
  Both fonts are under the SIL Open Font License 1.1; keep the OFL.txt files next to the fonts.

## Product and article images
Product images (images/products/*.jpg) and team photos (images/team/*.jpg) are taken from the current live site
(images/Product-Responsive-Images and images/Pics in the old site). The product images are small square logo tiles (363-585px);
replace them with larger originals or wide screenshots when available. Tomoko Yamaya has no photo on the live site yet:
add images/team/tomoko-yamaya.jpg and swap her initials for an <img> like the others.
Product cards (home page, Products), the product detail pages and the Market Analysis articles have image slots.
Until a file exists, each slot shows a labelled placeholder. Add the images at these paths (next to the .dc.html files):
- images/products/ivahini.jpg, images/products/smart-transfer.jpg, images/products/flyx.jpg
- images/blog/post-1.jpg, images/blog/post-2.jpg, images/blog/post-3.jpg (header image of Market Analysis articles 1-3)
Market Analysis has no list page: market-analysis.html is the first article, and every article shows the list of all
article titles on the left. To add an article, copy MarketAnalysis3.dc.html (and -light), change the text, and add its
title to the "All articles" list in every MarketAnalysis*.dc.html file.
Each image is used both on its card (16:9, 1600x900) and as the banner on its detail page (21:9, 2100x900; cropped to fill), so keep the subject centred.

## Advisor profile
AdvisorAjeeshSadanand.dc.html (and -light) -> advisor-ajeesh-sadanand.html is the full profile of Ajeesh Sadanand.
It is generated: edit the text in tools/make_advisor.py, run `python tools/make_advisor.py`, then rebuild the site.
(It takes its header, footer and page style from Flyx.dc.html, so run it again after changing those.)
The short card on the Team page (Advisory board) links to it with "View full profile"; that card is edited in Team.dc.html / Team-light.dc.html.

## How it works page
HowItWorks.dc.html (and -light) -> how-it-works.html is the detail page behind the "View more" button under
How it works on the home page. It is generated from the design in tools/source/pipeline-detail.html:
edit that file (or tools/make_how_it_works.py), run `python tools/make_how_it_works.py`, then rebuild the site.
All values on the page are marked as illustrative examples; replace them with real settings only if you want them public.

## Publishing (GitHub Pages)
.github/workflows/pages.yml publishes site/ to aiknow.in on every push to main. One-time setup in the repository:
Settings > Pages > Build and deployment > Source: "GitHub Actions" (custom domain: aiknow.in).
So: edit a design file, run `python tools/build_site.py`, commit (including site/) and push.

## Before launch
- Replace placeholders in square brackets: team bios, registration and regulatory status, emails and phone, legal pages.
- Replace the reference images with images you own or have licensed. The hero and trading-desk photos were cropped from screenshots that showed other websites' source tags.
- Product, careers and Market Analysis text is draft copy. Have all legal and risk text reviewed by a qualified professional.
- The contact form and product links are mock-ups and need to be connected.
