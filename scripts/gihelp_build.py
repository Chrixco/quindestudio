"""Builds the GameInventor help centre (/apps/gameinventor/help/) from scripts/gihelp/*.html.

    python3 scripts/gihelp_build.py

Each source file holds one area's guides: <article id="…" class="hp-art" data-topic> blocks (an <h3> title and a
<p class="hp-sum"> summary), optionally grouped under <h2 class="hp-group-h" id="…">Group</h2>. Reference pages
may hold <section class="hp-art"> blocks of <details data-topic> questions.

The script writes:
- apps/gameinventor/help/index.html            the hub: search, popular tasks, every area
- apps/gameinventor/help/<area>/index.html      one page per area, with its topic list and previous/next links
- assets/gihelp-index.js                        the search index for every page (titles, summaries, words)
and adds the pages to sitemap.xml. Links written as href="#id" to a guide on another page are rewritten to that page.
Run scripts/images.py and scripts/viewer.py afterwards (images get srcset; pages get the image viewer).
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "gihelp"
OUT = ROOT / "apps" / "gameinventor" / "help"
BASE = "/apps/gameinventor/help/"
UPDATED = "22 December 2026"
LASTMOD = "2026-12-22"
V = 4  # bump when gihelp.css or gihelp.js change

# slug, title, one line, what it covers (hub card)
AREAS = [
    ("getting-started", "Get started", "Your first project, the workspace, saving and the lessons in the app.", "Start here"),
    ("cards", "Cards", "Blueprints, layers, data, decks, backs and the card table.", "Cards ⌘1"),
    ("board", "Board", "Grids, tile blueprints, painting, regions, markers, setup and printing the board.", "Board ⌘2"),
    ("pieces", "Pieces", "Tokens, standees, dials and dice, piece blueprints, punchboards and 3D printing.", "Pieces ⌘3"),
    ("packaging", "Packaging", "Boxes, dielines, what goes inside, and a 3D mockup.", "Packaging ⌘4"),
    ("rules", "Rules", "The rulebook: starters, blocks, references, Word import, checks and export.", "Rules ⌘5"),
    ("play", "Playtest", "The virtual table: set up, play by hand, take notes and replay.", "Play ⌘8"),
    ("media", "Showcase, Pixel and Photo", "3D renders and videos, pixel art, and photo editing.", "⌘7 ⌘6"),
    ("print-export", "Print and export", "Print-and-play, print houses, cut files, images, spreadsheets.", "⌥⌘E"),
    ("reference", "Reference", "Keyboard shortcuts, troubleshooting, questions and a glossary.", "⌘/"),
    ("known-issues", "Known issues", "What does not work yet, and how to work around it.", "Status"),
]
POPULAR = [("getting-started", "start", "Start a project"), ("cards", "card-design", "Design a card"),
           ("cards", "spreadsheet", "Edit cards in Excel"), ("print-export", "print-home", "Print at home"),
           ("print-export", "print-house", "Send to a print house"), ("getting-started", "save", "Recover my work"),
           ("reference", "shortcuts", "Keyboard shortcuts")]

TEMPLATE_HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; manifest-src 'self'; media-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="theme-color" content="#1030ff">
<meta name="format-detection" content="telephone=no">
<meta name="apple-mobile-web-app-title" content="Quinde Studio">

<link rel="canonical" href="https://quindestudio.com{url}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon-64.png" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Quinde Studio">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="https://quindestudio.com{url}">
<meta property="og:image" content="https://quindestudio.com/assets/og-gameinventor.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="GameInventor: Design a complete tabletop game, then print it.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="https://quindestudio.com/assets/og-gameinventor.jpg">
<link rel="stylesheet" href="/assets/site.css?v=38">
<link rel="stylesheet" href="/assets/gihelp.css?v={v}">
<script src="/assets/project.js?v=38" defer></script>
<script src="/assets/gihelp-index.js?v={iv}" defer></script>
<script src="/assets/gihelp.js?v={v}" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header field-blue">
<div class="wrap bar">
<a class="brand" href="/" aria-label="Quinde Studio, home"><span class="mark" aria-hidden="true"></span><span>Quinde Studio</span></a>
<nav class="nav" aria-label="Main">
<ul>
<li><a href="/#games">Games</a></li>
<li><a href="/#apps" aria-current="page">Apps</a></li>
<li><a href="/#studio">Studio</a></li>
<li><a href="/press/">Press</a></li>
<li><a href="/support/">Support</a></li>
</ul>
</nav>
</div>
</header>
<main id="main">
"""

