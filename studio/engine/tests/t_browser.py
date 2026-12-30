"""The engine's own browser has to come back by itself: after a kill between jobs, during a job, after a first start that fails, and from a page that opens a dialog. And a made-to-order component must not bring a script along."""
import faulthandler, os, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); faulthandler.dump_traceback_later(110, exit=True)
import browser as BR, parts as PT
bad = []


def ok(n, v, x=""): print("ok  " if v else "FAIL", n, x, flush=True); v or bad.append(n)


b = BR.Browser(); ok("it runs", b.eval("1+1", "<p>x</p>") == 2)
b.proc.kill(); time.sleep(.3); ok("after a kill between two jobs", b.eval("1+2", "<p>x</p>") == 3)
mine = b.proc; threading.Timer(1, mine.kill).start(); ok("after a kill during a job", b.eval("new Promise(ok=>setTimeout(()=>ok(7),1800))", "<p>x</p>") == 7 and b.proc is not mine)
b.close()
for n, v in (("SingletonLock", f"x-{os.getppid()}"), ("SingletonCookie", "1"), ("SingletonSocket", "/nowhere")):
    os.makedirs(b.dir, exist_ok=True); q = os.path.join(b.dir, n); os.path.islink(q) and os.unlink(q); os.symlink(v, q)
z = time.time(); ok("with a lock that was copied along", b.eval("1+3", "<p>x</p>") == 4 and time.time() - z < 15, round(time.time() - z, 1))
b.close(); real, n = b._open, []


async def first():
    n.append(1)
    if len(n) == 1: raise RuntimeError("no page")
    return await real()


b._open = first; ok("after a first start that fails", b.eval("4", "<p>x</p>") == 4 and len(n) == 2)
ok("a dialog does not stop it", b.eval("alert(1);5", "<p>x</p>") == 5)
s = PT.safe('<div onclick="x()" style="a"><scr<script>x</script>ipt>alert(1)</scr</script>ipt><b ONLOAD=y>hi</b><iframe src=x></iframe><script>zz')
ok("no script is kept", not any(w in s.lower() for w in ("<script", "onclick", "onload", "<iframe")) and "hi" in s, s)
C = BR.Compiler(b); evil = {"c": "own-tip", "title": "X", "use": "x", "say": "", "demo": {"title": "</script><script>alert(1)</script>"}, "html": "<div style='padding:16px'><b>{{title}}</b><script>alert(1)</script></div>"}
t = time.time(); C.try_part(evil, {"kit": True, "own": [evil]}); ok("a part with a script is measured, not run", time.time() - t < 20, round(time.time() - t, 1))
# something to tap may hold boxes: the page after it stays in its frame, and no button ends up in another
TAPS = {"a box inside": "<div style='padding:8px'><b>Tip</b><div data-tap style='height:48px;display:flex'>Go<div>5 min</div></div></div>", "two of them": "<div><div data-tap style='height:44px'>One<div>a</div></div><div data-tap>Two</div></div>",
        "one in another": "<div data-tap><div data-tap>In<div>x</div></div><p>after</p></div>", "rows in one": "<div><div data-tap><div>{{title}}</div>{{#items}}<div data-tap><div>{{title}}</div></div>{{/items}}</div><p>end</p></div>", "only words": "<div><span data-tap>Go</span></div>"}
for n, h in TAPS.items():
    o = {"c": "own-tip", "title": "X", "use": "x", "say": "", "demo": {"title": "T", "items": [{"title": "a"}, {"title": "b"}]}, "html": h}
    r = C.kit("(()=>{const D=document.createElement('div');D.innerHTML=KIT.screen([{c:'nav-bar',title:'A'},{c:'own-tip',title:'T',items:[{title:'a'},{title:'b'}]},{c:'list',title:'Next',items:[{title:'Last'}]}],'s',[]);const o=D.querySelector('.own'),l=[...D.querySelectorAll('[data-c=list]')].pop();return {same:o.parentElement===l.parentElement,taps:o.querySelectorAll('button').length,deep:o.querySelectorAll('button button').length,words:o.textContent}})()", {"kit": True, "own": [o]})
    ok(f"tap: {n}", r["same"] and r["taps"] and not r["deep"], r)
b.close()
print("FAILED: " + ", ".join(bad) if bad else "all good"); sys.exit(bool(bad))
