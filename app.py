from pathlib import Path


ROOT = Path(__file__).resolve().parent / "www"
ASSETS = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styl.css": ("styl.css", "text/css; charset=utf-8"),
    "/lew.png": ("lew.png", "image/png"),
}
HEADERS = [
    ("Content-Security-Policy", "default-src 'none'; style-src 'self'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"),
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("Cache-Control", "no-cache"),
]


def app(environ, start_response):
    method = environ.get("REQUEST_METHOD")
    path = environ.get("PATH_INFO")
    extra = []
    if method not in {"GET", "HEAD"}:
        status, content_type, body = "405 Method Not Allowed", "text/plain", b"Method not allowed\n"
        extra.append(("Allow", "GET, HEAD"))
    elif path in ASSETS:
        filename, content_type = ASSETS[path]
        status, body = "200 OK", (ROOT / filename).read_bytes()
    elif path == "/healthz":
        status, content_type, body = "200 OK", "text/plain", b"ok\n"
    else:
        status, content_type, body = "404 Not Found", "text/plain", b"Not found\n"
    start_response(status, HEADERS + [("Content-Type", content_type), ("Content-Length", str(len(body)))] + extra)
    return [b"" if method == "HEAD" else body]
