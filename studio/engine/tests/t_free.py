"""Pages the agent designs itself (free.py), and the design system that grows out of them.
t_free.py 1|2   (1: the direction, the drawing and what is kept; 2: the interface: a new project from the start to the design system page)"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/.."]
O_ = H + "/out/free"; os.makedirs(O_, exist_ok=True); bad = []; part = (sys.argv[1:] or ["1"])[0]; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"
def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, str(x)[:900] if not v else "", flush=True)
    if not v: bad.append(n)

if part == "1":
    import fake as K, free as F, tempfile; log = tempfile.mkdtemp() + "/d.json"; F.LOG = lambda: log
    # ---- chance
    D = []
    for i in range(12): D.append(F.deal(i)); F.keep_deal(D[-1])
    ok("two apps in a row never get the same", all(a[k] != b[k] for a, b in zip(D, D[1:]) for k in F.AXES), D[:3]); ok("over time everything comes", len({d["ground"] for d in D}) >= 6 and len({d["lead"] for d in D}) >= 7, D)
    ok("what is decided is not dealt", not {"ground", "letter"} & set(F.deal(1, ("ground", "letter"))))
    # ---- what comes back is made safe
    v = F.tidy(K.IDEA); ok("a direction is read", v and v["colors"]["main"] == "#c03a22" and v["fonts"] == {"text": "Karla", "head": "Archivo Black"} and v["bar"] == "words" and len(v["page"]) == 5, v)
    v = F.tidy({**K.IDEA, "colors": {**K.IDEA["colors"], "text": "#e0dccf", "muted": "#e9e4d8", "onmain": "#c23c24"}, "fonts": {"head": "Nonsense Sans", "text": "Karla"}}); c = v["colors"]
    ok("words can always be read", F.contrast(c["text"], c["ground"]) >= 7 and F.contrast(c["muted"], c["ground"]) >= 4.5 and F.contrast(c["onmain"], c["main"]) >= 4.5, c); ok("a font that is not here is replaced", v["fonts"]["head"] == "Karla", v["fonts"])
    ok("nonsense is no direction", all(F.tidy(x) is None for x in (None, {}, {"idea": "x"}, {**K.IDEA, "page": ["a"]}, {**K.IDEA, "colors": {}})))
    A0 = F.tidy({**K.IDEA, "colors": {**K.IDEA["colors"], "ground": "#ffffff", "surface": "#b8b8b8", "text": "#111111"}}); ok("a dirty grey plane comes closer to the page", F.contrast("#ffffff", A0["colors"]["surface"]) < 1.4, A0["colors"])
    A1 = F.tidy({**K.IDEA, "colors": {**K.IDEA["colors"], "ground": "#b8845c", "surface": "#9e6b45", "text": "#111111"}})["colors"]; ok("a page is never the colour of mud", F.lum(A1["ground"]) > .55 and F.contrast(A1["ground"], A1["surface"]) < 1.6 and not F.dull("#ffb300") and not F.dull("#1f3b2d"), A1)
    M = A0["colors"]["main"]; w = f'<body><p>Hello</p><div class="fixed bottom-0 inset-x-0 px-5 pb-6"><div class="h-14 bg-[{M}] flex">Log a session</div></div></body>'; g = F.dock(w, A0, True); ok("a button in a pinned box comes above the tab bar", "fixed" not in g and "Log a session" in g, g)
    g = F.dock(f'<body><p>Hello</p><button class="mt-2 w-full h-[52px] bg-[{M}]">Save</button></body>', A0, False); ok("the button that ends a page gets a bar of its own", 'data-part="bottom-bar"' in g and g.index("bottom-bar") < g.index("Save"), g)
    g = F.seen('<div class="flex"><div class="w-[56px] h-[56px] bg-[#eeeeee]"></div><div><b>Juniper Bonsai</b><span>Hardy</span></div></div>', [], "#eeeeee"); ok("an empty square in a row becomes its picture", 'data-photo="Juniper Bonsai"' in g and "bg-" not in g, g)
    g = F.main_page('<body><header><button class="w-11"><i data-lucide="arrow-left" class="w-6"></i></button><h1>Trees</h1></header></body>'); ok("a tab page has no way back", "arrow-left" not in g and "<h1>Trees" in g and "<button" not in g, g)
    X = {"parts": {"button": '<button class="h-14 bg-[#c03a22]">Start walking</button>'}}; R = {"name": "Ride", "main_action": "Share my ride"}; ok("a kept button is shown with the words of this page", "Share my ride</button>" in F.kept(X, R) and "Start walking" not in F.kept(X, R), F.kept(X, R))
    g = F.own_words('<div class="w-full"><button class="a">Start walking</button></div>', R, X); ok("a page never carries the button of another page", "Share my ride" in g and "Start walking" not in g, g)
    W = {"issues": [], "whole": True, "words": 30, "full": 1, "hole": 20}; ok("a page that is one large map loses", F.weight({**W, "first": 3, "pic": .8}) > F.weight({**W, "first": 14, "pic": .35}) + 8)
    A2 = F.tidy({**K.IDEA, "colors": {**K.IDEA["colors"], "ground": "#424b57", "surface": "#444d5a", "text": "#f8f5ef"}})["colors"]; ok("a dark page is really dark and its cards can be seen", F.lum(A2["ground"]) < .046 and F.contrast(A2["ground"], A2["surface"]) >= 1.13, A2)
    I = F.tab_icons(["Next bus", "Bread", "Trees", "Home"], lambda n: __import__("orchestrator").Studio.tab_drawing(None, n)); ok("every tab has its own drawing", len({v[1] for v in I.values()}) == 4 and I["Next bus"][1] == "bus" and I["Home"][1] == "home" and "grid" not in [v[1] for v in I.values()], {k: v[1] for k, v in I.items()})
    g = F.no_roll('<p>Amara Okafor, Oxford Circus, Tuesday 5 January 10:30, Ravi Menon</p><p>Tuesday 5 January · 10:30</p><p>Amara Okafor · Vet · 4.9</p>'); ok("a line that only lists names and dates goes", "Oxford" not in g and g.count("<p>") == 2, g); W_ = __import__("world"); ok("a night app plays at night", W_.hour_of("Night buses home") == "23:40" and W_.hour_of("Invoices for plumbers") == "10:30")
    X["parts"]["header"] = '<div class="flex"><i data-lucide="chevron-left"></i><span class="t">New invoice</span></div>'; R2 = {"name": "Clients"}; g = F.own_words('<body><div class="s"><span>9:41</span></div><div class="flex"><span class="t">New invoice</span></div><p>Diego</p></body>', R2, X); ok("a page has its own heading", "Clients</span>" in g and "New invoice" not in g and "Clients</span>" in F.kept(X, R2), g)
    g = __import__("drawn.fill", fromlist=["x"]).fill('<div data-chart="bar" data-values="12,30,18,24" data-labels="£640,£1,200,£340" class="w-full h-[120px] text-[#2563eb]"></div>'); ok("amounts under a chart stay whole", "£1200" in g and "£1<" not in g, g[:500])
    g = F.sane('<div class="mx-3 w-full h-4"></div><i class="ring-2 ring-[96px]"></i><b class="w-full"></b>'); ok("full width leaves room for side margins", "w-[calc(100%-24px)]" in g and "ring-[96" not in g and "ring-2" in g and 'class="w-full"' in g, g)
    g = F.mend('<body><p>Hi there</p><div class="absolute bottom-0 inset-x-0 h-[90px]"></div></body>', {"name": "Clients"}, A0, [], True); ok("no empty plane under the tab bar", "bottom-0" not in g, g)
    g = F.mend('<body><p>Hi there</p><div class="absolute bottom-0 inset-x-0 px-4"><span>Plan a trip</span></div></body></html>', {"name": "Clients"}, A0, [], True); ok("a pinned block does not lie on the page above the tabs", "absolute" not in g and "Plan a trip" in g, g)
    ok("a picture's name ends with a whole word", F.NAMED("a red double-decker night bus at a lit stop near the river") == "a red double-decker night bus at a lit stop"); g = F.seen('<div class="w-full h-[260px] bg-[#eeeeee]"></div>', ["Photo of a calm sea"], "#eeeeee"); ok("a large empty plane becomes the photo it stood for", 'data-photo="calm sea"' in g, g)
    head = '<div class="flex"><button class="w-12 h-12 border-2 text-[18px]">‹ Back to Finds</button><div><p class="text-[32px]">Find 1 of 3</p><p class="text-[26px]">Common starfish</p></div></div>'; h = F.rename(head, "Tides")
    ok("a header passed on carries only the new page's name", F.head_of(head) == "Find 1 of 3" and ">Tides</p>" in h and not re.search("Find|starfish", h), h); ok("a small way back is an arrow, a wide one keeps its words", "chevron-left" in h and "Back to" in F.arrow('<div class="px-4">‹ Back to Finds</div>'), h)
    import browser as BR, home as HM; HM.inside = lambda *k, was=HM.inside: tempfile.mkdtemp() if k[0] == 'browser-profiles' else was(*k); b = BR.Browser(); w = b.eval("(()=>{const e=document.querySelector('p'),a=e.offsetWidth;e.style.fontFamily='var(--hf)';return [a,e.offsetWidth,document.fonts.check('700 26px Space Mono')]})()", '''<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&display=swap" media="print" onload="this.media='all'"><div class="m" style="--hf:&quot;Space Mono&quot;,monospace"><p style="font:700 26px Arial;display:inline-block">7 family finds this month</p></div>'''); b.close()
    ok("a new font is there before anything is measured, also the first time", w[2] and w[1] > w[0], w)
    cell = lambda n, c="h-[72px] rounded-full bg-[#1a150d] ring-4": f'<div class="p-1"><div class="{c}"></div><p class="mt-1">{n}</p></div>'
    ok("empty shapes with a name are places for pictures", F.holes(cell("Crab") + cell("Limpet") + cell("Snail")).count('data-photo="') == 3); ok("the bars of a drawn chart and a single block of colour are not", "data-photo" not in F.holes("".join(cell(d, f"w-6 h-[{60 + i}px] bg-[#1a150d]") for i, d in enumerate(("Mon", "Tue", "Wed")))) + F.holes(cell("Crab")))
    ok("a bar or empty space is no block", len(F.blocks(["Tab bar with 4 tabs", "Spacer 30px", "A row of photos"])) == 1); ok("a loop is noticed", F.looping("<p>Row of the same</p>" * 160) and not F.looping(K._drawn("Design the Home screen")))
    # ---- a whole app
    B = {"kit": True, "draw": "free", "much": 3}; scr = [{"id": "a", "name": "Home", "about": "The next walk"}, {"id": "b", "name": "Walker", "about": "One walker"}, {"id": "c", "name": "Activity", "about": "Past walks"}]; tabs = ["Home", "Activity"]
    S = K.Studio(); S.llm.nap = lambda *a: None; out = []; S.emit = lambda t, **k: out.append((t, k)); S.photos_in = lambda h, b: h
    s = lambda n, a: {"name": n, "purpose": "x", "shows": ["Next walk"], "main_action": a}
    r = F.run(S, "Strum", "People walk dogs", s("Home", "Book a walk"), ["Walk 17:30"], tabs, scr, "b", B, "a", True); A = [k for t, k in out if t == "art"]
    ok("the first page is drawn", r and "17:30" in r["html"] and "Book a walk" in r["html"] and not [i for i in r["issues"] if i["severity"] == "major"], r and r["issues"]); ok("the idea is told first, then what is kept", len(A) == 2 and A[0].get("idea") and A[0]["brand"]["primary"] == "#c03a22" and not A[0]["art"].get("parts") and A[1]["art"]["parts"], [list(a) for a in A])
    ok("names became drawings", "data-lucide" not in r["html"] and "data-chart=" not in r["html"].split("<style")[0] and r["html"].count("<svg") >= 3 and 'data-ph="brown dog"' in r["html"], r["html"][:600]); ok("the first page is drawn twice", S.llm.drew == 2, S.llm.drew)
    ok("the tab bar is the app's own", "Activity" in r["html"] and r["html"].count("dz-bar") >= 1); art = A[1]["art"]; ok("button and row are kept", {"button", "row"} <= set(art["parts"]) and art["see"].get("button", "").count("Book a walk") == 1 and art["drawn"] == ["Home: " + art["signature"]], {k: art.get(k) for k in ("parts", "drawn")})
    ok("colours follow the design system", "--primaryC" in r["html"] and "--bgC" in r["html"], r["html"][:900])
    B = {**B, **A[0]["brand"], "art": art}; out.clear(); S.llm.drew = 0; seen = []; T = S.llm.text; S.llm.text = lambda sy="", u="", *a, **k: (seen.append(u), T(sy, u, *a, **k))[1]
    r = F.run(S, "Strum", "People walk dogs", s("Walker", "Choose time"), [], tabs, scr, "", B, "b"); q = next(u for u in seen if u.startswith("iOS app"))
    ok("a later page is drawn once and gets what is there", S.llm.drew == 1 and "Parts of this app that exist already" in q and "button: <button" in q, (S.llm.drew, q[-500:])); ok("and has no new idea", not any(k.get("idea") for t, k in out if t == "art") and [k["art"]["drawn"][-1] for t, k in out if t == "art"] == ["Walker: The time"], out[-1:])
    ok("a page with a way back has no tab bar, its button has a bar of its own", "tab-bar" not in r["html"] and "Activity" not in r["html"] and 'data-part="bottom-bar"' in r["html"], r["html"][-400:]); B["art"] = [k["art"] for t, k in out if t == "art"][-1]
    # ---- looking again
    was, n0 = S.finish, [0]
    def breaks(*a, **k):
        n0[0] += 1
        if n0[0] == 2: raise RuntimeError("page script: broken")
        return was(*a, **k)
    S.finish = breaks; g = F.run(S, "Strum", "Dogs", s("Home", "Book a walk"), [], tabs, scr, "b", {k: v for k, v in B.items() if k != "art"}, "a", True, 0, "", ""); S.finish = was; ok("an attempt that breaks does not lose the page", g and "17:30" in g["html"] and n0[0] >= 2, n0)
    out.clear(); page = r["html"]; g = F.improve(S, "Strum", "Dogs", s("Walker", "Choose time"), [], tabs, scr, "", B, "b", page); ok("a good page stays when it is looked at", g.get("same") and "kept" in g["looks"], g)
    g = F.improve(S, "Faulty", "Dogs", s("Walker", "Choose time"), [], tabs, scr, "", B, "b", page); ok("a page with a fault is drawn again", g and (g.get("same") or g["html"]) and any(k.get("fault") for t, k in out if t == "look"), [t for t, k in out])
    # ---- nobody answers online: this Mac does it
    import thinker as TH; ask = TH.ask; TH.ask = lambda *a, **k: (None, None); out.clear(); B2 = {"kit": True, "draw": "free"}; r = F.run(S, "Strum", "Dogs", s("Home", "Book a walk"), [], tabs, scr, "b", B2, "a", True); TH.ask = ask
    ok("without internet this Mac finds the idea", r and any(k.get("idea") and k["art"]["by"] == "this Mac" for t, k in out if t == "art"), [t for t, k in out])
    # ---- a brand that is decided stays
    B3 = {**B, "primary": "#224488", "paper": None, "art": None, "tok": None, "txt": None, "panel": None, "dark": False}; B3 = {k: v for k, v in B3.items() if v is not None}; out.clear(); F.run(S, "Strum", "Dogs", s("Home", "Book a walk"), [], tabs, scr, "b", B3, "a", True); a = next(k for t, k in out if t == "art")
    ok("colours and fonts of the person stay", a["art"]["colors"]["main"] == "#224488" and a["art"]["fonts"]["text"] == "Karla" and not a["brand"], a["art"]["colors"])
else:
    from ui import Page
    p = Page(U + "/#edit", 1440, 900)
    p.js("window.sent=[];const f=window.fetch;window.fetch=(u,o)=>{if(/api.job/.test(u))sent.push(JSON.parse(o.body));return f(u,o)};await DizzyAgent.start({name:'Strum',about:'People walk dogs',brand:{kit:true,draw:'free',pics:'auto',corner:8,font:'Inter',size:1,dark:false,over:{},primary:'#0b6b5c'},help:true})")
    ok("the plan is there", p.wait("document.querySelector('#plan [data-go=draw]')", 60)); p.js("sent.length=0;[...document.querySelectorAll('button')].find(b=>/^Build everything/.test(b.textContent.trim())).click();await w(800)")
    ok("the idea shows while it works", p.wait("document.querySelector('.arx')", 60)); p.shot(O_ + "/idea.png"); K = "const S=JSON.parse(localStorage.getItem('dizzy-studio-1'));"
    ok("all pages finish", p.wait("!document.querySelector('[data-q=stop]')&&JSON.parse(localStorage.getItem('dizzy-studio-1')).screens.filter(s=>/class=\"m(?! kit)/.test(s.html)&&!s.todo).length>=3", 120)); v = p.js(K + "return [S.screens.filter(s=>!s.todo&&/class=\"m(?! kit)/.test(s.html)).length,Object.keys(S.brand.art?.parts||{}),S.brand.art?.drawn?.length,S.brand.primary]"); ok("the pages are free pages and the system has grown", v and v[0] >= 3 and "button" in v[1] and v[2] >= 3 and v[3] == "#0b6b5c", v)
    v = p.js("return sent.filter(x=>x.kind==='screen').map(x=>[x.data.brand.draw,!!x.data.brand.art,!!x.data.brand.art?.see])"); ok("later pages get what the first one found", v and v[0][:2] == ["free", False] and v[1][:2] == ["free", True] and not any(x[2] for x in v), v); p.shot(O_ + "/pages.png")
    p.js("[...document.querySelectorAll('button,[role=tab]')].find(b=>/^design system$/i.test(b.textContent.trim()))?.click();await w(700)"); v = p.js("return [!!document.querySelector('#ds-grown'),[...document.querySelectorAll('[data-grown-part]')].map(h=>h.shadowRoot.querySelector('.scr')?.textContent.trim().length>0)]"); ok("the design system page shows it", v and v[0] and len(v[1]) >= 2 and all(v[1]), v)
    p.js("document.querySelector('#ds-grown')?.scrollIntoView();await w(300)"); p.shot(O_ + "/system.png")
    v = p.js("document.querySelector('#grx').click();await w(300);" + K + "return [!!S.brand.art,!!document.querySelector('#ds-grown')]"); ok("a new idea can be asked for", v == [False, False], v)
    ok("no errors", not p.errors, p.errors[:3])
print("PASS" if not bad else "FAILED " + "; ".join(bad), flush=True); os._exit(1 if bad else 0)
