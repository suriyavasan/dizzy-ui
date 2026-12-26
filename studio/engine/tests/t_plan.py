"""From the first question to a drawn app: the guided start, the plan in phases, one agent whose session sums itself up, components that are missing.
t_plan.py 1|2|3   (1: guided start, the plan and changing it; 2: summing up, without online thinking; 3: a component is made on the way, narrow window)"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
O = H + "/out/plan"; os.makedirs(O, exist_ok=True); bad = []; part = sys.argv[1]; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"
IDLE = "!DizzyAgent.list.some(x=>x.st==='run'||x.st==='wait')"; RIGHT = "return $('#right').innerText"; PLAN = "return $('#plan').innerText"; NAMES = "return $$('#plan [data-e=name]').map(e=>e.textContent)"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


def say(t, idle=True):
    p.js(f"$('#ask').value={json.dumps(t)};$('#dock').requestSubmit();await w(250)")
    if idle: assert p.wait(IDLE, 60); time.sleep(.3)


def start(about, name="Plan test"):
    p.js(f"await DizzyAgent.start({{name:{json.dumps(name)},about:{json.dumps(about)},brand:{{...lookBrand('material',{{kit:true}}),pics:'auto'}},help:true}})")


p = Page(U + "/#edit", 1440 if part != "3" else 1200, 900)
if part == "1":
    p.js("DizzyStart.open();await w(300);if(!$('#nH').checked)$('#nH').click()"); ok("name and purpose stand on one page", p.js("return !!$('#nN')&&!!$('#nA')&&!!$('#nM')"))
    p.js("$('#nN').value='Fresh test';$('#nN').dispatchEvent(new Event('input'));$('#nM').click()"); ok("the magic button writes an idea into the field", p.wait("document.querySelector('#nA').value.length>40", 15), p.js("return $('#nA').value")); time.sleep(.6)
    p.wait("!document.querySelector('#nM').disabled", 20); p.js("$('#nOk').click();await w(500)"); seen = []
    for _ in range(9):
        assert p.wait("document.querySelector('.ops,#nU1')", 20); seen.append(p.js("return $('#nB h2').textContent"))
        if p.js("return !!$('#nU1')"): break
        p.js("$('.ops [data-i]').click();await w(150);if($('#nB p').textContent.includes('many'))$('#nOk').click();await w(500)")
    ok("it asks several questions, one at a time", len(set(seen)) == 8, seen); ok("never how many screens", not any("how many" in s.lower() for s in seen), seen)
    p.js("$('#nOk').click()"); assert p.wait("document.querySelector('.dsg #nPa')||document.querySelector('#nGo')", 30); p.js("if($('#nGo'))$('#nGo').click();await w(300);$('#nSk').click()"); assert p.wait("document.querySelector('.rs1')", 60); p.js("$('#nOk').click();await w(400)")
    ok("the plan opens with the agent beside it", p.js("return !$('#plan').hidden&&!$('#right').hidden&&$('#stage').hidden"))
    ok("phases show while the agent still thinks", p.wait("document.querySelectorAll('#plan .ph1').length>0&&!document.querySelector('#plan [data-p=phase]')", 15)); p.shot(O + "/1_live.png")
    ok("the plan arrives", p.wait(p.PLAN, 25)); t = p.js(PLAN); ok("phase by phase", p.js("return $$('#plan .pln1 button').length") == 3 and "What I will do in this phase" in t); p.shot(O + "/1_plan.png")
    ok("the agent offers the next step", "Build phase 1" in p.js(RIGHT), p.js(RIGHT)[-300:])
    n = len(p.js(NAMES)); say("Add a page for messages with the walker"); ok("a page is added by words", len(p.js(NAMES)) == n + 1, p.js(NAMES)); say("remove a page"); ok("and taken out by words", len(p.js(NAMES)) == n, p.js(NAMES))
    say("nonsense please"); ok("a wish that changes nothing says so", "Nothing in the plan changed" in p.js(RIGHT) or "did not" in p.js(RIGHT).lower(), p.js(RIGHT)[-400:])
    p.js("$('#plan [data-tab]').click();await w(200)"); p.go(p.js("return location.href")); p.wait("document.querySelectorAll('#plan .pg1').length>0", 10); ok("a reload comes back to the plan", p.js("return !$('#plan').hidden&&$$('#plan .pg1').length") == n)
    p.js("$('#right [data-se=nx]').click();await w(400)"); ok("building shows the phone", p.js("return $('#plan').hidden&&!$('#stage').hidden")); assert p.wait(IDLE, 60)
    ok("only phase 1 is drawn", p.js("return $$('#left .sc').length") == n and "Build phase 2" in p.js(RIGHT), p.js(RIGHT)[-300:])
    p.js("$('#side [data-v=plan]').click();await w(400)"); ok("the plan shows what is drawn", "2 of 2 drawn" in p.js(PLAN) and p.js("return $$('#plan .tnb').length") == 2, p.js(PLAN)[:300]); p.shot(O + "/1_phase1.png")
if part == "2":
    start("Walk dogs offline"); ok("a plan without the online thinker", p.wait(p.PLAN, 40), p.js(RIGHT)[-400:]); ok("and the agent says nobody answered", "did not answer" in p.js("$$('#right details').forEach(d=>d.open=true);await w(100);" + RIGHT), p.js(RIGHT)[-500:])
    p.js("$('#right [data-se=nx]').click();await w(400)"); assert p.wait(IDLE, 60); say("Bigger headings")
    p.js("DizzySessions.next('- Likes warm words. '+'The person chose this. '.repeat(400));await w(100)"); ok("a full session is known to be full", p.js("return DizzySessions.full()")); was = p.js("return DizzySessions.no")
    say("Make the list calmer"); assert p.wait(IDLE, 60); ok("it sums itself up and goes on by itself", p.js("return DizzySessions.no") == was + 1 and p.js("return !DizzySessions.full()"), p.js("return DizzySessions.no")); t = p.js(RIGHT)
    ok("the request still gets done", "Make the list calmer" in t and ("Changed" in t or "is now" in t), t[-500:]); ok("earlier sessions can be opened", p.js("return $$('#right .os1').length") == was); p.shot(O + "/2_sessions.png")
    time.sleep(.8); p.js("localStorage.setItem('dizzy-queue-1','null')"); p.go(U + "/?again" + p.js("return location.hash")); time.sleep(1.5); p.js("$('#right [data-t=reqs]')?.click();await w(300)"); ok("sessions come back after a reload", p.js("return $$('#right .os1').length") == was, p.js(RIGHT)[:300])
    p.js("$('#right [data-se=all]').click();await w(200);$('#right [data-se=muse]').click();await w(500)"); ok("online thinking can be switched off", p.js("return DizzyAgent.thinker.on") is False); p.js("await DizzyAgent.think(true)")
if part == "3":
    start("Learn chords on a guitar fretboard", "Strum test"); assert p.wait(p.PLAN, 40); p.js("$('#right [data-se=nx]').click();await w(400)"); assert p.wait(IDLE, 90)
    ok("a missing component is made first", p.js("return (JSON.stringify(DizzyAgent.list).match(/\"k\":\"own\",\"c\":\"own-/g)||[]).length") > 0, p.js("$$('#right details').forEach(d=>d.open=true);await w(100);" + RIGHT)[:900]); p.shot(O + "/3_made.png")
    ok("a page that is drawn again with a wish keeps its plan", p.js("const s=(await (await fetch('/api/projects/'+location.hash.replace('#file=',''))).json()).screens.find(s=>s.special),d=DizzyPlan.plus(s,'Use the same words');return d.shows.length>2&&/Fretboard/.test(d.special)&&/Use the same words$/.test(d.purpose)"))
    ok("and then used on the screen", p.js("for(const b of $$('#left .sc')){b.click();await w(250);if(R().querySelector('[data-c^=own-]'))return true}return false")); p.shot(O + "/3_used.png")
    p.js("$('#side [data-v=ds]').click();await w(500)"); ok("it is in the design system", "Made for this app" in p.js("return $('#cmp').innerText"))
    p.js("$('#nwt').value='A ring that shows the tempo';$('#nwc').requestSubmit();await w(200)"); assert p.wait(IDLE, 40); ok("a component by words", p.js("return $$('#cmp figure').filter(f=>/^own-/.test(f.dataset.c1)).length") >= 2)
    for w, h in ((1100, 800), (800, 800), (390, 800)):
        p.cdp("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False); p.js("$('#side [data-v=plan]')?.click();await w(400)"); p.shot(f"{O}/3_{w}.png")
        ok(f"the plan fits at {w}", p.js("const T=[...$('#top').children].filter(e=>e.offsetWidth&&getComputedStyle(e).position!=='sticky').map(e=>e.getBoundingClientRect()),P=$('#bPlay').getBoundingClientRect();return $('#side').getBoundingClientRect().right<=P.left+1&&P.right<=innerWidth&&T.every((r,i)=>!i||r.left>=T[i-1].right-1)&&!$('#plan').hidden&&$('#plan').scrollWidth<=$('#plan').clientWidth+1&&$('#ask').getBoundingClientRect().bottom<=innerHeight"), p.js("return [document.documentElement.scrollWidth,$('#plan').scrollWidth,$('#plan').clientWidth,$('#ask').getBoundingClientRect().bottom]"))
ok("no errors", not p.errors, p.errors[:3]); print("FAILED: " + ", ".join(bad) if bad else "ALL PASS"); p.close(); sys.exit(1 if bad else 0)
