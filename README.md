# Microwave Oven Repair Nairobi — static site

Live: https://microwaveovenrepairnairobi.github.io/

## Structure
- `index.html`, service/problem/area/contact pages, `404.html`, `blog/` — **generated**, don't hand-edit
- `assets/css/site.css`, `assets/js/site.js` — the only stylesheet and script
- `assets/uploads/` — images uploaded through the blog editor
- `content/posts/*.md` — **blog posts (the source of truth)**
- `_build/build.py` — shared header/footer/nav/`<head>`/JSON-LD, sitemap, feed, llms.txt
- `_build/cms.py`, `_build/admin/` — the blog CMS (local only, never published)
- `_build/content/*.json`, `_build/src/` — copy for the non-blog pages
- `_config.yml` keeps `content/`, `_build/` and `.github/` out of the published site

## Blog CMS
```
python3 _build/cms.py serve             # visual editor: http://127.0.0.1:8765/admin/
python3 _build/cms.py new "Post title"  # new draft in content/posts/
python3 _build/cms.py list
python3 _build/cms.py build             # rebuild everything
```
Needs only Python 3. Saving in the editor writes the markdown file and rebuilds the site; then commit and push.

### Post format (`content/posts/my-post.md`)
```
---
title: "Post title"
description: "120–160 characters for Google and the blog list"
date: 2026-12-04
updated: 2026-12-10      # optional
author: Jane Doe          # optional; default is the business
tags: microwave, safety
image: /assets/uploads/cover.jpg   # optional, 1200x630 ideal
image_alt: Describe the cover      # optional
draft: false              # true = not built, not in sitemap
---

Markdown body. Headings start at `##` (the title is the page's H1).
```
File name = URL: `my-post.md` → `/blog/my-post.html`. Use lowercase letters, numbers and hyphens.
Supported markdown: headings, bold/italic, links, images, lists, quotes, code blocks, tables, rules. Raw HTML is escaped.

### Publishing without a computer
`.github/workflows/build.yml` rebuilds and commits the site whenever `content/posts/**` changes on `main`, so you can also
create/edit a `.md` file directly on github.com. (Repo Settings → Actions → General → Workflow permissions must allow read/write.)

## Every build also produces
`sitemap.xml` (with posts), `feed.xml` (RSS), `llms.txt` (blog list auto-added; edit the intro in `_build/src/llms.base.txt`), `robots.txt`.
