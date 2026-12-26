"""One long-lived headless Chrome, driven directly over its debugging socket: compile, measure and photograph screens in well under a second each."""
import functools, atexit, http.server, signal
import asyncio, base64, json, os, re, shutil, subprocess, sys, tempfile, threading, time, urllib.request
import websockets
HERE = os.path.dirname(os.path.abspath(__file__)); PROTO = os.path.join(HERE, "..", "prototype")
import home, pc; CHROME = home.chrome()
sys.path.insert(0, os.path.join(HERE, "..", "..", "dataset", "eval_local"))
import ui_audit
AUDIT_JS = re.search(r"<script>(.*)</script>", ui_audit.JS, re.S).group(1).replace("},2500);", "},0);")

TAILWIND = open(os.path.join(HERE, "vendor", "tailwind-3.4.17.js"), "rb").read()   # kept in the project, so drawing needs no internet for it
PROJECTS = home.PROJECTS
KIT = [os.path.join(PROTO, "kit", f + ".js") for f in ("core", "css", "basics", "content", "more", "draw", "extra", "extra-css", "system", "own")]; ICON_SETS = os.path.join(PROTO, "library", "icons")
def kit_script(name):
    """The component library with one icon set, as one script for our own page."""
    f = os.path.join(ICON_SETS, re.sub(r"[^a-z-]", "", name) + ".json"); f = f if os.path.exists(f) else os.path.join(ICON_SETS, "lucide.json")
    return ("\n".join(open(p).read() for p in KIT) + f"\nKIT.icons.sets[{json.dumps(os.path.basename(f)[:-5])}]=" + open(f).read()).encode()
class Offline(Exception): pass
def plain(brand):
    """The look as it may stand inside a page's script: without the parts made for the app, and with no tag that could end the script."""
    return json.dumps({k: v for k, v in (brand or {}).items() if k != "own"}).replace("<", "\\u003c")
class Blank(http.server.BaseHTTPRequestHandler):
    """An empty page on this computer, and Tailwind next to it. Chrome only keeps its cache for pages with an address, and about:blank has none."""
    def do_GET(self):
        if self.path == "/tailwind.js": kind, body = "text/javascript", TAILWIND
        elif re.match(r"^/(library/photos|api/pic/[a-z0-9-]+)/[\w-]+\.(jpg|png)$", self.path):   # photos of the screen that is being looked at
            f = os.path.join(PROTO, self.path[1:]) if self.path.startswith("/library") else os.path.join(PROJECTS, *(lambda p: (p[3], "pic", p[4]))(self.path.split("/")))
            kind, body = "image/" + ("png" if f.endswith("png") else "jpeg"), open(f, "rb").read() if os.path.exists(f) else b""
        elif self.path.startswith("/kit/"): kind, body = "text/javascript", kit_script(self.path.split("/")[2])
        else: kind, body = "text/html", b"<!DOCTYPE html>"
        self.send_response(200); self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else "")); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass
class Cut(RuntimeError): pass
def said(f):
    try:
        with open(f) as h: return h.read()
    except OSError: return None   # not there yet, or it is being written at this moment
def again(f):
    """Once more with a new browser when the old one died in the middle."""
    @functools.wraps(f)
    def g(self, *a, **k):
        with self.lock:
            try: return f(self, *a, **k)
            except (Cut, websockets.ConnectionClosed): return f(self, *a, **k)
    return g
