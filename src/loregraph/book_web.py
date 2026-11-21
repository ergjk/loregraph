#!/usr/bin/env python3
"""Local multi-book browser over P-01 extraction data (stdlib only).

Technical-accumulation tool, NOT a product:
- binds 127.0.0.1 only; serves static UI + read-only JSON APIs;
- books are directories: books/<id>/meta.json + books/<id>/book.json;
- no model calls, no external network, no CDN.
"""
import argparse
import json
import mimetypes
import os
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
WEBUI_DIR = REPO_ROOT / "webui"
BOOK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
STATIC = {
    "/": "index.html",
    "/index.html": "index.html",
    "/app.js": "app.js",
    "/style.css": "style.css",
    "/vendor/graph-utils.js": "vendor/graph-utils.js",
}


class Library:
    def __init__(self, books_dir):
        self.dir = Path(books_dir)

    def books(self):
        out = []
        if not self.dir.is_dir():
            return out
        for child in sorted(self.dir.iterdir()):
            if not child.is_dir():
                continue
            meta_path = child / "meta.json"
            data_path = child / "book.json"
            if not (meta_path.is_file() and data_path.is_file()):
                continue
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            meta.setdefault("id", child.name)
            out.append(meta)
        return out

    def book(self, book_id):
        if not BOOK_ID_RE.match(book_id or ""):
            return None, None
        base = self.dir / book_id
        meta_path, data_path = base / "meta.json", base / "book.json"
        if not (meta_path.is_file() and data_path.is_file()):
            return None, None
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            data = json.loads(data_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None, None
        return meta, data


def make_handler(library):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LoreGraphBookWeb/0.1"

        def log_message(self, *args):
            pass

        def reply(self, status, data, content_type="application/json; charset=utf-8"):
            body = data if isinstance(data, bytes) else json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def local_request(self):
            host = urlparse("//" + self.headers.get("Host", "")).hostname
            origin = self.headers.get("Origin")
            allowed = {"127.0.0.1", "localhost", "::1"}
            if host not in allowed:
                return False
            if origin and origin not in (
                "http://127.0.0.1:%d" % self.server.server_port,
                "http://localhost:%d" % self.server.server_port,
            ):
                return False
            return True

        def do_GET(self):
            if not self.local_request():
                return self.reply(403, {"error": "本地访问限定（127.0.0.1）"})
            path = urlparse(self.path).path
            if path == "/api/health":
                return self.reply(200, {"ok": True})
            if path == "/api/books":
                return self.reply(200, {"books": library.books()})
            m = re.fullmatch(r"/api/books/([a-z0-9][a-z0-9_-]{0,63})", path)
            if m:
                meta, data = library.book(m.group(1))
                if meta is None:
                    return self.reply(404, {"error": "book not found"})
                return self.reply(200, {"meta": meta, "book": data})
            if path in STATIC:
                file_path = WEBUI_DIR / STATIC[path]
                if not file_path.is_file():
                    return self.reply(404, {"error": "static file missing"})
                ctype = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"
                if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                    ctype += "; charset=utf-8"
                return self.reply(200, file_path.read_bytes(), ctype)
            return self.reply(404, {"error": "not found"})

    return Handler


def make_server(books_dir, port=0):
    library = Library(books_dir)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(library))
    return server, library


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--books-dir", default=str(REPO_ROOT / "books"))
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--open", action="store_true")
    args = ap.parse_args(argv)
    server, library = make_server(args.books_dir, args.port)
    url = "http://127.0.0.1:%d" % server.server_port
    print("BOOK_WEB_OK url=%s books_dir=%s books=%d"
          % (url, args.books_dir, len(library.books())), flush=True)
    if args.open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("BOOK_WEB_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(2)
