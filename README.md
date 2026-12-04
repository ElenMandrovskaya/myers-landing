# Myers landing

Static site: plain HTML, CSS and a little JS. No build step.

- `index.html` the new landing page (edit texts here)
- `css/main.css` all styles of the new page
- `js/main.js` header, menu, sliders, scroll animations, film, contact form
- `img/slides/` slide backgrounds in WebP (`-d-` desktop, `-m-` mobile)
- `img/cards/` Solutions cards
- `media/` hero loop, film, posters
- `legacy.html` (+ `css/webflow-export.css`, `css/site.css`, `js/site.js`) the old Webflow version, for comparison only
- `tools/render.py` generator used once to build `index.html` from the Webflow content; `tools/build.py` builds `legacy.html`

## Run locally
    python3 -m http.server 8000   # then open http://localhost:8000

## Contact form
In `index.html` replace `FORM_ENDPOINT` in `<form id="contact-form" action="FORM_ENDPOINT">` with your form service URL (Formspree, Web3Forms, etc.).

## Deploy on GitHub Pages
Settings → Pages → Deploy from a branch → `main` / root. For the custom domain add a `CNAME` file with the domain and a CNAME DNS record pointing to `<user>.github.io`.

## Legal pages and cookie consent

- `privacy.html` and `terms.html` are built by `python3 tools/legal.py` (run it after `tools/render.py`; it reuses the header and footer from `index.html`).
- Placeholders are highlighted on the pages (`<mark class="todo">`) — replace them in `tools/legal.py` with the real company details and re-run. Have the final text checked by a lawyer.
- `js/cookies.js` shows the consent banner and the settings dialog. The choice is saved in `localStorage` (`myers-consent`). The footer “Cookie settings” button reopens it.
- To add analytics or marketing tags, write them as `<script type="text/plain" data-consent="analytics" src="…"></script>` (or `marketing`). They run only after consent. Then list the tool in the Privacy Policy and bump `VERSION` in `cookies.js` to ask everyone again.

## Fonts and icons (self-hosted)

- Fonts (Inter, Inter Tight; variable, Latin + Latin Extended) live in `fonts/` and are declared at the top of `css/main.css`. Nothing is loaded from Google.
- Icons are inlined as SVG by `tools/render.py` from `tools/icons/*.svg` (Lucide 0.460.0, ISC license). To use a new icon, download it to `tools/icons/<name>.svg` from `https://unpkg.com/lucide-static@0.460.0/icons/<name>.svg`, then re-run `render.py` and `legal.py`.
- The site makes no third-party requests on load, apart from the product video links the user clicks.

## Languages (English, Czech, German)

- English is the source: `tools/render.py` (landing, content in `tools/content.json`) and `tools/legal.py` (privacy, terms) write the English pages.
- `tools/i18n.py` translates them with the dictionaries `tools/i18n/cs.json` and `tools/i18n/de.json` (key = the English string exactly as in the HTML) and writes `cs/` and `de/`. It also adds the language switcher, `hreflang` and canonical links.
- Full rebuild after any change:

  ```
  python3 tools/render.py && python3 tools/legal.py && python3 tools/i18n.py
  ```
- Changed or added an English text? Run `python3 tools/i18n.py --check`: it lists strings that have no translation yet (they show in English until you add them to the JSON files). `--keys` rewrites `tools/i18n/_keys.json` with all current English strings.
- Cookie banner texts live in `js/cookies.js` (`TEXTS`); form messages are `data-msg-*` attributes on the form.
- First visit: the English page sends visitors whose browser language is Czech or German to `cs/` or `de/`; the choice made with the switcher is remembered in `localStorage` (`myers-lang`).
- When the real domain is known, change `SITE` in `tools/i18n.py` (and the og:image URL in `tools/render.py`).
- Have the Czech and German legal texts reviewed by a lawyer or native speaker.
