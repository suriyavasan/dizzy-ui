"""Changes stay inside the selection, on component screens and on freehand screens, with the stand-in model.
The stand-in misbehaves on purpose: it also tries to change and add things nobody selected.
t_local.py 1|2   (1: component screens, 2: freehand screens)"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
O = H + "/out/local"; os.makedirs(O, exist_ok=True); bad = []; part = sys.argv[1]
IDLE = "document.querySelector('#run').hidden"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


p = Page(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit")
p.new('Local test', how="kit" if part == "1" else "free")
assert p.wait(p.PLAN, 45)
p.build(); time.sleep(1); assert p.wait(IDLE, 120)
p.js("$$('#left .sc')[0].click();await w(200);$('#right [data-t=design]').click()")


def send(t, idle=True):
    p.js(f"$('#ask').value={json.dumps(t)};$('#dock').requestSubmit();await w(300)")
    if idle: assert p.wait(IDLE, 60); time.sleep(.3)


def box(x0, y0, x1, y1):
    p.cdp("Input.dispatchMouseEvent", type="mouseMoved", x=x0, y=y0, button="none")
    p.cdp("Input.dispatchMouseEvent", type="mousePressed", x=x0, y=y0, button="left", clickCount=1)
    for k in range(1, 7): p.cdp("Input.dispatchMouseEvent", type="mouseMoved", x=x0 + (x1 - x0) * k / 6, y=y0 + (y1 - y0) * k / 6, button="left", buttons=1)
    p.cdp("Input.dispatchMouseEvent", type="mouseReleased", x=x1, y=y1, button="left", clickCount=1); time.sleep(.3)


CHIP = "return $('#scp').innerText.trim()"
if part == "1":
    # every component as [name, its data, its drawn html]
    ALL = "return [...R().querySelectorAll('.scr:last-child [data-c]')].filter(e=>!e.parentElement.closest('[data-c]')).map(e=>{const p=JSON.parse(e.dataset.p);delete p._k;const c=e.cloneNode(true);c.removeAttribute('data-p');c.querySelectorAll('[data-p]').forEach(x=>x.removeAttribute('data-p'));return [e.dataset.c,JSON.stringify(p),c.outerHTML]})"
    RECT = "const L=[...R().querySelectorAll('.scr:last-child .dz-b>[data-c]')].filter(e=>e.dataset.c!=='nav-bar');"
    def diff(a, b): return [i for i in range(max(len(a), len(b))) if i >= len(a) or i >= len(b) or a[i] != b[i]]
    a = p.js(ALL); print([x[0] for x in a])
    ok("chip says whole screen", p.js(CHIP).endswith("the whole screen"), p.js(CHIP))
    q = p.js(RECT + "const r=L[1].getBoundingClientRect();return [r.left+6,r.top+6]"); p.click(*q); p.js("$('#right [data-t=design]').click()")
    ok("chip names the part", p.js(CHIP).startswith("Only"), p.js(CHIP)); p.shot(O + "/chip.png")
    i = p.js("return [...R().querySelectorAll('.scr:last-child [data-c]')].filter(e=>!e.parentElement.closest('[data-c]')).indexOf([...R().querySelectorAll('.scr:last-child .dz-b>[data-c]')].filter(e=>e.dataset.c!=='nav-bar')[1])")
    send("Warmer words"); b = p.js(ALL); ok("one part: only it changed", diff(a, b) == [i], (diff(a, b), i, len(a), len(b))); ok("it did change", "Warmer words" in b[i][1])
    ok("nothing uninvited", not any("Uninvited" in x[1] for x in b)); ok("selection stays", p.js(CHIP).startswith("Only"), p.js(CHIP)); p.shot(O + "/after.png")
    p.js("$('#bUndo').click();await w(300)"); ok("one undo step", p.js(ALL) == a, diff(p.js(ALL), a)); p.js("$('#bRedo').click();await w(300)")
    a = p.js(ALL); send("Even warmer"); b = p.js(ALL); ok("the next request is about the same part", diff(a, b) == [i], diff(a, b))
    # a request that needs more than the part
    send("something outside"); ok("offers the next larger thing", "instead" in p.js("return $('#right').innerText"), p.js("return $('#right').innerText")[:300]); ok("and changed nothing", p.js(ALL) == b); p.shot(O + "/wider.png")
    # a text inside a part
    p.js("$('#right [data-t=design]').click()"); a = p.js(ALL)
    q = p.js("const e=[...R().querySelectorAll('.scr:last-child .dz-b [data-t]')].find(e=>/title$/.test(e.dataset.t)&&/items/.test(e.dataset.t)&&e.offsetWidth);e.scrollIntoView({block:'center'});await w(100);window.T=e;const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,e.dataset.t,e.textContent]")
    p.cdp("Input.dispatchMouseEvent", type="mouseMoved", x=q[0], y=q[1], button="none"); p.cdp("Input.dispatchMouseEvent", type="mousePressed", x=q[0], y=q[1], button="left", clickCount=1, modifiers=4); p.cdp("Input.dispatchMouseEvent", type="mouseReleased", x=q[0], y=q[1], button="left", clickCount=1, modifiers=4); time.sleep(.3)
    print(p.js(CHIP)); send("Fresh oat milk"); b = p.js(ALL); d = diff(a, b); ok("a text: one component touched", len(d) == 1, d)
    x, y = json.loads(a[d[0]][1]), json.loads(b[d[0]][1]); n = int(q[2].split(".")[1]); I, J = x["items"], y["items"]
    ok("a text: only that item", [k for k in range(len(I)) if I[k] != J[k]] == [n] and J[n]["title"] == "Fresh oat milk", (I, J)); ok("a text: style only on it", list(y.get("_s", {})) == ["t:" + q[2]], y.get("_s"))
    ok("a text: nothing else in the component", {k for k in y if x.get(k) != y.get(k)} == {"items", "_s"}, {k for k in y if x.get(k) != y.get(k)})
    # several parts with an area
    p.js("$('#bUndo').click();await w(200)"); a = p.js(ALL); p.js("R().querySelector('.scr:last-child .m').scrollTop=0;DizzyTools.run('area');await w(100)")
    r = p.js(RECT + "const a=L[0].getBoundingClientRect(),b=L[1].getBoundingClientRect(),v=$('.vp').getBoundingClientRect();return [v.left+3,a.top+2,v.right-3,b.bottom-2,2]")
    box(*r[:4]); print(p.js(CHIP)); p.shot(O + "/area.png"); send("Two at once"); b = p.js(ALL); ok("area: two parts", len(diff(a, b)) == 2, (diff(a, b), p.js(CHIP))); ok("tool went back", p.js("return $('#tools [data-t=select]').getAttribute('aria-pressed')") == "true")
    # an empty place
    p.js("await w(100);DizzyTools.run('area');R().querySelector('.scr:last-child .m').scrollTop=1e5;await w(200)"); a = p.js(ALL)
    g = p.js("const L=[...R().querySelectorAll('.scr:last-child .dz-b>[data-c]')],a=L[L.length-2].getBoundingClientRect(),b=L[L.length-1].getBoundingClientRect();return [a.left+20,a.bottom+3,a.right-20,b.top-3]")
    if g[3] - g[1] > 7:
        box(*g); ok("empty place", p.js(CHIP).startswith("Goes under “"), p.js(CHIP)); p.shot(O + "/gap.png"); send("Say hello"); b = p.js(ALL)
        ok("one new part, in between", len(b) == len(a) + 1 and [x for x in b if "Say hello" not in x[1]] == a, (len(a), len(b)))
    # work elsewhere while the agent works
    p.js("$('#bUndo').click();await w(200);R().querySelector('.scr:last-child .m').scrollTop=0"); q = p.js(RECT + "const r=L[0].getBoundingClientRect();return [r.left+r.width*.5,r.top+24]"); p.click(*q); p.js("$('#right [data-t=design]').click()"); a = p.js(ALL); print("     first:", p.js(CHIP))
    send("Slow one", idle=False); p.js("const S=JSON.parse(localStorage.getItem('dizzy-studio-1'));" + RECT + "const r=L[1].getBoundingClientRect();window.Q=[r.left+r.width*.5,r.top+24]"); q = p.js("return window.Q"); p.click(*q); p.js("$('#right [data-t=design]').click();await w(50)")
    print("     now:", p.js(CHIP + "+' | '+document.activeElement.id")); p.shot(O + "/meanwhile.png"); p.cdp("Input.dispatchKeyEvent", type="keyDown", key="Backspace", code="Backspace"); time.sleep(.1); assert p.wait(IDLE, 40); time.sleep(.3); b = p.js(ALL); ok("own work meanwhile is kept", len(b) == len(a) - 1 and any("Slow one" in x[1] for x in b), (len(a), len(b)))
else:
    ALL = "const m=R().querySelector('.scr:last-child').cloneNode(true);m.querySelector('style').textContent=m.querySelector('style').textContent.replace(/\\/\\*cz\\d+\\*\\/[\\s\\S]*?\\/\\*cz\\*\\//g,'');return m.innerHTML"
    PICK = "const L=[...R().querySelectorAll('.scr:last-child .m [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>5&&e.getBoundingClientRect().top>150&&e.getBoundingClientRect().bottom<700);const e=L[%d];const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,e.dataset.i,e.textContent]"
    LOOK = "const e=R().querySelector('.scr:last-child');return [...e.querySelectorAll('.m [data-i]')].filter(x=>x.dataset.i!=='%s'&&!x.contains(e.querySelector('[data-i=\"%s\"]'))).map(x=>{const s=getComputedStyle(x);return [x.dataset.i,s.color,s.backgroundColor,s.fontSize,s.padding,s.fontWeight].join()})"
    a = p.js(ALL); q = p.js(PICK % 1); p.click(q[0], q[1]); p.js("$('#right [data-t=design]').click()"); print(p.js(CHIP), q)
    la = p.js(LOOK % (q[2], q[2])); send("Say it warmer"); b = p.js(ALL)
    cut = lambda h: p.js("const d=document.createElement('div');d.innerHTML=" + json.dumps(h) + f";d.querySelector('[data-i=\"{q[2]}\"]')?.remove();return d.innerHTML")
    ok("it changed", a != b, p.js("return $('#right').innerText")[:300]); ok("freehand: the outside is the same", cut(a) == cut(b)); ok("freehand: the outside looks the same", p.js(LOOK % (q[2], q[2])) == la); p.shot(O + "/free.png")
    ok("selection stays", p.js(CHIP).startswith("Only"), p.js(CHIP)); p.js("$('#bUndo').click();await w(300)"); ok("one undo step", p.js(ALL) == a)
    p.js("DizzyTools.run('area');await w(100)"); v = p.js("const v=$('.vp').getBoundingClientRect();return [v.left,v.top,v.right,v.bottom]"); box(v[0] + 6, v[1] + 120, v[2] - 6, v[1] + 420); print(p.js(CHIP)); ok("area picks parts", p.js(CHIP).startswith("Only"), p.js(CHIP)); p.shot(O + "/freearea.png")
ok("no errors", not p.errors, p.errors); print("FAILED: " + ", ".join(bad) if bad else "ALL PASS"); sys.exit(1 if bad else 0)
