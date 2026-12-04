"""Tiny dependency-free Markdown renderer + front-matter parser for the blog.
Supports: # headings, paragraphs, **bold**, *italic*, `code`, [links](url), ![images](url),
bullet/numbered lists, > blockquotes, ``` code fences, --- rules, and | tables |.
Raw HTML is escaped, so post files can't inject markup or scripts.
"""
import re, html

def esc(s): return html.escape(s, quote=True)

_SAFE_URL = re.compile(r'^(https?://|mailto:|tel:|/|#|\./|\.\./)', re.I)
def _url(u):
    u = u.strip()
    return u if _SAFE_URL.match(u) or re.match(r'^[\w./-]+$', u) else '#'

def slugify(t):
    s = re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
    return s or 'section'

def inline(t):
    codes = []
    def keep(m):
        codes.append('<code>' + esc(m.group(1)) + '</code>'); return f'\x00{len(codes)-1}\x00'
    t = re.sub(r'`([^`]+)`', keep, t)
    t = esc(t)
    t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+&quot;([^&]*)&quot;)?\)',
               lambda m: f'<img src="{_url(html.unescape(m.group(2)))}" alt="{m.group(1)}" loading="lazy">', t)
    def link(m):
        u = _url(html.unescape(m.group(2)))
        ext = u.startswith('http')
        return f'<a href="{u}"' + (' target="_blank" rel="noopener"' if ext else '') + f'>{m.group(1)}</a>'
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    t = re.sub(r'(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])', r'<em>\1</em>', t)
    return re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], t)

def render(md, heading_ids=True):
    lines = md.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    out, i, toc = [], 0, []
    while i < len(lines):
        ln = lines[i]
        if not ln.strip(): i += 1; continue
        if ln.strip().startswith('```'):
            buf = []; i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'): buf.append(lines[i]); i += 1
            i += 1; out.append('<pre><code>' + esc('\n'.join(buf)) + '</code></pre>'); continue
        m = re.match(r'^(#{1,4})\s+(.*?)\s*#*\s*$', ln)
        if m:
            lvl = max(2, len(m.group(1)))          # post title is the page <h1>; body starts at h2
            txt = m.group(2); sid = slugify(re.sub(r'[*_`]', '', txt))
            if lvl == 2: toc.append((sid, re.sub(r'[*_`]', '', txt)))
            out.append(f'<h{lvl}' + (f' id="{sid}"' if heading_ids else '') + f'>{inline(txt)}</h{lvl}>'); i += 1; continue
        if re.match(r'^(-{3,}|\*{3,})\s*$', ln): out.append('<hr>'); i += 1; continue
        if ln.lstrip().startswith('>'):
            buf = []
            while i < len(lines) and lines[i].lstrip().startswith('>'): buf.append(re.sub(r'^\s*>\s?', '', lines[i])); i += 1
            out.append('<blockquote>' + render('\n'.join(buf), False) + '</blockquote>'); continue
        if '|' in ln and i + 1 < len(lines) and re.match(r'^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$', lines[i + 1]):
            cells = lambda s: [c.strip() for c in s.strip().strip('|').split('|')]
            head = cells(ln); i += 2; rows = []
            while i < len(lines) and '|' in lines[i] and lines[i].strip(): rows.append(cells(lines[i])); i += 1
            h = '<tr>' + ''.join(f'<th>{inline(c)}</th>' for c in head) + '</tr>'
            b = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in r) + '</tr>' for r in rows)
            out.append(f'<div class="pg-table-wrap"><table>{h}{b}</table></div>'); continue
        m = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)', ln)
        if m:
            ordered = m.group(2)[0].isdigit(); tag = 'ol' if ordered else 'ul'; items = []
            while i < len(lines):
                mm = re.match(r'^(\s*)([-*+]|\d+[.)])\s+(.*)', lines[i])
                if mm: items.append(mm.group(3)); i += 1
                elif lines[i].startswith('  ') and lines[i].strip() and items: items[-1] += ' ' + lines[i].strip(); i += 1
                else: break
            out.append(f'<{tag}>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + f'</{tag}>'); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#{1,4}\s|```|>|[-*+]\s|\d+[.)]\s|-{3,}\s*$)', lines[i]):
            buf.append(lines[i].strip()); i += 1
        if not buf: buf = [lines[i].strip()]; i += 1
        out.append('<p>' + inline(' '.join(buf)) + '</p>')
    render.toc = toc
    return '\n'.join(out)

# ───────────── front matter ─────────────
def parse(text):
    """Return (meta dict, body). Front matter is a simple `key: value` block between --- lines."""
    text = text.replace('\r\n', '\n').lstrip('\ufeff')
    meta, body = {}, text
    if text.startswith('---\n'):
        end = text.find('\n---', 4)
        if end != -1:
            for ln in text[4:end].split('\n'):
                if ':' in ln and not ln.lstrip().startswith('#'):
                    k, v = ln.split(':', 1); meta[k.strip().lower()] = v.strip()
            body = text[end + 4:].lstrip('\n')
    for k, v in list(meta.items()):
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'': meta[k] = v[1:-1]
    return meta, body

def dump(meta, body):
    order = ['title', 'description', 'date', 'updated', 'author', 'tags', 'image', 'draft']
    keys = [k for k in order if k in meta] + [k for k in meta if k not in order]
    def q(v):
        v = str(v)
        return '"' + v.replace('"', '\\"') + '"' if re.search(r'[:#"]', v) and not re.match(r'^\d{4}-\d{2}-\d{2}$', v) else v
    fm = '\n'.join(f'{k}: {q(meta[k])}' for k in keys if str(meta[k]) != '')
    return f'---\n{fm}\n---\n\n{body.strip()}\n'
