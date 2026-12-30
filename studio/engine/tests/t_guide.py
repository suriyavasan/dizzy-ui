"""The guided start: questions made for the app, the agent deciding every choice of the design system, and the person taking over at any point.
t_guide.py 1|2|3   (1: all the way with the online thinker; 2: pausing, choosing oneself, another direction, going back; 3: this Mac only, no answer at all, no engine, narrow)"""
import functools, http.server, json, os, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
O = H + "/out/guide"; os.makedirs(O, exist_ok=True); bad = []; part = sys.argv[1]; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"; ST = "document.querySelector"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


def begin(p, name="Strum", about="Book a dog walk nearby and follow it on a map", online=True):
    p.js(f"if(DizzyAgent.on)await DizzyAgent.think({json.dumps(online)});DizzyStart.open();await w(300);const T=(q,v)=>{{const e=$(q);e.value=v;e.dispatchEvent(new Event('input',{{bubbles:true}}))}};T('#nN',{json.dumps(name)});T('#nA',{json.dumps(about)});$('#nOk').click();await w(300)")


def answer(p, skip=False):
    """Every question; returns their texts."""
    seen = []
    for _ in range(9):
        assert p.wait("document.querySelector('.ops,#nU1')", 25), "no question"
        seen.append(p.js("return $('#nB h2').textContent"))
        if p.js("return !!$('#nU1')"): return seen
        p.js("await w(80);$('#nOk').click();await w(200)" if skip else "const m=$('#nB p').textContent.includes('many');$('.ops [data-i]').click();await w(120);if(m)$('#nOk').click();await w(480)")
    return seen


def result(p, secs):
    return p.wait(ST + "('.dec')", secs)


def fits(p): return p.js("const D=$('#neu');return D.scrollWidth<=D.clientWidth+1&&[...D.querySelectorAll('footer button,header button')].filter(b=>b.offsetWidth).every(b=>{const r=b.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1&&r.bottom<=innerHeight+1})")


S = "JSON.parse(localStorage.getItem('dizzy-studio-1'))"
NAV = "return $$('.fin nav small').map(x=>x.textContent)"
if part == "1":
    p = Page(U + "/#edit", 1440, 900); p.js("DizzyStart.open();await w(300);$('#nOk').click();await w(100)"); ok("a name is needed", p.js("return !!$('#nN')")); p.js("$('#nx1').click();await w(200)")
    begin(p); ok("the first question is about this app", p.wait(ST + "('.ops')", 15) and "Strum" in p.js("return $('#nB h2').textContent"), p.js("return $('#nB').innerText")); ok("no 'other' among the options, a field for own words instead", p.js("return !$$('.ops b').some(b=>b.textContent==='Other')&&!!$('#nO')"))
    p.js("$('.ops [data-i]').focus()"); p.js("$('.ops [data-i]').dispatchEvent(new KeyboardEvent('keydown',{key:'2',bubbles:true}));await w(600)"); ok("a number key answers and moves on", p.js("return $('#nC1').textContent") == "2 of 8", p.js("return $('#nC1').textContent"))
    p.js("$('#nBk').click();await w(200)"); ok("going back keeps the answer", p.js("return $('.ops [aria-pressed=true] b').textContent") == "Neighbours"); p.js("$('#nOk').click();await w(200)")
    p.js("const e=$('#nO');e.value='The walk that runs right now';e.dispatchEvent(new Event('input',{bubbles:true}));await w(50);$('#nOk').click();await w(250)"); ok("own words are an answer", p.js("return $('#nC1').textContent") == "3 of 8"); s = answer(p); ok("eight questions in all, the last one open", len(s) == 6 and "Anything else" in s[-1], s)
    p.js("const e=$('#nU1');e.value='Prices in rupees';e.dispatchEvent(new Event('input',{bubbles:true}));$('#nOk').click()"); ok("it shows the idea and what it learns from", p.wait(ST + "('.idea1')", 20) and p.js("return $$('.rf1>div').length") == 3, p.js("return $('#nB').innerText")); p.shot(O + "/1_idea.png")
    ok("then it chooses by itself", p.wait(ST + "('.dsg')", 12)); ok("on the same pages a person uses", p.js("return $$('.fin nav [data-f]').length>=16&&$$('.fo [data-o]').length>3&&!!$('.fin aside')")); assert p.wait(ST + "All('.fin nav .ok').length>=4", 30); ok("the list fills with what it chose", p.js(NAV)[:2] == ["#c8452d", "Opposite"], p.js(NAV))
    p.wait(ST + "('.fo [aria-pressed=true]')", 10); ok("and says why", len(p.js("return $('#nW1').textContent")) > 8, p.js("return $('.dsg').innerText")); p.shot(O + "/1_auto.png"); ok("it reaches the result without a click", result(p, 75)); time.sleep(.8); p.shot(O + "/1_done.png")
    t = p.js("return $('.rs1').innerText"); ok("every choice has its reason", p.js("return $$('.dec [data-f]').length>=16&&$$('.dec small').every(s=>s.textContent.length>5)"), t); ok("rules are written", "rupees" in t or p.js("return $('#nRu').value.split('\\n').length") >= 3)
    p.js("const e=$('#nRu');e.value+='\\nNever use a mascot.';e.dispatchEvent(new Event('input',{bubbles:true}));$('#nOk').click();await w(700)")
    b = json.loads(p.js("return JSON.stringify(%s.brand)" % S))
    ok("the choices are in the new file", b["primary"] == "#c8452d" and b["paper"] == "#f4ecd8" and b["hfont"] == "Bricolage Grotesque" and b["font"] == "Karla", {k: b.get(k) for k in ("primary", "paper", "hfont", "font")}); ok("so are the idea and the rules, mine too", "marker" in b["say"] and "Never use a mascot." in b["ds"]["rules"], b.get("ds"))
    ok("the plan starts", p.wait(p.PLAN, 40)); p.js("$('#side [data-v=ds]').click();await w(600)"); ok("the design system page tells where the look comes from", p.js("return /Dog-eared map/.test($('#ds-from')?.innerText||'')")); p.shot(O + "/1_system.png")
