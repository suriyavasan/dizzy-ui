import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import html as _h
import importlib.util; sp = importlib.util.spec_from_file_location("dz_html", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dz_html.py")); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H)
f = H.closes(1); assert not f(' class="a"><b>x</b><br><img src="a>b">'); assert f(' class="a"><b>x</b><br><img src="a>b"></div>')
assert H.close_all('<div><p>hi <sp') == '<div><p>hi </p></div>'
h = H.number('<body class="x"><div><svg><path/></svg><p>a</p></div></body>'); assert h.count("data-i") == 3, h
s, e = H.find_part(h, 1); assert h[s:e].startswith('<div data-i="1"') and h[s:e].endswith("</div>")
assert "min-h-[844px]" in H.scrollable('<body class="relative h-[844px] overflow-hidden">')
print("unit ok")

# hands: what the model says about layers is kept to what is selected, to the phone and to the colour that was named
import hands as HD, compose as C
P = HD.lies([{"n": 1, "kind": "rectangle", "x": 30, "y": 110, "w": 330, "h": 140}, {"n": 2, "kind": "text", "x": 50, "y": 124, "w": 98, "h": 22}, {"n": 3, "kind": "rectangle", "x": 30, "y": 280, "w": 165, "h": 50, "on": True}, {"n": 4, "kind": "text", "x": 60, "y": 294, "w": 45, "h": 22}])
assert P[1]["over"] == 1 and P[3]["over"] == 3
R = HD.keep_to([{"do": "set", "n": [1, 2, 3, 4], "radius": 999, "fill": "primary", "w": 824}], P, "make it a full width pill")
assert {tuple(o["n"]) for o in R} == {(3,)} and R[-1]["w"] == 350 and R[-1]["x"] == 20, R
R = HD.keep_to([{"do": "draw", "kind": "star", "x": 800, "y": 40, "w": 40, "h": 40, "fill": "warning"}], P, "add a yellow star"); assert R[0]["x"] == 350 and R[0]["fill"] == HD.NICE["yellow"], R
assert HD.keep_to([{"do": "set", "n": [1], "fill": "error"}], P, "make it red") == []
assert [d["c"] for d in HD.buttons("Header: A\nButton: Order again\nBottom tabs: x", [{"c": "nav-bar"}, {"c": "tab-bar"}])] == ["nav-bar", "button", "tab-bar"]
print("ok   hands")
assert "Tofu" not in C.ask_screen("A", "b", {"name": "Orders"}, ["Recipe: Tofu"], [], [], False, like=True) and "Tofu" in C.ask_screen("A", "b", {"name": "Orders"}, ["Recipe: Tofu"], [], [], False)   # drawn words win over stored facts
D = [{"kind": "box", "x": 30, "y": 110, "w": 330, "h": 140}, {"kind": "text", "x": 50, "y": 124, "w": 98, "h": 22, "text": "Weekly plan"}, {"kind": "text", "x": 50, "y": 169, "w": 155, "h": 22, "text": "3 dinners, 2 people"}, {"kind": "box", "x": 20, "y": 280, "w": 350, "h": 50}, {"kind": "text", "x": 163, "y": 290, "w": 64, "h": 31, "text": "Order"}]
assert HD.sketch(D) == ['a card with the title "Weekly plan" and under it "3 dinners, 2 people"', 'a button that says "Order"'], HD.sketch(D)
assert HD.lost(D, [{"c": "box", "items": []}, {"c": "button", "title": "Order now"}]) == ["Weekly plan", "3 dinners, 2 people"] and HD.lost(D, [{"title": "Weekly plan", "sub": "3 dinners for 2 people", "b": "Order now"}]) == []
row = lambda y, t: [{"kind": "ellipse", "x": 20, "y": y, "w": 60, "h": 60}, {"kind": "text", "x": 95, "y": y + 18, "w": 120, "h": 22, "text": t}]
assert HD.sketch(row(100, "Maya") + row(180, "Leo") + D[3:]) == ['a list with 2 rows, one under the other, each with a small picture or icon: "Maya", "Leo"', 'a button that says "Order"'], HD.sketch(row(100, "Maya") + row(180, "Leo") + D[3:])
assert HD.sketch(D + [{"kind": "star", "x": 350, "y": 100, "w": 40, "h": 40}]) == HD.sketch(D)

import exact as X, local as LO
T = ["Pizza dinner", "$60.00", "Hi, Alex", "Split details", "Sam, Jordan and Taylor", "Sam", "Tom & Ann", "Edit"]
for ask, want in {"Change Pizza dinner to Sushi night": [("Pizza dinner", "Sushi night")], "change the title pizza dinner to \"late lunch\"": [("Pizza dinner", "late lunch")], "Change “$60.00” to “$72.50”. Change “Sam” to “Priya”": [("$60.00", "$72.50"), ("Sam", "Priya")],
                  "Rename the button Split details to See the split": [("Split details", "See the split")], "Replace Sam with Priya.": [("Sam", "Priya")], "change $60.00 to $72": [("$60.00", "$72")], "Replace Tom & Ann with Ann & Bo": [("Tom & Ann", "Ann & Bo")],
                  "Change Pizza dinner to a smaller size": None, "Change Edit to Red": None, "Make the title bigger": None, "Change the photo to a night photo": None, "Change Burger to Sushi": None, "Move Edit to the left": None, "Change Pizza dinner to Sushi night and make it bold": None, "Turn the list into a grid": None}.items(): assert X.pairs(ask, T) == want, (ask, X.pairs(ask, T))
h = '<div class="a" title="Sam"><style>.Sam{}</style><b>Sam</b> <i> Sam, Jordan </i><u>Samuel</u><p>Tom &amp; Ann</p></div>'
assert X.in_html(h, [("Sam", "Bo & Co")]) == '<div class="a" title="Sam"><style>.Sam{}</style><b>Bo &amp; Co</b> <i> Bo &amp; Co, Jordan </i><u>Samuel</u><p>Tom &amp; Ann</p></div>', X.in_html(h, [("Sam", "Bo & Co")])
assert X.in_node({"c": "list", "title": "Sam", "items": [{"title": "Sam", "to": "Sam", "icon": "Sam"}]}, [("Sam", "Bo")]) == {"c": "list", "title": "Bo", "items": [{"title": "Bo", "to": "Sam", "icon": "Sam"}]}
for ask, want in {"Make this card dark with white text": "#17181c", "make this blue": "#2563eb", "a green background": "#2f9e44", "Make this card's text white": None, "make everything on this screen less dark": None, "Make this a dark card": "#17181c", "give this a red border": None, "Add a white button": None, "make this title bigger": None, "Make this title blue": None, "make this amount green": None}.items(): assert X.ground(ask) == want, (ask, X.ground(ask))
g = X.on_ground('<div class="flex gap-3"><b class="text-white">A</b></div>', '<div class="flex gap-3"><b>A</b></div>', "Make this card dark with white text"); assert 'bg-[#17181c]' in g and "p-3" in g and g.endswith("</b></div>"), g
assert X.on_ground('<div class="bg-black p-4">A</div>', '<div class="bg-white p-4">A</div>', "make this dark") == '<div class="bg-black p-4">A</div>' and X.line("<p class='x'>Hi</p>") and not X.line("<p><b>Hi</b></p>")
assert "an amount: text-[28px] font-bold" in X.look('<div class="p-4 bg-white"><span class="text-[28px] font-bold mt-2">$60.00</span></div>') and "mt-2" not in X.look('<div class="p-4"><span class="text-[28px] mt-2">$1</span></div>')
print("ok   exact words, grounds and examples")

css = '[data-m="s1"] .bg-\\[\\#17181c\\]{color:a;}[data-m="s1"] .text-\\[28px\\]{font-size:28px;}[data-m="s1"] .p-3{padding:1px;}[data-m="s1"] .gap-\\[3px\\],[data-m="s1"] .w-1\\/2{x:y;}[data-m="s1"] .other{x:y;}'
got = LO.only(css, {"bg-[#17181c]", "text-[28px]", "p-3", "w-1/2"}, "8"); assert all(k in got for k in ("17181c", "28px\\]", ".p-3", "w-1")) and "other" not in got and "gap-" not in got, got   # sizes and colours in brackets arrive too
print("ok   rules of a changed part")

a, b = '<div><b class="x">Pizza</b><i>Split 4 ways</i></div>', '<div><b class="y">Pizza</b><i class="z">Sat, Dec 14</i></div>'
assert X.keep_words(b, a, "Make the $60 bigger, like on Split Results") == '<div><b class="y">Pizza</b><i class="z">Split 4 ways</i></div>' and X.keep_words(b, a, "Use the date instead") == b and X.keep_words(b, a, "Make it shorter") == b
print("ok   words stay when only the look changes")

import pics as PX
got = {q: (PX.local(q) or [PX.topic(q) or {}])[0].get("id", "") for q in ("flat white and cortado", "cortado in glass", "flat white cup", "almond croissant on plate", "leather bag", "modern flat interior", "hiking trail", "smiling woman portrait", "city skyline at dusk")}
kind = {q: v.rsplit("-", 1)[0] for q, v in got.items()}; cups = {"latte", "coffee", "cappuccino", "espresso", "cafe", "tea", "pour"}
assert all(kind[q] in cups for q in ("flat white and cortado", "cortado in glass", "flat white cup")) and not kind["almond croissant on plate"] and kind["leather bag"].split("-")[0] in ("backpack", "handbag") and kind["hiking trail"] and kind["smiling woman portrait"] and kind["city skyline at dusk"], got
print("ok   photos", got)

# the guided start: what a model answers is brought to what the page knows, never further
import taste as TA
O = [{"k": "color", "n": "Main colour", "options": ["Blue", "Olive"]}, {"k": "corner", "n": "Corners", "options": ["Sharp", "Round", "Very round"]}, {"k": "font", "n": "Text", "options": ["Inter"]}]; F = ["Inter", "Karla"]
c = lambda k, p: (lambda r: r and (r.get("pick") or r.get("own")))(TA.tidy_choice({"k": k, "pick": p, "why": "x"}, O, F))
assert [c("color", "olive"), c("color", "#C8452D"), c("color", "Silver"), c("corner", "very round"), c("corner", "The very round one"), c("corner", "#c8452d"), c("font", "karla"), c("font", "Papyrus"), c("nope", "Blue")] == ["Olive", "#c8452d", None, "Very round", "Very round", None, "Karla", None, None]
d = TA.tidy_direction({"idea": "A tide table.", "refs": [{"id": "Oura", "take": "Paper"}, {"id": "madeup"}, "uber"]}); assert [r["id"] for r in d["refs"]] == ["oura", "uber"] and TA.tidy_direction({"title": "x"}) is None and TA.tidy_direction("x") is None
q = TA.tidy_questions({"questions": [{"topic": "avoid", "q": "B?", "options": ["One", "Two", "Other", "two"]}, {"topic": "who", "q": "A?", "options": [{"t": "One"}, {"t": "Two"}]}, {"topic": "who", "q": "Again?", "options": ["x", "y"]}, {"topic": "job", "q": "Alone?", "options": ["x"]}]}); assert [(x["k"], len(x["options"])) for x in q] == [("who", 2), ("avoid", 2)], q
r = TA.tidy_rules({"rules": ["On the first page, " + "a very long rule " * 20, "Short enough rule"]}); assert all(len(x) <= 201 and x.endswith(".") for x in r) and r[1] == "Short enough rule."
assert len(TA.REFS) == 134 and 22 <= len(TA.shortlist("a calm app for sleep", 36)) <= 36
print("ok   guided start")
L = [{"c": "heading", "title": "Hi"}, {"c": "button", "title": "Save"}]; import compose as CO, local as LO
o = CO.ops('{"do":"style","n":2,"style":{"size":0.8}}', L); assert CO.apply(L, o, 0)[1]["_s"] and CO.apply(L, o, 0)[1]["title"] == "Save", o   # an answer that only names a look counts
assert '"title":"Save"' in LO.whole(L[1])
# ---- a page that needs a second attempt (Dec 24: an email page of a plant app came out as a wallet, because the second attempt was asked without its instructions)
import json, orchestrator as O, compose as C
def two_tries():
    asked = []; mail = [{"c": "nav-bar", "title": "Your email", "back": True}, {"c": "text", "text": "We send a code to your email address"}]; purse = [{"c": "nav-bar", "title": "My Wallet"}, {"c": "balance", "title": "Balance", "value": "$42"}, {"c": "list", "items": [{"title": "Burger & Co", "value": "$12", "img": "burger"}]}]
    answers = [json.loads(json.dumps(mail)) + [{"c": "card", "title": "Email", "img": "envelope"}], purse, purse]; was = C.write, C.thin; got = []
    st = object.__new__(O.Studio); st.llm = None; st.free = True; st.emit = lambda *a, **k: None; st.step = lambda *a, **k: None; st.think = lambda *a, **k: ({}, ""); st.kit_screen = lambda L, *a, **k: got.append(L) or {}
    C.write = lambda llm, q, on=None, t=.5, *a: asked.append(q) or answers[len(asked) - 1]; C.thin = lambda L, zone=None: len(asked) == 1
    try: st.kit_build("Sprig", "Take a photo of a plant and learn its name", {"name": "Email Entry", "purpose": "Collect the email address to register", "shows": ["Field for the email address"], "main_action": "Continue"}, [], [], [{"id": "a", "name": "Email Entry"}], None, {}, "a")
    finally: C.write, C.thin = was
    return asked, got
asked, got = two_tries()
assert len(asked) == 2 and asked[0] == asked[1] and "Email Entry" in str(asked[1]), asked
assert "Wallet" not in json.dumps(got) and "email" in json.dumps(got).lower(), got
import parts as PT
assert all(PT.known(n) for n in ("email field", "toggle switch", "plant list")) and not any(PT.known(n) for n in ("guitar fretboard", "seating plan"))
print("ok   second attempts")

print("ok   answers about looks")

import agents as AG
pl = AG.tidy_phases({"phases": [{"name": "A", "goal": "", "pages": [{"name": n, "about": "x", "points": ["1", "2", "3"], "main_action": "Save \u2192 Log", "next": "Cloth"} for n in ("Home", "Cloth", "Log")]}], "tabs": ["Home", "Log"]})
assert all(s["main_action"] == "Save" for s in pl["flows"][0]["screens"]), pl
did = AG.run_ops(pl, AG.read_ops({"ops": [{"do": "add_page", "phase": "A", "page": {"name": "Cloth D-115", "about": "x", "points": ["a"]}}, {"do": "add_page", "phase": "A", "after": "Home", "page": {"name": "Pick yarn", "about": "x", "points": ["a"], "next": "Log"}}, {"do": "change_page", "name": "Log", "page": {"name": "Diary", "points": ["only one"]}}, {"do": "remove_page", "name": "Nowhere"}]}))
assert [s["name"] for s in pl["flows"][0]["screens"]] == ["Home", "Pick yarn", "Cloth", "Diary"] and pl["tabs"] == ["Home", "Diary"], pl
assert len(pl["flows"][0]["screens"][3]["shows"]) == 3 and pl["flows"][0]["screens"][1]["next"] == "Diary", pl   # a page is never emptied, links follow a new name
assert AG.where({"needs": ["x", "y"]}, {"where": {"1": ["home", "Gone"], "2": "Diary"}}, pl) == [{"need": "x", "pages": ["Home"]}, {"need": "y", "pages": ["Diary"]}]
AG.run_ops(pl, AG.read_ops({"ops": [{"do": "change_page", "name": "Home", "page": {"main_action": "pick yarn", "next": "Diary"}}]})); assert pl["flows"][0]["screens"][0]["next"] == "Pick yarn", pl
print("ok   the plan in passes")

import sources as SRC
src = "Swaps happen only at the guild hall on Saturdays. There is no signal in most sheds, so everything has to work offline and catch up later."
got = SRC.tidy({"say": "x", "points": [{"words": "everything has to work offline", "point": "Works offline"}, {"words": "Nobody may add drafts while offline", "point": "No drafts offline"}, {"words": "swaps happen only at the guild hall, on Saturday", "point": "Swaps on Saturdays"}, {"words": "", "point": "A page for lost drafts"}]}, "n", text=src)
assert got["points"] == ["Works offline", "Swaps on Saturdays"], got
assert SRC.tidy({"say": "x", "points": ["a plain line"]}, "n", text=src)["points"] == ["a plain line"]
print("ok   notes from files show where they come from")

import reader as RD
html = ("<html><title>Looms</title><body>" + "".join(f"<h2>Part {i}</h2><p>{'Threads run over and under each other in part %d. ' % i * 12}</p>" for i in range(20)) + "</body></html>").encode()
small, big = RD.words(html, "text/html"), RD.words(html, "text/html", 120_000)
assert len(small["text"]) < 2400 and len(big["text"]) > 9000 and "part 19" in big["text"] and "\n\nPart 3:" in big["text"], (len(small["text"]), len(big["text"]))
print("ok   a whole page from a link")