class Browser:
    def __init__(self):
        self.loop = asyncio.new_event_loop(); threading.Thread(target=self.loop.run_forever, daemon=True).start(); self.proc = None; self.blank = None; self.pump = None; self.lock = threading.RLock(); atexit.register(self.close)
    def _run(self, c, t=60):
        f = asyncio.run_coroutine_threadsafe(c, self.loop)
        try: return f.result(t)
        except TimeoutError: f.cancel(); raise
    def start(self):
        """Ready means: Chrome runs and the line to it is open. A half-started or cut-off one is replaced, never used."""
        for n in range(3):
            if self.proc and self.proc.poll() is None and self.pump and not self.pump.done(): return
            self.close()
            try: self._start()
            except Exception:
                self.close()
                if n == 2: raise
    def _start(self):
        if not self.blank: h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Blank); threading.Thread(target=h.serve_forever, daemon=True).start(); self.blank = f"http://127.0.0.1:{h.server_port}/"
        # lasting profiles, so the browser's own cache keeps Tailwind and the fonts between runs; each engine that runs at the same time takes the next one
        nest = home.inside("browser-profiles", os.path.join(HERE, ".browser")); os.makedirs(nest, exist_ok=True)
        for n in range(6):
            self.hold = open(os.path.join(nest, f"in-use-{n}" if n else "in-use"), "w")
            try: pc.lock(self.hold); self.dir, self.temp = os.path.join(nest, f"profile{n or ''}"), False; break
            except OSError: self.hold.close()
        else: self.dir, self.temp = tempfile.mkdtemp(prefix="dizzy-chrome-"), True
        self.leftover()
        port_file = os.path.join(self.dir, "DevToolsActivePort"); old = said(port_file)
        self.proc = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--disable-component-update", "--disable-background-networking", "--disable-sync", "--disable-default-apps", "--remote-debugging-port=0", f"--user-data-dir={self.dir}", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        f = os.path.join(self.dir, "DevToolsActivePort")
        for _ in range(100):
            if (said(f) or "").count("\n") >= 1 and said(f) != old: break
            if self.proc.poll() is not None: raise RuntimeError("Chrome closed again right after it started.")
            time.sleep(0.1)
        else: raise RuntimeError("Chrome did not say where it can be reached.")
        self.port = int(said(f).split("\n")[0]); self._run(self._open())
    def leftover(self):
        """After a crash our own headless Chrome can still hold this profile. We own the lock now, so that one is stopped, and only that one."""
        try: pid = int(os.readlink(os.path.join(self.dir, "SingletonLock")).rsplit("-", 1)[1])
        except (OSError, ValueError, IndexError): return
        cmd = subprocess.run(["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True).stdout
        if f"--user-data-dir={self.dir} " not in cmd + " " or "--headless" not in cmd:   # not our browser: the lock came along when the folder was copied. Chrome would refuse to start for it
            for n in ("SingletonLock", "SingletonSocket", "SingletonCookie"):
                try: os.unlink(os.path.join(self.dir, n))
                except OSError: pass
            return
        os.kill(pid, signal.SIGTERM)
        for _ in range(100):
            if subprocess.run(["ps", "-p", str(pid)], capture_output=True).returncode: return
            time.sleep(.1)
        os.kill(pid, signal.SIGKILL); time.sleep(.5)
    async def _open(self):
        t = None
        ask = lambda: json.loads(urllib.request.urlopen(f"http://127.0.0.1:{self.port}/json/list", timeout=3).read()); end = time.time() + 25
        while time.time() < end and self.proc and self.proc.poll() is None:   # the first page can come a moment after the port. Asked beside the loop: a browser that does not answer must not stop everything else
            try: t = next((x for x in await self.loop.run_in_executor(None, ask) if x["type"] == "page"), None)
            except (OSError, ValueError): pass
            if t: break
            await asyncio.sleep(.1)
        if not t: raise RuntimeError("Chrome did not open a page.")
        self.ws = await websockets.connect(t["webSocketDebuggerUrl"], max_size=2**28, open_timeout=10); self.id = 0; self.wait = {}; self.pump = asyncio.ensure_future(self._pump())
        for m in ("Page.enable", "Runtime.enable"): await self._send(m)
    async def _pump(self):
        try:
            async for m in self.ws:
                d = json.loads(m)
                f = self.wait.pop(d.get("id"), None)
                if f: f.done() or f.set_result(d)
                elif d.get("method") == "Page.javascriptDialogOpening": self.id += 1; await self.ws.send(json.dumps({"id": self.id, "method": "Page.handleJavaScriptDialog", "params": {"accept": False}}))   # a page that asks something would stand still for ever
        except websockets.ConnectionClosed: pass
        finally:   # nobody may wait for an answer that cannot come
            for f in self.wait.values():
                if not f.done(): f.set_exception(Cut("The browser that draws the screens stopped."))
            self.wait.clear()
    async def _send(self, method, **p):
        self.id += 1; f = self.loop.create_future(); self.wait[self.id] = f; await self.ws.send(json.dumps({"id": self.id, "method": method, "params": p})); d = await asyncio.wait_for(f, 45)
        if "error" in d: raise RuntimeError(method + ": " + d["error"]["message"])
        return d["result"]
    async def _eval(self, js):
        r = await self._send("Runtime.evaluate", expression=js, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r: raise RuntimeError("page script: " + (r["exceptionDetails"].get("exception", {}).get("description") or r["exceptionDetails"]["text"])[:600])
        return r["result"].get("value")
    async def _load(self, html, w=390, h=844, tailwind=False, scale=2):
        if tailwind: html = html.replace('"https://cdn.tailwindcss.com"', f'"{self.blank}tailwind.js"')
        await self._send("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=scale, mobile=True)
        await self._send("Page.navigate", url=self.blank)
        for _ in range(200):
            if await self._eval("location.protocol==='http:'&&document.readyState==='complete'&&!document.body.childNodes.length"): break
            await asyncio.sleep(.01)
        ft = await self._send("Page.getFrameTree"); await self._send("Page.setDocumentContent", frameId=ft["frameTree"]["frame"]["id"], html=html)
        if tailwind:   # the Tailwind script compiles in the page; wait for its style sheet and for it to settle
            ready = await self._eval("""new Promise(ok=>{const t=Date.now();let n=-1,same=0;const f=()=>{const s=[...document.querySelectorAll('style')].filter(x=>x.textContent.includes("--tw-border-spacing-x")).map(x=>x.textContent.length)[0]||0;if(s&&s===n)same++;else same=0;n=s;const up=document.body&&document.readyState!=='loading';if((up&&s&&same>=3)||Date.now()-t>40000)ok(up?s:0);else setTimeout(f,60)};f()})""")
            return bool(ready)
        else: await self._eval("Promise.race([new Promise(ok=>{const f=()=>document.readyState==='complete'?document.fonts.ready.then(()=>requestAnimationFrame(()=>setTimeout(ok,30))):setTimeout(f,20);f()}),new Promise(ok=>{const t=Date.now(),f=()=>Date.now()-t>5000&&document.readyState!=='loading'||Date.now()-t>20000?ok():setTimeout(f,50);f()})])")
    @again
    def shot(self, path, html=None, w=390, h=844, tailwind=False, scale=2, js=None):
        with self.lock:
            self.start()
            async def go():
                if html is not None: await self._load(html, w, h, tailwind, scale)
                if js: await self._eval(js)
                return (await self._send("Page.captureScreenshot", format="jpeg" if path.endswith("jpg") else "png", **({"quality": 88} if path.endswith("jpg") else {})))["data"]
            open(path, "wb").write(base64.b64decode(self._run(go())))
    @again
    def eval(self, js, html=None, w=390, h=844, tailwind=False):
        with self.lock:
            self.start()
            async def go():
                if html is not None:   # a page that Tailwind did not style gets a second try, never an unstyled result
                    for n in range(2):
                        if await self._load(html, w, h, tailwind) is not False: break
                    else: raise Offline("Tailwind, which styles the model's pages, did not finish. Try again.")
                return await self._eval(js)
            return self._run(go(), 110)
    def close(self):
        if self.proc:
            self.proc.terminate()
            try: self.proc.wait(5)
            except subprocess.TimeoutExpired: self.proc.kill(); self.proc.wait(5)   # a busy Chrome can ignore the polite signal
            self.proc = self.pump = None
            if self.temp: shutil.rmtree(self.dir, ignore_errors=True)   # only the temporary folder this object made
            if not self.hold.closed: self.hold.close()

_js = lambda *n: "\n".join(open(p).read() for p in n)
DESIGN = os.path.join(PROTO, "design.js"); KIT_CSS = KIT[1]; PAGE = os.path.join(HERE, "js", "page.js"); ICONS = [os.path.join(HERE, "js", f) for f in ("lucide.js", "iconize.js")]

STATES = os.path.join(HERE, "js", "states.js")

def font_url(brand):
    w = dict(re.findall(r"'([^']+)':'([\d;]+)'", re.search(r"const FONTW=\{(.*?)\}", open(DESIGN).read()).group(1))); fam = [f for f in dict.fromkeys((brand.get("font"), brand.get("hfont"))) if f and f != "SF Pro"]
    if not fam: return "data:text/css,"
    return "https://fonts.googleapis.com/css2?" + "&".join(f"family={f.replace(' ', '+')}:wght@{w.get(f, '400;500;600;700')}" for f in fam) + "&display=swap"
class Compiler:
    """page HTML (Tailwind script) -> a screen: scoped, offline, bound to the design system."""
    def __init__(self, browser=None): self.b = browser or Browser()
    def compile(self, html, brand, sid, prev=None, top=False):
        import dz_html as H
        again = prev is not None
        if not again: html = H.clean_head(html)
        with self.b.lock:
            r = self.b.eval(_js(DESIGN, *ICONS, PAGE) + f"\ndzCompile({json.dumps({'brand': brand, 'sid': sid, 'again': again, 'prev': prev, 'top': top})})", html if again else H.scrollable(html), tailwind=True)
        meta = {"mclass": r["mclass"] if not again else prev["mclass"], "mstyle": r["mstyle"] if not again else prev["mstyle"], "status": r["status"] if not again else prev["status"], "map": r["map"], "accent": r.get("accent"), "support": r.get("support"), "base": "" if not again else prev.get("base", "")}
        if not again: meta["base"] = "".join(re.findall(r"<style[^>]*>(.*?)</style>", html, re.S))
        out = f'<style>{r["css"]}</style><div class="m {meta["mclass"]}" data-m="{sid}" data-sbar="{meta["status"]}"' + (f' style="{meta["mstyle"]}"' if meta["mstyle"] else "") + f'>{r["inner"]}</div>'
        other = self.contrast(out, {**brand, "dark": not brand.get("dark")}, fix=True, polish=True); polished = other["polish"]; other = other["html"]   # the app can switch to dark later, so both looks must be readable
        fixed = self.contrast(other, brand, fix=True); again = self.contrast(fixed["html"], {**brand, "dark": not brand.get("dark")}, fix=True)["html"]; fixed["html"] = again; out = re.sub(r'data-sbar="\w*"', f'data-sbar="{fixed["tone"]}"', fixed["html"], count=1); meta["status"] = fixed["tone"]
        return {"html": out, "meta": meta, "taps": r["taps"], "icons": r.get("icons"), "height": r["height"], "contrast": fixed["list"], "polish": polished}
    def page(self, screen_html, brand, w=390, h=844, st=54, sb=26):
        """The finished screen alone on a phone-sized page, exactly as the player shows it."""
        return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width={w}"><link rel="stylesheet" href="{font_url(brand)}" media="print" onload="this.media=\'all\'"><style data-dz="1">html,body{{margin:0;height:100%}}#p{{position:fixed;inset:0;overflow:hidden;--st:{st}px;--sb:{sb}px;--zm:{w/390}}}</style></head>'
                f'<body><div id="p"><div class="scr">{screen_html}</div></div><script>{_js(KIT_CSS, KIT[7], DESIGN) if 'class="m kit' in screen_html else _js(DESIGN)}\nconst q=document.createElement("style");q.textContent=screenCss()+":root{{"+cssVars(system({plain(brand)}).t)+"}}";document.head.append(q)</script></body></html>')
    def state(self, screen_html, brand, kind, o):
        """An empty, loading, error or offline version of a finished screen, readable in light and dark."""
        out = self.b.eval(_js(PAGE, STATES) + f"\ndzState({json.dumps(kind)},{json.dumps(o)})", self.page(screen_html, brand))
        for b in ({**brand, "dark": not brand.get("dark")}, brand): out = self.contrast(out, b, fix=True)["html"]
        return out
    def kit(self, js, brand, screens=(), html=""):
        """Run something with the component library: draw components, or read those of a finished screen (html)."""
        with self.b.lock:
            self.b.start(); page = f'<!DOCTYPE html><html><head><script src="{self.b.blank}kit/{brand.get("icons") or "lucide"}"></script></head><body>{html}</body></html>'
            return self.b.eval(f"KIT.use({json.dumps(brand)},{json.dumps([{'id': s['id'], 'name': s['name']} for s in screens])});\n{js}", page)
    def draw(self, parts, brand, sid, screens): return self.kit(f"KIT.screen({json.dumps(parts)},{json.dumps(sid)})", brand, screens)
    def try_part(self, o, brand):
        """A new component alone on a phone. -> what is wrong with it, or ''"""
        b = {**brand, "own": [*(brand.get("own") or []), o]}
        try: html = self.draw([{"c": "nav-bar", "title": o["title"]}, {"c": o["c"], **o.get("demo", {})}], b, "try", [])
        except Exception as e: return "it could not be drawn"
        if f'data-c="{o["c"]}"' not in html: return "the html had nothing usable: only div, span, p, button and svg shapes with inline styles are allowed"
        r = self.b.eval(r"""(()=>{const e=document.querySelector('.own');if(!e)return null;const b=e.getBoundingClientRect(),L=[...e.querySelectorAll('*')].map(x=>[x,x.getBoundingClientRect()]).filter(([x,r])=>r.width&&r.height),wide=L.filter(([x,r])=>r.right>b.right+6||r.left<b.left-6).length,T=L.filter(([x])=>[...x.childNodes].some(n=>n.nodeType===3&&n.data.trim())),small=T.filter(([x])=>x.localName!=='text'&&x.localName!=='tspan'&&parseFloat(getComputedStyle(x).fontSize)<11).length;let over=0;for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const [a,p]=T[i],[c,q]=T[j];if(a.contains(c)||c.contains(a))continue;const w=Math.min(p.right,q.right)-Math.max(p.left,q.left),h=Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top);if(w>4&&h>5)over++}return {h:b.height,wide,small,over,text:e.textContent.trim().length,shapes:e.querySelectorAll('path,circle,rect,line,polyline,polygon,ellipse').length,gap:/\{\{/.test(e.textContent)}})()""", self.page(html, b))
        if not r: return "nothing was drawn"
        return "; ".join(w for w in (r["h"] < 40 and "it is empty or too low", r["h"] > 640 and f"it is {round(r['h'])} px high, 420 is the most", r["wide"] and "parts of it stick out at the sides", r["over"] > 1 and "words lie on top of each other", r["small"] > 2 and "text is smaller than 11 px", r["gap"] and "a gap was not filled", r["text"] + r["shapes"] * 4 < 12 and "there is almost nothing in it") if w)
    def hold(self, L, brand, screens=(), old=(), facts=(), ask=""):
        """The check of the design system: only known components, looks, icons and colours, the app's own words, money and facts. -> the components, and in words what was put right."""
        t = self.b.eval(_js(DESIGN) + f"\nsystem({json.dumps(brand)}).t", "<p></p>"); r = self.kit(f"KIT.hold({json.dumps(list(L))},{json.dumps({'old': list(old), 'facts': list(facts), 'ask': ask, 'tokens': t})})", brand, screens); return r["L"], r["notes"]
    def read(self, html, target=None):
        """A finished screen -> its components, and where the selected element sits: component number and what it says."""
        return self.kit(f"(()=>{{const m=document.querySelector('.m'),e=m.querySelector('[data-i=\"{int(target or 0)}\"]');let r=e&&e.closest('[data-c]');while(r&&r.parentElement.closest('[data-c]'))r=r.parentElement.closest('[data-c]');const T=[...m.querySelectorAll('[data-c]')].filter(x=>!x.parentElement.closest('[data-c]'));return {{list:KIT.list(m),at:r?T.indexOf(r)+1:0,part:r&&e!==r?(e.textContent.trim().replace(/\\s+/g,' ').slice(0,80)||(e.closest('[data-im]')?'the picture':e.closest('[data-ic]')||e.querySelector('[data-ic]')?'the icon':'')):''}}}})()", {}, (), html)
    def contrast(self, screen_html, brand, fix=False, polish=False):
        js = _js(PAGE) + ("\nvar PO=dzPolish();" if polish else "\nvar PO=[];") + f"\nvar L=dzContrast({str(fix).lower()});({{list:L,polish:PO,tone:dzTone(),html:document.querySelector('.scr').innerHTML}})"
        return self.b.eval(js, self.page(screen_html, brand))
    def audit(self, screen_html, brand, platform="ios", w=390, h=844):
        """Same measurements as the evaluation audit, on the finished screen."""
        html = self.page(screen_html, brand, w, h)
        self.b.eval(f"document.documentElement.setAttribute('data-platform','{platform}');" + AUDIT_JS, html, w, h)
        d = self.b.eval("new Promise(ok=>{const f=()=>{const a=document.documentElement.getAttribute('data-audit');a?ok(a):setTimeout(f,30)};f()})"); r = ui_audit.group(json.loads(d))
        # content that scrolls behind the fixed bottom bar is normal, not an overlap
        bar = self.b.eval("[...document.querySelectorAll('.dz-bar *')].filter(e=>!e.children.length||[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())).map(e=>e.textContent.trim().slice(0,24)).filter(Boolean)") or []
        inbar = lambda t: any('"' + b in t for b in bar)
        r["issues"] = [i for i in r["issues"] if not (i["kind"] == "overlap" and inbar(i["problem"]) != inbar(i.get("element") or ""))]
        # a row that can be swiped sideways is allowed to run past the edge
        swipe = self.b.eval("[...document.querySelectorAll('.m *')].filter(e=>{if(!e.textContent.trim()||e.getBoundingClientRect().right<=391)return false;for(let p=e.parentElement;p&&!p.matches('.dz-b,.m');p=p.parentElement)if(/auto|scroll/.test(getComputedStyle(p).overflowX))return true;return false}).map(e=>e.textContent.trim().replace(/\\s+/g,' ').slice(0,24))") or []
        r["issues"] = [i for i in r["issues"] if not (i["kind"] == "clipped_right" and any('"' + t in (i.get("element") or "") for t in swipe))]
        for t in self.b.eval(_js(PAGE) + "\ndzCovered()", self.page(screen_html, brand, w, h), w, h):
            if not any(t[:20] in (i.get("element") or "") + i["problem"] for i in r["issues"] if i["kind"] == "overlap"): r["issues"].append({"kind": "overlap", "severity": "major", "problem": "something drawn on top hides this text", "element": f'<div> "{t}"'})
        return r
    def picture(self, screen_html, brand, path, w=390, h=844, scale=2): self.b.shot(path, self.page(screen_html, brand, w, h), w, h, scale=scale)
