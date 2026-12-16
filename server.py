"""Loopback-only media server. No directory listing, writes, CORS or upload endpoints."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

WEB = Path(__file__).resolve().parent / "web"
TYPES = {".html":"text/html; charset=utf-8", ".css":"text/css", ".js":"text/javascript",
         ".svg":"image/svg+xml", ".jpg":"image/jpeg", ".mp4":"video/mp4"}


def interval(value, n):
    match = re.fullmatch(r"bytes=(\d*)-(\d*)", value)
    if not match or not any(match.groups()):
        raise ValueError()
    x, y = match.groups()
    start = int(x) if x else max(0, n-int(y))
    stop = min(n, int(y)+1) if x and y else n
    if start >= stop:
        raise ValueError()
    return start, stop


def handler(base, share):
    catalog = json.loads((base/"catalog.json").read_text())
    routes = {"/"+file:WEB/file for file in ("index.html","style.css","app.js","season.js","wordmark.svg")}
    routes["/"] = routes["/index.html"]
    approved = set(share)
    for row in catalog["titles"]:
        key = row["id"]
        if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,47}",key):
            raise ValueError("ID")
        if key in approved and row.get("localOnly", False) is not False:
            raise ValueError("This title is restricted to household playback")
        row["share"] = key in approved
        approved.discard(key)
        for ext in (".mp4",".jpg"):
            name = key+ext
            file = base/name
            if file.is_symlink() or not file.is_file():
                raise ValueError("Missing media file")
            routes["/"+name] = file
    if approved:
        raise ValueError("Unknown sharing ID")

    class Catalog(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            if self.headers.get("Host") not in {f"{x}:{self.server.server_port}" for x in ("127.0.0.1","localhost")}:
                return self.send_error(403)
            route = urlsplit(self.path).path
            if route == "/catalog.json":
                data = json.dumps(catalog).encode()
                self.headers_for(200,"application/json",len(data))
                self.end_headers()
                if self.command=="GET":
                    self.wfile.write(data)
                return
            path = routes.get(route)
            if path is None or path.is_symlink() or not path.is_file():
                return self.send_error(404)
            size = path.stat().st_size
            header = self.headers.get("Range")
            try:
                a,b = interval(header,size) if header else (0,size)
            except ValueError:
                self.send_response(416)
                self.send_header("Content-Range",f"bytes */{size}")
                self.end_headers()
                return
            self.headers_for(206 if header else 200,TYPES[path.suffix],b-a)
            self.send_header("Accept-Ranges","bytes")
            if header:
                self.send_header("Content-Range",f"bytes {a}-{b-1}/{size}")
            self.end_headers()
            if self.command=="HEAD":
                return
            try:
                with path.open("rb") as f:
                    f.seek(a)
                    while a < b:
                        data = f.read(min(256*1024,b-a))
                        if not data:
                            break
                        self.wfile.write(data)
                        a += len(data)
            except (BrokenPipeError, ConnectionResetError):
                return

        def headers_for(self, status, content, length):
            self.send_response(status)
            self.send_header("Content-Type",content)
            self.send_header("Content-Length",str(length))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cross-Origin-Resource-Policy","same-origin")
            self.send_header("Content-Security-Policy",
                "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
    return Catalog


def serve(folder, port, share):
    with ThreadingHTTPServer(("127.0.0.1",port),handler(folder,share)) as http:
        print(f"DADFLIX is running at http://127.0.0.1:{http.server_port}",flush=True)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass
