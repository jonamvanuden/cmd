"""Login for the command center: credentials from the env file, signed session cookies,
and a per-IP failed-login limiter."""
from __future__ import annotations

import hashlib
import hmac
import os
import threading
import time

COOKIE = "cmd_session"
SESSION_SECONDS = 7 * 24 * 3600
MAX_FAILS = 5              # failed logins per IP ...
FAIL_WINDOW = 15 * 60      # ... within this many seconds, then 429 until the window passes


def load_env_file(path: str) -> None:
    """KEY=VALUE lines into os.environ (existing variables win). Missing file: no-op."""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                value = value.strip().strip('"').strip("'")
                os.environ.setdefault(key.strip(), value)
    except FileNotFoundError:
        pass


def _secret() -> bytes:
    s = os.environ.get("CMD_SECRET") or ""
    if len(s) < 16:
        raise RuntimeError("CMD_SECRET missing or shorter than 16 characters")
    return s.encode()


def check_credentials(user: str, password: str) -> bool:
    want_user = os.environ.get("CMD_USER", "")
    want_pass = os.environ.get("CMD_PASSWORD", "")
    if not want_user or not want_pass:
        return False
    # compare both, always, so timing doesn't reveal which one was wrong
    ok_user = hmac.compare_digest(user.encode(), want_user.encode())
    ok_pass = hmac.compare_digest(password.encode(), want_pass.encode())
    return ok_user and ok_pass


def _sign(user: str, exp: int) -> str:
    return hmac.new(_secret(), f"{user}|{exp}".encode(), hashlib.sha256).hexdigest()


def make_session(user: str, now: float | None = None) -> str:
    exp = int((now or time.time()) + SESSION_SECONDS)
    return f"{user}|{exp}|{_sign(user, exp)}"


def session_user(value: str | None, now: float | None = None) -> str | None:
    """The user of a valid, unexpired session cookie, else None."""
    if not value or value.count("|") != 2:
        return None
    user, exp, sig = value.split("|")
    if not exp.isdigit() or int(exp) < (now or time.time()):
        return None
    if not hmac.compare_digest(sig, _sign(user, int(exp))):
        return None
    if user != os.environ.get("CMD_USER"):   # renamed user in the env file logs everyone out
        return None
    return user


class Limiter:
    """Counts failed logins per IP in a sliding window."""

    def __init__(self, max_fails: int = MAX_FAILS, window: int = FAIL_WINDOW):
        self.max_fails, self.window = max_fails, window
        self._fails: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def _recent(self, ip: str, now: float) -> list[float]:
        return [t for t in self._fails.get(ip, []) if now - t < self.window]

    def blocked(self, ip: str, now: float | None = None) -> bool:
        now = now or time.time()
        with self._lock:
            self._fails[ip] = self._recent(ip, now)
            return len(self._fails[ip]) >= self.max_fails

    def fail(self, ip: str, now: float | None = None) -> None:
        now = now or time.time()
        with self._lock:
            self._fails[ip] = self._recent(ip, now) + [now]

    def reset(self, ip: str) -> None:
        with self._lock:
            self._fails.pop(ip, None)
