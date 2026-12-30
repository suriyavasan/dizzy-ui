"""The design system: its page, what the agent reads of it, and the check that holds every answer to it. Stand-in model."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
O = H + "/out/system"; os.makedirs(O, exist_ok=True); bad = []
IDLE = "document.querySelector('#run').hidden"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


p = Page(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit"); p.new('System test', how="kit")
assert p.wait(p.PLAN, 45); p.build(); time.sleep(1); assert p.wait(IDLE, 90)
S = "JSON.parse(localStorage.getItem('dizzy-studio-1'))"; HOLD = "return KIT.hold(%s,%s)"
hold = lambda L, **o: p.js(HOLD % (json.dumps(L), json.dumps(o)))
p.js("$('#side [data-v=ds]').click();await w(900)"); p.shot(O + "/1_top.png")
ids = "look colour type space shape motion icons parts states screens words facts access mine agent check".split()
ok("every section is there", p.js("return %s.filter(i=>!$('#ds-'+i))" % json.dumps(ids)) == [])
for i in ("colour", "type", "space", "shape", "icons", "parts", "states", "words", "agent"): p.js(f"$('#ds-{i}').scrollIntoView();await w(350)"); p.shot(f"{O}/2_{i}.png")
ok("nothing runs out of its card", p.js("return $$('#ds .dc').filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.id)") == [], p.js("return $$('#ds .dc').filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.id)"))
# type: one change, every screen
size = "const e=R()?.querySelector('.scr:last-child .h2');return e?getComputedStyle(e).fontSize:''"
p.js("const i=$('[data-ty=heading]');i.value=26;i.dispatchEvent(new Event('change'));await w(500);$('#side [data-v=screens]').click();$$('#left .sc')[0].click();await w(500)"); ok("a text style changes the screens", p.js(size) == "26px", p.js(size)); p.js("$('#side [data-v=ds]').click();await w(400);$('#tyr').click();await w(500)")
# components on and off, looks
p.js("$('#dq').value='carousel';$('#dq').oninput({target:$('#dq')});await w(200)"); ok("search", p.js("return $$('#cmp figure').length") in (1, 2, 3)); p.js("$('[data-off=carousel]').click();$('#dq').value='';$('#dq').oninput({target:$('#dq')});await w(200)")
ok("the agent reads it", "Never use these components: carousel." in p.js("return $('#agt').textContent"), p.js("return $('#agt').textContent"))
r = hold([{"c": "carousel", "title": "Trails", "items": [{"img": "lake", "title": "Lake path", "text": "3.5 km"}]}]); ok("a part that is off is replaced", r["L"] and r["L"][0]["c"] not in ("carousel", "gallery") and "Lake path" in json.dumps(r["L"]), r)
# words, money, facts
p.js("$('[data-vo=cur] [data-v=\"€\"]').click();await w(200);$('[data-vo=clock] [data-v=\"24\"]').click();await w(200);$('[data-vo=excl] [data-v=no]').click();await w(200);$('#wa').click();await w(100);const a=$('[data-w0]'),b=$('[data-w1]');a.value='cheap';a.dispatchEvent(new Event('change'));b.value='good value';b.dispatchEvent(new Event('change'));$('#fx').value='Flat white, 200 ml, €4.20';$('#fx').dispatchEvent(new Event('change'));$('#rx').value='Always show the distance';$('#rx').dispatchEvent(new Event('change'));await w(200)")
t = p.js("return $('#agt').textContent"); ok("rules say it all", all(x in t for x in ("€12.50", "17:30", "exclamation", "good value", "distance")), t)
r = hold([{"c": "list", "title": "Cheap drinks!", "items": [{"title": "Flat white", "value": "$5.00", "text": "Until 5:30 PM"}, {"title": "Tea", "value": "$3"}]}], facts=["Flat white, 200 ml, €4.20"]); x = r["L"][0]
ok("voice and money are put right", x["title"] == "Good value drinks" and x["items"][1]["value"] == "€3" and "17:30" in x["items"][0]["text"], x); ok("prices come from the facts", x["items"][0]["value"] == "€4.20", x); ok("and it says so", any("facts" in n for n in r["notes"]), r["notes"])
r = hold([{"c": "list", "items": [{"title": "Flat white", "value": "€9"}]}], facts=["Flat white, 200 ml, €4.20"], ask="Flat white costs 9 now"); ok("what the person asks for wins", r["L"][0]["items"][0]["value"] == "€9", r)
r = hold([{"c": "hologram-widget"}, {"c": "list", "items": [{"icon": "zorblax", "title": "Coffee"}]}, {"c": "text", "text": "Lorem ipsum dolor sit amet"}, {"c": "card", "title": "Hello {name}", "text": "Now", "_s": {"": "--primary:#ff00aa"}}], tokens=p.js("return system(%s.brand).t" % S)); s = json.dumps(r)
ok("made-up parts, signs, filler and colours go", "hologram-widget" not in json.dumps(r["L"]) and "zorblax" not in json.dumps(r["L"]) and "orem" not in json.dumps(r["L"]) and "{name}" not in json.dumps(r["L"]) and "ff00aa" not in json.dumps(r["L"]), r)
r = hold([{"c": "card", "title": "Hi", "_s": {"": "--primary:#ff00aa"}}], tokens={"primary": "#112233"}, ask="make it pink"); ok("a colour that was asked for stays", "ff00aa" in json.dumps(r["L"]), r)
L = [{"c": "carousel", "title": "Cheap", "items": [{"title": "Tea", "value": "$3"}]}]; L = p.js("return %s.map(KIT.props)" % json.dumps(L)); ok("what was there before is not touched", hold(L, old=L)["L"] == L)
# check and put right
p.js("$('#ds-check').scrollIntoView();$('#ckb').click();await w(400)"); t = p.js("return $('#dsC').innerText"); ok("the check finds things", "Put" in t and "Carousel" in t, t[:300]); p.shot(O + "/3_check.png")
k = p.js("return $$('#dsC .hls>div').length"); p.js("$('#ckf').click();await w(700)"); ok("and puts them right", p.js("return $$('#dsC .hls>div').length") < k and "carousel" not in p.js("return %s.screens.map(s=>s.html).join('')" % S).split('data-c="carousel"')[0][-1:] and p.js("return !%s.screens.some(s=>s.html.includes('data-c=\"carousel\"'))" % S), p.js("return $('#dsC').innerText")[:300]); p.shot(O + "/4_right.png")
# the agent is held to it
p.js("$('#side [data-v=screens]').click();$$('#left .sc')[0].click();await w(300)"); q = p.js("const r=[...R().querySelectorAll('.scr:last-child .dz-b>[data-c]')].filter(e=>e.dataset.c!=='nav-bar')[0].getBoundingClientRect();return [r.left+r.width/2,r.top+24]"); p.click(*q)
p.js("$('#ask').value='A cheap walk for $18';$('#dock').requestSubmit()"); time.sleep(.5); assert p.wait(IDLE, 40); time.sleep(.4); s = p.js("return R().querySelector('.scr:last-child').innerText"); ok("the agent's words pass through it", "good value walk" in s.lower() and "€18" in s, s[:200]); p.js("$('#right [data-t=reqs]').click()"); ok("and the request says so", "Held to the design system: “cheap” is now" in p.js("return $('#right').innerText"), p.js("return $('#right').innerText")[:300]); p.shot(O + "/5_agent.png")
# a state by hand
p.js("$('#right [data-t=design]').click();const e=[...R().querySelectorAll('.scr:last-child [data-c]')].find(e=>/^(button|button-bar)$/.test(e.dataset.c));window.hasB=!!e"); print("  a button on this screen:", p.js("return hasB"))
i = p.js("const x=%s.screens.findIndex(s=>/data-c=\"button(-bar)?\"/.test(s.html));$$('#left .sc')[x].click();await w(400);const e=[...R().querySelectorAll('.scr:last-child [data-c]')].find(e=>/^(button|button-bar)$/.test(e.dataset.c));e.scrollIntoView({block:'center'});await w(300);const r=e.getBoundingClientRect();return [r.left+12,r.top+8]" % S); p.click(*i); time.sleep(.3); p.js("$('#right [data-t=look]').click();await w(200)")
ok("a state can be chosen", p.js("const s=$('[data-state]');if(!s)return 'no field';s.value='disabled';s.dispatchEvent(new Event('change'));await w(400);return !!R().querySelector('.scr:last-child .is-disabled')") is True)
# files
m = p.js("return DizzySystem.markdown()"); j = p.js("return DizzySystem.json()"); ok("the file for agents is complete", all(x in m for x in ("## Colour", "## Type", "## Components", "**nav-bar**", "## Facts", "Flat white", "Switched off, never use: carousel", "Checkout")) and len(j["components"]) > 120, m[:200]); open(O + "/design-system.md", "w").write(m)
time.sleep(2.2); p.go(p.js("return location.href")); ok("kept", p.js("return %s.brand.ds.off" % S) == ["carousel"])
ok("no errors", not p.errors, p.errors); print("FAILED: " + ", ".join(bad) if bad else "ALL PASS"); sys.exit(1 if bad else 0)
