"""HTML for the command center. Mobile first; a three.js scene (static/scene.min.js) behind the UI."""
from __future__ import annotations

import html

STAGES = ["Script", "Voice", "Approval", "Video", "Done"]

CSS = """
:root{--bg:#05070a;--glass:rgba(14,20,28,.55);--line:rgba(120,220,210,.16);--text:#e6edf3;--dim:#8a9aab;
--teal:#4fd1c5;--violet:#8b5cf6;--amber:#f6ad55;--r:18px;--safe-b:env(safe-area-inset-bottom,0px)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html,body{margin:0;min-height:100%;background:radial-gradient(120% 80% at 50% 10%,#0e1a24 0%,#05070a 60%) fixed;color:var(--text);
font:16px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
#bg{position:fixed;inset:0;width:100vw;height:100vh;z-index:0;display:block}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.wrap{position:relative;z-index:1}
.brand{font-family:ui-monospace,Menlo,Consolas,monospace;letter-spacing:.32em;font-size:12px;color:var(--teal);
text-shadow:0 0 12px rgba(79,209,197,.6);margin:0}
.glass{background:var(--glass);border:1px solid var(--line);border-radius:var(--r);
backdrop-filter:blur(14px) saturate(140%);-webkit-backdrop-filter:blur(14px) saturate(140%)}
@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1;box-shadow:0 0 0 0 currentColor}50%{opacity:.55;box-shadow:0 0 0 6px transparent}}
@keyframes scan{from{transform:translateX(-100%)}to{transform:translateX(100%)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}

/* ---------- login ---------- */
.login{min-height:100svh;display:flex;flex-direction:column;justify-content:flex-end;padding:20px 18px calc(24px + var(--safe-b))}
.login form{width:100%;max-width:420px;margin:0 auto;padding:24px 20px;animation:rise .7s .15s both}
.login h1{margin:6px 0 18px;font-size:26px;font-weight:650;letter-spacing:-.01em}
label{display:block;font-size:13px;color:var(--dim);margin:14px 0 6px}
input{width:100%;padding:14px 14px;font-size:16px;color:var(--text);background:rgba(5,9,13,.7);
border:1px solid var(--line);border-radius:12px;transition:border-color .2s,box-shadow .2s}
input:focus{outline:none;border-color:var(--teal);box-shadow:0 0 0 3px rgba(79,209,197,.18),0 0 24px rgba(79,209,197,.18)}
.btn{position:relative;overflow:hidden;margin-top:22px;width:100%;min-height:52px;border:0;border-radius:12px;cursor:pointer;
font-size:16px;font-weight:650;color:#03201c;background:linear-gradient(90deg,var(--teal),#7be3d9);
box-shadow:0 8px 30px rgba(79,209,197,.35)}
.btn::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.45),transparent);
animation:scan 2.6s ease-in-out infinite}
.btn:active{transform:scale(.985)}
.error{margin:14px 0 0;padding:10px 12px;border-radius:10px;background:rgba(120,20,30,.45);border:1px solid rgba(252,165,165,.3);
color:#fecaca;font-size:14px}
@media (min-width:760px){.login{justify-content:center}}

/* ---------- dashboard ---------- */
.top{position:sticky;top:0;z-index:5;display:flex;align-items:center;justify-content:space-between;
padding:calc(10px + env(safe-area-inset-top,0px)) 16px 10px;background:linear-gradient(rgba(5,7,10,.85),rgba(5,7,10,0))}
.who{display:flex;align-items:center;gap:10px;font-size:13px;color:var(--dim)}
.ghost{min-height:36px;padding:0 14px;border-radius:99px;border:1px solid var(--line);background:rgba(5,9,13,.5);color:var(--dim);font-size:13px;cursor:pointer}
.hero{height:48svh;min-height:320px;display:flex;align-items:flex-end;padding:0 18px 14px;max-width:1100px;margin:0 auto}
.hero h1{margin:0;font-size:28px;font-weight:700;letter-spacing:-.02em;animation:rise .6s both}
.hero p{margin:4px 0 0;color:var(--dim);font-size:14px;animation:rise .6s .1s both}
main{padding:0 14px calc(28px + var(--safe-b));display:grid;gap:14px;max-width:1100px}
.sec{padding:16px;animation:rise .6s both}
.sec:nth-child(2){animation-delay:.08s}.sec:nth-child(3){animation-delay:.16s}.sec:nth-child(4){animation-delay:.24s}
.sec h2{margin:0 0 12px;font-size:12px;font-weight:600;color:var(--dim);letter-spacing:.14em;text-transform:uppercase}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.stat{padding:12px;border-radius:14px;background:rgba(5,9,13,.5);border:1px solid var(--line)}
.stat b{display:block;font-size:22px;font-weight:700;color:var(--text)}
.stat span{font-size:12px;line-height:1.3;color:var(--dim);display:block}
.steps{list-style:none;margin:0;padding:0}
.steps li{position:relative;display:flex;align-items:center;gap:12px;padding:10px 0 10px 4px}
.steps li:not(:last-child)::after{content:"";position:absolute;left:11px;top:34px;bottom:-8px;width:2px;
background:linear-gradient(var(--teal),rgba(79,209,197,.05))}
.dot{width:16px;height:16px;flex:none;border-radius:50%;border:2px solid var(--teal);background:rgba(79,209,197,.15);
box-shadow:0 0 12px rgba(79,209,197,.5)}
.steps li.you .dot{border-color:var(--amber);background:rgba(246,173,85,.15);box-shadow:0 0 12px rgba(246,173,85,.5)}
.steps small{display:block;color:var(--dim);font-size:12px}
.row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.row:first-of-type{border-top:0;padding-top:0}
.row h3{margin:0;font-size:15px;font-weight:600}.row p{margin:2px 0 0;color:var(--dim);font-size:13px}
.pill{display:inline-flex;align-items:center;gap:6px;flex:none;font-size:12px;padding:4px 10px;border-radius:99px;
border:1px solid var(--line);color:var(--amber);white-space:nowrap}
.pill i{width:7px;height:7px;border-radius:50%;background:currentColor;color:var(--amber);animation:pulse 2s infinite}
@media (min-width:760px){
 .hero{height:52vh;padding:0 40px 24px}.hero h1{font-size:40px}
 main{grid-template-columns:1fr 1fr;padding:0 40px 40px;margin:0 auto}
 .sec.wide{grid-column:1/-1}
}
"""


def _doc(title: str, body: str, scene: str, extra_attrs: str = "") -> str:
    return (f"<!doctype html><html lang=en><head><meta charset=utf-8>"
            f"<meta name=viewport content='width=device-width,initial-scale=1,viewport-fit=cover'>"
            f"<meta name=theme-color content='#05070a'><meta name=robots content='noindex,nofollow'>"
            f"<title>{html.escape(title)}</title><style>{CSS}</style></head>"
            f"<body data-scene={scene} {extra_attrs}><canvas id=bg aria-hidden=true></canvas>"
            f"<div class=wrap>{body}</div>"
            f"<script type=module src=/static/scene.min.js></script></body></html>")


def login_page(error: str = "") -> str:
    err = f"<p class=error role=alert>{html.escape(error)}</p>" if error else ""
    return _doc("CMD · login", f"""
<div class=login><form class=glass method=post action=/login autocomplete=on data-burst>
  <p class=brand>CMD · STOPSLOP</p>
  <h1>Command center</h1>
  <label for=u>Username</label><input id=u name=username autocomplete=username autocapitalize=none required>
  <label for=p>Password</label><input id=p name=password type=password autocomplete=current-password required>
  {err}
  <button class=btn type=submit>Sign in</button>
</form></div>""", "login")


def dashboard_page(user: str) -> str:
    u = html.escape(user)
    steps = [
        ("Script", "You send text (soon via Telegram)", ""),
        ("Voice", "Qwen3-TTS · your cloned voice", ""),
        ("Approval", "You OK the voice before the GPU spends money", "you"),
        ("Video", "LongCat · talking head, chunk by chunk", ""),
        ("Done", "Video delivered to you", ""),
    ]
    step_html = "".join(f"<li class='{c}'><span class=dot></span><div>{html.escape(n)}<small>{html.escape(d)}</small></div></li>"
                        for n, d, c in steps)
    pill = "<span class=pill><i></i>not wired yet</span>"
    return _doc("CMD · stopslop", f"""
<div class=top><p class=brand>CMD</p>
  <form method=post action=/logout class=who><span class=mono>{u}</span><button class=ghost>Sign out</button></form></div>
<section class=hero><div><h1>All systems standing by</h1><p>Nothing is running yet. Jobs will show up here live.</p></div></section>
<main>
  <section class="sec glass wide"><h2>Now</h2>
    <div class=stats><div class=stat><b>–</b><span>running</span></div><div class=stat><b>–</b><span>waiting for you</span></div><div class=stat><b>–</b><span>done today</span></div></div>
  </section>
  <section class="sec glass"><h2>Video pipeline</h2><ol class=steps>{step_html}</ol></section>
  <section class="sec glass"><h2>Endpoints</h2>
    <div class=row><div><h3>TTS</h3><p class=mono>tts-serverless</p></div>{pill}</div>
    <div class=row><div><h3>LongCat</h3><p class=mono>serverless_longcat</p></div>{pill}</div>
    <div class=row><div><h3>Telegram</h3><p>Talk to your agents</p></div>{pill}</div>
  </section>
</main>""", "dash", f"data-stages='{','.join(STAGES)}'")
