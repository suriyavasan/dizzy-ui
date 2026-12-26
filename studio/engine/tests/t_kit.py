"""Editing by hand on component screens, with a real mouse and real keys (stand-in server). Part 1, 2 or 3."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import Page

part = sys.argv[1] if len(sys.argv) > 1 else "1"
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/kit"); os.makedirs(O, exist_ok=True)
bad = []; t0 = time.time()


def ok(name, v, extra=""):
    print("ok  " if v else "FAIL", name, extra if not v else "", flush=True)
    if not v: bad.append(name)


p = Page(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit")
p.new("Kit test", "Book a dog walker", "kit"); assert p.wait(p.PLAN, 20)
p.build(); time.sleep(1); assert p.wait("document.querySelector('#run').hidden", 40)
p.js("$$('#left .sc')[0].click()"); p.wait("document.querySelector('.vp .host').shadowRoot.querySelectorAll('.im.has').length>=4", 12)


def pos(q):
    r = p.js(f"const e=R().querySelector({json.dumps(q)});if(!e)return null;const b=e.getBoundingClientRect();return [b.left+b.width/2,b.top+b.height/2]")
    assert r, "not found " + q
    return r


def mouse(t, x, y, n=1, mod=0):
    p.cdp("Input.dispatchMouseEvent", type=t, x=x, y=y, button="left", buttons=1 if t != "mouseReleased" else 0, clickCount=n, modifiers=mod)


def click(q, n=1, mod=0, dy=0):
    x, y = pos(q)
    for k in range(1, n + 1): mouse("mousePressed", x, y + dy, k, mod); mouse("mouseReleased", x, y + dy, k, mod)
    time.sleep(.25)


def drag(q, dx, dy, mod=0, shot=None):
    x, y = pos(q) if isinstance(q, str) else q
    p.cdp("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y); time.sleep(.05); mouse("mousePressed", x, y, 1, mod)
    for k in range(1, 9): p.cdp("Input.dispatchMouseEvent", type="mouseMoved", x=x + dx * k / 8, y=y + dy * k / 8, button="left", buttons=1, modifiers=mod); time.sleep(.03)
    if shot: p.shot(f"{O}/{shot}.png")
    mouse("mouseReleased", x + dx, y + dy, 1, mod); time.sleep(.3)


def key(k, code=None, mod=0, vk=0):
    for t in ("keyDown", "keyUp"): p.cdp("Input.dispatchKeyEvent", type=t, key=k, code=code or k, modifiers=mod, windowsVirtualKeyCode=vk)
    time.sleep(.25)


undo = lambda: key("z", "KeyZ", 4, 90)
sel = lambda: p.js("return $('#right .crumb')?.innerText.replace(/\\s+/g,' ')||''")
order = lambda: p.js("return [...R().querySelectorAll('.dz-b>[data-c]')].map(e=>e.dataset.c).join()")
data = lambda q: p.js(f"return R().querySelector({json.dumps(q)})?.dataset.p||''")

if part == "1":   # select, type, reorder, spacing, icon, add
    ok("pictures are filled in", p.js("return R().querySelectorAll('.im.has').length") >= 4)
    T = ".k-list [data-n='items.0'] [data-t='items.0.title']"; got = []
    for _ in range(3): click(T); got.append(sel())
    ok("each click goes one level deeper", got[0] == "List" and got[1] == "List › Item 1" and "Title" in got[2], got)
    key("Escape", vk=27); ok("Escape goes one level up", sel() == got[1], sel())
    click(".k-list [data-t='items.1.title']", 2); ok("double-click starts typing", p.js("return !!$('#typ')"))
    p.cdp("Input.insertText", text="Omar <b>H</b>"); key("Enter", vk=13)
    ok("typed text is kept as text", p.js("return R().querySelector('.k-list [data-t=\"items.1.title\"]').textContent") == "Omar <b>H</b>")
    undo(); ok("undo", "Omar Haddad" in data(".k-list"))
    click(".k-list [data-t='items.1.title']", 2); p.cdp("Input.insertText", text="nope"); key("Escape", vk=27); ok("Escape while typing changes nothing", "Omar Haddad" in data(".k-list"), data(".k-list")[-200:])
    o = order(); click(".k-stats"); drag(".k-stats", 0, 190, shot="1_drag"); ok("drag to another place", order() != o and order().index("list") < order().index("stats"), order())
    key("Escape", vk=27); key("Escape", vk=27); click(".k-list [data-n='items.0']"); click(".k-list [data-n='items.0']")
    print("   icons offered:", p.js("return $$('#right [data-ico]').map(e=>e.dataset.ico)"), sel()); p.shot(O + "/2_item.png")
    h = p.js("const r=$$('.hd1').find(e=>/left/.test(e.ariaLabel)).getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]"); drag(h, 20, 0, shot="2_padding")
    ok("padding handle", "padding-left" in data(".k-list"), data(".k-list")[-200:])
    p.js("$('[data-ico]').click();await w(500);const q=$('#icq');q.value='dog';q.dispatchEvent(new Event('input'));await w(200);$('[data-i1]').click();await w(400)")
    ok("icon from the library", json.loads(data(".k-list"))["items"][0].get("icon"), data(".k-list")[:300])
    o = order(); p.js("$('#tools [data-add=comp]').click();await w(700);$$('.as').find(a=>a.dataset.as==='tabs').click();await w(500)"); ok("add from the library", order().count("tabs") == o.count("tabs") + 1, order()); p.shot(O + "/3_add.png")

    p.js("$('#bShare').click();for(let i=0;i<600&&!$('#shz.done');i++)await w(100);$('[data-sz=html]').click()"); ok("export made", p.wait("window.__export", 25)); x = p.js("return window.__export")
    ok("export holds the pictures", x.count("data:image/") >= 4 and "library/photos" not in x and "data-p=" not in x, [x.count("data:image/"), "library/photos" in x, "data-p=" in x])
    with open(O + "/export.html", "w") as f: f.write(x)
    e = Page("file://" + O.replace(" ", "%20") + "/export.html", 390, 844, dark=False); ok("export plays", e.wait("document.querySelector('.m')", 15)); e.shot(O + "/4_export.png")
    ok("export loads nothing", not e.js("return performance.getEntriesByType('resource').map(x=>x.name).filter(x=>x.startsWith('http'))") and not e.errors, e.errors[:3]); e.close()
elif part == "3":   # several at once, locks, my parts
    click(".k-stats"); p.js("$('#right [data-t=design]').click();await w(100)"); key("Escape", vk=27)
    big = lambda: p.js("return $('#right .gp h4')?.innerText||''")
    o = order(); click(".k-stats"); click(".k-list", mod=8); ok("Shift-click selects two", big() == "2 parts selected", big()); p.shot(O + "/8_many.png")
    p.js("const i=$('[data-px=\"padding-left\"]');i.value=18;i.dispatchEvent(new Event('change'));await w(300)"); ok("one spacing for both", "padding-left" in data(".k-stats") and "padding-left" in data(".k-list")); ok("still selected", big() == "2 parts selected", big())
    key("ArrowDown", vk=40); ok("both move down", order().index("carousel") < order().index("stats") < order().index("list"), order()); undo(); ok("one undo brings both back", order() == o, order())
    click(".k-stats"); click(".k-list", mod=8); drag(".k-stats", 0, -260); ok("drag both", order().index("stats") < order().index("card") and order().index("list") < order().index("card"), order()); undo()
    click(".k-stats"); click(".k-list", mod=8); key("c", "KeyC", 4, 67); p.js("$$('#left .sc')[1].click();await w(500)"); key("v", "KeyV", 4, 86); ok("both are pasted on another screen", "stats" in order() and "list" in order(), order())
    key("Backspace", vk=8); ok("both are deleted", "stats" not in order(), order()); p.js("$$('#left .sc')[0].click();await w(500)")
    p.js("$('[data-lt=layers]').click();await w(300);$$('.ly').find(l=>l.innerText.includes('Numbers')).querySelector('[data-lock]').click();await w(300)"); key("Escape", vk=27); click(".k-stats"); ok("a locked part is passed by", not sel().startswith("Numbers"), sel()); p.shot(O + "/9_lock.png")
    p.js("$$('.ly').find(l=>l.innerText.includes('Numbers')).querySelector('[data-lock]').click();await w(300)"); key("Escape", vk=27); click(".k-stats"); ok("and unlocked again", sel() == "Numbers", sel())
    p.js("$('[data-k1=more]').click();await w(100);$('[data-k1=mine]').click();await w(200);$('#smv').value='Score row';$('dialog[open] .pri').click();await w(500);$('#tools [data-add=comp]').click();await w(700)"); ok("saved as my part", "Score row" in p.js("return $('#left').innerText"), p.js("return $('#left').innerText")[:200])
    p.js("DizzyBox.stop(true);await w(300);$('[data-lt=screens]').click();$$('#left .sc')[1].click();await w(500);$('#tools [data-add=comp]').click();await w(700);$('[data-my]').click();await w(900);DizzyBox.stop(true);await w(300)"); ok("used on another screen", "_of" in data(".k-stats"))
    time.sleep(.8); click(".k-stats [data-t='items.0.title']", 2); p.cdp("Input.insertText", text="Outings"); key("Enter", vk=13); key("Escape", vk=27); key("Escape", vk=27); p.shot(O + "/10_mine.png")
    p.js("$('[data-k1=push]').click();await w(500)"); p.js("$('[data-lt=screens]').click();$$('#left .sc')[0].click();await w(500)"); ok("all copies are updated", "Outings" in data(".k-stats"), data(".k-stats"))
else:   # move freely, copy, layers, pictures, design system
    click(".k-stats"); drag(".k-stats", 30, 12, 1); a = data(".k-stats"); ok("Option-drag moves freely", "translate" in a, a)
    key("ArrowRight", mod=1, vk=39); ok("Option-arrow nudges", data(".k-stats") != a)
    ok("the page does not scroll sideways", p.js("return [...R().querySelectorAll('*')].every(e=>!e.matches('.scr,.m,.dz-b')||e.scrollLeft===0)"))
    key("d", "KeyD", 4, 68); ok("duplicate", order().count("stats") == 2, order()); key("Backspace", vk=8); ok("delete", order().count("stats") == 1, order())
    click(".k-stats"); key("c", "KeyC", 4, 67); p.js("$$('#left .sc')[1].click();await w(500)"); key("v", "KeyV", 4, 86); ok("paste on another screen", "stats" in order(), order())
    o = order(); key("ArrowUp", vk=38); ok("arrow moves it up", order() != o, order())
    p.js("$('[data-lt=layers]').click();await w(300);$$('.ly .g')[2].click();await w(300)"); ok("layers select", sel() != "" or p.js("return !!$('.bx b')")); p.shot(O + "/5_layers.png")
    p.js("$$('[data-eye]')[2].click();await w(300)"); ok("hide", p.js("return [...R().querySelectorAll('[data-c]')].some(e=>e.style.display==='none')")); undo()
    p.js("$('[data-lt=screens]').click();$$('#left .sc')[0].click();await w(600);R().querySelector('.k-carousel').scrollIntoView({block:'center'});await w(300)")
    click(".k-carousel [data-im='items.0.img']", 2, dy=-40); time.sleep(1); ok("double-click a picture opens the picker", p.js("return $('#pcs').open")); p.shot(O + "/6_pictures.png")
    p.js("$('#pcq').value='forest';$('#pcg').click();await w(900);$('[data-p]')?.click();await w(700)"); ok("picture is replaced", "forest" in data(".k-carousel"), data(".k-carousel")[:200])
    p.js("$('#side [data-v=ds]').click();await w(1500);$('[data-pk=tab-bar] [data-v=plain]').click();await w(1000)"); p.shot(O + "/7_system.png")
    p.js("$('#side [data-v=screens]').click();await w(700)"); ok("a component look applies to every screen", p.js("return R().querySelector('.k-tab-bar').className").strip().endswith("v-plain"), p.js("return R().querySelector('.k-tab-bar').className"))
    c = p.js("return getComputedStyle(R().querySelector('.m')).getPropertyValue('--p600')"); n = p.js("return $$('#left .sc').length"); time.sleep(1.5)
    p.go(p.js("return location.href")); ok("everything is saved", p.js("return $$('#left .sc').length") == n and "v-plain" in p.js("return R().querySelector('.k-tab-bar').className"))
    ok("moved part is saved", "translate" in data(".k-stats"))
ok("no errors", not p.errors, p.errors[:4]); p.close()
print("FAILED: " + ", ".join(bad) if bad else "PASS", part, round(time.time() - t0), "s")
