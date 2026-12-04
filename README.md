# Microwave Oven Repair Nairobi — static site

Live: https://microwaveovenrepairnairobi.github.io/

## Structure
- `index.html`, `microwave-repair-nairobi-service.html`, `microwave-problems.html`, `area.html`, `lavington.html`, `runda.html`, `kiambu.html`, `contact.html`, `404.html` — generated pages (do not hand-edit)
- `assets/css/site.css`, `assets/js/site.js` — the only stylesheet and script, used by every page
- `_build/build.py` — shared header, footer, navigation, `<head>`, canonicals and JSON-LD
- `_build/content/*.json` and `_build/src/home-body.html` — page copy

## Editing
1. Change copy in `_build/content/` (or `_build/src/home-body.html`), or shared parts in `_build/build.py`.
2. Run `python3 _build/build.py` (needs only Python 3).
3. Commit and push. `_build/` is ignored by GitHub Pages.

Constants (phone, email, domain, partner link, date) are at the top of `build.py`.