FOOT = """</main>
<footer class="site-footer field-blue">
<div class="wrap foot">
<div>
<p><strong>Quinde Studio</strong></p>
<p>Games and apps.</p>
<p><a href="mailto:hello@quindestudio.com">hello@quindestudio.com</a></p>
</div>
<nav class="foot-nav" aria-label="Footer">
<ul>
<li><a href="/press/">Press</a></li>
<li><a href="/support/">Support</a></li>
<li><a href="/privacy/">Privacy policy</a></li>
<li><a href="/terms/">Terms</a></li>
</ul>
</nav>
<p class="fine">&copy; 2026 Christian Corral. Quinde Studio is the studio name of Christian Corral. Apple, iPhone, iPad and Game Center are trademarks of Apple Inc. Set in Helvetica Neue and proportioned by the golden ratio.</p>
</div>
</footer>
</body>
</html>
"""

SEARCH = """<div class="hp-search" role="search" hidden data-needs-js>
<label class="sr-only" for="hp-q">Search the GameInventor help</label>
<input id="hp-q" type="search" placeholder="Search the help, for example “bleed” or “tile blueprint”" autocomplete="off" spellcheck="false" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="hp-results">
<kbd class="hp-slash" aria-hidden="true">/</kbd>
<ul id="hp-results" class="hp-results" role="listbox" aria-label="Results" hidden></ul>
</div>
<p class="hp-head-cta"><a class="btn" href="/apps/gameinventor/help/contact/">Contact support</a></p>
"""

ICON = ('<img class="hp-icon" src="/assets/icons/gameinventor-128.png" srcset="/assets/icons/gameinventor-128.png 1x, '
        '/assets/icons/gameinventor-256.png 2x" alt="" width="128" height="128">')


