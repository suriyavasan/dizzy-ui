"""Small asks on pages that are drawn freely: the navigation, the list of screens, something between two parts, own components.
t_spot.py 1|2|3   (1: the engine; 2: the interface: screens, navigation, in between; 3: components and layers)"""
import json, os, re, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/.."]
O_ = H + "/out/spot"; os.makedirs(O_, exist_ok=True); bad = []; part = (sys.argv[1:] or ["1"])[0]
def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, str(x)[:900] if not v else "", flush=True)
    if not v: bad.append(n)

if part == "1":
    import fake as K, newpart as N, nav as NV, spot as SP, browser as BR, orchestrator as OR
    from drawn import named
    # ---- the name of a component
    W = {"Create a component that shows a bus ticket with a barcode": "Bus ticket", "add a new component for a rating": "Rating", "make a new component: route progress": "Route progress", "make a ticket component": "Ticket", "I want a component to show the seats that are free": "Seats", "Fretboard": "Fretboard", "a card for the next bus with a countdown": "Next bus card"}
    G = {w: N.called(w) for w in W}; ok("a component gets a short name", G == W, G)
    # ---- codes by name
    h = named('<div class="p-4"><div data-code="bar" class="h-10 w-40 bg-black"></div><div data-code="qr"></div></div>'); ok("barcode and QR code are drawn by the app", h.count("<svg") == 2 and "Barcode" in h and "QR code" in h and "bg-black" not in h, h[:300])
    st = K.Studio(); ev = []; st.emit = lambda t, **k: ev.append({"type": t, **k}); A = {"colors": {"ground": "#ffffff", "surface": "#f4f4f4", "text": "#111111", "muted": "#666666", "main": "#0b6b5c", "onmain": "#ffffff", "accent": "#0b6b5c"}, "fonts": {"head": "Inter", "text": "Inter"}, "idea": "x", "shape": "x", "type": "x", "bar": "plain"}
    B = {"kit": True, "draw": "free", "primary": "#0b6b5c", "corner": 8, "font": "Inter", "size": 1, "dark": False, "over": {}, "art": A}
    # ---- a drawing becomes a part of the library
    raw = '<div class="flex flex-col gap-3 bg-[#f4f4f4] p-4 rounded-xl"><div class="flex justify-between"><b class="text-[18px]">Chennai</b><span class="text-[#0b6b5c]">Seat 12</span></div><div data-code="bar"></div><button class="h-12 rounded-full bg-[#0b6b5c] text-white">Show</button></div>'
    said = []; st.llm.text = lambda s, q, *a, **k: said.append(q) or raw; st.llm.json = lambda *a, **k: {"lines": ["Head: Chennai, Seat 12", "Barcode", "Button Show"]}
    st.do_newpart("Bus", "Buses in a city", "Create a component that shows a bus ticket with a barcode", B); o = next((e["part"] for e in ev if e["type"] == "own"), None)
    ok("it is drawn as asked, not a ready shape", o and o["title"] == "Bus ticket" and not o.get("shape") and "Barcode" in o["html"] and "- Barcode" in said[0], o); ok("nothing on a page changes", not [e for e in ev if e["type"] in ("screen", "live")], ev)
    s0 = re.search(r'style="([^"]*)"', o["html"])[1]; ok("the looks stand on the elements", "flex-direction:column" in s0 and "gap:12px" in s0 and "class=" not in o["html"], s0); ok("in the colours of the app", "var(--primary)" in o["html"] and "var(--text)" in s0, o["html"][:500])
    n = []; st.llm.text = lambda s, q, *a, **k: n.append(q) or ('<div class="flex"><span>One two three four five six</span><span class="w-[60px] shrink-0">Words that stand in a narrow column</span></div>' if len(n) < 2 else raw); ev.clear(); st.do_newpart("Bus", "Buses", "make a fare component", B); ok("a squeezed drawing is made once more", len(n) == 2 and "narrow column" in n[1], n[1:])
    # ---- the navigation
    M = {"mclass": "", "mstyle": "", "status": "dark", "map": {}, "base": ""}; page = lambda i, w: st.c.compile(OR.wrap(f'<div class="dz-b"><div class="px-5 pt-[60px]"><p>{w}</p></div></div>', M, B), B, i, prev=M)["html"]
    P = [{"id": i, "me": i, "html": page(i, w), "meta": M} for i, w in (("a", "Home page"), ("b", "Alerts page"), ("c", "Share page"))]; T = [{"id": "a", "name": "Home"}, {"id": "b", "name": "Alerts"}, {"id": "c", "name": "Share"}]
    r = {p["id"]: p["html"] for p in NV.make(st, B, T, "plain", P)["pages"]}; ok("every page gets the same bar", all(len(re.findall(r'data-to="', h)) == 3 for h in r.values()) and all(f'data-to="{i}"' in h for h in r.values() for i in "abc"), {k: len(re.findall(r'data-to="', h)) for k, h in r.items()})
    P2 = [{**p, "html": r[p["id"]]} for p in P]; r2 = NV.make(st, B, T[:2], "plain", P2)["pages"]; d = {p["id"]: p for p in r2}; r3 = {p["id"]: p["html"] for p in NV.make(st, B, T, "plain", [{**p, "html": d[p["id"]]["html"]} for p in P])["pages"]}; ok("a page that comes back into the navigation loses its back arrow", 'data-nb' in d["c"]["html"] and 'data-nb' not in r3["c"] and 'data-go="back"' not in r3["c"], r3["c"][-900:])
    ok("a tab that is taken out goes on all pages", all('data-to="c"' not in p["html"] for p in r2) and 'data-to="a"' in d["b"]["html"]); ok("its page stays and gets a way back", "Share page" in d["c"]["html"] and 'data-go="back"' in d["c"]["html"] and d["c"]["back"], d["c"]["html"][-600:])
    ok("a page that is a tab keeps its words", "Home page" in d["a"]["html"] and "Alerts page" in d["b"]["html"])
    # ---- a marked place is the place
    o1 = SP.outline(st, P2[0]["html"], B); SP.lines(o1); S = SP.tidy({"say": "", "steps": [{"do": "remove", "n": 1}]}, o1, "a small note", chosen=True, place="after")
    ok("something between two parts never takes one away", not any(x["do"] == "remove" for x in (S or {}).get("steps", [])), S)
    # ---- a page that begins with a picture: what is pinned at its top stands below the clock
    top = lambda b: st.c.compile(OR.wrap(f'<div class="dz-b">{b}</div>', M, B), B, "c", prev=M)
    x = top('<div class="relative h-[240px] bg-[#dddddd]"><div class="absolute top-2 left-3 right-3 flex justify-between"><span>Koyambedu</span><span>T. Nagar</span></div></div><div class="p-5">Bus 29C arrives</div>'); ok("tags on a map stand below the clock", re.search(r'<div[^>]*class="absolute[^>]*margin-top: ?\d+px', x["html"]) and any(k == "stood behind the clock" for k, _ in x["polish"]), x["polish"])
    x = top('<div class="pt-[60px] px-5">Bus 29C arrives</div>'); ok("a page that keeps clear is left alone", not any(k == "stood behind the clock" for k, _ in x["polish"]), x["polish"])
    # ---- steps that keep rows whole
    row = lambda n, w: f'<div class="flex justify-between py-3 border-b border-[#111111]"><b>{n}</b><span>{w}</span></div>'; body = f'<div class="dz-b"><div class="h-11 px-4 flex items-center justify-between mt-[50px]"><div class="w-11 h-11"><i data-lucide="arrow-left" class="w-6 h-6"></i></div><div class="text-[17px]">Alerts</div><div class="w-11"></div></div><div class="px-5">{row("41D", "To Broadway")}{row("49C", "To Guindy")}</div></div>'
    h = st.c.compile(OR.wrap(named(body), M, B), B, "z", prev=M)["html"]; o2 = SP.outline(st, h, B); SP.lines(o2); L = o2["show"]; at = lambda w: next(k + 1 for k, x in enumerate(L) if (x.get("t") or "") == w)
    S = SP.tidy({"steps": [{"do": "move", "n": at("41D"), "at": "after", "to": at("49C")}, {"do": "move", "n": at("To Broadway"), "at": "after", "to": at("To Guindy")}]}, o2, "swap the two buses 41D and 49C")["steps"]; ok("two rows change places as rows", len(S) == 1 and S[0]["line"]["t"].startswith("41D To"), S)
    S = SP.tidy({"steps": [{"do": "add", "kind": "icon", "icon": "bell", "at": "right", "n": at("Alerts")}]}, o2, "put the bell icon on the top right")["steps"][0]; g = SP.add(st, h, M, S, B, "z", "App", "Alerts", [], o2, SP.look_of(st, B, o2)); ok("an icon at the top right takes the empty place in the head", g and re.search(r'class="[^"]*w-11[^"]*"[^>]*><svg[^>]*data-i="%d"' % g[1], g[0]), g and g[0][-1500:])
    t1 = st.c.compile(OR.wrap(named('<div class="dz-b"><h1 class="px-4 pt-16 text-[40px] leading-none">Family</h1><div class="px-4">Shared account</div></div>'), M, B), B, "z", prev=M)["html"]; o3 = SP.outline(st, t1, B); SP.lines(o3); k3 = next(k + 1 for k, x in enumerate(o3["show"]) if x.get("t") == "Family")
    def bell(ask): S = SP.tidy({"steps": [{"do": "add", "kind": "icon", "icon": "bell", "at": "right", "n": k3}]}, o3, ask)["steps"][0]; g = SP.add(st, t1, M, S, B, "z", "App", "Family", [], o3, SP.look_of(st, B, o3)); return st.c.b.eval(f"(()=>{{const r=document.querySelector('.m [data-i=\"{g[1]}\"]').getBoundingClientRect();return [r.left,r.right,r.width]}})()", st.c.page(g[0], B))
    v = bell("Put a bell icon at the top right"); ok("beside a wide title the top right is the edge of the page", 366 <= v[1] <= 378 and v[2] <= 26, v); v = bell("Put a bell right of the word Family"); ok("right of a word stays beside the word", v[1] < 260, v)
    ok("names that were given have to be shown", SP.must("add a card with my saved stops: T. Nagar, Guindy and Adyar") == ["T. Nagar", "Guindy", "Adyar"])
    st.c.b.close()
