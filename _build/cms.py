#!/usr/bin/env python3
"""Mini CMS for the blog. Zero dependencies (Python 3.8+).

  python3 _build/cms.py serve            # open the editor at http://127.0.0.1:8765/admin/
  python3 _build/cms.py new "Post title" # create content/posts/<slug>.md
  python3 _build/cms.py list             # list posts (drafts marked)
  python3 _build/cms.py build            # rebuild the whole site

Posts are plain markdown files in content/posts/. The editor only ever listens on
127.0.0.1 and writes to that folder and assets/uploads/; it is never published.
"""
import argparse, base64, datetime, http.server, json, mimetypes, os, re, socketserver, subprocess, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
import mdlite, build as site

POSTS = os.path.join(ROOT, 'content', 'posts')
UPLOADS = os.path.join(ROOT, 'assets', 'uploads')
SLUG_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
IMG_EXT = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.svg'}
MAX_UPLOAD = 6 * 1024 * 1024

def slugify(t):
    s = re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
    return s[:80].strip('-') or 'post'

def unique_slug(base):
    s, n = base, 2
    while os.path.exists(os.path.join(POSTS, s + '.md')):
        s = f'{base}-{n}'; n += 1
    return s

def read_post(slug):
    if not SLUG_RE.match(slug): raise ValueError('bad slug')
    with open(os.path.join(POSTS, slug + '.md'), encoding='utf-8') as f:
        meta, body = mdlite.parse(f.read())
    return dict(slug=slug, meta=meta, body=body)

