"""HTML for the command center. Inline CSS, no external assets."""
from __future__ import annotations

import html

CSS = """
:root { --bg:#0b0d10; --panel:#12161b; --line:#1f262e; --text:#d8dee6; --dim:#7b8794; --accent:#4fd1c5; --warn:#f6ad55; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--text); font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif; }
.mono { font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }
a { color:var(--accent); }
.center { min-height:100vh; display:grid; place-items:center; padding:24px; }
.card { width:100%; max-width:360px; background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:28px; }
.brand { font-family:ui-monospace,Menlo,Consolas,monospace; letter-spacing:.18em; font-size:13px; color:var(--accent); margin:0 0 20px; }
label { display:block; font-size:13px; color:var(--dim); margin:14px 0 6px; }
input { width:100%; padding:10px 12px; background:var(--bg); color:var(--text); border:1px solid var(--line); border-radius:8px; font-size:15px; }
input:focus { outline:none; border-color:var(--accent); }
button { margin-top:20px; width:100%; padding:10px; border:0; border-radius:8px; background:var(--accent); color:#06201d; font-weight:600; font-size:15px; cursor:pointer; }
.error { margin:14px 0 0; padding:9px 12px; border-radius:8px; background:#2a1414; color:#fca5a5; font-size:14px; }
header { display:flex; align-items:center; justify-content:space-between; padding:16px 28px; border-bottom:1px solid var(--line); }
header .brand { margin:0; }
header form button { margin:0; width:auto; padding:6px 14px; background:transparent; color:var(--dim); border:1px solid var(--line); font-weight:400; font-size:13px; }
main { max-width:1100px; margin:0 auto; padding:28px; }
h2 { font-size:13px; font-weight:500; color:var(--dim); letter-spacing:.08em; text-transform:uppercase; margin:28px 0 12px; }
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:14px; }
.panel { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px; }
.panel h3 { margin:0 0 6px; font-size:15px; }
.panel p { margin:0; color:var(--dim); font-size:14px; }
.tag { display:inline-block; margin-top:12px; font-size:12px; padding:2px 8px; border-radius:99px; border:1px solid var(--line); color:var(--warn); }
.flow { display:flex; align-items:center; gap:8px; flex-wrap:wrap; color:var(--dim); font-size:14px; }
.flow span { padding:6px 12px; border:1px solid var(--line); border-radius:8px; background:var(--panel); color:var(--text); }
"""


def _doc(title: str, body: str) -> str:
    return (f"<!doctype html><html lang=en><head><meta charset=utf-8>"
            f"<meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<meta name=robots content='noindex,nofollow'><title>{html.escape(title)}</title>"
            f"<style>{CSS}</style></head><body>{body}</body></html>")


def login_page(error: str = "") -> str:
    err = f"<p class=error role=alert>{html.escape(error)}</p>" if error else ""
    return _doc("CMD · login", f"""
<div class=center><form class=card method=post action=/login autocomplete=on>
  <p class=brand>CMD · STOPSLOP</p>
  <label for=u>Username</label><input id=u name=username autocomplete=username required autofocus>
  <label for=p>Password</label><input id=p name=password type=password autocomplete=current-password required>
  {err}
  <button type=submit>Sign in</button>
</form></div>""")


def dashboard_page(user: str) -> str:
    u = html.escape(user)
    return _doc("CMD · stopslop", f"""
<header><p class=brand>CMD · STOPSLOP</p>
  <form method=post action=/logout><span class=mono style="color:var(--dim);font-size:13px;margin-right:12px">{u}</span><button>Sign out</button></form>
</header>
<main>
  <h2>Video pipeline</h2>
  <div class=flow><span>Script</span>→<span>Voice · Qwen3-TTS</span>→<span>Your approval</span>→<span>Video · LongCat</span>→<span>Done</span></div>

  <h2>Agents</h2>
  <div class=grid>
    <div class=panel><h3>Video agent</h3><p>Text in, talking-head video out. Waits for your OK on the voice before rendering.</p><span class=tag>not wired yet</span></div>
  </div>

  <h2>Endpoints</h2>
  <div class=grid>
    <div class=panel><h3>TTS</h3><p class=mono>tts-serverless</p><span class=tag>not connected</span></div>
    <div class=panel><h3>LongCat</h3><p class=mono>serverless_longcat</p><span class=tag>not connected</span></div>
  </div>
</main>""")
