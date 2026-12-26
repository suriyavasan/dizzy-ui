"""Uses the installed app on Windows the way a person does, with the real model:  python check.py <folder for pictures>   Needs: pip install websockets
Made for a fresh machine (GitHub's): it installs nothing, but it writes into the app's own folder and stops the app."""
import asyncio, base64, json, os, subprocess, sys, tempfile, time, urllib.request, zipfile
import websockets
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); APP = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "Dizzy Studio"); HOME = os.path.join(os.environ["LOCALAPPDATA"], "Dizzy Studio"); EXE = os.path.join(APP, "Dizzy Studio.exe"); bad = []
def ok(what, good, more=""): print("ok  " if good else "FAIL", what, str(more)[:400], flush=True); good or bad.append(what)
def running(): return [x for x in subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process | ? { $_.CommandLine -like '*Dizzy Studio*' -and $_.Name -notlike 'powershell*' -and $_.Name -notlike 'python3*' } | % { $_.Name }"], capture_output=True, text=True).stdout.split("\n") if x.strip()]
class App:
    def __init__(self, port=9333):
        self.loop = asyncio.new_event_loop(); self.n = 0; self.errors = []; self.p = subprocess.Popen([EXE, f"--remote-debugging-port={port}"]); self.port = port
        for _ in range(120):
            try: t = [x for x in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=3)) if x["type"] == "page"][0]; break
            except Exception: time.sleep(.5)
        self.ws = self.loop.run_until_complete(websockets.connect(t["webSocketDebuggerUrl"], max_size=1 << 28)); self.cdp("Runtime.enable")
    def cdp(self, m, **p):
        async def go():
            self.n += 1; me = self.n; await self.ws.send(json.dumps({"id": me, "method": m, "params": p}))
            while True:
                d = json.loads(await asyncio.wait_for(self.ws.recv(), 90))
                if d.get("method") == "Runtime.exceptionThrown": self.errors.append(d["params"]["exceptionDetails"].get("exception", {}).get("description", "?")[:300])
                if d.get("id") == me: return d.get("result", {})
        return self.loop.run_until_complete(go())
    def js(self, c):
        r = self.cdp("Runtime.evaluate", expression="(async()=>{const w=n=>new Promise(r=>setTimeout(r,n)),$=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)],R=()=>$('.vp .host').shadowRoot;" + c + "})()", awaitPromise=True, returnByValue=True)
        return r.get("result", {}).get("value") if "exceptionDetails" not in r else "ERROR " + str(r["exceptionDetails"].get("exception", {}).get("description"))
    def wait(self, c, sec=30):
        t = time.time()
        while time.time() - t < sec:
            if self.js(f"return !!({c})") is True: return round(time.time() - t, 1) or .1
            time.sleep(.3)
        return False
    def shot(self, n): open(os.path.join(OUT, n + ".png"), "wb").write(base64.b64decode(self.cdp("Page.captureScreenshot", format="png")["data"]))
    def ask(self, words, sec):
        k = self.js("return DizzyAgent.list.length"); t = time.time(); self.js(f"$('#ask').value={json.dumps(words)};$('#ask').dispatchEvent(new Event('input',{{bubbles:true}}));$('#dock').requestSubmit();await w(400)")
        self.wait(f"DizzyAgent.list.length>{k}&&!DizzyAgent.running&&!DizzyAgent.list.some(x=>x.st==='wait')", sec); time.sleep(1); r = self.js(f"return DizzyAgent.list.slice({k}).map(x=>[x.kind,x.st,x.did||x.err||''].join(' | ')).join(' ; ')"); print("    ", words, "->", r, round(time.time() - t), "s", flush=True); return r or ""