def write_post(slug, meta, body):
    if not SLUG_RE.match(slug): raise ValueError('Slug may only contain lowercase letters, numbers and hyphens')
    os.makedirs(POSTS, exist_ok=True)
    clean = {k: str(v).strip() for k, v in meta.items() if str(v).strip() != '' and k in
             ('title', 'description', 'date', 'updated', 'author', 'tags', 'image', 'image_alt', 'draft')}
    if not clean.get('title'): raise ValueError('Title is required')
    if clean.get('date') and not re.match(r'^\d{4}-\d{2}-\d{2}$', clean['date']): raise ValueError('Date must be YYYY-MM-DD')
    if clean.get('image') and not re.match(r'^(https?://|/)', clean['image']): raise ValueError('Image must start with / or https://')
    with open(os.path.join(POSTS, slug + '.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(mdlite.dump(clean, body))

def list_posts():
    out = []
    if os.path.isdir(POSTS):
        for fn in sorted(os.listdir(POSTS)):
            if fn.endswith('.md') and SLUG_RE.match(fn[:-3]):
                m, b = mdlite.parse(open(os.path.join(POSTS, fn), encoding='utf-8').read())
                out.append(dict(slug=fn[:-3], title=m.get('title', fn[:-3]), date=m.get('date', ''),
                                draft=str(m.get('draft', 'false')).lower() in ('true', 'yes', '1')))
    out.sort(key=lambda p: (p['date'], p['slug']), reverse=True)
    return out

def rebuild():
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        site.build_all()
    return buf.getvalue().strip()

# ───────────────────────── local web server ─────────────────────────
class Handler(http.server.BaseHTTPRequestHandler):
    server_version = 'MiniCMS'
    def log_message(self, *a): pass
    def _host_ok(self):
        h = (self.headers.get('Host') or '').split(':')[0]
        return h in ('127.0.0.1', 'localhost')
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
    def _file(self, path, ctype=None):
        try: data = open(path, 'rb').read()
        except OSError: return self._json({'error': 'not found'}, 404)
        self.send_response(200); self.send_header('Content-Type', ctype or mimetypes.guess_type(path)[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(len(data))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        if not self._host_ok(): return self._json({'error': 'forbidden'}, 403)
        u = urllib.parse.urlparse(self.path); p = urllib.parse.unquote(u.path)
        if p in ('/admin', '/admin/'): return self._file(os.path.join(HERE, 'admin', 'index.html'), 'text/html; charset=utf-8')
        if p == '/api/posts': return self._json(list_posts())
        if p.startswith('/api/post/'):
            try: return self._json(read_post(p[len('/api/post/'):]))
            except Exception: return self._json({'error': 'not found'}, 404)
        # preview the built site (read-only, confined to ROOT, never serves source folders)
        rel = p.lstrip('/') or 'index.html'
        if rel.endswith('/'): rel += 'index.html'
        full = os.path.normpath(os.path.join(ROOT, rel))
        top = rel.split('/')[0]
        if not full.startswith(ROOT + os.sep) or top in ('_build', 'content', '.git', '.github') or not os.path.isfile(full):
            return self._json({'error': 'not found'}, 404)
        return self._file(full)

    def do_POST(self):  return self._mutate('POST')
    def do_DELETE(self): return self._mutate('DELETE')

    def _mutate(self, method):
        # Blocks drive-by requests from other websites: they cannot set this header without a CORS preflight, which we never grant.
        if not self._host_ok() or self.headers.get('X-CMS') != '1': return self._json({'error': 'forbidden'}, 403)
        p = urllib.parse.unquote(urllib.parse.urlparse(self.path).path)
        n = int(self.headers.get('Content-Length') or 0)
        if n > MAX_UPLOAD * 2: return self._json({'error': 'too large'}, 413)
        try: data = json.loads(self.rfile.read(n) or b'{}')
        except ValueError: return self._json({'error': 'bad json'}, 400)
        try:
            if method == 'POST' and p == '/api/preview':
                return self._json({'html': mdlite.render(data.get('body', ''))})
            if method == 'POST' and p == '/api/save':
                slug = data.get('slug') or ''
                if not slug:
                    slug = unique_slug(slugify(data.get('meta', {}).get('title', '')))
                old = data.get('oldSlug') or ''
                if slug != old and os.path.exists(os.path.join(POSTS, slug + '.md')):
                    raise ValueError(f'A post with the slug "{slug}" already exists')
                write_post(slug, data.get('meta', {}), data.get('body', ''))
                if old and old != slug and SLUG_RE.match(old) and os.path.exists(os.path.join(POSTS, old + '.md')):
                    os.remove(os.path.join(POSTS, old + '.md'))
                return self._json({'slug': slug, 'build': rebuild()})
            if method == 'DELETE' and p.startswith('/api/post/'):
                slug = p[len('/api/post/'):]
                if not SLUG_RE.match(slug): raise ValueError('bad slug')
                os.remove(os.path.join(POSTS, slug + '.md'))
                return self._json({'ok': True, 'build': rebuild()})
            if method == 'POST' and p == '/api/upload':
                name = os.path.basename(data.get('name', 'image'))
                stem, ext = os.path.splitext(name.lower())
                if ext not in IMG_EXT: raise ValueError('Only jpg, png, webp, gif or svg images are allowed')
                raw = base64.b64decode(data.get('data', ''), validate=True)
                if len(raw) > MAX_UPLOAD: raise ValueError('Image is over 6 MB')
                os.makedirs(UPLOADS, exist_ok=True)
                fn = slugify(stem) + ext
                k = 2
                while os.path.exists(os.path.join(UPLOADS, fn)): fn = f'{slugify(stem)}-{k}{ext}'; k += 1
                open(os.path.join(UPLOADS, fn), 'wb').write(raw)
                return self._json({'url': '/assets/uploads/' + fn})
            if method == 'POST' and p == '/api/build':
                return self._json({'build': rebuild()})
        except ValueError as ex:
            return self._json({'error': str(ex)}, 400)
        except Exception as ex:
            return self._json({'error': 'server error: ' + str(ex)}, 500)
        return self._json({'error': 'not found'}, 404)

class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

def serve(port):
    rebuild()
    srv = Server(('127.0.0.1', port), Handler)
    print(f'Editor:  http://127.0.0.1:{port}/admin/\nPreview: http://127.0.0.1:{port}/blog/\nPress Ctrl+C to stop. Commit and push to publish.')
    try: srv.serve_forever()
    except KeyboardInterrupt: print('\nStopped.')

# ───────────────────────── CLI ─────────────────────────
def main():
    ap = argparse.ArgumentParser(description='Blog CMS')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('serve'); s.add_argument('--port', type=int, default=8765)
    n = sub.add_parser('new'); n.add_argument('title'); n.add_argument('--publish', action='store_true', help='not a draft')
    sub.add_parser('list'); sub.add_parser('build')
    a = ap.parse_args()
    if a.cmd == 'serve': serve(a.port)
    elif a.cmd == 'new':
        slug = unique_slug(slugify(a.title))
        write_post(slug, dict(title=a.title, description='', date=datetime.date.today().isoformat(), tags='', draft='false' if a.publish else 'true'), 'Write your article here.\n\n## First section\n')
        print('Created', os.path.relpath(os.path.join(POSTS, slug + '.md'), ROOT))
    elif a.cmd == 'list':
        for p in list_posts(): print(f"{p['date']:10}  {'DRAFT ' if p['draft'] else '      '} {p['slug']}  —  {p['title']}")
    elif a.cmd == 'build': print(rebuild())

if __name__ == '__main__':
    main()
