from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent / "www"
ASSETS = {'/': ('index.html', 'text/html; charset=utf-8'), '/assets/index.css': ('assets/index.css', 'text/css; charset=utf-8'), '/index.html': ('index.html', 'text/html; charset=utf-8'), '/assets/blog.css': ('assets/blog.css', 'text/css; charset=utf-8'), '/blog.html': ('blog.html', 'text/html; charset=utf-8'), '/assets/kontakt.css': ('assets/kontakt.css', 'text/css; charset=utf-8'), '/kontakt.html': ('kontakt.html', 'text/html; charset=utf-8'), '/assets/dokumenty.css': ('assets/dokumenty.css', 'text/css; charset=utf-8'), '/dokumenty.html': ('dokumenty.html', 'text/html; charset=utf-8'), '/assets/licencja.css': ('assets/licencja.css', 'text/css; charset=utf-8'), '/licencja.html': ('licencja.html', 'text/html; charset=utf-8'), '/assets/logowanie.css': ('assets/logowanie.css', 'text/css; charset=utf-8'), '/logowanie.html': ('logowanie.html', 'text/html; charset=utf-8'), '/assets/rejestracja.css': ('assets/rejestracja.css', 'text/css; charset=utf-8'), '/rejestracja.html': ('rejestracja.html', 'text/html; charset=utf-8'), '/assets/pobierz.css': ('assets/pobierz.css', 'text/css; charset=utf-8'), '/pobierz.html': ('pobierz.html', 'text/html; charset=utf-8'), '/assets/panel-opis.css': ('assets/panel-opis.css', 'text/css; charset=utf-8'), '/panel-opis.html': ('panel-opis.html', 'text/html; charset=utf-8'), '/materialy/Kasacja-Monitoring-prywatnosc.html': ('materialy/Kasacja-Monitoring-prywatnosc.html', 'text/html; charset=utf-8'), '/materialy/Kasacja-Monitoring-rodo.html': ('materialy/Kasacja-Monitoring-rodo.html', 'text/html; charset=utf-8'), '/materialy/Kasacja-Monitoring-konstytucja.html': ('materialy/Kasacja-Monitoring-konstytucja.html', 'text/html; charset=utf-8'), '/materialy/Kasacja-Monitoring-sad.html': ('materialy/Kasacja-Monitoring-sad.html', 'text/html; charset=utf-8'), '/materialy/Kasacja-Monitoring-reklamy.html': ('materialy/Kasacja-Monitoring-reklamy.html', 'text/html; charset=utf-8'), '/materialy/Kasacja-Monitoring-cookies.html': ('materialy/Kasacja-Monitoring-cookies.html', 'text/html; charset=utf-8')}
ASSETS.update({
    "/materialy/Kasacja-Monitoring-cookies.pdf": ("materialy/Kasacja-Monitoring-cookies.pdf", "application/pdf"),
    "/materialy/Kasacja-Monitoring-konstytucja.pdf": ("materialy/Kasacja-Monitoring-konstytucja.pdf", "application/pdf"),
    "/materialy/Kasacja-Monitoring-prywatnosc.pdf": ("materialy/Kasacja-Monitoring-prywatnosc.pdf", "application/pdf"),
    "/materialy/Kasacja-Monitoring-reklamy.pdf": ("materialy/Kasacja-Monitoring-reklamy.pdf", "application/pdf"),
    "/materialy/Kasacja-Monitoring-rodo.pdf": ("materialy/Kasacja-Monitoring-rodo.pdf", "application/pdf"),
    "/materialy/Kasacja-Monitoring-sad.pdf": ("materialy/Kasacja-Monitoring-sad.pdf", "application/pdf"),
})
INTRO_FILM = "/intro-kasacji/intro.mp4"
HOMEPAGES = {"/", "/index.html"}
ASSETS.update({
    "/intro-kasacji/intro.css": ("intro-kasacji/intro.css", "text/css; charset=utf-8"),
    "/intro-kasacji/intro.js": ("intro-kasacji/intro.js", "text/javascript; charset=utf-8"),
    INTRO_FILM: ("intro-kasacji/intro.mp4", "video/mp4"),
})
AUDIO_PAGES = {"/dokumenty.html", "/licencja.html"}
AUDIO_ROUTES = {
    f"/odsluch/{name}.mp3"
    for name in ("prywatnosc", "rodo", "konstytucja", "sad", "reklamy", "cookies", "licencja", "regulamin")
}
ASSETS.update({route: (route.lstrip("/"), "audio/mpeg") for route in AUDIO_ROUTES})
ASSETS.update({
    "/odsluch/odsluch.css": ("odsluch/odsluch.css", "text/css; charset=utf-8"),
    "/odsluch/odsluch.js": ("odsluch/odsluch.js", "text/javascript; charset=utf-8"),
})
HEADERS = [
    ("Content-Security-Policy", "default-src 'none'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"),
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
        if path == INTRO_FILM or path in AUDIO_ROUTES:
            size = len(body)
            extra.append(("Accept-Ranges", "bytes"))
            span = re.fullmatch(r"bytes=(\d{0,16})-(\d{0,16})", environ.get("HTTP_RANGE", ""))
            if span and any(span.groups()):
                first, last = span.groups()
                begin = int(first) if first else max(0, size-int(last))
                end = min(size-1,int(last)) if first and last else size-1
                if 0 <= begin <= end < size:
                    status, body = "206 Partial Content", body[begin:end+1]
                    extra.append(("Content-Range", f"bytes {begin}-{end}/{size}"))
                else:
                    status, body = "416 Range Not Satisfiable", b""
                    extra.append(("Content-Range", f"bytes */{size}"))
        if filename.startswith("materialy/"):
            extra.append(("Content-Disposition", f'attachment; filename="{Path(filename).name}"'))
    elif path == "/healthz":
        status, content_type, body = "200 OK", "text/plain", b"ok\n"
    else:
        status, content_type, body = "404 Not Found", "text/plain", b"Not found\n"
    headers = HEADERS
    if (path in HOMEPAGES or path in AUDIO_PAGES) and status == "200 OK":
        headers = [(key, value + "; script-src 'self'; media-src 'self'" if key == "Content-Security-Policy" else value)
                   for key, value in HEADERS]
    start_response(status, headers + [("Content-Type", content_type), ("Content-Length", str(len(body)))] + extra)
    return [b"" if method == "HEAD" else body]
