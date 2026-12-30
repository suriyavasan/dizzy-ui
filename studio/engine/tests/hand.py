"""Real mouse and keys on the phone, for the drawing tests."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import Page
ALT, CTRL, CMD, SHIFT = 1, 2, 4, 8
VK = {"Escape": 27, "Enter": 13, "Backspace": 8, "Tab": 9, "ArrowLeft": 37, "ArrowUp": 38, "ArrowRight": 39, "ArrowDown": 40}


class Hand(Page):
    def __init__(self, out, **k):
        super().__init__(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit", **k); self.bad = []; self.t0 = time.time()
        self.O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/" + out); os.makedirs(self.O, exist_ok=True)
    def ok(self, name, v, extra=""):
        print("ok  " if v else "FAIL", name, extra if not v else "", flush=True)
        if not v: self.bad.append(name)
    def kit(self, tab="design"):
        """A drawn app. The old checks work on the Design tab, the ones about looks pass tab='look'"""
        self.new("Kit test", "Book a dog walker", "kit"); assert self.wait(self.PLAN, 45)
        self.build(); time.sleep(1); assert self.wait("document.querySelector('#run').hidden", 200); self.js("$$('#left .sc')[0].click()"); time.sleep(.4); self.js(f"$('#right [data-t={tab}]').click();await w(100)")
    def empty(self):
        """A new empty screen, opened."""
        self.js("DizzyBox.start('screen');await w(150);[...$$('#bxo .op')].find(b=>/Empty screen/.test(b.textContent)).click();await w(500)")
    def ev(self, t, x, y, n=1, mod=0, held=True):
        self.cdp("Input.dispatchMouseEvent", type=t, x=x, y=y, button="left" if t != "mouseMoved" or held else "none", buttons=1 if t != "mouseReleased" and held else 0, clickCount=n, modifiers=mod)
    def at(self, x, y):
        """Screen coordinates (390 wide) -> page coordinates"""
        o = self.js("const r=R().querySelector('.dz-b').getBoundingClientRect();return [r.left,r.top,r.width/390]"); return o[0] + x * o[2], o[1] + y * o[2]
    def tapat(self, x, y, n=1, mod=0):
        X, Y = self.at(x, y); self.ev("mouseMoved", X, Y, held=False)
        for k in range(1, n + 1): self.ev("mousePressed", X, Y, k, mod); self.ev("mouseReleased", X, Y, k, mod)
        time.sleep(.2)
    def pull(self, a, b, mod=0, shot=None, page=False, steps=8):
        """Drag from a to b, both in screen coordinates (or page ones)."""
        (x, y), (X, Y) = (a, b) if page else (self.at(*a), self.at(*b)); self.ev("mouseMoved", x, y, held=False); time.sleep(.04); self.ev("mousePressed", x, y, 1, mod)
        for k in range(1, steps + 1): self.ev("mouseMoved", x + (X - x) * k / steps, y + (Y - y) * k / steps, 1, mod); time.sleep(.02)
        if shot: self.shot(f"{self.O}/{shot}.png")
        self.ev("mouseReleased", X, Y, 1, mod); time.sleep(.25)
    def key(self, k, mod=0, code=None):
        c = code or ("Key" + k.upper() if len(k) == 1 and k.isalpha() else "Digit" + k if k.isdigit() else {"[": "BracketLeft", "]": "BracketRight", "/": "Slash", "=": "Equal", "-": "Minus"}.get(k, k)); vk = VK.get(k) or (ord(k.upper()) if len(k) == 1 and k.isalnum() else 0)
        for t in ("keyDown", "keyUp"): self.cdp("Input.dispatchKeyEvent", type=t, key=k.upper() if mod & SHIFT and len(k) == 1 else k, code=c, modifiers=mod, windowsVirtualKeyCode=vk)
        time.sleep(.2)
    def type(self, t): self.cdp("Input.insertText", text=t); time.sleep(.1)
    def undo(self): self.key("z", CMD)
    def draw(self, tool, a, b, mod=0, shot=None):
        self.key(tool) if len(tool) == 1 else self.js(f"DizzyStudioTool={json.dumps(tool)};$('#tools [data-g=rect]').click();await w(80);[...$$('#pop button')].find(b=>b.textContent.startsWith({json.dumps(tool)})).click()"); self.pull(a, b, mod, shot)
    def parts(self):
        """Every free or framed part of the screen as data"""
        return self.js("const G=e=>{const g=DizzyTools.geo(e),p=JSON.parse(e.dataset.p);return {c:p.c,k:p._d?.k,name:p._name||'',x:Math.round(g.x),y:Math.round(g.y),w:Math.round(g.w),h:Math.round(g.h),rot:DizzyTools.rot(e)||0,s:p._s?.['']||'',t:p.title||'',kids:(p.items||[]).length,d:p._d||null,x1:p._x||null}};return [...R().querySelectorAll('.dz-b>[data-c]')].map(G)")
    def cmd(self, i): r = self.js(f"DizzyTools.run({json.dumps(i)});await w(250)"); return r
    def set(self, q, v): self.js(f"const e=$('#right {q}')||$('#pop {q}');if(!e)throw new Error('no field '+{json.dumps(q)});e.focus();e.value={json.dumps(str(v))};e.dispatchEvent(new Event(e.matches('select,[type=checkbox]')?'change':'input',{{bubbles:true}}));if(!e.matches('select'))e.dispatchEvent(new Event('change',{{bubbles:true}}));document.activeElement.blur();await w(220)")
    def press(self, q): self.js(f"const e=$('#pop {q}')||$('#right {q}')||$({json.dumps(q)});if(!e)throw new Error('no button '+{json.dumps(q)});e.click();await w(250)")
    def cs(self, q, prop): return self.js(f"return getComputedStyle(R().querySelector({json.dumps(q)}))[{json.dumps(prop)}]")
    def toast(self): return self.js("return $('#toast').textContent")
    def end(self):
        self.ok("no errors on the page", not self.errors, self.errors[:4]); self.close(); print(f"{'PASS' if not self.bad else str(len(self.bad)) + ' FAILED: ' + '; '.join(self.bad)} {time.time() - self.t0:.0f} s"); sys.exit(1 if self.bad else 0)