# ---- the parts that are new on Windows, with the Python inside the app
PY = os.path.join(APP, "resources", "python", "python.exe"); ENG = os.path.join(APP, "resources", "studio", "engine"); T = tempfile.mkdtemp()
part = os.path.join(T, "parts.py"); open(part, "w", encoding="utf-8").write(f'''
import sys, os, io, zipfile; sys.path.insert(0, {ENG!r}); import pc, sources
print("memory", pc.memory() // 10**9 > 7)
pc.keep_key("Dizzy check", "k-é-123"); print("key", pc.key("Dizzy check") == "k-é-123" and pc.key("Dizzy nobody") == "")
b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); z.writestr("word/document.xml", '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Water your plants, €4</w:t></w:r></w:p></w:body></w:document>'); z.close()
print("word", "€4" in sources.read("a.docx", b.getvalue())["text"])
print("rtf", "Water the fern" in sources.read("a.rtf", rb"{{\\rtf1\\ansi Water the fern\\par}}")["text"])
from pypdf import PdfWriter
w = PdfWriter(); w.add_blank_page(200, 200); o = io.BytesIO(); w.write(o)
try: sources.read("a.pdf", o.getvalue()); print("pdf", False)
except sources.Bad as e: print("pdf", "no text in it" in str(e))
f = open(os.path.join({T!r}, "l"), "w"); g = open(os.path.join({T!r}, "l"), "w"); pc.lock(f)
try: pc.lock(g); print("lock", False)
except OSError: print("lock", True)
''')
r = subprocess.run([PY, "-B", "-s", "-X", "utf8", part], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "DIZZY_HOME": T}); subprocess.run(["cmdkey", "/delete:Dizzy check"], capture_output=True)
for n in ("memory", "key", "word", "rtf", "pdf", "lock"): ok("part: " + n, f"{n} True" in r.stdout, "" if f"{n} True" in r.stdout else r.stdout + r.stderr[-600:])

a = App(); ok("first page asks for the model", a.wait("$('#b')&&!$('#b').hidden&&/model/.test($('#b').textContent)", 60), a.js("return $('main').innerText")); ok("it says PC", a.js("return !/\\bMac\\b/.test(document.body.innerText)")); time.sleep(1); a.shot("1-first-start")
a.js("$('#b').click()"); time.sleep(8); a.shot("2-download"); t0 = time.time()
while time.time() - t0 < 2400:
    u = json.load(urllib.request.urlopen("http://127.0.0.1:9333/json"))
    if any("127.0.0.1:87" in x["url"] for x in u): break
    s = a.js("return $('main')?$('#t').textContent+' '+$('#p').textContent+' '+$('#n').textContent:''"); print("    ", s, flush=True)
    if s and "not work" in s: break
    time.sleep(20)
ok("the studio opens by itself after the download", a.wait("location.port&&typeof DizzyAgent==='object'&&$$('#home article').length", 60), f"{time.time() - t0:.0f} s"); time.sleep(3); a.shot("3-start-page")
ok("five examples", a.js("return $$('#home article').length") == 5, a.js("return $$('#home article').map(e=>e.innerText.split('\\n')[0]).join()"))
def show(n): a.js("if($('#home').hidden){DizzyFiles.open();await w(1500)}" + f"$$('#home article').find(e=>e.innerText.includes({json.dumps(n)})).querySelector('[data-op]').click();await w(2500)")
show("Table Nine"); a.shot("4-example"); ok("shortcuts say Ctrl", "Ctrl" in str(a.js("return $('#bUndo').title")), a.js("return $('#bUndo').title"))
a.js("$$('button').find(b=>b.innerText.trim()==='Play').click();await w(2500)"); a.shot("5-play"); a.js("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));$$('button').find(b=>/^Close/.test(b.innerText.trim()))?.click();await w(800)")
r = a.ask("Change Osteria Lume to Casa Lume", 60); ok("exact words are changed", a.js("return R().textContent.includes('Casa Lume')"), r)
show("Stride"); before = a.js("return R().querySelector('.m').innerHTML"); r = a.ask("Add a short tip about warming up", 3600); ok("the real model changes a screen", "| done |" in r and a.js("return R().querySelector('.m').innerHTML") != before, r); time.sleep(2); a.shot("6-model-edit")
ok("the model runs from inside the app", "llama-server.exe" in " ".join(running()), running()); ok("no errors on the page", not a.errors, a.errors[:3]); ok("projects are kept", os.path.exists(os.path.join(HOME, "projects", "example-stride", "project.json")))
print(open(os.path.join(HOME, "model.log"), encoding="utf-8", errors="replace").read()[:1500])

subprocess.run(["taskkill", "/IM", "Dizzy Studio.exe"], capture_output=True)   # as if the window was closed
for _ in range(30):
    if not running(): break
    time.sleep(1)
ok("closing the window ends everything", not running(), running())
b = App(9334); ok("the second start needs no download", b.wait("location.port&&$$('#home article').length", 60)); ok("the change was saved", "Casa Lume" in open(os.path.join(HOME, "projects", "example-table-nine", "project.json"), encoding="utf-8").read())
subprocess.run(["taskkill", "/F", "/PID", str(b.p.pid)], capture_output=True)   # as if it crashed
for _ in range(30):
    if not running(): break
    time.sleep(1)
ok("a crash leaves nothing behind", not running(), running())
print("ALL PASS" if not bad else f"{len(bad)} FAILED: {bad}"); sys.exit(bool(bad))
