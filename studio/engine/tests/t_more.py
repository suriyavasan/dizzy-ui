"""Versions, states, walk-through and comments in the shared file, with the stand-in model.
t_more.py 1|2   (1: versions and states, 2: walk-through and comments)"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page

O = H + "/out/more"; os.makedirs(O, exist_ok=True); bad = []; t0 = time.time(); part = sys.argv[1]
IDLE = "document.querySelector('#run').hidden"
LEFT = "return $$('#left .sc').map(x=>x.innerText.replace(/\\n/g,': '))"
NOW = "return $('#left .sc[aria-current=true]').innerText"
TXT = "return R().querySelector('.scr:last-child .m').textContent.replace(/\\s+/g,' ').slice(0,300)"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


p = Page(f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}/#edit")
p.new('More test')
assert p.wait(p.PLAN, 45)
p.build(); time.sleep(1); assert p.wait(IDLE, 90)
p.js("$$('#left .sc')[0].click();await w(200);$('#right [data-t=design]').click()")


def versions_and_states():
    p.shot(O + "/panel.png"); one = p.js(TXT)
    p.js("$('#right [data-t=look]').click();await w(200);$('#right [data-do=ver]').click()"); time.sleep(3)
    ok("versions are drawn live", p.js("return !!$('.work iframe')")); assert p.wait(IDLE, 60); time.sleep(.4); p.js("$('#right [data-t=look]').click();await w(100)")
    ok("button is ready again", "Two other versions" in p.js("return $('#right [data-do=ver]').innerText")); ok("three to pick from", p.js("return $$('#cmp2 .seg button').length") == 3)
    ok("the screen itself is untouched", p.js(TXT) == one)
    p.js("$('#cmp2 [data-v=\"1\"]').click();await w(300)"); two = p.js(TXT); ok("version 2 is shown", two != one); p.shot(O + "/versions.png")
    ok("looking changes nothing", p.js("$$('#left .sc')[1].click();await w(200);$$('#left .sc')[0].click();await w(300);" + TXT) == one)
    p.js("$('#cmp2 [data-v=\"1\"]').click();await w(300)")
    name = p.js("return [...R().querySelectorAll('.scr:last-child .m [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>6)[1].textContent.trim()")
    p.tap(name); time.sleep(.3)
    ok("first click takes that version", p.js(TXT) == two and p.js("return $('#cmp2 [data-v=\"1\"]').getAttribute('aria-pressed')") == "true")
    p.tap(name); ok("second click selects in it", p.js("return !!$('.bx b')"))
    p.js("$('#cmp2 [data-v=\"2\"]').click();await w(250);$('#cmp2 [data-v=use]').click();await w(400)"); three = p.js(TXT)
    ok("picked", three not in (one, two) and p.js("return $('#cmp2').hidden"))
    p.js("$('#bUndo').click();await w(400)"); ok("undo brings the choice back", p.js("return !$('#cmp2').hidden") and p.js(TXT) == two)
    p.js("$('#bRedo').click();await w(300);$('#right [data-t=design]').click();await w(100)")

    p.js("DizzyAgent.extra(['empty'])"); time.sleep(.5); assert p.wait(IDLE, 40)
    ok("empty version listed", any("Home, empty" in x for x in p.js(LEFT)), p.js(LEFT))
    p.js("$('#right [data-t=look]').click();await w(150);$('#right [data-do=states]').click()"); time.sleep(.5); assert p.wait(IDLE, 60); time.sleep(.4)
    L = p.js(LEFT); ok("all four under their screen", [x.split(":")[0].strip() for x in L[:5]] == ["Home", "Home, empty", "Home, loading", "Home, error", "Home, offline"], L)
    p.js("$$('#left .sc')[2].click();await w(300)"); p.shot(O + "/loading.png")
    p.js("$$('#left .sc')[3].click();await w(300);$('#right [data-t=design]').click()"); p.shot(O + "/error.png")
    p.js("$('#bPlay').click();await w(200)"); p.tap("Try again"); time.sleep(.5)
    ok("try again opens the screen", p.js(NOW).strip() == "Home", p.js(NOW)); p.js("$('#tools [data-t=select]').click();await w(200)")
    p.js("$('#next').click();await w(300)"); ok("next skips them", "Walker" in p.js(NOW), p.js(NOW))
    p.js("$('#prev').click();await w(200);$('#right [data-t=design]').click();$('#sn').value='Start';$('#sn').onchange();await w(200)")
    ok("names follow", "Start, empty" in str(p.js(LEFT)), p.js(LEFT))
    n = p.js("return $$('#left .sc').length"); p.js("$('#right [data-a=dels]').click();await w(300)")
    ok("deleting takes them along", p.js("return $$('#left .sc').length") == n - 5)
    p.js("$('#bUndo').click();await w(300)"); ok("undo brings them back", p.js("return $$('#left .sc').length") == n)
    time.sleep(1.2); p.go(p.js("return location.href")); ok("saved", p.js("return $$('#left .sc').length") == n)


def walk_and_comments():
    p.js("DizzyAgent.walk(DizzyAgent.goals()[0].f.name)"); shown = p.wait("document.querySelector('.work b')", 8); ok("the tap is shown", shown); p.shot(O + "/walking.png")
    assert p.wait(IDLE, 60); time.sleep(.4); r = p.js("return $('#right').innerText")
    ok("report", "The shortest way is" in r and "Reached" in r, r[:400]); p.shot(O + "/report.png")
    if p.js("return $$('#right [data-wk]').length"): p.js("$('#right [data-wk]').click();await w(300)"); ok("show selects the part", p.js("return !!$('.bx b')"))
    p.js("$$('#left .sc')[0].click();await w(200);$('#right [data-t=look]').click();await w(100);$('#right [data-do=walk]').click();await w(300);$('#ask').value='See my past walks';$('#ask').dispatchEvent(new Event('input',{bubbles:true}));$('#dock').requestSubmit()")
    time.sleep(1); assert p.wait(IDLE, 60); ok("own goal", "See my past walks" in p.js("return $('#right').innerText"))

    p.js("$('#bShare').click();for(let i=0;i<600&&!$('#shz.done');i++)await w(100);$('[data-sz=talk]').click()"); assert p.wait("window.__export", 20)
    with open(O + "/export.html", "w") as f: f.write(p.js("return window.__export"))
    p.js("DizzyZip.shut();await w(250)")
    e = Page("file://" + O.replace(" ", "%20") + "/export.html", 390, 844, dark=False); e.wait("document.querySelector('.fb button')", 15)
    PT = ("const e=[...document.querySelectorAll('#p > .scr [data-i]')].filter(e=>!e.children.length&&e.textContent.trim().length>6&&e.getBoundingClientRect().top>90)[%d];"
          "const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2,e.textContent.trim().replace(/\\s+/g,' ')]")
    e.js("$('.fb button').click()"); x, y, w1 = e.js(PT % 0); e.click(x, y); ok("comment box", bool(e.js("return !!$('.fs textarea')")), w1); e.shot(O + "/comment.png")
    e.js("$('.fs textarea').value='Make this <b>bigger</b> “please”, 太小';$('.fs input').value='Ana';$('.fs .go').click()")
    x, y, w2 = e.js(PT % 1); e.click(x, y); e.js("$('.fs textarea').value='Second one';$('.fs .go').click()")
    ok("pins", e.js("return $$('.fp').length") == 2); e.shot(O + "/pins.png")
    e.js("$('.fb button').click();$$('.fb button').pop().click()"); msg = e.js("return window.__comments")
    ok("message", "from Ana (2)" in msg and "DIZZY1:" in msg, msg[:200]); e.shot(O + "/send.png")
    ok("the sheet closes", e.js("$$('.fs button')[0].click();return !$('.fs')")); ok("file has no errors", not e.errors, e.errors[:3]); e.close()

    M = "$('#bShare').click();for(let i=0;i<600&&!$('#shz.done');i++)await w(100);$('[data-sz=in]').click();await w(200);$('#ct').value=" + json.dumps("Hi! here you go\n" + msg.replace("DIZZY1:", "DIZZY1:\n") + "\nbye") + ";$('#cg').click();await w(300)"
    p.js(M); r = p.js("return $('#right').innerText"); ok("comments are notes", "Ana, just now" in r and "Make this <b>bigger</b>" in r and "Second one" in r, r[:300])
    ok("on their part", p.js("return $$('#ov .pn').length") == 2, p.js("return $$('#ov .pn').length")); p.shot(O + "/notes.png")
    n = p.js("return $$('#right .rq').length"); p.js(M); ok("not added twice", p.js("return $$('#right .rq').length") == n and "already here" in p.js("return $('#toast').innerText"))
    p.js("$('#bShare').click();for(let i=0;i<600&&!$('#shz.done');i++)await w(100);$('[data-sz=in]').click();await w(200);$('#ct').value='hello';$('#cg').click()"); ok("other text is refused", "No comments found" in p.js("return $('#cm').innerText"))


versions_and_states() if part == "1" else walk_and_comments()
ok("no errors", not p.errors, p.errors[:4]); p.close()
print("FAILED: " + ", ".join(bad) if bad else f"PASS {part}", round(time.time() - t0), "s")
