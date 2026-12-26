"""dizzy design "brief"   -> a phone screen as HTML, with icons, charts, maps and photo placeholders drawn in
dizzy critique shot.png  -> a UX critique of a screenshot
Talks only to the local Ollama server. Standard library only."""
import argparse, base64, html, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request, webbrowser
from pathlib import Path
from . import __version__
from .finish import finish
MODEL = "suriyanarayananrs/dizzy-ui:alpha"
DESIGN = "You are a senior mobile product designer who also writes front-end code. Design ONE mobile app screen as a single self-contained HTML file for a 390x844 phone viewport. You may load Tailwind with a script tag pointing at https://cdn.tailwindcss.com . No external images; use inline SVG, emoji or CSS shapes. Follow the named platform's conventions (iOS Human Interface Guidelines or Android Material 3): status bar, safe areas, navigation pattern, tap targets >= 44pt/48dp, system typography. Use realistic content, not lorem ipsum. Output ONLY the HTML document, starting with the html doctype declaration."
CRITIC = "You are Dizzy, a senior mobile UX critic for iOS and Android. Critique precisely: cite the element, the problem, why it matters, and a concrete fix."
def host():
    h = os.environ.get("OLLAMA_HOST") or "127.0.0.1:11434"
    h = h if "://" in h else "http://" + h
    h = h.replace("//0.0.0.0", "//127.0.0.1").rstrip("/")
    return h if re.search(r":\d+$", h) or h.startswith("https") else h + ":11434"
def looping(t):
    """True when the end of the text is one piece repeated over and over"""
    m = re.search(r"(.{12,500}?)\1{7,}$", t[-5000:], re.S)
    return bool(m) and len(m.group(0)) > 1500
def lost(t):
    """True when a page keeps writing styles and never starts its body (in training the body starts within 928 characters)"""
    return len(t) > 2500 and "<!doctype" in t[:200].lower() and "<body" not in t.lower()
