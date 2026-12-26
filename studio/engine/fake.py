"""Stands in for the model so the interface can be tested quickly:  DIZZY_FAKE=1 DIZZY_PORT=8790 python server.py"""
import glob, json, os, random, re, time
import agents as A, llm as M, orchestrator as O, walk as W
P = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../dataset/eval_local/results/design_run19/*.html"))) or [os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests", "data", "0_home.direct.html")]
def _pass(user):
    """What a planner answers in each pass of the plan, or None when this is something else."""
    if "understand what this person wants" in user: return {} if "fail" in user else {"for": PLAN["for"], "understood": PLAN["understood"], "needs": ["Find a walker who is free today", "Book a time", "Follow what is booked", "Look back at past walks"] + (["Riders pay with cash"] if "cash" in user else []), "facts": PLAN["facts"], "avoid": ["No banners"], "risks": PLAN["risks"]}
    if "Now divide the app into phases" in user: return {} if "fail" in user else {"phases": [{**f, "pages": [{"name": p["name"], "about": p["about"].split(". ")[0] + "."} for p in f["pages"]]} for f in PLAN["phases"]], "tabs": PLAN["tabs"]}
    if "Work out the phase" in user:
        f = next(f for f in PLAN["phases"] if f"Work out the phase \"{f['name']}\"" in user); d = json.loads(json.dumps({"pages": f["pages"]}))
        if "fretboard" in user and len(d["pages"]) > 1: d["pages"][1]["special"] = "Fretboard: six strings with dots"
        return d
    if "Check this plan against" in user: return {"say": "Everything has a page. I put the price on the booking page.", "where": {"1": ["Home", "Walker"], "2": ["Walker"], "3": ["Booked"], "4": ["Activity"]}, "ops": [{"do": "change_page", "name": "Booked", "page": {"points": ["Time and place", "$18 for 30 minutes", "Message to Mia"]}}]}
    if "use this app in your head" in user: return {"say": "The way from Home to Booked works. Nothing to change.", "where": {"1": ["Home"], "2": ["Walker"], "3": ["Booked"], "4": ["Activity"]}, "ops": []}
    if "<material>" in user: return {"app": "Owners find a dog walker nearby and book a walk.", "say": "A brief for the app.", "points": ["Riders pay with cash", "Prices in rupees", "The first page shows the next walk"]}
class FakeLLM:
    model = True
    def __init__(self): import threading; self.stop = threading.Event()
    def nap(self, s):
        t = time.time()
        while time.time() - t < s:
            if self.stop.is_set(): raise M.Stopped()
            time.sleep(.05)
    def look(self, system, user, images, role=None, max_tokens=900): self.nap(.5); return '{"say": "A sketch of a home page", "points": ["Big button at the bottom", "Green and cream"]}'
    tap = None
    def json(self, system="", user="", *a, **k):
        self.nap(.4)
        d = _pass(user)
        if d is not None: self.nap(.4); return d
        if "multiple-choice questions" in user: return {} if "fail" in user else QS
        if "Choose the direction" in user: return {} if "fail" in user else {"title": "From this Mac", "idea": "A plain note on the fridge.", "signature": "", "refs": []}
        if "Decide only this one now" in user: o = user.split("exactly as written: ")[1].split("; "); return {"pick": o[min(1, len(o) - 1)].split(" (or ")[0].split("\n")[0], "why": "Decided on this Mac."}
        if '"rules"' in user: return {"rules": ["Always say when the walk starts."]}
        return {}
    def say(self, text, secs=1.0, role=None):
        """writes this text slowly, so the interface has something to show"""
        for n in range(1, 6): self.nap(secs / 5); self.tap and self.tap(text[:len(text) * n // 5], False, 0, role)
        self.tap and self.tap(text, True, secs, role)
PLAN = {"for": "People who walk dogs after work", "understood": "Owners need a walker they trust, close by and today. Choosing must take a minute, and the walk must be easy to follow.", "facts": ["Walker: Mia Torres", "Dog: Biscuit", "Price: $18 for 30 minutes"], "tabs": ["Home", "Activity"], "risks": ["The price on the walker and at the booking must match"], "phases": [
    {"name": "Book a walk", "goal": "Find a walker nearby and book a time.", "pages": [{"name": "Home", "about": "People see their next walk first, then walkers who are free today. This is the page they open every day.", "points": ["Greeting with the name of the dog", "Card with the next walk, today 5:30 PM with Mia Torres", "Three numbers: walks, km, rating", "List of walkers nearby with price"], "main_action": "Book a walk", "next": "Walker"},
        {"name": "Walker", "about": "Everything about one walker on one page, so people can decide.", "points": ["Photo, name, 4.9 from 212 walks", "Free times today", "30 minutes $18, 60 minutes $30"], "main_action": "Choose time", "next": "Booked"}, {"name": "Booked", "about": "Says that the walk is booked and what happens next.", "points": ["Time and place", "Message to Mia"], "main_action": "Done", "next": "Home"}]},
    {"name": "Past walks", "goal": "Look back at walks and book again.", "pages": [{"name": "Activity", "about": "All past walks with their route, newest first.", "points": ["Walks by week", "Total distance"], "main_action": "Book again", "next": "Walker"}]}]}
QS = {"questions": [{"topic": k, "q": q, "options": [{"t": a, "d": b, **({"colors": c[0]} if c else {})} for a, b, *c in O]} for k, q, O in (
    ("who", "Who walks the dogs in Strum?", (("Owners after work", "Short on time, book on the way home"), ("Neighbours", "They know each other already"), ("Professional walkers", "Many dogs, a full calendar"), ("Other", "x"))), ("job", "What comes first when the app opens?", (("The next walk", "Time, place and walker on top"), ("Walkers nearby", "A list with faces"), ("The live map", "Where the dog is now"))),
    ("when", "Where is the phone when someone books?", (("In one hand, leash in the other", "Big buttons at the bottom"), ("At the desk", "More on one page"))), ("must", "What has to be there from day one?", (("Live map", "Follow the walk"), ("Photo after the walk", "Proof that all went well"), ("Paying in the app", "No cash"))),
    ("feel", "How should booking a walk feel?", (("Like a note on the fridge", "Short and personal"), ("Like a good vet", "Calm and exact"))), ("look", "Which world is closest?", (("Worn paper map", "Cream and marker red", ["#f4ecd8", "#2b2620", "#c8452d"]), ("Rubber ball", "Loud and round", ["#fff6e0", "#1c1c1c", "#f2b705"]))), ("avoid", "What should it not become?", (("A pet shop", "No banners"), ("A taxi app", "The dog is not a parcel"))))]}
PICKS = [("color", "#c8452d", "The red marker on the map you chose."), ("accent", "Opposite", "A cool tone beside the red."), ("back", "#f4ecd8", "The worn paper of the map."), ("ground", "None", "The paper is enough."), ("hfont", "Bricolage Grotesque", "Letters with a hand-made edge."), ("head", "Marker pen", "The marker again."), ("font", "Karla", "Easy to read while walking."), ("corner", "Slightly round", "Paper has corners."), ("depth", "Thin line", "Lines like on a map."),
    ("btn", "Pill", "Easy to hit with one hand."), ("size", "Large text", "Read at arm's length."), ("icons", "Bold", "Strong enough outdoors."), ("photo", "As they are", "Dogs look best as they are."), ("nav-bar", "Large title", "You see at once where you are."), ("tab-bar", "Plain", "Nothing to learn."), ("list", "Separate cards", "One walker, one card.")]
import thinker as TH
def _online(system, user, max_tokens=9000, on=None, stop=None, good=None, limit=100, tried=None):
    """The free online thinker, played: thoughts first, then the answer grows. "offline" in the words plays the case that nobody answers."""
    if not TH.config()["on"] or "offline" in user: return None, None
    if "MAKE" in system or "draws one component" in system: d = {"title": "Fretboard", "use": "shows where the fingers go", "say": "guitar chord", "demo": {"title": "C major", "items": [{"title": "Ring", "value": "3"}, {"title": "Middle", "value": "2"}]}, "html": "<div style='background:var(--surface);border-radius:var(--rl);padding:16px'><b style='font-size:17px'>{{title}}</b><svg viewBox='0 0 318 120' style='width:100%;display:block'><line x1='0' y1='20' x2='318' y2='20' style='stroke:var(--text);stroke-width:2'/><line x1='0' y1='60' x2='318' y2='60' style='stroke:var(--text);stroke-width:2'/><circle cx='80' cy='40' r='12' style='fill:var(--primary)'/></svg><script>alert(1)</script><div style='display:flex;gap:16px' onclick='alert(2)'>{{#items}}<span style='font-size:14px'>{{title}} {{value}}</span>{{/items}}</div></div>"}
    elif "multiple-choice questions" in user: d = QS
    elif "Choose the direction" in user: d = {"title": "Second look" if "already seen" in user else "Dog-eared map", "idea": "Every walk is a line on a well-used paper map, with one marker colour for what happens next.", "signature": "The route of the walk, drawn as one thick marker line", "refs": [{"id": "oura", "take": "Warm paper instead of white"}, {"id": "Uber", "take": "One decision a page"}, {"id": "nonsense", "take": "x"}, {"id": "basecamp", "take": "A marker for what matters"}]}
    elif "decide the design system" in user: d = {"choices": [{"k": k, "pick": p, "why": w} for k, p, w in PICKS], "rules": ["Always show when the next walk starts", "Always use a real photo of the walker", "Never show more than one big button."]}
    elif "Change the plan" in user:
        ask = user.split("The person says: ")[1].split("\n")[0]; d = {"say": "Added a page.", "ops": [{"do": "add_page", "phase": "Past walks", "after": "Activity", "page": {"name": "Chat", "about": ask, "points": ["Messages with Mia", "Quick answers"], "main_action": "Send", "next": "Home"}}]}
        if "remove" in ask: d = {"say": "Took it out.", "ops": [{"do": "remove_page", "name": "Booked"}]}
        if "nonsense" in ask: d = {"say": "", "ops": []}
    elif "Work out one page" in user: d = {"name": "Page", "about": "What belongs here.", "points": ["A title", "A list of three"], "main_action": "Save", "next": ""}
    else: d = _pass(user) or PLAN
    llm = S1[0]; llm.nap(.3); quick = _pass(user) is not None   # the plan has six passes
    for t in ("The person wants to book walks. ", "The person wants to book walks. Trust matters most, so the walker page needs a rating and a face. "): on and on("", t, "Kilo"); llm.nap(.3 if quick else .8)
    s = json.dumps(d)
    for n in range(1, 5): on and on(s[:len(s) * n // 4], "", "Kilo"); llm.nap(.25 if quick else .75)
    v = good(s) if good else s; return (v, "Kilo") if v else (None, None)
TH.ask = _online; S1 = []
A.compact = lambda llm, app, about, memory, turns, on=None: (llm.nap(1), "- Likes: short titles\n- " + str(len(turns)) + " requests were done")[1]
import parts as PT
PT.need = lambda llm, app, about, page, want: {"name": "Fretboard", "shows": "Six strings with dots"} if "fretboard" in (page + want).lower() else None
class Studio(O.Studio):
    def __init__(self): super().__init__(); self.llm = FakeLLM(); self.llm.tap = self.tap; self.k = 0; S1[:] = [self.llm]
    def build(self, app, about, s, facts, tabs, screens, nxt, brand, speed, sid, first=False, extra=""):
        self.step(f"Planning {s['name']}", screen=sid, phase="plan"); self.llm.say(f"iOS app '{app}', a dog walking app. {s['name']}: a large card with the next walk, three numbers, and a list of walkers nearby.", 1); page = open(P[self.k % len(P)]).read(); self.k += 1; self.step(f"Drawing {s['name']}", screen=sid, phase="draw")
        for n in range(1, 9): self.llm.nap(.6); self.emit("live", screen=sid, html=page[:len(page) * n // 8]); self.tap(page[:len(page) * n // 8], n == 8, 4.8, "design")
        if s["name"] in tabs: page = self.with_tabs(page, tabs, s["name"], self.tokens(brand), screens)
        self.step(f"Checking {s['name']} and linking its taps", screen=sid, phase="check"); return self.finish(page, brand, sid, app, screens, nxt, first)
def _choose(llm, app, who, goal, name, lines, taps, past, dead, can_finish):
    llm.nap(.4); L = [t for t in taps if t["i"] not in dead]; miss = [t for t in L if t["do"] == "miss"]; go = [t for t in L if t["do"] == "go" and t["to"] != "back"]
    return ((miss[0] if miss and not dead else go[0] if go else "stuck"), "This looks like the next step.")
W.choose = _choose
def _fix(llm, part, change, *a, **k):
    llm.say(part, 2, 'design'); w = change.split("\n")[0][:24]; new, n = re.subn(r">([^<>]{3,40})<", lambda m: ">" + w + "<", part, count=1)
    return new if n else part.replace("</", " " + w + "</", 1)
_sub = lambda llm, app, about, facts, screens, start, ask, on=None: (llm.nap(1), {"name": "Refund", "screens": [{"name": "Ask refund", "purpose": ask, "shows": [], "main_action": "Send"}, {"name": "Refund sent", "purpose": "Confirm", "shows": [], "main_action": "Done"}]})[1]
A.fix_part = _fix; A.plan_subflow = _sub; A.route = lambda llm, ask, parts, screen: (next((n for n in (2, 1, 3, 4, 5) if n <= len(parts) and len(parts[n - 1].strip()) > 8), min(2, len(parts))), len(parts)); A.critique = lambda *a, **k: [{"severity": "major", "element": "Continue", "problem": "The main button is hard to find.", "fix": "Make it stand out."}]
# ---- component screens
import compose as C, json, itertools
HOME = [{"c": "nav-bar", "v": "profile", "user": "Nora Quist", "title": "Good morning, Nora", "text": "Biscuit is ready for a walk", "items": [{"icon": "bell", "on": True, "to": "Reminders"}]}, {"c": "card", "v": "cover", "img": "forest trail", "title": "Walk with Mia Torres", "text": "Today, 5:30 PM, 30 minutes", "badge": "Booked", "to": "Walker"},
    {"c": "stats", "items": [{"value": 12, "title": "Walks"}, {"value": "18.4", "title": "km"}, {"value": "4.9", "title": "Rating"}]}, {"c": "list", "title": "Walkers nearby", "action": {"title": "See all", "to": "Walker"}, "items": [{"img": "woman portrait", "title": "Mia Torres", "text": "4.9, 212 walks", "value": "$18", "to": "Walker"}, {"img": "man portrait", "title": "Omar Haddad", "text": "4.8, 96 walks", "value": "$16", "to": "Walker"}]},
    {"c": "carousel", "title": "Trails to try", "items": [{"img": "misty mountain", "title": "Pine Ridge", "text": "6.2 km"}, {"img": "lake", "title": "Lake path", "text": "3.5 km"}, {"img": "quetzal plush toy", "title": "Old mill", "text": "4.1 km"}]}, {"c": "tab-bar", "items": [{"icon": "home", "title": "Home", "on": True}, {"icon": "calendar", "title": "Activity", "to": "Activity"}]}]
OTHER = [{"c": "nav-bar", "title": "Walker", "back": True, "items": [{"icon": "heart"}]}, {"c": "contact", "v": "card", "title": "Mia Torres", "text": "4.9, 212 walks", "items": [{"icon": "chat", "to": "Chat"}, {"icon": "phone"}]}, {"c": "time-slots", "title": "Today", "items": [{"title": "4:00"}, {"title": "4:30"}, {"title": "5:30", "on": True}]}, {"c": "choice-list", "title": "How long?", "items": [{"title": "30 minutes", "value": "$18", "on": True}, {"title": "60 minutes", "value": "$30"}]}, {"c": "button-bar", "title": "Total", "value": "$18", "button": {"title": "Book now", "to": "Booked"}}]
def _write(llm, q, on=None, temp=.5, max_tokens=1500):
    out = []
    use = re.search(r'This screen shows the part "(own-[\w-]+)"', q)
    for d in json.loads(json.dumps(HOME if "tabs" in q.lower() and "Screen: Home" in q else OTHER))[:-1] + ([{"c": use[1]}] if use else []) + json.loads(json.dumps(HOME if "tabs" in q.lower() and "Screen: Home" in q else OTHER))[-1:]: llm.nap(.35); out.append(d); on and on(list(out)); llm.tap and llm.tap("\n".join(json.dumps(x) for x in out), False, 0, None)
    llm.tap and llm.tap("\n".join(json.dumps(x) for x in out), True, 2, None); return out
def _change(llm, ask, L, app="", about="", me="", target=None, part="", names=(), on=None, rules=""):
    ask = ask.split("\n")[0]; n = target or 2; llm.say(json.dumps({"do": "replace", "n": n, "c": L[n - 1]["c"], "title": ask[:24]}), 1.5)
    if "same" in ask: return []
    if "cannot see" in ask: return [{"n": n, "do": "replace", "c": L[n - 1]["c"], "style": {"size": 1}}]
    if "new price" in ask: n = next(i for i, d in enumerate(L) if "$18" in json.dumps(d)); return [{"n": n + 1, "do": "replace", **json.loads(json.dumps(L[n]).replace("$18", "$21"))}]
    return [{"n": n, "do": "replace", "c": L[n - 1]["c"], "title": ask[:24]}]
def _styles(llm, words, app, about, looks, n=4):
    llm.nap(1.5); return [{"base": b, "name": nm, "why": "Fits " + words[:20], "primary": p, "dark": d, "corner": c, "font": f, "heading": h} for b, nm, p, d, c, f, h in (("soft", "Morning bakery", "#8a4b2a", False, 22, "Nunito Sans", "Nunito Sans"), ("editorial", "Paper and ink", "#3d3a35", False, 2, "Inter", "Playfair Display"), ("night", "Late oven", "#e0913a", True, 14, "Inter", "Inter"), ("playful", "Sprinkles", "#d6467e", False, 26, "Nunito Sans", "Nunito Sans"))][:n]
C.write = _write; C.change = _change; C.styles = _styles
import hands as HD
def _commands(llm, words, parts, name, app, height=844, on=None):
    llm.nap(1); on = [p["n"] for p in parts if p.get("on")]
    if "nothing" in words: return []
    raw = [{"do": "set", "n": on, "fill": "primary", "radius": 20, "text": words[:18] if len(on) == 1 else None}, {"do": "draw", "kind": "star", "x": 300, "y": 120, "w": 50, "h": 50, "fill": "#ffcc00"}, {"do": "front", "n": on}, {"do": "explode", "n": on}]
    return [d for d in (HD.check(x, {p["n"] for p in parts}) for x in raw) if d]
HD.commands = _commands; HD.see = lambda llm, path, note="": (llm.nap(1), "Header with the title Walker. A round photo with the name Mia Torres. Three times side by side. A button Book now.")[1]
HD.missing = lambda llm, app, about, start, screens: (llm.nap(1), [{"name": "Settings", "purpose": "Change name, address and alerts", "from": screens[0]["name"]}, {"name": "Refund", "purpose": "Ask for money back", "from": ""}])[1]

import local as LO
def _comps(llm, ask, sel, around, **k):
    ask = ask.split("\n")[0]; llm.say("\n".join(json.dumps({"do": "replace", "n": i + 1, "title": ask[:24]}) for i in range(len(sel))), 1)
    if "outside" in ask: return [], True
    if "same" in ask: return [], False
    if "remove" in ask: return [{"do": "remove", "n": 1}], False
    # a badly behaved model: it also tries to add something nobody asked for
    return [{"do": "replace", "n": i + 1, "c": s["node"]["c"], "title": ask[:24]} for i, s in enumerate(sel)] + [{"do": "after", "n": 1, "c": "button", "title": "Uninvited"}], False
def _bits(llm, ask, sel, around, **k):
    ask = ask.split("\n")[0]; llm.say(json.dumps({"n": 1, "text": ask[:20]}), 1)
    if "outside" in ask: return [], True
    return [{"at": i, **c} for i, s in enumerate(sel) if (c := LO.bit({"text": ask[:20], "icon": "bell", "img": "red apple", "set": {"title": ask[:20]}, "style": {"color": "primary", "size": 20}}, s))], False
def _read(llm, app, about, screen, on, thread, around, screens, facts=()):
    llm.nap(.6); t = [m for m in thread if not m.get("agent")][-1]["text"]
    if t.startswith("Why"): return {"act": "answer", "say": "It shows the next walk, so people see it first."}
    if t.startswith("Hmm"): return {"act": "ask", "say": "Which colour do you want?"}
    if t.startswith("New screen"): return {"act": "screen", "name": "Refund", "purpose": t}
    if t.startswith("Opens"): return {"act": "link", "to": screens[-1], "button": ""}
    return {"act": "change", "request": t}
LO.comps = _comps; LO.bits = _bits; LO.read = _read; LO.here = lambda llm, ask, *a, **k: (llm.nap(1), [{"c": "banner", "title": ask.split("\n")[0][:24]}])[1]
import mind as MI
def _think(llm, app, about, me, ask, parts=(), sel=(), past=(), seen=(), others=(), by="", new=False, calls=True, facts=(), on=None, log=(), memory=""):
    done = [l.split('"')[1] for l in log if l.count('"') > 1 and not l.startswith("The person")]
    m = {"think": f"You want this on {me}: {ask[:60]}." + (f" Last time I did: {done[-1][:40]}." if done else ""), "do": f"Change {len(sel) or 'one'} part{'s' if len(sel) > 1 else ''} to fit “{ask[:40]}”.", "keep": "Everything else."}
    for n in range(1, 5): llm.nap(.2); on and on(json.dumps(m, ensure_ascii=False)[:n * 60])
    c = [{"screen": n, "ask": "Use the same words", "named": MI.named(n, ask)} for n in others if calls and (MI.named(n, ask) or "suggest" in ask)][:1]
    return {**m, "look": [seen[0]["parts"][0][0]] if seen else [], "call": c}
MI.think = _think

def _idea(llm, name, about, on=None): t = (about + " They see who is close, agree on a time and leave a short note afterwards.") if about.strip() else "Neighbours lend each other tools: see what is close by, ask for it, and agree on a time to bring it back."; llm.say(t, 1); return t
A.idea = _idea
