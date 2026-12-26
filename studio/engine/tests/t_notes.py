"""Comments: making them on parts, areas and screens, threads, and the agent working on them, with the stand-in model."""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
O = H + "/out/notes"; os.makedirs(O, exist_ok=True); bad = []
IDLE = "document.querySelector('#run').hidden"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


p = Page(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit"); p.new('Note test', how="kit")
assert p.wait(p.PLAN, 30); p.build(); time.sleep(1); assert p.wait(IDLE, 90)
p.js("$$('#left .sc')[0].click();await w(200)")
ALL = "return [...R().querySelectorAll('.scr:last-child [data-c]')].filter(e=>!e.parentElement.closest('[data-c]')).map(e=>{const p=JSON.parse(e.dataset.p);delete p._k;return JSON.stringify(p)})"
p.js("window.Notes1=()=>{const b=$('#tools [data-t=note]');if(b.getAttribute('aria-pressed')!=='true')b.click()}"); N = lambda: p.js("return $('#tools .bdg')?.textContent||''"); PANEL = "return $('#right').innerText"; NOTES = "return JSON.parse(localStorage.getItem('dizzy-studio-1')).notes"
AT = "const L=[...R().querySelectorAll('.scr:last-child .dz-b>[data-c]')].filter(e=>e.dataset.c!=='nav-bar');const r=L[%d].getBoundingClientRect();return [r.left+r.width*.5,r.top+%d]"


def comment(n, text, y=12, ask=False):
    p.js("window.Notes1();await w(100)"); p.click(*p.js(AT % (n, y))); assert p.wait("document.querySelector('#nt')", 5)
    p.js(f"$('#nt').value={json.dumps(text)};$('#{'na' if ask else 'ns'}').click();await w(200)")


comment(0, "Use a calmer title"); ok("pin", p.js("return $$('#ov .pn').length") == 1); ok("listed", "Use a calmer title" in p.js(PANEL) and N() == "1", p.js(PANEL)[:200]); p.shot(O + "/one.png")
a = p.js(ALL); p.js("$('#right [data-c=every]').click()"); time.sleep(.4); ok("shown as in work", "agent" in p.js(PANEL).lower()); assert p.wait(IDLE, 40); time.sleep(.4); b = p.js(ALL)
d = [i for i in range(len(a)) if a[i] != b[i]]; ok("only the commented part changed", len(a) == len(b) and len(d) == 1, d)
n = p.js(NOTES)[0]; ok("the agent says what it did", n["re"][-1].get("agent") and "Changed" in n["re"][-1]["text"] or "is now" in n["re"][-1]["text"], n); ok("it waits for you", "Check it" in p.js(PANEL)); p.shot(O + "/worked.png")
p.js("$('#cmp2 [data-v=u]').click();await w(300)"); ok("undo change opens the comment again", p.js(ALL) == a and not p.js(NOTES)[0].get("st"), p.js(NOTES))
p.js("$('#right [data-c=done]').click();await w(200)"); ok("resolved", N() == "" and p.js("return $$('#ov .pn').length") == 0)
p.js("$('#right [data-cf=done]').click();await w(100)"); ok("still there", "Use a calmer title" in p.js(PANEL)); p.js("$('#right [data-cf=here]').click()")
# questions
comment(1, "Why is this here?", ask=True); time.sleep(.3); assert p.wait(IDLE, 20); time.sleep(.2); ok("a question gets an answer and no change", p.js(ALL) == a and "people see it first" in p.js(PANEL), p.js(PANEL)[:400])
comment(2, "Hmm, should this pop?", ask=True); time.sleep(.3); assert p.wait(IDLE, 20); time.sleep(.2); ok("it can ask back", "has a question" in p.js(PANEL)); p.shot(O + "/asks.png")
p.js("$$('#right [data-n] [data-c=show]')[1].click();await w(200)"); ok("thread opens", "Which colour" in (p.js("return $('#nb')&&$('#nb').innerText") or "")); p.shot(O + "/thread.png")
p.js("$('#nt').value='Green';$('#ns').click()"); time.sleep(.4); assert p.wait(IDLE, 30); time.sleep(.3); b = p.js(ALL); ok("my answer continues the work", len([1 for x, y in zip(a, b) if x != y]) == 1, p.js(PANEL)[:300])
# whole screen, new screen, prompt, area
k = p.js("return $$('#left .sc').length"); p.js("window.Notes1();$('#cw').value='New screen for refunds';$('#right [data-c=add]').click();await w(200)"); ok("comment on the screen", p.js(NOTES)[-1]["on"] == "The screen")
p.js("$('#ask').value='go through my comments';$('#dock').requestSubmit()"); time.sleep(.5); assert p.wait(IDLE, 60); time.sleep(.4); ok("a comment can ask for a screen", p.js("return $$('#left .sc').length") == k + 1 and "Refund" in p.js("return $('#left').innerText"))
p.js("$$('#left .sc')[0].click();await w(200);window.Notes1()"); v = p.js("const v=$('.vp').getBoundingClientRect();return [v.left+4,v.top+110,v.right-4,v.top+430]")
for t, x, y in [("mousePressed", v[0], v[1]), ("mouseMoved", v[0] + 60, v[1] + 90), ("mouseMoved", v[2], v[3]), ("mouseReleased", v[2], v[3])]: p.cdp("Input.dispatchMouseEvent", type=t, x=x, y=y, button="left", buttons=1, clickCount=1)
time.sleep(.3); ok("comment on an area", p.js("return !!$('#nb')&&!!$('.arb')") and "parts" in p.js("return $('#nb').innerText"), p.js("return $('#nb')&&$('#nb').innerText")); p.js("$('#nt').value='Too close together';$('#nt').focus()"); p.shot(O + "/area.png")
p.cdp("Input.dispatchKeyEvent", type="keyDown", key="Enter", code="Enter"); time.sleep(.3); q = p.js(NOTES)[-1]; ok("Enter saves", q["text"] == "Too close together" and q.get("box") and len(q["refs"]) > 1, q)
# play
p.js("$('#bPlay').click();await w(300)"); ok("play from the top right", p.js("return $('#bPlay').innerText.trim()") == "Stop" and p.js("return !$('#tools [data-t=play]')&&!$$('#ov .pn').length")); p.shot(O + "/play.png"); p.js("$('#bPlay').click();await w(200)")
r = p.js("const a=$('#bPlay').getBoundingClientRect();return [a.right,a.top,innerWidth]"); ok("it is in the corner", r[2] - r[0] < 40 and r[1] < 40, r)
p.js("$('#side [data-v=board]').click();await w(500)"); p.shot(O + "/board.png"); p.js("$('#bPlay').click();await w(400)"); ok("play from the board", p.js("return !!$('.vp')&&$('#bPlay').innerText.trim()") == "Stop"); p.js("$('#bPlay').click()")
time.sleep(2.2); p.go(p.js("return location.href")); ok("kept", len(p.js(NOTES)) == 5, len(p.js(NOTES)))
ok("no errors", not p.errors, p.errors); print("FAILED: " + ", ".join(bad) if bad else "ALL PASS"); sys.exit(1 if bad else 0)