def ask(model, system, content, images=None, quiet=False, **opt):
    """streamed chat call -> (text, reason): stop, length or loop"""
    msg = {"role": "user", "content": content, **({"images": images} if images else {})}
    body = {"model": model, "messages": [{"role": "system", "content": system}, msg], "stream": True, "think": False, "options": opt}
    req = urllib.request.Request(host() + "/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    out, n, t0, why = [], 0, time.time(), "stop"
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            for line in r:
                d = json.loads(line)
                if d.get("error"): sys.exit("Ollama: " + d["error"])
                out.append(d.get("message", {}).get("content", "")); n += 1
                if not quiet and n % 20 == 0 and sys.stderr.isatty(): print(f"\r  writing... {n} tokens, {time.time() - t0:.0f} s ", end="", file=sys.stderr, flush=True)
                if d.get("done"): why = d.get("done_reason") or "stop"
                elif n % 150 == 0 and (lost("".join(out)) or looping("".join(out))): why = "loop"; break
    except urllib.error.HTTPError as e:
        m = e.read().decode("utf8", "replace")
        sys.exit(f"The model {model} is not installed. Run: ollama pull {model}" if e.code == 404 else f"Ollama error {e.code}: {m[:300]}")
    except urllib.error.URLError as e: sys.exit(f"Ollama is not running at {host()} ({e.reason}). Start the Ollama app and try again.")
    if not quiet: print(("\r" if sys.stderr.isatty() else "") + f"  {n} tokens in {time.time() - t0:.0f} s" + " " * 20, file=sys.stderr)
    return "".join(out), why
def page(t):
    t = re.sub(r"<think>.*?</think>", "", t, flags=re.S); m = re.search(r"```(?:html)?\s*(.*?)(?:```|$)", t, re.S); t = m.group(1) if m else t
    i = t.lower().find("<!doctype"); return t[i:].strip() if i >= 0 else t.strip()
def problems(h, why):
    """faults that ruin a whole page, found without a browser"""
    p = []
    if why == "length": p.append("cut off at the length limit")
    if why == "loop": p.append("started repeating itself")
    if "<html" not in h.lower(): p.append("no HTML page in the answer")
    elif "cdn.tailwindcss.com" not in h: p.append("styling is missing")
    b = re.search(r"<body.*", h, re.S | re.I); t = re.sub(r"<(script|style|svg)\b.*?</\1>|<[^>]+>", " ", b.group(0) if b else "", flags=re.S)
    if len(re.sub(r"\s+", " ", t).strip()) < 80: p.append("almost nothing on the screen")
    return p
def chrome():
    c = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    c += [os.path.join(os.environ.get(k, ""), "Google", "Chrome", "Application", "chrome.exe") for k in ("ProgramFiles", "ProgramFiles(x86)", "LocalAppData") if os.environ.get(k)]
    return next((x for x in c if os.path.exists(x)), None) or next((shutil.which(x) for x in ("google-chrome", "chromium", "chromium-browser", "chrome") if shutil.which(x)), None)
def shoot(src, png):
    c = chrome()
    if not c: return False
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as d:
        f = Path(d, "f.html"); f.write_text(f'<!DOCTYPE html><body style="margin:0;overflow:hidden"><iframe src="{src.resolve().as_uri()}" style="border:0;width:390px;height:844px;display:block"></iframe></body>', encoding="utf-8")
        try: subprocess.run([c, "--headless=new", f"--user-data-dir={d}/p", "--allow-file-access-from-files", "--hide-scrollbars", "--force-device-scale-factor=2", "--window-size=390,844", "--virtual-time-budget=6000", f"--screenshot={png.resolve()}", f.as_uri()], capture_output=True, timeout=60)
        except subprocess.TimeoutExpired: pass
    return png.exists()
PREVIEW = '<!DOCTYPE html><html><head><meta charset="utf-8"><title>{t}</title></head><body style="margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;background:#e8eaed;font:14px/1.5 system-ui,sans-serif;color:#3c4043"><iframe src="screen.html" title="Generated screen" style="border:0;width:390px;height:844px;border-radius:40px;background:#fff;box-shadow:0 12px 40px rgba(0,0,0,.18)"></iframe><p style="margin:0;max-width:560px;text-align:center">{t}</p></body></html>'
def design(a):
    brief = sys.stdin.read().strip() if a.brief == "-" else a.brief.strip()
    if not brief: sys.exit("The brief is empty.")
    best = None
    for k in range(a.tries):
        print(f"Drawing, try {k + 1} of up to {a.tries}", file=sys.stderr)
        o = {} if a.seed is None else {"seed": a.seed + k}
        t, why = ask(a.model, DESIGN, brief, **o); raw = page(t); h = finish(raw); p = problems(h, why)
        if best is None or len(p) < len(best[2]): best = (raw, h, p)
        if not p: break
        print("  this one failed: " + ", ".join(p), file=sys.stderr)
    raw, h, p = best; d = Path(a.out or Path("out", re.sub(r"[^a-z0-9]+", "-", brief.lower())[:40].strip("-") + time.strftime("-%m%d-%H%M%S"))); d.mkdir(parents=True, exist_ok=True)
    (d / "raw.html").write_text(raw, encoding="utf-8"); (d / "screen.html").write_text(h, encoding="utf-8"); (d / "preview.html").write_text(PREVIEW.format(t=html.escape(brief[:300])), encoding="utf-8")
    (d / "brief.txt").write_text(brief + "\n", encoding="utf-8")
    if a.png: print("Screenshot: " + str(d / "screen.png") if shoot(d / "screen.html", d / "screen.png") else "No screenshot: Chrome was not found or did not answer.")
    print(f"Screen:  {d / 'screen.html'}\nPreview: {d / 'preview.html'}")
    if a.open: webbrowser.open((d / "preview.html").resolve().as_uri())
    if p: print("All tries had a serious fault; saved the least bad one (" + ", ".join(p) + ").", file=sys.stderr); return 1
    return 0
def critique(a):
    f = Path(a.image)
    if not f.is_file(): sys.exit(f"No such picture: {f}")
    t, why = ask(a.model, CRITIC, f"Critique this {a.platform} screen. Return JSON with screen_type, strengths, issues (severity, category, description, fix) and scores 1-10.", [base64.b64encode(f.read_bytes()).decode()], temperature=0.2, num_predict=2500)
    m = re.search(r"\{.*\}", t, re.S)
    try: d = json.loads(m.group(0)) if m else None
    except ValueError: d = None
    if a.json or not isinstance(d, dict): print(json.dumps(d, indent=1, ensure_ascii=False) if d else t); return 0 if d else 1
    print(f"Screen: {d.get('screen_type', '?')}\n\nWorks well")
    for s in d.get("strengths") or []: print(f"  + {s}")
    print("\nTo fix")
    for i in d.get("issues") or []: print(f"  [{i.get('severity', '?')}] {i.get('description', '')}\n      Fix: {i.get('fix', '')}" if isinstance(i, dict) else f"  - {i}")
    s = d.get("scores")
    if isinstance(s, dict): print("\nScores  " + ", ".join(f"{k} {v}" for k, v in s.items()))
    return 0
def main():
    p = argparse.ArgumentParser(prog="dizzy", description=f"Dizzy UI {__version__}: mobile screens from a brief, on your own computer."); p.add_argument("--version", action="version", version=__version__); s = p.add_subparsers(dest="cmd", required=True)
    d = s.add_parser("design", help="draw one phone screen from a brief"); d.add_argument("brief", help='what to draw, or "-" to read it from standard input'); d.add_argument("-o", "--out", help="folder for the result (default: out/<brief>-<time>)")
    d.add_argument("--tries", type=int, default=3, help="draw again when a page is broken, up to this many times (default 3)"); d.add_argument("--png", action="store_true", help="also save a screenshot (needs Chrome)"); d.add_argument("--seed", type=int); d.add_argument("--no-open", dest="open", action="store_false", help="do not open the preview in the browser"); d.set_defaults(f=design)
    c = s.add_parser("critique", help="review a screenshot (experimental)"); c.add_argument("image"); c.add_argument("--platform", choices=["ios", "android"], default="ios"); c.add_argument("--json", action="store_true"); c.set_defaults(f=critique)
    for x in (d, c): x.add_argument("--model", default=os.environ.get("DIZZY_MODEL", MODEL))
    a = p.parse_args()
    if getattr(a, "tries", 1) < 1: p.error("--tries must be 1 or more")
    try: sys.exit(a.f(a))
    except KeyboardInterrupt: sys.exit("\nStopped.")
