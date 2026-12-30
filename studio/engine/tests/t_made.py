"""Parts that only this app has: invented while the design system is decided, chosen by the person, given to pages of the plan, and pages built around them.
t_made.py 1|2|3   (1: the rules and every drawing; 2: onboarding, plan and a page; 3: nobody answers)"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/.."]
from ui import Page
import made as MD, parts as PT, compose as C, browser as B
O = H + "/out/made"; os.makedirs(O, exist_ok=True); bad = []; part = sys.argv[1]; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"; Q = "document.querySelector"
def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)

if part == "1":
    # ---- the answer of the model
    v = {"parts": [{"name": "The Starter Jar", "shape": "Jar", "shows": "How far the starter is.", "title": "Starter that is far too long for the place it gets", "value": "70 percent of all", "level": "70%", "items": [{"title": "Fed", "level": 30}]}, {"name": "Second jar", "shape": "vessel", "form": "pot", "title": "x"},
        {"name": "Way", "shape": "path", "form": "ridge", "title": "Way", "items": [{"title": "A", "on": True}, {"title": "B", "on": True}, {"title": "C"}]}, {"name": "Beat", "shape": "pattern", "form": "dots", "title": "Beat", "items": [{"title": "Hat", "text": "x-x-x-x-"}, {"title": "Kick", "text": "x---x---"}]}, {"name": "Half", "shape": "scales", "items": [{"title": "one"}]}, {"name": "<b>", "shape": "ring"}, "nonsense"]}
    L = MD.tidy(v, "Crumb"); ok("a form stands for its shape, a shape is used once, half answers are left out", [(o["shape"], o["form"]) for o in L] == [("vessel", "jar"), ("path", "ridge"), ("pattern", "dots")], L)
    ok("words are cut to their place, never inside a word", L[0]["title"] == "Starter Jar" and L[0]["demo"]["title"] == "Starter that is far too long"[:28].rsplit(" ", 0)[0] and L[0]["demo"]["level"] == 70 and len(L[0]["demo"]["value"]) <= 13, L[0]); ok("only one stop is now", [i.get("on") for i in L[1]["demo"]["items"]] == [None, True, None], L[1]); ok("one look for the whole app", len({(o["ground"], o["ink"]) for o in L}) == 1 and MD.look("Crumb") == MD.look("crumb "))
    ok("nothing usable is no part", MD.tidy({}) == [] and MD.tidy(None) == [] and MD.tidy({"parts": "x"}) == [])
    s = {"special": "Starter Jar: how far it is"}; ok("the plan names the part", MD.of(s, L)["c"] == "own-starter-jar" and MD.of({"special": "Jar of nails: x"}, L) is None and MD.of({}, L) is None)
    C.OWN = [o["c"] for o in L]; P = [{"c": "nav-bar", "title": "Home"}, {"c": "hero", "title": "Welcome"}, {"c": "stats", "items": [{"value": 1, "title": "x"}]}, {"c": "list", "title": "Next", "items": [{"title": "Knead"}]}, {"c": "card", "title": "Tip"}, {"c": "text", "text": "Hello"}, {"c": "list", "items": [{"title": "More"}]}, {"c": "button", "title": "Feed"}, {"c": "tab-bar", "items": []}]
    R = MD.lead(json.loads(json.dumps(P)), L[0]); ok("a page is built around its part: right after the header, at most three calm parts, the bottom stays", [C.name(d) for d in R] == ["nav-bar", "own-starter-jar", "list", "card", "text", "button", "tab-bar"] and R[1]["level"] == 70, R)
    R = MD.lead([P[0], P[3], {"c": "own-way", "title": "To the lake", "items": [{"title": "Gate"}, {"title": "Bridge"}, {"title": "Lake"}]}, {"c": "list", "items": [{"title": "Gate"}, {"title": "Bridge"}, {"title": "Lake"}]}], L[1]); ok("its own words are kept, what is missing comes from the example, nothing twice", [C.name(d) for d in R] == ["nav-bar", "own-way", "list"] and R[1]["title"] == "To the lake" and R[1]["items"][1].get("on") is True and R[2]["title"] == "Next", R)
    R = MD.lead([P[0], {"c": "own-way", "items": [{"title": "Gate"}]}], L[1]); ok("too little content falls back to the example", len(R[1]["items"]) == 3, R)
    ok("a page with only a button under its part is unfinished", MD.bare([P[0], {"c": "own-way"}, {"c": "button"}, {"c": "tab-bar"}]) and not MD.bare([P[0], {"c": "own-way"}, P[3], {"c": "button"}]))
    ok("a floating button gives way to the button at the bottom", [C.name(d) for d in MD.lead([P[0], P[3], {"c": "fab"}, {"c": "button"}], L[0])] == ["nav-bar", "own-starter-jar", "list", "button"]); ok("signs of a rhythm stay out of other shapes", "text" not in MD.tidy({"parts": [{"name": "Jar", "shape": "vessel", "title": "Jar", "level": 40, "text": "x--x--x-"}]})[0]["demo"])
    N = [P[0], {"c": "balance", "title": "Alex", "value": "$16.85"}, {"c": "balance", "title": "Jo", "value": "$4"}, {"c": "own-beat", "title": "x"}, {"c": "button"}]; R = MD.lead(N, L[0]); ok("big numbers under a part become quiet rows, and there is one part a page", [C.name(d) for d in R] == ["nav-bar", "own-starter-jar", "list", "button"] and [i["title"] for i in R[2]["items"]] == ["Alex", "Jo"], R)
    ok("one part on other pages too", [d["c"] for d in MD.single([{"c": "own-way"}, {"c": "list"}, {"c": "own-beat"}])] == ["own-way", "list"])
    R = MD.lead([P[0], {"c": "own-way", "v": "plain", "title": "Split", "items": [{"title": "All"}]}, {"c": "list", "items": [{"title": "You", "value": "$16"}, {"title": "Alex", "value": "$17"}, {"title": "Jo", "value": "$18"}]}, {"c": "button"}], L[1]); ok("a part without enough content takes the rows of its page, not the example, and stands on the chosen ground", [i["title"] for i in R[1]["items"]] == ["You", "Alex", "Jo"] and "v" not in R[1], R)
    R = C.tidy([{"c": "nav-bar", "title": "Mates"}, {"c": "card", "items": [{"title": "Alex", "value": "$16"}, {"title": "Jo", "value": "$17"}]}, {"c": "button", "title": "Settle"}], {"name": "Mates", "purpose": "Everyone"}, [], False, "", lambda *a: "home"); ok("rows in a card without words become a list", [C.name(d) for d in R][:2] == ["nav-bar", "list"], R)
    class M:
        def __init__(self, d): self.d = d
        def json(self, *a, **k): return self.d
    def plan(): return {"tabs": ["Today"], "flows": [{"screens": [{"name": "Today", "purpose": "Everything for the loaf now"}, {"name": "Settings", "purpose": "Change the units"}, {"name": "Steps", "purpose": "The way through the two days, stop after stop"}]}]}
    p = plan(); n = MD.place(M({"places": [{"part": 2, "page": 2}, {"part": 2, "page": 3}, {"part": 9, "page": 1}]}), "Crumb", p, L[:2]); S = p["flows"][0]["screens"]; ok("every chosen part gets a page, settings get none", n == 2 and S[0]["special"].startswith("Starter Jar:") and "special" not in S[1] and S[2]["special"].startswith("Way:"), S)
    p = plan(); MD.place(M(None), "Crumb", p, L[:2]); S = p["flows"][0]["screens"]; ok("also without an answer", S[0].get("special") and S[2].get("special") and "special" not in S[1], S)
    ok("the writer is told what to fill in", PT.line(L[0]).startswith("own-starter-jar(title,value,level,items[title,level])"), PT.line(L[0]))

    # ---- every shape in every form: words never lie on top of each other, on every ground
    c = B.Compiler(); src = open(H + "/data/shapes.json").read(); D = json.loads(src); brand = {"primary": "#2f6b4f", "accent": "#e08a3c", "corner": 14, "font": "Inter", "kit": True}; F = c.kit("KIT.SHAPES", brand); ok("page and engine know the same shapes", {k: " ".join(v) for k, v in F.items()} == {k: v[0] for k, v in MD.SHAPES.items()}, [k for k in F if " ".join(F[k]) != MD.SHAPES.get(k, [""])[0]])
    wrong = []; G = ["plain", "stage", "poster", "panel"]; k = 0
    for s in F:
        for f in F[s]:
            k += 1; w = c.try_part({"c": f"own-{s}-{f}", "title": f, "use": "x", "shape": s, "form": f, "ground": G[k % 4], "ink": MD.look(f)["ink"], "demo": D[s]}, {**brand, "dark": k % 3 == 0})
            if w: wrong.append(f"{s}/{f}: {w}")
    ok(f"all {k} drawings are clean", not wrong, wrong); c.close() if hasattr(c, "close") else None
    print("ALL PASS" if not bad else f"FAILED {bad}"); sys.exit(bool(bad))

# ---- the onboarding step
p = Page(U + "/#edit", 1440, 900)
def begin(name, about): p.js(f"DizzyStart.open();await w(300);const T=(q,v)=>{{const e=$(q);e.value=v;e.dispatchEvent(new Event('input',{{bubbles:true}}))}};T('#nN',{json.dumps(name)});T('#nA',{json.dumps(about)});$('#nOk').click();await w(300)")
def questions():
    for _ in range(9):
        assert p.wait(Q + "('.ops,#nU1')", 25)
        if p.js("return !!$('#nU1')"): break
        p.js("await w(80);$('#nOk').click();await w(200)")
    p.js("$('#nOk').click()"); assert p.wait(Q + "('#nGo')", 25)
J = "JSON.parse(localStorage.getItem('dizzy-studio-1'))"; WROTE = ["own-next-walk", "own-walkers-nearby", "own-book-again"]
if part == "2":
    ok("the first page asks for nothing but the app", p.js("DizzyStart.open();await w(300);return $$('#nB input[type=checkbox]').length") == 0); ok("how full the pages are is one slider", p.js("const r=$('#nMr');return r.type+r.min+r.max+r.value+$('#nMt').textContent").startswith("range153"), p.js("return $('#nMt')?.textContent"))
    a = p.js("return $('.mup').innerHTML"); p.js("const r=$('#nMr');r.value=5;r.dispatchEvent(new Event('input',{bubbles:true}));await w(200)"); ok("the picture and the words follow it", p.js("return $('.mup').innerHTML") != a and "Crowded" in p.js("return $('#nMu').innerText") and p.js("return $('#nMr').getAttribute('aria-valuetext')") == p.js("return $('#nMt b').textContent")); p.shot(O + "/1_slider.png"); p.js("$('#nx1').click();await w(200)")
    begin("Strum", "Book a dog walk nearby and follow it on a map"); questions(); p.js("$('#nGo').click();await w(300);$('#nSk').click()"); ok("no page that asks which components: the result comes next", p.wait(Q + "('.dec')", 60) and not p.js("return !!$('.md1')||!!$('[data-m][aria-pressed]')")); p.shot(O + "/1_wait.png")
    ok("its components are written meanwhile and shown", p.wait(Q + "All('#nMg [data-m]').length>=4&&document.querySelector('#nMw').hidden", 60), p.js("return $('.rs1').innerText")[:600]); L = p.js("return $$('#nMg [data-m]').map(x=>x.dataset.m)"); ok("the three that carry the app, and drawings from its subject", L[:3] == WROTE and "own-lead-line" in L, L); time.sleep(.6)
    ok("each is really drawn", p.js("return $$('#nMg .fv').every(e=>e.shadowRoot?.querySelector('[data-c^=own-]')&&e.offsetHeight>50)"), p.js("return $$('#nMg .fv').map(e=>e.offsetHeight)")); p.shot(O + "/1_result.png")
    c = p.js("const e=$('[data-m=own-next-walk] .fv').shadowRoot.querySelector('[data-c]');return [e.innerText.includes('17:30'),getComputedStyle(e).fontFamily]"); ok("with the words of the app", c[0], c)
    p.js("$('#nOk').click();await w(900)"); b = json.loads(p.js(f"return JSON.stringify({J}.brand)")); ok("they are in the new file, together with the slider", [o["c"] for o in b.get("own", [])][:3] == WROTE and b.get("much", 3) == 3, [[o["c"] for o in b.get("own", [])], b.get("much")])
    assert p.wait(p.PLAN, 60); L = json.loads(p.js(f"return JSON.stringify({J}.screens.map(s=>[s.name,s.special||'']))")); ok("the drawings get pages in the plan, the first page has its own main component already", sum(bool(x[1]) for x in L) >= 1 and not L[0][1], L); p.shot(O + "/2_plan.png")
    p.js("[...document.querySelectorAll('#plan button')].find(x=>/^(Build|Draw|Create)/.test(x.textContent.trim()))?.click()"); ok("pages wear them", p.wait(f"{J}.screens.some(s=>/data-c=\"own-(next-walk|walkers-nearby|book-again)\"/.test(s.html||''))", 60), p.js(f"return {J}.screens.map(s=>(s.html||'').match(/data-c=\"[^\"]+/g)?.join())")); time.sleep(.5); p.shot(O + "/2_page.png")
if part == "3":
    begin("Failo", "this will fail"); questions(); p.js("$('#nGo').click();await w(200);$('#nSk').click()"); ok("nobody answers: the result is there all the same", p.wait(Q + "('.dec')", 60)); ok("and says nothing about components that do not exist", p.wait(Q + "('.mdx').hidden", 40), p.js("return $('.mdx')?.innerText")); p.js("$('#nx1').click()")
ok("no page errors", not [e for e in p.errors if "404" not in e], p.errors); p.close(); print("ALL PASS" if not bad else f"FAILED {bad}"); sys.exit(bool(bad))
