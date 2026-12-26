"""One agent for all screens: its session, its thinking while it works, the same change on other screens, summing up.
t_agent.py 1|2   (1: component screens, 2: freehand screens)"""
import json, os, sys, time, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
O = H + "/out/agent"; os.makedirs(O, exist_ok=True); bad = []; part = sys.argv[1]; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"
IDLE = "document.querySelector('#run').hidden"; PANEL = "return $('#right').innerText"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


p = Page(U + "/#edit"); p.new("Agent test", how="kit" if part == "1" else "free")
ok("the plan shows what the agent thinks", p.wait("document.querySelector('#right .mu1')?.textContent.length>5", 20))
assert p.wait(p.PLAN, 30); p.build(); time.sleep(1.5)
ok("the Agent tab opens by itself when work starts", p.js("return $('#right [data-t=reqs]').getAttribute('aria-pressed')") == "true" and "Dizzy agent" in p.js(PANEL), p.js(PANEL)[:200])
ok("the tab is called Agent", p.js("return $('#right [data-t=reqs]').textContent").startswith("Agent"))
ok("steps show while it works", p.wait("document.querySelectorAll('#right .tr .st').length>0", 5)); p.shot(f"{O}/{part}_1_building.png")
p.js("$('#right [data-t=design]').click()"); time.sleep(6); ok("later screens do not take the panel away", p.js("return $('#right [data-t=design]').getAttribute('aria-pressed')") == "true")
assert p.wait(IDLE, 120)


def send(t, idle=True):
    p.js(f"$('#ask').value={json.dumps(t)};$('#dock').requestSubmit();await w(300)")
    if idle: assert p.wait(IDLE, 60); time.sleep(.3)


def go(n): p.js(f"$$('#left .sc').find(b=>b.innerText.trim().startsWith({json.dumps(n)})).click();await w(250)")


go("Home"); send("Make the list calmer", False)
ok("the thought shows while it is written", p.wait("[...document.querySelectorAll('#right .th')].some(e=>/Make the list/.test(e.innerText))", 6), p.js(PANEL)[-400:]); p.shot(f"{O}/{part}_2_thinking.png")
ok("what it writes shows too", p.wait("document.querySelector('#right .tr li.on ul,#right .tr li.on pre')", 6), p.js(PANEL)[-400:]); p.shot(f"{O}/{part}_2b_writing.png"); assert p.wait(IDLE, 60); time.sleep(.4)
t = p.js(PANEL); ok("the plan and the result stay in the session", "Will do" in t and ("Changed" in t or "is now" in t or "Done" in t), t[-500:])
send("Warmer headings"); ok("it remembers earlier requests", "Last time I did: Make the list calmer" in p.js(PANEL), p.js(PANEL)[-500:])
go("Walker"); t = p.js(PANEL); ok("the same session goes on, on another screen", "Dizzy agent" in t and "calmer" in t, t[:300])

# calling
go("Home"); p.js("$('#ask').focus();$('#ask').value='@Wa';$('#ask').setSelectionRange(3,3);$('#ask').dispatchEvent(new Event('input',{bubbles:true}));await w(80)")
ok("typing @ lists the screens", "Walker" in p.js("return $('#atm')?.innerText||''")); p.shot(f"{O}/{part}_3_at.png")
p.js("$('#ask').dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true,cancelable:true}))"); ok("Enter takes the name", p.js("return $('#ask').value") == "@Walker " and p.js("return !$('#atm')"), p.js("return $('#ask').value"))
# the answer to the job comes late, after the engine has begun: nothing of the start is lost
p.js("const f=window.fetch;window.fetch=async(u,o)=>{const r=await f(u,o);if(/api.job/.test(u)){window.fetch=f;await new Promise(r=>setTimeout(r,1500))}return r}")
send("@Walker shorter title"); t = p.js(PANEL)
ok("the agent does it on the screen that was named", "You · Walker" in t and "horter title" in t, t[-600:]); ok("it looked at the screen the wish came from", "Looked at Home" in t, t[-600:]); ok("the phone stays where it was", "Home" in p.js("return $('#ask').placeholder"), p.js("return $('#ask').placeholder"))
go("Home"); send("Use one title style here and on Walker"); time.sleep(.5); assert p.wait(IDLE, 60); go("Home"); t = p.js(PANEL)
ok("the other screen follows when the request names it", "Also for Walker" in t, t[-600:]); p.shot(f"{O}/{part}_4_called.png")
go("Walker"); t = p.js(PANEL); ok("it says why the other screen changed", "Because of the change on Home" in t and "Use the same words" in t, t[-500:]); ok("a change that followed does not lead to more", p.js("return $$('#right .tu.by').every(e=>!e.innerText.includes('The same stands on'))&&$$('#right .tu.by').length>0"), t[-500:])
go("Home"); send("Quieter please"); ok("nothing is proposed without a reason", "The same stands on" not in p.js(PANEL).split("Quieter please", 1)[-1], p.js(PANEL)[-400:])
if part == "1":   # the price stands on other screens too
    send("suggest a new price"); t = p.js(PANEL); ok("a call nobody asked for is only a proposal, with the reason", "The same stands on" in t and "Change “$18” to “$21”" in t and p.js("return !!$('#right [data-se=call]')"), t[-500:]); p.shot(f"{O}/{part}_5_proposal.png")
    p.js("$('#right [data-se=nocall]')?.click();await w(100)"); ok("it can be refused", "Left as it is" in p.js(PANEL))
