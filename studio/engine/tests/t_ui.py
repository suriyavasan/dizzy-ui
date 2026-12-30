"""End-to-end test of the interface with the stand-in model (server on 8790 with DIZZY_FAKE=1)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import Page

URL = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit"
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/ui"); os.makedirs(O, exist_ok=True)
bad = []; t0 = time.time()


def ok(name, v, extra=""):
    print("ok  " if v else "FAIL", name, extra if not v else "", flush=True)
    if not v: bad.append(name)


LEFT = "return $$('#left .sc').map(x=>x.innerText.replace(/\\n/g,': '))"
IDLE = "document.querySelector('#run').hidden"
p = Page(URL)
ok("sample opens", p.js("return $$('#left .sc').length>5")); p.shot(O + "/1_sample.png")
p.new('Paws', 'Book a dog walker for this evening and follow the walk')
ok("plan arrives", p.wait(p.PLAN, 45)); p.shot(O + "/3_plan.png")
ok("the plan has words and pointers for every page", p.js("return $$('#plan .pg1').length===4&&$$('#plan .pg1').every(e=>e.querySelector('[data-e=about]').textContent.length>20&&e.querySelectorAll('.ptl li').length>1)"))
ok("it says what happens in each phase", p.js("return $$('#plan .wht li').length>5&&!/how many/i.test($('#plan').innerText)"))
p.build(); time.sleep(4); p.shot(O + "/4_live.png")
ok("drawn live", p.js("return !!$('.work iframe')"))
ok("all built", p.wait(IDLE, 60), p.js(LEFT)); time.sleep(.5); p.shot(O + "/5_built.png")
ok("tabs are linked", p.js("return R().querySelectorAll('.scr:last-child [data-part=tab-bar] [data-go]').length>=1"))
ok("one bottom bar", p.js("return R().querySelectorAll('.scr:last-child .dz-bar').length===1"))

p.js("$('#bPlay').click()"); time.sleep(.3); p.tap("Activity"); time.sleep(.5)
ok("tap plays", p.js("return $('#left .sc[aria-current=true]').innerText.startsWith('Activity')"))
p.js("$('#tools [data-t=select]').click();$$('#left .sc')[0].click()"); time.sleep(.3)

name = p.js("return [...R().querySelectorAll('.m [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>6)[1].textContent.trim()")
p.tap(name); ok("select shows a box", p.js("return !!$('.bx b')")); p.shot(O + "/6_selected.png")
p.js("$('#ask').value='Say hello';$('#dock').requestSubmit()"); time.sleep(1); p.shot(O + "/7_editing.png")
ok("edit arrives", p.wait("!document.querySelector('#cmp2').hidden", 20)); p.shot(O + "/8_compare.png")
p.js("$('#cmp2 [data-v=u]').click()"); time.sleep(.2); ok("undo change", name in p.js("return R().textContent"))
ok("undo keeps built screens", p.js("for(let i=0;i<5;i++){$('#bUndo').click();await w(60)}return $$('#left .sc').length===4&&!R().querySelector('.sk')"))

p.js("$('#tools [data-t=note]').click()"); time.sleep(.2); p.tap(name); ok("note box", p.js("return !!$('#nt')"))
p.js("$('#nt').value='Say it warmer';$('#ns').click();await w(100);$('#right [data-c=ask]').click()")
ok("note is sent and done", p.wait("document.querySelector('#right').innerText.includes('Say it warmer')&&!document.querySelector('#cmp2').hidden", 20)); p.shot(O + "/9_note.png")
p.js("$('#cmp2 [data-v=k]').click();$('#tools [data-t=select]').click()"); time.sleep(.6)
import json; cf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../projects-test", p.js("const q=JSON.parse(localStorage.getItem('dizzy-queue-1'));return (Array.isArray(q)?q:q.q).slice(-1)[0].project"), "choices.jsonl"); C = [json.loads(l) for l in open(cf)] if os.path.exists(cf) else []
ok("keep and undo are recorded", [c["kept"] for c in C] == [False, True] and all(c["before"] != c["after"] and c["target"] and c["ask"] for c in C), [{k: c[k] for k in ("kept", "ask", "target")} for c in C])

p.js("$('#ask').value='Add a screen for walker reviews';$('#dock').requestSubmit()"); time.sleep(.5)
ok("new screen placed", "Walker reviews" in str(p.js(LEFT)), p.js(LEFT)); p.wait(IDLE, 40)
p.js("$('#tools [data-add=flow]').click();await w(500);$('#ask').value='ask for a refund';$('#ask').dispatchEvent(new Event('input',{bubbles:true}));$('#dock').requestSubmit()"); time.sleep(3)
ok("subflow planned", "Ask refund" in str(p.js(LEFT)), p.js(LEFT))
p.js("$('#right [data-t=reqs]').click()"); p.shot(O + "/10_subflow.png"); ok("subflow built", p.wait(IDLE, 60))

n = p.js("return $$('#left .sc').length"); p.go(p.js("return location.href"))
ok("reload keeps the project", p.js("return $$('#left .sc').length") == n)
for d in ("galaxy", "pixel", "small", "all"):
    p.js(f"$('#dev').value='{d}';$('#dev').onchange({{target:$('#dev')}})"); time.sleep(.4); p.shot(f"{O}/11_{d}.png")
p.js("$('#dev').value='iphone';$('#dev').onchange({target:$('#dev')});$('#side [data-v=ds]').click();await w(500);$('#md [data-d=\"1\"]').click()"); p.shot(O + "/12_system.png")
p.js("$('#side [data-v=screens]').click()"); time.sleep(.6); p.shot(O + "/13_dark.png")
p.js("$('#bShare').click();for(let i=0;i<600&&!$('#shz.done');i++)await w(100);$('[data-sz=html]').click()"); ok("export made", p.wait("window.__export", 20))
with open(O + "/export.html", "w") as f: f.write(p.js("return window.__export"))
e = Page("file://" + O.replace(" ", "%20") + "/export.html", 390, 844, dark=False); played = e.wait("document.querySelector('.m')", 15); e.shot(O + "/14_export.png")
ok("export plays", played)
ok("export loads nothing", not e.js("return performance.getEntriesByType('resource').map(x=>x.name).filter(x=>x.startsWith('http'))")); e.close()
ok("no errors", not p.errors, p.errors[:4]); p.close()
print("FAILED: " + ", ".join(bad) if bad else "PASS", round(time.time() - t0), "s")
