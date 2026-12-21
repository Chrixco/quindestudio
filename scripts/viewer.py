"""Adds the image viewer to every page and a glass carousel to each project page.

    python3 scripts/viewer.py          # apply
    python3 scripts/viewer.py --check  # show what would change

1. Every HTML page (except games/magic-mountain/, which is built from QuindeStudio-MM-build and
   links the viewer itself) gets <link href="/assets/viewer.css"> and <script src="/assets/viewer.js">.
2. Each project page (games/*/ and apps/*/) with at least two screenshots gets a carousel band right
   under its hero, built from the page's own a.zoom screenshots, between
   <!-- carousel:start --> and <!-- carousel:end --> (re-running replaces it).
Bump V when viewer.css or viewer.js change.
"""
import html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = 5
CSS = f'<link rel="stylesheet" href="/assets/viewer.css?v={V}">'
JS = f'<script src="/assets/viewer.js?v={V}" defer></script>'
CHECK = '--check' in sys.argv

ARROW_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
ARROW_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'


def attr(tag, name):
    m = re.search(rf'\s{name}="([^"]*)"', tag)
    return html.unescape(m.group(1)) if m else ''


def shots(page):
    """The page's screenshots, in order, once each: (href, caption, img tag)."""
    out, seen = [], set()
    for m in re.finditer(r'<a class="zoom"([^>]*)>\s*(<img[^>]*>)', page):
        a, img = m.group(1), m.group(2)
        href = attr(a, 'href')
        if href in seen:
            continue
        seen.add(href)
        out.append((href, attr(a, 'data-caption'), img))
    return out


def carousel(name, items):
    slides = []
    for i, (href, cap, img) in enumerate(items, 1):
        keep = {k: attr(img, k) for k in ('srcset', 'width', 'height', 'alt')}
        a = f'src="{html.escape(href)}"'
        if keep['srcset']:
            a += f' srcset="{html.escape(keep["srcset"])}" sizes="(max-width: 40rem) 84vw, 60rem"'
        if keep['width'] and keep['height']:
            a += f' width="{keep["width"]}" height="{keep["height"]}"'
        a += f' alt="{html.escape(keep["alt"])}" loading="lazy" decoding="async"'
        figcap = f'<figcaption>{html.escape(cap)}</figcaption>' if cap else ''
        slides.append(f'<li class="car-slide" aria-roledescription="slide" aria-label="{i} of {len(items)}">'
                      f'<figure><img {a}>{figcap}</figure></li>')
    return ('<!-- carousel:start -->\n'
            f'<section class="gallery-band field-blue" aria-label="{html.escape(name)} gallery">\n'
            f'<div class="carousel" data-carousel aria-roledescription="carousel" aria-label="{html.escape(name)} screenshots">\n'
            '<div class="car-viewport" tabindex="0"><ul class="car-track">\n'
            + '\n'.join(slides) +
            '\n</ul></div>\n'
            f'<button type="button" class="car-btn car-prev" aria-label="Previous image">{ARROW_L}</button>\n'
            f'<button type="button" class="car-btn car-next" aria-label="Next image">{ARROW_R}</button>\n'
            '<div class="car-dots"></div>\n'
            '</div>\n</section>\n'
            '<!-- carousel:end -->\n')


changed = []
for f in sorted(ROOT.rglob('*.html')):
    rel = f.relative_to(ROOT).as_posix()
    if rel.startswith('games/magic-mountain/') or '/node_modules/' in rel or f.name.startswith('._'):
        continue
    s0 = s = f.read_text(encoding='utf-8')
    # 1. viewer on every page
    s = re.sub(r'<link rel="stylesheet" href="/assets/viewer\.css\?v=\d+">\n?', '', s)
    s = re.sub(r'<script src="/assets/viewer\.js\?v=\d+" defer></script>\n?', '', s)
    s, n = re.subn(r'(<link rel="stylesheet" href="/assets/site\.css[^"]*">)', r'\1\n' + CSS, s, count=1)
    if not n:
        s, n = re.subn(r'(<link rel="stylesheet" href="[^"]*">)', r'\1\n' + CSS, s, count=1)
    if n and '</head>' in s:
        s = s.replace('</head>', JS + '\n</head>', 1)
    # 2. carousel on project pages
    s = re.sub(r'<!-- carousel:start -->.*?<!-- carousel:end -->\n?', '', s, flags=re.S)
    if re.match(r'(games|apps)/[^/]+/index\.html$', rel):
        items = shots(s)
        if len(items) >= 2:
            name = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
            name = re.sub(r'<[^>]+>', '', name.group(1)).strip() if name else rel.split('/')[1]
            m = re.search(r'<section class="phero[^"]*".*?</section>\n?', s, re.S)
            if m:
                s = s[:m.end()] + carousel(name, items) + s[m.end():]
    if s != s0:
        changed.append(rel)
        if not CHECK:
            f.write_text(s, encoding='utf-8')
print(('would change' if CHECK else 'changed'), len(changed), 'pages')
for c in changed:
    print(' ', c)