else:
    from hand import Hand, CMD, ALT
    p = Hand("spot"+part); ok = p.ok; K = "const S=JSON.parse(localStorage.getItem('dizzy-studio-1'));"; READY = "!document.querySelector('[data-q=stop]')&&JSON.parse(localStorage.getItem('dizzy-studio-1')).screens.filter(s=>/class=\"m(?! kit)/.test(s.html)&&!s.todo).length>=3"
    p.js("window.sent=[];const f=window.fetch;window.fetch=(u,o)=>{if(/api.job/.test(u))sent.push(JSON.parse(o.body));return f(u,o)};await DizzyAgent.start({name:'Strum',about:'People walk dogs',brand:{kit:true,draw:'free',pics:'auto',corner:8,font:'Inter',size:1,dark:false,over:{},primary:'#0b6b5c'},help:true})")
    ok("the plan is there", p.wait("document.querySelector('#plan [data-go=draw]')", 60)); p.js("[...document.querySelectorAll('button')].find(b=>/^Build everything/.test(b.textContent.trim())).click();await w(800)"); ok("the pages are drawn", p.wait(READY, 120)); p.wait("!DizzyAgent.running", 20)
    p.js("[...document.querySelectorAll('button,[role=tab]')].find(b=>/^screens$/i.test(b.textContent.trim())).click();await w(400);$$('#left .sc')[0].click();await w(500)")
    names = lambda: p.js(K + "return S.screens.filter(s=>!s.of).map(s=>s.name)"); menu = lambda i: p.js(f"const b=$$('#left .sc')[{i}],r=b.getBoundingClientRect();b.dispatchEvent(new MouseEvent('contextmenu',{{bubbles:true,cancelable:true,clientX:r.left+40,clientY:r.top+20}}));await w(200);return $$('.mnu button').map(b=>b.textContent.trim())")
    pick = lambda t: p.js(f"[...$$('.mnu button')].find(b=>b.textContent.trim().startsWith({json.dumps(t)})).click();await w(500)")
    if part == "2":
        # ---- the list of screens
        N0 = names(); L = menu(0); ok("a right click on a screen has it all", all(any(x.startswith(w) for x in L) for w in ("Add a screen after", "Add an empty screen", "Duplicate", "Rename", "Move down", "Delete")), L); p.shot(p.O + "/menu.png")
        pick("Add an empty screen"); N1 = names(); ok("a screen comes right after it", len(N1) == len(N0) + 1 and N1[0] == N0[0] and N1[2] == N0[1], N1); p.undo(); ok("and can be taken back", names() == N0, names())
        menu(0); pick("Move down"); ok("a screen moves down", names()[:2] == [N0[1], N0[0]], names()); p.undo(); ok("undo brings the order back", names() == N0)
        xy = p.js("return $$('#left .sc').map(b=>{const r=b.getBoundingClientRect();return [r.left+80,r.top+r.height/2,r.height]})"); p.pull(xy[0][:2], (xy[1][0], xy[1][1] + xy[1][2] * .4), page=True); ok("a screen can be dragged to another place", names()[:2] == [N0[1], N0[0]], names()); p.undo()
        menu(1); pick("Delete"); ok("a screen can be deleted", names() == [N0[0]] + N0[2:], names()); v = p.js(K + "return S.screens.filter(s=>!s.of).map(s=>(s.html.match(/data-to=\"/g)||[]).length)"); p.undo(); ok("undo brings it back", names() == N0, names())
        # ---- the navigation
        BAR = K + "return S.screens.filter(s=>!s.of).map(s=>(s.html.match(/data-to=\"/g)||[]).length)"; TABS = p.js("return DizzyNav.tabs()"); b0 = p.js(BAR); ok("there is a navigation", len(TABS) >= 2 and max(b0) == len(TABS), (TABS, b0))
        R = p.js("const T=DizzyNav.tabs(),n=JSON.parse(localStorage.getItem('dizzy-studio-1')).screens.find(s=>s.id===T.at(-1)).name;return ['remove '+n+' from the navigation','How do I remove the '+n+' tab from the primary navigation?','make the navigation the same on all pages','remove the navigation','add a share button in the home','put a search bar above the navigation','delete the first card'].map(t=>DizzyNav.read(t,null)?.act||null)"); ok("sentences about the navigation are understood, others are not", R == ["remove", "remove", "same", "gone", None, None, None], R)
        p.js(K + "const T=DizzyNav.tabs(),s=S.screens.find(s=>!s.of&&!T.includes(s.id)&&/class=\"m(?! kit)/.test(s.html));if(s)await DizzyNav.add(s.id);await w(600)"); TABS = p.js("return DizzyNav.tabs()"); b0 = p.js(BAR); ok("a page can be put into the navigation", len(TABS) >= 3 and max(b0) == len(TABS), (TABS, b0))
        p.js(f"await DizzyNav.take({json.dumps(TABS[-1])});await w(600)"); b1 = p.js(BAR); ok("one tab less, on every page", p.js("return DizzyNav.tabs().length") == len(TABS) - 1 and max(b1) in (0, len(TABS) - 1) and len(set(x for x in b1 if x)) <= 1, (b0, b1)); ok("the page itself is still there", names() == N0); p.shot(p.O + "/nav.png")
        p.undo(); ok("one undo for all pages", p.js(BAR) == b0, (b0, p.js(BAR)))
        # ---- something in between
        p.js("$$('#left .sc')[0].click();await w(500)"); g = p.js("const L=DizzyBetween.blocks?DizzyBetween.blocks():[];return L.length"); ok("the page has parts to put something between", g is None or g >= 1, g)
        p.js("window.sent.length=0;const e=[...R().querySelectorAll('.dz-b [data-i]')].find(e=>e.getBoundingClientRect().height>40&&e.getBoundingClientRect().height<300&&e.textContent.trim().length>5);const r=e.getBoundingClientRect();window.__p=[r.left+r.width/2,r.top+r.height/2]"); x, y = p.js("return window.__p"); p.ev("mouseMoved", x, y, held=False); p.ev("mousePressed", x, y); p.ev("mouseReleased", x, y); time.sleep(.4)
        p.js("DizzyBetween.near((()=>{let q;for(const e of R().querySelectorAll('.dz-b [data-i]'))if(!q&&e.getBoundingClientRect().height>40&&e.getBoundingClientRect().height<300&&e.textContent.trim().length>5)q=e;return q})(),1);await w(500)"); t = p.js("return $('#dock').innerText"); ok("the place is marked and named", re.search(r"Goes (between|below|above|under|at|after)", t or ""), t); p.shot(p.O + "/between.png"); p.key("Escape"); p.key("Escape")
    else:
        # ---- a new component
        h0 = p.js(K + "return S.screens.map(s=>s.html).join('')"); p.js("window.sent.length=0;$('#ask').value='Create a component that shows a bus ticket with a barcode';$('#ask').dispatchEvent(new Event('input',{bubbles:true}));$('#dock').requestSubmit();await w(400)"); v = p.js("return sent.map(x=>[x.kind,!!x.data.page?.html])"); ok("a component is made as a component, not as a change of the page", v == [["newpart", True]], v)
        ok("it is made", p.wait("DizzyAgent.list.at(-1).st==='done'", 60), p.js("const x=DizzyAgent.list.at(-1);return [x.st,x.err]")); time.sleep(1.6); v = p.js(K + "return [S.brand.own?.length,$('#left .as')?.innerText,$('#left').innerText.slice(0,200)]"); ok("it stands first in the library, marked as new", v[0] and "New" in (v[1] or ""), v); ok("no page changed", p.js(K + "return S.screens.map(s=>s.html).join('')") == h0); p.shot(p.O + "/part.png")
        n = p.js(K + "return (S.screens.find(s=>s.id===S.cur).html.match(/class=\"[^\"]*\\blib\\b/g)||[]).length"); p.js("[...document.querySelectorAll('#right button')].filter(b=>/Put it on this page/.test(b.textContent)).at(-1)?.click();await w(600)"); m = p.js(K + "return (S.screens.find(s=>s.id===S.cur).html.match(/class=\"[^\"]*\\blib\\b/g)||[]).length"); ok("one press puts it on the page", m == n + 1, (n, m)); p.shot(p.O + "/placed.png")
        # ---- the layers of a drawn page
        p.js("[...document.querySelectorAll('#left button')].find(b=>b.getAttribute('aria-label')?.match(/^Close/))?.click();await w(300);if(!$('#left [data-lt=layers]'))$('[data-g=comp]')?.click();await w(300);$('#left [data-lt=layers]')?.click();await w(500)"); v = p.js("return [!!$('#left .pl1'),$$('#left .pl1 .ly').map(x=>x.innerText.trim())]"); own = p.js(K + "return S.brand.own.at(-1).title"); ok("a drawn page has its layers, with the new part by its name", v[0] and own in v[1], (own, v))
        p.js("$$('#left .pl1 .ly .g')[0].click();await w(400)"); x, y = p.js("const e=R().querySelector('.dz-b .lib');e.scrollIntoView({block:'center'});await w(300);const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]"); p.ev("mouseMoved", x, y, held=False); p.ev("mousePressed", x, y); p.ev("mouseReleased", x, y); time.sleep(.6); v = p.js("return [$$('#left .pl1 .ly.on').map(x=>x.innerText.trim()),$('#dock').innerText.slice(0,80)]"); ok("a click takes the part as one and marks its layer", v[0] == [own] and own in v[1], v)
        p.undo(); ok("and it can be taken back", p.js(K + "return S.screens.map(s=>s.html).join('')") == h0)
    p.end()
print("PASS" if not bad else "FAILED " + "; ".join(bad), flush=True); os._exit(1 if bad else 0)
