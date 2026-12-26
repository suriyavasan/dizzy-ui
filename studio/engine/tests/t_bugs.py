"""One check for every bug found by the interface review (stand-in model, port 8790).  t_bugs.py 1|2|3|4"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page

URL = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit"; O = H + "/out/ui"; bad = []; t0 = time.time(); part = sys.argv[1]
IDLE = "document.querySelector('#run').hidden"
LEFT = "return $$('#left .sc').map(x=>x.innerText.replace(/\\n/g,': '))"
LAST = "R().querySelector('.scr:last-child')"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


p = Page(URL)


def new(name="Paws", edit=""):
    p.new(name, 'Book a dog walker for this evening and follow the walk')
    assert p.wait(p.PLAN, 20)
    if edit: p.js(edit + "await w(50)")
    p.build()


def pick(n): p.js(f"$$('#left .sc')[{n}].click();await w(200);$('#right [data-t=design]').click();await w(100)")
def ask(t): p.js("$('#ask').value=" + json.dumps(t) + ";$('#dock').requestSubmit();await w(200)")
def token(n): return p.js("return getComputedStyle(document.documentElement).getPropertyValue('--" + n + "').trim()")
def words(): return p.js("return [...R().querySelectorAll('.m [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>6)[1].textContent.trim()")


if part == "1":   # screens taken out while the agent works, reload during a change, the old view
    new(); time.sleep(1); pick(2); p.js("$('[data-a=dels]').click();await w(300)")
    ok("a screen taken out leaves the queue", "Booked" not in str(p.js(LEFT)))
    p.wait(IDLE, 60); p.js("$('#bUndo').click();await w(400)")
    ok("undo brings it back and it gets drawn", p.wait(IDLE, 40) and not p.js("return " + LAST + ".querySelector('.sk')"), p.js(LEFT))
    ok("no screen stays empty", all("Waiting" not in x and "Did not" not in x for x in p.js(LEFT)), p.js(LEFT))
    pick(0); t = words(); p.tap(t); ask("Say hello"); p.go(p.js("return location.href"))
    ok("a change survives a reload", p.wait("!document.querySelector('#cmp2').hidden", 25))
    p.js("$('#cmp2 [data-v=b]').click();await w(200)"); old = t in p.js("return " + LAST + ".textContent"); p.tap(t)
    ok("clicking in the old view returns to the new one", old and p.js("return $('#cmp2 [data-v=a]').getAttribute('aria-pressed')==='true'") and t not in p.js("return " + LAST + ".textContent"))

if part == "2":   # everyday wording
    new(); p.wait(IDLE, 60); n = len(p.js(LEFT)); c = token("primary")
    for t in ("Make the title on this screen bigger", "make everything on this screen less dark", "Change the main button colour to #ff0000", "Add a button to this page"): ask(t)
    p.wait(IDLE, 60)
    ok("a change is not taken for a new screen", len(p.js(LEFT)) == n, p.js(LEFT))
    ok("a button colour is not the main colour", token("primary") == c)
    ok("'less dark' does not switch the mode", token("surface") == "#ffffff")
    ask("Make the whole app dark"); ok("asking for dark mode works", token("surface") != "#ffffff")
    ask("Change the app to light mode"); ok("and back to light", token("surface") == "#ffffff")
    ask("Change the main colour to #7a3cff"); ok("main colour works", "#7a3cff" in p.js("return document.documentElement.style.cssText"))
    ask("Add a screen for reviews"); ok("a new screen is still possible", len(p.js(LEFT)) == n + 1, p.js(LEFT)); p.wait(IDLE, 30)

if part == "3":   # names, tabs, text size, comparison, long names
    new("Q&A \"x\"", "const e=$('#plan [data-e=name]');e.focus();e.textContent='<b title=1>Hi</b>';e.blur();"); p.wait(IDLE, 60); pick(0)
    tabs = "return " + LAST + ".querySelector('[data-part=tab-bar]').textContent"
    ok("a name with markup is shown as text", "<b title" in p.js(tabs), p.js(tabs))
    p.js("const s=$('#sn');s.value='Start';s.onchange();await w(300)"); ok("renaming a screen renames its tab", "Start" in p.js(tabs), p.js(tabs))
    size = "const e=[..." + LAST + ".querySelectorAll('.m [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>3)[0];return parseFloat(getComputedStyle(e).fontSize)"
    a = p.js(size); p.js("$('#side [data-v=ds]').click();await w(500);const z=$('#fz');z.value='1.12';z.onchange({target:z});$('#side [data-v=screens]').click();await w(600)"); b = p.js(size)
    ok("text size changes model screens", abs(b / a - 1.12) < .02, (a, b)); p.shot(O + "/b_large.png")
    p.js("$('#dev').value='all';$('#dev').onchange({target:$('#dev')});await w(700)")
    ok("status bar is readable in the comparison", p.js("return $$('.stb').every(e=>getComputedStyle(e).color==='rgb(17, 17, 17)')"), p.js("return $$('.stb').map(e=>getComputedStyle(e).color)")); p.shot(O + "/b_compare.png")
    p.js("$('#dev').value='iphone';$('#dev').onchange({target:$('#dev')});await w(300);const s=$('#sn');s.value='A very long screen name that goes on and on without an end in sight';s.onchange();await w(300)")
    ok("long names stay in the panel", p.js("return $('#left').scrollWidth<=$('#left').clientWidth&&$('#right').scrollWidth<=$('#right').clientWidth")); p.shot(O + "/b_long.png")
    p.js("const m=$('[data-more]');m&&m.click();await w(100)"); ok("all tap gaps can be opened", not p.js("return !!$('[data-more]')"))

if part == "4":   # the plan box, a busy agent, a narrow window
    p.new('Paws', 'Walks'); p.wait(p.PLAN, 20)
    for _ in range(3):
        for k in ("keyDown", "keyUp"): p.cdp("Input.dispatchKeyEvent", type=k, key="Escape", code="Escape", windowsVirtualKeyCode=27)
        time.sleep(.2)
    ok("Escape does not lose the plan", p.js("return !$('#plan').hidden&&$$('#plan .pg1').length===4"))
    n = p.js("$('#plan [data-p=add]').click();await w(150);return $$('#plan .pg1').length"); ok("a page can be added by hand", n == 5, n)
    ok("words in the plan can be typed over", p.js("const e=$('#plan .pg1 [data-e=about]');e.focus();e.textContent='People see today first.';e.blur();await w(200);return JSON.parse(localStorage.getItem('dizzy-studio-1')).screens.some(s=>s.about==='People see today first.')"))
    p.build(); p.js("await w(900);DizzyStart.open();await w(200)")
    ok("New project explains that the agent is busy", not p.js("return $('#neu').open") and "still working" in p.js("return $('#toast').textContent"))
    p.cdp("Emulation.setDeviceMetricsOverride", width=390, height=800, deviceScaleFactor=1, mobile=False); time.sleep(.5)
    ok("Stop is there on a narrow window", p.js("const b=$('#run button');return !!b&&getComputedStyle(b).display!=='none'&&$('#run').getBoundingClientRect().right<=391")); p.shot(O + "/b_narrow.png")
    ok("undo and the way to a new file too", p.js("return [$('#bUndo'),$('#bHome')].every(e=>getComputedStyle(e).display!=='none')")); p.wait(IDLE, 60)
    p.js("$('#bHome').click()"); assert p.wait("document.querySelector('#hn')", 20); p.js("$('#hn').click();await w(300)"); ok("a new file starts from Files there", p.js("return $('#neu').open&&!!$('#nN')"), p.js("return $('#toast').textContent"))

ok("no errors", not p.errors, p.errors[:3]); p.close()
print("FAILED: " + ", ".join(bad) if bad else "PASS", part, round(time.time() - t0), "s")