if part == "2":
    p = Page(U + "/#edit", 1440, 900); begin(p); answer(p); p.js("$('#nOk').click()"); assert p.wait(ST + "('.dsg')", 25); p.js("$('#nPa').click();await w(300)"); a = p.js("return $('#nC1').textContent"); time.sleep(3.5); ok("Pause stops it", p.js("return $('#nC1').textContent") == a and "go on" in p.js("return $('#nPa').textContent"), [a, p.js("return $('#nC1').textContent")])
    p.js("$('#nPa').click()"); ok("and it goes on from there", p.wait(ST + "All('.fin nav .ok').length>=3", 25)); n = p.js("return $$('.fo [data-o]').length")
    p.js("$('[data-f=\"7\"]').click();await w(400)"); ok("a step can be opened from the list", p.js("return $('.fin [aria-current=step]').textContent").startswith("Corners"), p.js("return $('.fin [aria-current=step]').textContent")); p.js("$$('.fo [data-o]').find(x=>x.innerText.trim()==='Very round').click();await w(200)"); ok("my choice is marked as mine", p.js(NAV)[7] == "You", p.js(NAV))
    p.js("$('#nSk').click()"); ok("Skip to the result", result(p, 40)); t = p.js("return $$('.dec [data-f]')[7].innerText"); ok("the agent leaves my choice alone", "Very round" in t and "Your choice" in t, t)
    p.js("$('.dec [data-f=\"0\"]').click();await w(400)"); ok("any choice can be reopened from the result", p.js("return !!$('.dsg')&&$('#nC1').textContent.startsWith('1 ')")); p.js("$$('.fo [data-o]')[3].click();await w(200);$('#nSk').click();await w(500)"); ok("and changed", "Your choice" in p.js("return $$('.dec [data-f]')[0].innerText"), p.js("return $$('.dec [data-f]')[0].innerText"))
    p.js("$('#nAg').click()"); ok("another direction is a different one", p.wait(ST + "('.idea1')", 20) and "Second look" in p.js("return $('#nB h2').textContent"), p.js("return $('#nB h2').textContent")); p.js("$('#nx1').click();await w(300)"); time.sleep(2); ok("closing stops everything", not p.js("return $('#neu').open") and p.js("return !document.querySelector('.dsg #nPa')||!$('#neu').open"))
    p.js("DizzyStart.open();await w(300)"); ok("a new start is empty", p.js("return $('#nN').value+$('#nA').value") == ""); p.js("$('#nx1').click()")
if part == "3":
    p = Page(U + "/#edit", 1440, 900); begin(p, online=False); s = answer(p, skip=True); ok("questions come from this Mac too", len(s) == 8 and any("Strum" in x for x in s), s); p.js("$('#nOk').click()"); assert p.wait(ST + "('#nGo')", 25); ok("a direction from this Mac", "From this Mac" in p.js("return $('#nB h2').textContent")); p.js("$('#nGo').click();await w(300);$('#nSk').click()"); ok("all choices decided here", result(p, 60) and p.js("return $$('.dec small').filter(s=>s.textContent==='Decided on this Mac.').length") >= 15, p.js("return $('#nB').innerText")[:900]); p.js("$('#nx1').click();await w(200)")
    begin(p, about="this will fail", online=False); s = answer(p); ok("without an answer there are general questions", len(s) == 8, s); p.js("$('#nOk').click()"); assert p.wait(ST + "('#nGo')", 25); p.js("$('#nGo').click();await w(200);$('#nSk').click()"); ok("and the design comes from the look that fits", result(p, 20) and p.js("return $$('.dec b').every(b=>b.textContent.trim())"), p.js("return $('#nB').innerText")[:900]); p.js("$('#nx1').click();await DizzyAgent.think(true)"); p.close()
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=H + "/../../prototype")); threading.Thread(target=h.serve_forever, daemon=True).start()
    p = Page(f"http://127.0.0.1:{h.server_port}/index.html#edit", 390, 780); begin(p); ok("without the engine the questions are there at once", p.wait(ST + "('.ops')", 3)); ok("fits a phone: questions", fits(p)); p.shot(O + "/3_q.png"); s = answer(p); p.js("$('#nOk').click();await w(300)"); ok("fits a phone: idea", fits(p)); assert p.wait(ST + "('.dsg')", 10); time.sleep(1.2); ok("fits a phone: choosing", fits(p)); p.shot(O + "/3_auto.png"); p.js("$('#nSk').click()"); assert result(p, 10); time.sleep(.5); ok("fits a phone: result", fits(p)); p.shot(O + "/3_done.png"); ok("the button makes a file", "Create the file" in p.js("return $('#nOk').textContent"))
if part == "2":
    r = p.js("""return DizzyStart.visible({by:{color:'agent',accent:'agent'},got:{color:{k:'color',own:'#d8c9ae'},accent:{k:'accent',own:'#ffffff'}}},{primary:'#d8c9ae',accent:'#ffffff',paper:'#efe7da'})""")
    ok("a pale main colour is made strong enough for buttons", r["ratio"] >= 3, r); ok("a white second colour is not kept on light paper", "accent" not in r["b"], r)
ok("no page errors", not [e for e in p.errors if "404" not in e], p.errors); p.close(); print("ALL PASS" if not bad else f"FAILED {bad}"); sys.exit(bool(bad))
