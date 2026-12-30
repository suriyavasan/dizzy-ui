"""Drives the real interface in headless Chrome.  Page(url).js("...") / .shot(path)
Chrome profiles go to DIZZY_TMP (or the system temp folder) and are left there."""
import asyncio, atexit, base64, json, os, socket, subprocess, tempfile, time, urllib.request
import websockets

import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import home; CHROME = home.chrome()
HELP = ("const w=ms=>new Promise(r=>setTimeout(r,ms));const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)];"
        "const R=()=>$('.vp .host').shadowRoot;")


class Page:
    def __init__(self, url, w=1440, h=900, dark=True, args=()):
        self.loop = asyncio.new_event_loop()
        self.own = tempfile.TemporaryDirectory(prefix="dizzy-ui-", dir=os.environ.get("DIZZY_TMP"), ignore_cleanup_errors=True); self.dir = self.own.name   # goes away with this page
        k = socket.socket(); k.bind(("127.0.0.1", 0)); port = k.getsockname()[1]; k.close()
        self.p = subprocess.Popen([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--remote-debugging-port={port}", f"--user-data-dir={self.dir}", "--no-first-run", "--disable-component-update", "--disable-background-networking", "--disable-sync", "--disable-default-apps", f"--window-size={w},{h}", *args, "about:blank"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        atexit.register(self.stop)
        target = None
        for _ in range(150):
            try:
                target = [x for x in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json")) if x["type"] == "page"][0]
                break
            except Exception:
                time.sleep(.2)
        self.n = 0; self.errors = []
        self.ws = self.loop.run_until_complete(websockets.connect(target["webSocketDebuggerUrl"], max_size=1 << 28))
        for m in ("Page.enable", "Runtime.enable"):
            self.cdp(m)
        self.cdp("Emulation.setFocusEmulationEnabled", enabled=True)
        self.cdp("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        self.cdp("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark" if dark else "light"}])
        self.cdp("Page.addScriptToEvaluateOnNewDocument", source="try{localStorage.getItem('dizzy-draw')??localStorage.setItem('dizzy-draw','')}catch{}")   # most checks are about pages made of components; t_free.py is about the others
        self.go(url)

    def cdp(self, method, limit=40, **params):
        async def go():
            self.n += 1; me = self.n
            await self.ws.send(json.dumps({"id": me, "method": method, "params": params}))
            while True:
                m = json.loads(await asyncio.wait_for(self.ws.recv(), limit))
                if m.get("method") == "Runtime.exceptionThrown":
                    self.errors.append(m["params"]["exceptionDetails"].get("exception", {}).get("description", "?")[:300])
                if m.get("method") == "Runtime.consoleAPICalled" and m["params"]["type"] == "error":
                    self.errors.append(str([a.get("description") or a.get("value") for a in m["params"]["args"]])[:300])
                if m.get("id") == me:
                    if "error" in m: raise RuntimeError(m["error"])
                    return m.get("result", {})
        return self.loop.run_until_complete(go())

    def go(self, url):
        for _ in range(12):   # an engine that is still starting refuses the connection
            if not self.cdp("Page.navigate", url=url).get("errorText"): break
            time.sleep(1)
        time.sleep(.5); self.wait("document.readyState==='complete'", 20); time.sleep(.6)

    def js(self, code):
        r = self.cdp("Runtime.evaluate", expression="(async()=>{" + HELP + code + "})()", awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", str(r)))
        return r["result"].get("value")

    def wait(self, cond, sec=30):
        t = time.time()
        while time.time() - t < sec:
            try:   # an answer can get lost while the page changes process, so ask again
                if self.cdp("Runtime.evaluate", limit=4, expression=f"!!({cond})", returnByValue=True).get("result", {}).get("value"): return True
            except (TimeoutError, RuntimeError): pass
            time.sleep(.15)
        return False

    def click(self, x, y):
        for t in ("mouseMoved", "mousePressed", "mouseReleased"):
            self.cdp("Input.dispatchMouseEvent", type=t, x=x, y=y, button="none" if t == "mouseMoved" else "left", clickCount=0 if t == "mouseMoved" else 1)
        time.sleep(.25)

    def tap(self, words):
        """Click the element on the phone that shows these words, with a real mouse click."""
        p = self.js("const W=" + json.dumps(words) + ";const e=[...R().querySelectorAll('.scr:last-child *')].filter(e=>!e.closest('style')&&e.textContent.trim().replace(/\\s+/g,' ').startsWith(W)).pop();"
                    "if(!e)return null;e.scrollIntoView({block:'center'});await w(80);const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]")
        if not p: return False
        self.click(*p); return True

    def shot(self, path):
        with open(path, "wb") as f: f.write(base64.b64decode(self.cdp("Page.captureScreenshot", format="png")["data"]))

    PLAN = "document.querySelector('#plan [data-p=phase]')&&!DizzyPlan.busy"
    def new(self, name, about="Walk", how="free", look=None):
        """A new app. kit = through the onboarding, as a person does it. free = the trained designer writes HTML; that is a setting of older files now."""
        if how == "free": return self.js(f"await DizzyAgent.start({{name:{json.dumps(name)},about:{json.dumps(about)},brand:{{...lookBrand({json.dumps(look or 'calm')})||{{}},kit:false}}}});await w(200)")
        self.js(f"DizzyStart.open();await w(300);const T=(q,v)=>{{const e=$(q);e.value=v;e.dispatchEvent(new Event('input',{{bubbles:true}}))}};T('#nN',{json.dumps(name)});T('#nA',{json.dumps(about)});$('#nLk').click();await w(700);"
                + (f"$('[data-l={look}]').click();await w(200);" if look else "") + "$('#nOk').click();await w(500);if($('#neu').open)$('#nSk').click();await w(500)")

    def build(self): self.js("[...$$('#right [data-se=nx]')].pop().click();await w(200)")   # everything that is planned

    def close(self):
        try: self.loop.run_until_complete(self.ws.close())
        except Exception: pass
        self.stop()

    def stop(self):   # also runs when a check stops half-way; a busy Chrome can ignore the polite signal
        if self.p.poll() is None:
            self.p.terminate()
            try: self.p.wait(5)
            except subprocess.TimeoutExpired: self.p.kill(); self.p.wait(5)
        self.own.cleanup()
