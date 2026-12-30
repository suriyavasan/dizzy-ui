"""The agent looks at its own page and improves it (review.py).
t_review.py 1|2   (1: the rules and the loop with a model that answers as told; 2: the interface: setting, session, first draft, improving a page that is there)"""
import json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/.."]
O_ = H + "/out/review"; os.makedirs(O_, exist_ok=True); bad = []; part = (sys.argv[1:] or ["1"])[0]; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"
def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, str(x)[:900] if not v else "", flush=True)
    if not v: bad.append(n)

if part == "1":
    import fake as F, llm as M, review as RV
    bar = lambda a, b=None: {"c": "button-bar", "button": {"title": a, "to": "Next"}, **({"button2": {"title": b}} if b else {})}; T = RV.TITLE
    # ---- rules
    L, d = RV.settle([{"c": "nav-bar", "title": "Pay"}, {"c": "button", "title": "Pay ₹99"}, bar("Skip")], {"main_action": "Pay ₹99"}); ok("a way out is never the main button", T(L[-1]["button"]) == "Pay ₹99" and T(L[-1]["button2"]) == "Skip" and len(L) == 2 and d, L)
    L, d = RV.settle([{"c": "list", "title": "Rooms", "items": [{"title": "A"}]}, bar("Not now")], {"main_action": "Record room"}); ok("the plan knows the main button when the page does not", T(L[-1]["button"]) == "Record room", L)
    L, d = RV.settle([{"c": "button", "title": "Share"}, bar("Book")], {"main_action": "Book"}); ok("two loud buttons become one", L[0]["v"] == "outline" and T(L[-1]["button"]) == "Book", L)
    L, d = RV.settle([{"c": "button", "title": "Record room"}, bar("Finish all")], {"main_action": "Record room"}); ok("the button the page is for moves to the bottom", T(L[-1]["button"]) == "Record room" and T(L[-1]["button2"]) == "Finish all" and len(L) == 1, L)
    two = {"c": "stats", "title": "Week", "items": [{"title": "Km", "value": "4"}]}; L, d = RV.settle([two, dict(two), bar("Go")], {}); ok("the same thing twice stands once", len(L) == 2 and "twice" in d[0], (L, d))
    pro = {"c": "profile", "title": "Elena", "items": [{"title": "Km", "value": "4"}, {"title": "Days", "value": "9"}]}; L, d = RV.settle([pro, {"c": "stats", "items": pro["items"]}, bar("Go")], {}); ok("the same numbers stand once", [x["c"] for x in L] == ["profile", "button-bar"] and len(d) == 1, (L, d))
    ok1 = [{"c": "nav-bar", "title": "X"}, two, bar("Go", "Later")]; L, d = RV.settle(ok1, {"main_action": "Go"}); ok("a good page is left alone", L == ok1 and not d, (L, d))
    ok("the fault about the button gives the other one its place", T(RV.swap([bar("Finish", "Record")], "The FINISH button is the brightest, so it looks like the main action")[0]["button"]) == "Record" and RV.swap([bar("Finish", "Skip")], "Finish is the brightest button") is None and RV.swap([bar("Finish", "Record")], "The page is empty") is None)
    ok("no fault is no fault", all(RV.eye(type("L", (), {"look": lambda s, *a, x=x: x})(), "", {"name": "A"}, "B") is None for x in ('{"fault": ""}', '{"fault": "None"}', "nonsense", '{"fault": "No clear fault here"}')))
    # ---- the loop
    B = {"primary": "#c0392b", "corner": 8, "font": "Inter", "kit": True, "much": 3}; scr = [{"id": "a", "name": "Home"}, {"id": "b", "name": "Walker"}]
    P = [{"c": "nav-bar", "title": "Walker", "back": True}, {"c": "stats", "title": "Week", "items": [{"title": "Km", "value": "4"}, {"title": "Walks", "value": "9"}]}, {"c": "list", "title": "Walks", "items": [{"title": f"Walk {i}", "text": "Pine Ridge", "value": "4 km"} for i in range(9)]}, bar("Book")]
    S = F.Studio(); S.llm.nap = lambda *a: None; out = []; S.emit = lambda t, **k: out.append((t, k)); page = S.kit_screen(P, B, "b", scr)
    def go(app, looks=3, other=None, **k):
        out.clear(); return S.looked(dict(page), P, {"name": "Walker", "purpose": "See one walker", "shows": [], "main_action": "Book"}, app, "Dog walks", scr, ["Home"], B, "b", (), looks, other=other, **k)
    r = go("Good"); ok("a good page stays, after one look", r["html"] == page["html"] and "draft" not in r and [x["n"] for x in r["story"]] == [1] and "kept it as it was" in r["looks"], r.get("story"))
    r = go("Faulty"); ok("a fault is put right, and the page is looked at again", r["html"] != page["html"] and r["draft"] == page["html"] and [x["kept"] for x in r["story"]] == [True, True] and r["story"][1].get("end") and "improved it" in r["looks"], r.get("story"))
    ok("every step is told", [k["round"] for t, k in out if t == "look"] == [1, 2] and not any("n" in k for t, k in out) and any(t == "live" for t, k in out) and any("Comparing" in k["label"] for t, k in out if t == "step"), [t for t, k in out])
    S.llm.worse = True; r = go("Faulty Stubborn"); ok("a version that does not win both times is not kept", r["html"] == page["html"] and "draft" not in r and not any(x["kept"] for x in r["story"]) and len(r["story"]) == 1, r.get("story"))
    seen = []; S.free = False; r = go("Faulty Stubborn", other=lambda n, f: seen.append(n) or None); ok("after a lost repair another arrangement is tried, then it ends", seen == [1] and len(r["story"]) == 2, (seen, r.get("story"))); S.llm.worse = False; S.free = True
    r = go("Faulty Stubborn", looks=9); ok("never more than four rounds", max(x["n"] for x in r["story"]) <= RV.MOST, r.get("story"))
    r = go("Faulty", looks=0); ok("switched off it does not look", "story" not in r and not out)
    look = S.llm.look
    import traceback; traceback.print_exc = lambda *a: None   # this one is wanted
    def boom(*a, **k): raise RuntimeError("no eyes")
    S.llm.look = boom; r = go("Faulty"); ok("when looking fails the page is still there", r["html"] == page["html"]); S.llm.look = look
    n = [0]
    def halt(*a, **k):
        n[0] += 1
        if n[0] == 4: raise M.Stopped()
        return look(*a, **k)
    S.llm.look = halt; r = go("Faulty Stubborn"); S.llm.look = look; ok("a stop keeps what is good so far", r.get("halted") and r["html"] != page["html"], r.keys()); out.clear()
    try: S.show(r, "b"); ok("and is passed on", False)
    except M.Stopped: ok("and is passed on", [t for t, k in out] == ["screen"])
