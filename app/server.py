"""cmd.stopslop.so: the command center. Standard library only.

    python -m app.server            # reads CMD_ENV_FILE (default /etc/cmd/cmd.env), then ./.env

Behind nginx on 127.0.0.1:CMD_PORT (default 8710).
"""
from __future__ import annotations

import html
import os
import sys
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import auth

STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
STATIC_TYPES = {".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8"}
from .pages import dashboard_page, login_page

limiter = auth.Limiter()


class Handler(BaseHTTPRequestHandler):
    server_version = "cmd"
    sys_version = ""

    # ------------------------------------------------------------------ helpers
    def log_message(self, fmt, *args):  # one line per request, without the default noise
        sys.stderr.write(f"{self.client_ip()} {self.command} {self.path} {fmt % args}\n")

    def client_ip(self) -> str:
        # nginx sets X-Real-IP; direct connections (tests) use the socket address
        return self.headers.get("X-Real-IP") or self.client_address[0]

    def secure(self) -> bool:
        return self.headers.get("X-Forwarded-Proto") == "https" or os.environ.get("CMD_SECURE_COOKIE") == "1"

    def session(self) -> str | None:
        jar = cookies.SimpleCookie(self.headers.get("Cookie") or "")
        return auth.session_user(jar[auth.COOKIE].value if auth.COOKIE in jar else None)

    def send(self, code: int, body: str | bytes = "", ctype: str = "text/html; charset=utf-8", headers: dict | None = None,
             cache: str = "no-store"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data:; frame-ancestors 'none'; form-action 'self'")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def redirect(self, where: str, cookie: str | None = None):
        headers = {"Location": where}
        if cookie is not None:
            headers["Set-Cookie"] = cookie
        self.send(303, "", headers=headers)

    def cookie(self, value: str, max_age: int) -> str:
        c = f"{auth.COOKIE}={value}; Path=/; Max-Age={max_age}; HttpOnly; SameSite=Strict"
        return c + "; Secure" if self.secure() else c

    def same_origin(self) -> bool:
        """POSTs must come from our own pages (SameSite=Strict covers modern browsers; this covers the rest)."""
        origin = self.headers.get("Origin")
        if not origin:
            return True  # non-browser clients and older browsers omit it; the session cookie is still required
        return urlparse(origin).netloc == self.headers.get("Host")

    # ------------------------------------------------------------------ routes
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/healthz":
            return self.send(200, "ok\n", "text/plain")
        if path.startswith("/static/"):
            return self.static(path[len("/static/"):])
        if path == "/login":
            if self.session():
                return self.redirect("/")
            return self.send(200, login_page())
        user = self.session()
        if not user:
            return self.redirect("/login")
        if path == "/":
            return self.send(200, dashboard_page(user))
        return self.send(404, "not found\n", "text/plain")

    def static(self, name: str):
        """Public assets (the login page needs them too). Flat folder, known extensions only."""
        ext = os.path.splitext(name)[1]
        if "/" in name or "\\" in name or name.startswith(".") or ext not in STATIC_TYPES:
            return self.send(404, "not found\n", "text/plain")
        try:
            with open(os.path.join(STATIC_DIR, name), "rb") as f:
                data = f.read()
        except OSError:
            return self.send(404, "not found\n", "text/plain")
        return self.send(200, data, STATIC_TYPES[ext], cache="public, max-age=3600")

    def do_POST(self):
        path = urlparse(self.path).path
        if not self.same_origin():
            return self.send(403, "bad origin\n", "text/plain")
        if path == "/login":
            return self.login()
        if path == "/logout":
            return self.redirect("/login", self.cookie("", 0))
        return self.send(404, "not found\n", "text/plain")

    def login(self):
        ip = self.client_ip()
        if limiter.blocked(ip):
            return self.send(429, login_page("Too many attempts. Try again in 15 minutes."))
        length = min(int(self.headers.get("Content-Length") or 0), 4096)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        user = (form.get("username") or [""])[0].strip()
        password = (form.get("password") or [""])[0]
        if auth.check_credentials(user, password):
            limiter.reset(ip)
            return self.redirect("/", self.cookie(auth.make_session(user), auth.SESSION_SECONDS))
        limiter.fail(ip)
        sys.stderr.write(f"failed login from {ip} as {html.escape(user)!r}\n")
        return self.send(401, login_page("Wrong username or password."))


def make_server(host: str = "127.0.0.1", port: int = 8710) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Handler)


def main():
    auth.load_env_file(os.environ.get("CMD_ENV_FILE", "/etc/cmd/cmd.env"))
    auth.load_env_file(".env")
    auth._secret()  # fail fast on a missing secret
    if not os.environ.get("CMD_USER") or not os.environ.get("CMD_PASSWORD"):
        sys.exit("CMD_USER / CMD_PASSWORD missing from the env file")
    port = int(os.environ.get("CMD_PORT", "8710"))
    srv = make_server(os.environ.get("CMD_HOST", "127.0.0.1"), port)
    print(f"cmd center on http://{srv.server_address[0]}:{port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