def text_of(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def figures(src):
    """[[fig:name|alt text|caption]] → a zoomable screenshot (assets/img/gi-help-<name>.webp)."""
    from PIL import Image

    def fig(m):
        name, alt, cap = (x.strip() for x in m.groups())
        path = ROOT / "assets" / "img" / f"gi-help-{name}.webp"
        w, h = Image.open(path).size
        url = f"/assets/img/gi-help-{name}.webp"
        narrow = " hp-shot--narrow" if h > w else ""
        return (f'<figure class="hp-shot{narrow}"><a class="zoom" href="{url}" data-caption="{html.escape(text_of(cap) or alt)}">'
                f'<img class="hp-img" src="{url}" alt="{html.escape(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"></a>'
                + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")
    return re.sub(r"\[\[fig:([^|\]]+)\|([^|\]]+)\|([^\]]*)\]\]", fig, src)


def parse(area):
    """Groups and topics of one area, in order: [(group title or None, group id, [topic dicts])]."""
    src = figures((SRC / f"{area}.html").read_text(encoding="utf-8"))
    # give every question an id so search can link to it
    def qid(m):
        summary = text_of(m.group(2))
        return f'<details id="q-{slug(summary)}" data-topic>{m.group(1)}'
    src = re.sub(r'<details data-topic>(<summary>(.*?)</summary>)', qid, src)
    items = []
    pat = re.compile(r'<h2 class="hp-group-h" id="([^"]+)">(.*?)</h2>|<(article|section) id="([^"]+)" class="hp-art[^"]*"[^>]*>(.*?)</\3>', re.S)
    groups = []
    for m in pat.finditer(src):
        if m.group(1):
            groups.append((text_of(m.group(2)), m.group(1), []))
            continue
        if not groups:
            groups.append((None, None, []))
        body = m.group(5)
        title = re.search(r"<h3[^>]*>(.*?)</h3>", body, re.S)
        summ = re.search(r'<p class="hp-sum">(.*?)</p>', body, re.S)
        t = {"id": m.group(4), "title": text_of(title.group(1)) if title else m.group(4),
             "sum": text_of(summ.group(1)) if summ else "", "text": text_of(body), "questions": []}
        for q in re.finditer(r'<details id="([^"]+)" data-topic><summary>(.*?)</summary>(.*?)</details>', body, re.S):
            t["questions"].append({"id": q.group(1), "title": text_of(q.group(2)), "text": text_of(q.group(3))})
        for d in re.finditer(r'<div data-topic><dt>(.*?)</dt><dd>(.*?)</dd></div>', body, re.S):
            t["questions"].append({"id": t["id"], "title": text_of(d.group(1)), "text": text_of(d.group(2))})
        groups[-1][2].append(t)
    return src, groups


def page_head(title, desc, url):
    return TEMPLATE_HEAD.format(title=html.escape(title), desc=html.escape(desc), url=url, v=V, iv=V)


def toc(current, all_groups):
    out = ['<nav class="hp-toc" aria-label="Help topics">', '<details class="hp-toc-d" open>', "<summary>All topics</summary>",
           f'<p class="hp-toc-home"><a href="{BASE}"{" aria-current=\"page\"" if current is None else ""}>Help home</a></p>', "<ul class=\"hp-toc-areas\">"]
    for slug_, title, *_ in AREAS:
        here = slug_ == current
        out.append(f'<li{" class=\"is-here\"" if here else ""}><a href="{BASE}{slug_}/"{" aria-current=\"page\"" if here else ""}>{html.escape(title)}</a>')
        if here:
            out.append("<ul>")
            for gtitle, gid, topics in all_groups[slug_]:
                if gtitle:
                    out.append(f'<li class="hp-toc-g">{html.escape(gtitle)}</li>')
                for t in topics:
                    out.append(f'<li><a href="#{t["id"]}">{html.escape(t["title"])}</a></li>')
            out.append("</ul>")
        out.append("</li>")
    out += ["</ul>", "</details>", "</nav>"]
    return "\n".join(out)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources, groups = {}, {}
    for a, *_ in AREAS:
        sources[a], groups[a] = parse(a)
    owner = {}
    for a in groups:
        for _, gid, topics in groups[a]:
            if gid:
                owner[gid] = a
            for t in topics:
                owner[t["id"]] = a
                for q in t["questions"]:
                    owner.setdefault(q["id"], a)

    def relink(src, area):
        def fix(m):
            target = m.group(1)
            a = owner.get(target)
            if a and a != area:
                return f'href="{BASE}{a}/#{target}"'
            return m.group(0)
        return re.sub(r'href="#([^"]+)"', fix, src)

    # search index
    index = []
    for a, title, *_ in AREAS:
        for _, _, topics in groups[a]:
            for t in topics:
                if t["sum"] or not t["questions"]:
                    index.append({"t": t["title"], "s": t["sum"], "u": f"{BASE}{a}/#{t['id']}", "a": title,
                                  "k": t["text"][:1200].lower()})
                for q in t["questions"]:
                    index.append({"t": q["title"], "s": q["text"][:160], "u": f"{BASE}{a}/#{q['id']}",
                                  "a": f"{title} · {t['title']}", "k": q["text"][:600].lower()})
    (ROOT / "assets" / "gihelp-index.js").write_text(
        "// Generated by scripts/gihelp_build.py: the GameInventor help search index.\nwindow.GIHELP = "
        + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

    # area pages
    for i, (a, title, line, _) in enumerate(AREAS):
        url = f"{BASE}{a}/"
        prev_ = AREAS[i - 1] if i > 0 else None
        next_ = AREAS[i + 1] if i + 1 < len(AREAS) else None
        n = sum(len(t) for _, _, t in groups[a])
        pn = ['<nav class="hp-pn" aria-label="More help">']
        if prev_:
            pn.append(f'<a class="hp-pn-prev" href="{BASE}{prev_[0]}/"><span>Previous</span>{html.escape(prev_[1])}</a>')
        if next_:
            pn.append(f'<a class="hp-pn-next" href="{BASE}{next_[0]}/"><span>Next</span>{html.escape(next_[1])}</a>')
        pn.append("</nav>")
        body = relink(sources[a], a)
        page = (page_head(f"{title} — GameInventor Help — Quinde Studio", f"GameInventor help: {line}", url)
                + f"""<section class="hp-head hp-head--sub field-blue" aria-labelledby="top">
<div class="wrap">
<p class="crumb"><a href="/#apps">Apps</a> <span aria-hidden="true">/</span> <a href="/apps/gameinventor/">GameInventor</a> <span aria-hidden="true">/</span> <a href="{BASE}">Help</a></p>
<h1 id="top">{html.escape(title)}</h1>
<p class="lede">{html.escape(line)}</p>
{SEARCH}</div>
</section>

<div class="hp-body field-white">
<div class="wrap hp-grid">
{toc(a, groups)}
<div class="hp-main">
<p class="hp-meta muted small">{n} guides · Updated {UPDATED}</p>
{body}
{"".join(pn)}
</div>
</div>
</div>

""" + FOOT)
        (OUT / a).mkdir(exist_ok=True)
        (OUT / a / "index.html").write_text(page, encoding="utf-8")

    # hub
    cards = []
    for a, title, line, keys in AREAS:
        topics = [t for _, _, ts in groups[a] for t in ts]
        first = "".join(f'<li><a href="{BASE}{a}/#{t["id"]}">{html.escape(t["title"])}</a></li>' for t in topics[:4])
        more = f'<a class="hp-area-all" href="{BASE}{a}/">All {len(topics)} guides</a>' if len(topics) > 4 else f'<a class="hp-area-all" href="{BASE}{a}/">Open</a>'
        cards.append(f'<li class="hp-area"><h2><a href="{BASE}{a}/">{html.escape(title)}</a></h2><p class="hp-area-keys">{html.escape(keys)}</p>'
                     f'<p>{html.escape(line)}</p><ul>{first}</ul>{more}</li>')
    pop = "".join(f'<li><a href="{BASE}{a}/#{i}">{html.escape(t)}</a></li>' for a, i, t in POPULAR)
    total = sum(1 for a in groups for _, _, ts in groups[a] for _ in ts)
    hub = (page_head("GameInventor Help: guides, tutorials and answers — Quinde Studio",
                     "How to use GameInventor: cards and blueprints, boards, pieces, packaging, the rulebook, playtesting and printing. Step-by-step guides with screenshots, troubleshooting and answers.",
                     BASE)
           + f"""<section class="hp-head field-blue" aria-labelledby="top">
<div class="wrap">
<p class="crumb"><a href="/#apps">Apps</a> <span aria-hidden="true">/</span> <a href="/apps/gameinventor/">GameInventor</a></p>
<h1 id="top">{ICON}GameInventor Help</h1>
<p class="lede">Guides, tutorials and answers, from your first card to the file you send to the printer.</p>
{SEARCH}<ul class="hp-quick" aria-label="Popular">{pop}</ul>
<p class="hp-note">GameInventor is in development. This help follows the current build, updated {UPDATED}. {total} guides. Shortcuts show the Mac keys; on Windows and Linux use Ctrl for ⌘.</p>
</div>
</section>

<section class="hp-body field-white" aria-label="Help by area">
<div class="wrap">
<ul class="hp-areas">
{chr(10).join(cards)}
</ul>
<div class="hp-contact hp-contact--hub">
<h2>Still stuck?</h2>
<p><a class="btn btn--solid" href="{BASE}contact/">Contact support</a> <a class="btn" href="{BASE}known-issues/">Known issues</a></p>
<p>Write to <a href="mailto:support@quindestudio.com?subject=GameInventor">support@quindestudio.com</a>. Tell us what you were trying to do, what happened instead, and your computer and system version. A screenshot helps. In the app, <b>Help ▸ Report a bug…</b> fills most of that in for you.</p>
</div>
</div>
</section>

""" + FOOT)
    (OUT / "index.html").write_text(hub, encoding="utf-8")

    # contact support
    contact = relink(figures((SRC / "_contact.html").read_text(encoding="utf-8")), "contact")
    cpage = (page_head("Contact support — GameInventor Help — Quinde Studio",
                       "Get help with GameInventor: search the guides, check known issues, or write to the people who make it.",
                       f"{BASE}contact/")
             + f"""<section class="hp-head hp-head--sub field-blue" aria-labelledby="top">
<div class="wrap">
<p class="crumb"><a href="/#apps">Apps</a> <span aria-hidden="true">/</span> <a href="/apps/gameinventor/">GameInventor</a> <span aria-hidden="true">/</span> <a href="{BASE}">Help</a></p>
<h1 id="top">Contact support</h1>
<p class="lede">Tell us what is going on. We will suggest a guide that may answer it right away, and help you write a message we can act on the first time.</p>
</div>
</section>

<div class="hp-body field-white">
<div class="wrap">
{contact}
</div>
</div>

""" + FOOT)
    (OUT / "contact").mkdir(exist_ok=True)
    (OUT / "contact" / "index.html").write_text(cpage, encoding="utf-8")

    # sitemap
    sm = ROOT / "sitemap.xml"
    s = sm.read_text(encoding="utf-8")
    s = re.sub(r"  <url><loc>https://quindestudio\.com/apps/gameinventor/help/[^<]*</loc>.*?</url>\n", "", s)
    entries = f"  <url><loc>https://quindestudio.com{BASE}</loc><lastmod>{LASTMOD}</lastmod><priority>0.6</priority></url>\n  <url><loc>https://quindestudio.com{BASE}contact/</loc><lastmod>{LASTMOD}</lastmod><priority>0.5</priority></url>\n" + "".join(
        f"  <url><loc>https://quindestudio.com{BASE}{a}/</loc><lastmod>{LASTMOD}</lastmod><priority>0.5</priority></url>\n" for a, *_ in AREAS)
    s = s.replace("  <url><loc>https://quindestudio.com/apps/gameinventor/privacy/</loc>", entries + "  <url><loc>https://quindestudio.com/apps/gameinventor/privacy/</loc>", 1)
    sm.write_text(s, encoding="utf-8")
    print(f"hub + {len(AREAS)} area pages, {total} guides, {len(index)} search entries")


if __name__ == "__main__":
    main()