else:
    from ui import Page
    p = Page(U + "/#edit", 1440, 900); p.js("window.sent=[];const f=window.fetch;window.fetch=(u,o)=>{if(/api.job/.test(u))sent.push(JSON.parse(o.body));return f(u,o)}")
    p.js("localStorage.removeItem('dizzy-looks');await DizzyAgent.start({name:'Faulty',about:'People walk dogs',brand:{...lookBrand('material',{kit:true}),pics:'auto'},help:true})")
    ok("the plan is there", p.wait("document.querySelector('#plan [data-go=draw]')", 60)); p.js("sent.length=0;$('#plan [data-go=draw]').click();await w(800)")
    ok("it looks until it is good unless told otherwise", p.js("return sent.find(x=>x.kind==='screen')?.data.looks") == 3, p.js("return sent.map(x=>[x.kind,x.data.looks])"))
    ok("the session tells what was seen", p.wait("[...document.querySelectorAll('.lo1')].some(e=>/numbers are missing/.test(e.textContent))", 90)); ok("the first draft can be compared", p.wait("document.querySelector('[data-q=draft]')", 60)); p.shot(O_ + "/session.png")
    ok("all pages finish", p.wait("!document.querySelector('[data-q=stop]')", 150)); K = "const S=JSON.parse(localStorage.getItem('dizzy-studio-1')),s=S.screens.find(s=>s.html.includes('class=\"m kit'));"
    v = p.js("$('[data-q=draft]').click();await w(700);const b=document.body.innerText;return [/before/i.test(b),/after/i.test(b)]"); ok("before and after can be switched", v and all(v), v); p.shot(O_ + "/draft.png")
    # ---- a page that is there
    p.js("[...document.querySelectorAll('button')].find(b=>/^(close|done)$/i.test(b.textContent.trim()))?.click();await w(300)")
    v = p.js(K + "sent.length=0;window.was=s.html;window.sid=s.id;DizzyAgent.improve(s.id);await w(900);const d=sent.find(x=>x.kind==='better');return d&&[d.data.looks,d.data.html===was,!!d.data.s.name]"); ok("a page that is there can be improved", v == [3, True, True], v)
    ok("it is improved", p.wait("JSON.parse(localStorage.getItem('dizzy-studio-1')).screens.find(s=>s.id===sid).html!==was", 60)); p.js("await w(600)"); p.shot(O_ + "/better.png")
    # ---- the setting
    v = p.js("$('.mtr')?.click();await w(400);const B=$$('[data-se=looks]');const a=B.map(b=>[b.textContent,b.getAttribute('aria-pressed')]);B[2].click();await w(300);return [a,localStorage.getItem('dizzy-looks'),$$('[data-se=looks]')[2].getAttribute('aria-pressed')]"); ok("how often is a setting", v[0] == [["Until it is good", "true"], ["Once", "false"], ["Not at all", "false"]] and v[1:] == ["0", "true"], v); p.shot(O_ + "/setting.png")
    ok("no errors", not p.errors, p.errors[:3])
print("PASS" if not bad else "FAILED " + "; ".join(bad), flush=True); os._exit(1 if bad else 0)