send("ask Walker to use a warmer photo"); ok("plain words call as well", "Use a warmer photo" in p.js(PANEL), p.js(PANEL)[-400:])
p.js("$('#right [data-se=all]').click();await w(150)"); t = p.js(PANEL); ok("the whole history and the settings", "Warmer headings" in t and "What I have in my head" in t and "Think before changing something" in t, t[:400]); ok("the list of what happened uses the panel's width", p.js("return $('#right ol.lg').clientWidth") > 150); p.shot(f"{O}/{part}_6_all.png"); p.js("$('#right [data-se=one]').click()")

# with a selection the thought is about that part only
go("Home"); p.js("$('#right [data-t=design]').click()"); q = p.js("const e=R().querySelector('.scr:last-child [data-c=list] [data-t]')||[...R().querySelectorAll('.scr:last-child .m [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>3)[2];const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]"); p.click(*q); send("suggest a shorter one"); t = p.js(PANEL)
ok("with a selection no other agent is proposed", "suggest a shorter one" in t and "The same stands on" not in t.split("suggest a shorter one")[-1], t[-500:]); ok("the session says what was selected", " · " in t.split("suggest a shorter one")[0][-60:], t[-600:])

# switched off, and after a reload
p.js("$('#right [data-se=all]').click();await w(100);$('#right [data-se=think]').click();$('#right [data-se=one]').click()"); send("Plain request"); ok("thinking can be switched off", "Plain request" not in p.js("return $$('#right .th').map(e=>e.innerText).join()"))
time.sleep(.8); pid = p.js("return JSON.parse(localStorage.getItem('dizzy-queue-1')).q.at(-1).project")
d = json.load(urllib.request.urlopen(f"{U}/api/projects/{pid}/agents")); ok("sessions are kept with the project", len(d["turns"]) >= 8 and any(t.get("trace") for t in d["turns"]), len(d["turns"]))
p.js("localStorage.setItem('dizzy-queue-1','null')"); p.go(U + "/?again#file=" + pid); p.wait("document.querySelector('#left .sc')", 10); time.sleep(1); go("Home"); p.js("$('#right [data-t=reqs]').click();await w(300)"); t = p.js(PANEL); ok("and come back after a reload", "Make the list calmer" in t and "Plain request" in t, t[:500])
p.js("const c=$$('#right details[data-det]');if(c.length)c.at(-1).open=true;await w(200)"); ok("old steps can be opened", p.js("return $$('#right .tr .st').length") > 0); p.shot(f"{O}/{part}_7_reload.png")
over = p.js("return $$('#right *').filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX==='visible'&&e.clientWidth>0).map(e=>e.className||e.tagName).slice(0,5)"); over and over.append(p.js("return $$('#right .tr *').filter(e=>e.getBoundingClientRect().right>e.closest('.tr').getBoundingClientRect().right+1).map(e=>e.tagName+'.'+e.className+' '+Math.round(e.getBoundingClientRect().width)+' in '+Math.round(e.parentElement.getBoundingClientRect().width)+': '+e.innerText.slice(0,60)).slice(0,4)")); ok("nothing runs out of the panel", not over, over); ok("no errors", not p.errors, p.errors[:3])
print("FAILED: " + ", ".join(bad) if bad else "ALL PASS"); p.close(); sys.exit(1 if bad else 0)
