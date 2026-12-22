# quindestudio.com

Static site for Quinde Studio and Word Laddered. No build step, no dependencies, no third-party requests.

This folder is separate from the game's Xcode project. `Logo/` holds the source logo; the site uses processed copies in `assets/`.

## Preview

    python3 -m http.server 8765

Then open http://localhost:8765/. Links are root-relative (`/assets/...`), so preview over HTTP, not `file://`.

## Layout

| Path | What |
|---|---|
| `index.html` | Studio home with the Word Laddered hero, playable demo, rules, features, contact |
| `games/<name>/`, `apps/<name>/` | One page per project: Word Laddered, Magic Mountain, Automata Dungeon, GameInventor, Dusk, RepoSync |
| `press/ support/ privacy/ terms/` | Press kit, support (App Store Support URL), privacy index (website privacy plus links to each app's policy), terms |
| `games/<name>/privacy/`, `apps/<name>/privacy/` | One privacy policy per game or app. Word Laddered's App Store Privacy Policy URL is `/games/word-laddered/privacy/` |
| `404.html` | Not-found page |
| `assets/site.css` | All styles. Two colours (`--blue`, `--white`); type, spacing and layout follow the golden ratio |
| `assets/heromap.js` | Magic Mountain's living map (ported from the game's own website) |
| `assets/video` | The Magic Mountain how-to-play video (17 MB) and its poster |
| `assets/project.js` | Project pages: in-page navigation and five small previews (Dusk warmth, RepoSync limits, GameInventor card, Magic Mountain frames, Automata Dungeon sandbox) |
| `assets/viewer.js`, `assets/viewer.css` | Every page: click an image to enlarge it on liquid glass (× button, Esc or a click outside the frame closes; arrows, keys and swipes step through), and the glass carousels. Images inside links, SVGs, anything under 180 px, `[data-no-zoom]`, and elements with their own zoom or tilt (`[data-zoom]`, `[data-tilt]`) are left alone |
| `scripts/gihelp_build.py`, `scripts/gihelp/` | The GameInventor help centre (`apps/gameinventor/help/`): one source file per area, built into the hub, area pages, contact page, search index (`assets/gihelp-index.js`) and sitemap entries. Write `[[fig:name|alt|caption]]` for a screenshot in `assets/img/gi-help-<name>.webp`. After editing, run `python3 scripts/gihelp_build.py`, then `scripts/images.py` and `scripts/viewer.py`. Screenshots use the Chess sample game only |
| `scripts/viewer.py` | Links the viewer on every page and builds each project page's carousel from its `a.zoom` screenshots. Run it after adding screenshots or pages; bump `V` in it when `viewer.*` change |
| `assets/engine.js`, `assets/demo.js` | Demo board: simplified game rules (engine) and the DOM driver |
| `assets/` icons, `og-image.png`, `favicon.svg`, `favicon.ico` | Brand and social images |
| `_headers` | Security headers and caching for Netlify / Cloudflare Pages |
| `CNAME`, `.nojekyll` | GitHub Pages custom domain support |
| `robots.txt`, `sitemap.xml`, `site.webmanifest`, `.well-known/security.txt` | Crawlers, PWA metadata, security contact |

The HTML pages were generated from one template; edit them directly now.
When you change `site.css` or the scripts, bump the `?v=` query in the HTML so browsers refetch.

## Images

Put full-size images in `assets/img/` (webp, jpg or png), use them in the HTML as `<img src="/assets/img/name.webp" width=… height=…>`, then run:

    python3 scripts/images.py

It makes smaller copies (`name-480.webp`, `-800`, `-1200`, `-1600`, never wider than the original) and adds `srcset` and `sizes` to every `<img>` that shows the image, so phones download small files and large screens get sharp ones. It only rebuilds what changed; `--check` shows what it would do. Needs Pillow. Add a class to `SIZES` in the script when a new layout draws images at a new width.

## Before it goes live

- [ ] Set up mailboxes: `hello@`, `support@`, `privacy@`, `security@quindestudio.com` (or change them everywhere).
- [ ] Choose a host and point DNS at it. Cloudflare Pages or Netlify apply `_headers` (CSP, HSTS, etc.). GitHub Pages ignores it; the pages carry a CSP meta tag as a fallback.
- [ ] Confirm HTTPS works on `quindestudio.com` and `www` redirects to it.
- [ ] Re-read each app's privacy policy against its shipping build. The RepoSync, GameInventor and Automata Dungeon policies were written from their source code on 25 November 2026.
- [ ] Have `terms/` and `privacy/` reviewed by a lawyer. They are plain-language drafts with no governing-law clause.
- [ ] Update `lastmod` in `sitemap.xml` and the "Last updated" dates when content changes.
- [ ] After launch: add the App Store badge and link, a `apple-itunes-app` Smart App Banner meta tag (needs the app ID), real screenshots and the trailer on `/press/`, and update the `MobileApplication` JSON-LD with the store URL.

## Checks

Colours are only `#1030ff` and `#ffffff`; text contrast is 7.3:1. Keyboard, screen-reader and reduced-motion paths are covered; there are no cookies, no analytics, and no inline scripts or styles (the CSP forbids them).
