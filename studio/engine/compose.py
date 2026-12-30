"""The designer that works with the component library. The model writes one JSON line per component; the interface draws them.
The long part of the prompt (how to answer + every component) never changes, so it is read once and kept (llm.py, `keep`)."""
import json, os, re, subprocess
import agents as A, hands as HD
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "prototype", "kit"); LIST = os.path.join(KIT, "catalogue.txt")

def catalogue():
    """The list of components, written by the library itself. Made again when a component file is newer."""
    src = [os.path.join(KIT, f + ".js") for f in ("core", "basics", "content", "more", "draw", "extra", "system")]
    if not os.path.exists(LIST) or os.path.getmtime(LIST) < max(map(os.path.getmtime, src)):
        js = "globalThis.CSS={escape:s=>s};const fs=require('fs');require('vm').runInThisContext(" + json.dumps(src) + ".map(f=>fs.readFileSync(f,'utf8')).join('\\n')+';globalThis.K=KIT');process.stdout.write(K.catalogue()+'\\n@@'+JSON.stringify({rare:K.rare(),names:K.ALIAS,zone:Object.fromEntries(K.order.map(c=>[c,K.D[c].zone||'body'])),patterns:K.PATTERNS}))"
        try: r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired): r = None
        if r and r.returncode == 0: open(LIST, "w").write(r.stdout)
        elif not os.path.exists(LIST): raise RuntimeError("The component list is missing.")
    t, z = open(LIST).read().split("\n@@"); z = json.loads(z); global PATTERNS, NAMES, RARE; RARE = z.get("rare", {}); z["zone"].update({c: "body" for c in OWN}); NAMES = z.get("names", {}); PATTERNS = [tuple(p[1:]) for p in z["patterns"]]; return t, z["zone"]

WRITER = "kit"   # Dizzy (the released training) answers the long component prompt, for new screens and for changes. One writer, because that prompt is kept in memory once. Against the plain model: better screens, changes 15 of 21 right for both (26 December 2026)
RARE = {}; OWN = []   # OWN: the parts made for the app that is being worked on
def extras(text, most=6):
    """The special parts whose words fit this screen. They are not in the long list, so that list stays short for the small model."""
    catalogue(); W = set(re.findall(r"[a-z]{3,}", str(text).lower())); W |= {w[:-1] for w in W if w.endswith("s")} | {w[:-3] for w in W if w.endswith("ing") and len(w) > 6}
    S = sorted(((len(W & set(words.split())) + 2 * all(p in W for p in c.split("-")), c) for c, (line, words) in RARE.items()), reverse=True)
    return [c for n, c in S if n >= 2][:most]
def extra_lines(text):
    L = extras(text); return "\nMore parts that may fit this screen:\n" + "\n".join(RARE[c][0] for c in L) + "\n" if L else ""

HOW = """You are Dizzy, a senior mobile product designer. You design phone screens by choosing components from the library below and filling them with real content. You never write HTML, colours or sizes: the library draws everything.

How to answer: one component per line, every line one JSON object that starts with {"c":"component-name". Order: the header, then the content from top to bottom, then the bar at the bottom. Nothing else, no comments.

Fields:
- items is a list of objects. Every object can have: icon, img, title, text (small second line), value (number, price or time on the right), badge (short state such as Paid), on (true for the chosen or active one), to.
- icon is one plain word: coffee, train, wallet, dog, bell.
- img says in 2 to 4 words what a photo shows, a real thing one could photograph: "ramen bowl", "forest trail". For people leave img out: their initials are shown.
- to is the name of the screen that opens. Use the exact names you are given. Use "back" to go back.
- v chooses another look of the component. Leave it out unless this screen needs it.

What makes a good screen:
- One clear purpose. The most important thing comes first and is the largest.
- 4 to 7 components in the content, of different kinds. Not only lists.
- Real, specific words and numbers for this app. Names, prices, times and totals fit together. One currency.
- Titles under 5 words, second lines under 9 words. Nothing said twice, and the header title is not repeated below.
- Money that was spent starts with a minus, money that came in with a plus.
- One main button. In forms, checkout, booking and details it is a button-bar at the bottom.

# The library: name(fields) v:looks when to use it
"""
EXAMPLES = """

# Examples

App: Sprout, reminds people to water their plants. Screen: Home, see what needs care today. Tabs: Home, Plants, Shop.
{"c":"nav-bar","v":"profile","user":"Ada Lind","title":"Good morning, Ada","text":"3 plants are thirsty","items":[{"icon":"bell","on":true,"to":"Reminders"}]}
{"c":"card","v":"cover","img":"monstera plant","title":"Water Monty today","text":"Monstera, living room, 300 ml","badge":"Due now","to":"Plant details"}
{"c":"checklist","title":"Today","items":[{"title":"Water Monty","text":"300 ml","on":true},{"title":"Mist the fern","text":"Bathroom"},{"title":"Turn the cactus","text":"Kitchen window"}]}
{"c":"carousel","v":"small","title":"Your plants","action":{"title":"See all","to":"Plants"},"items":[{"img":"fern in pot","title":"Fern","text":"In 2 days","to":"Plant details"},{"img":"cactus","title":"Cactus","text":"In 9 days","to":"Plant details"},{"img":"peace lily","title":"Peace lily","text":"In 3 days","to":"Plant details"}]}
{"c":"streak","value":12,"title":"Days without a dry plant"}
{"c":"tab-bar","items":[{"icon":"home","title":"Home","on":true},{"icon":"plant","title":"Plants","to":"Plants"},{"icon":"bag","title":"Shop","to":"Shop"}]}

App: Fork, orders food from local kitchens. Screen: Checkout, confirm address and pay. Main action: Place order. Next screen: Order placed.
{"c":"nav-bar","title":"Checkout","back":true}
{"c":"list","v":"card","items":[{"icon":"location","title":"41 Birch Lane, flat 6","text":"Leave at the door","value":"Change","to":"Addresses"},{"icon":"clock","title":"Today, 12:30 to 12:45","text":"Rosa's Kitchen is open","value":"Change"}]}
{"c":"cart-list","items":[{"img":"margherita pizza","title":"Margherita pizza","text":"Thin crust","value":"$14.50","qty":1},{"img":"lemonade glass","title":"Lemonade","text":"Large","value":"$4.00","qty":2}]}
{"c":"promo-code","hint":"Promo code"}
{"c":"choice-list","v":"cards","title":"Pay with","items":[{"icon":"card","title":"Visa ending 4821","on":true},{"icon":"apple-logo","title":"Apple Pay"}]}
{"c":"price-summary","lines":[{"title":"2 dishes","value":"$22.50"},{"title":"Delivery","value":"$2.50"}],"value":"$25.00"}
{"c":"button-bar","title":"Total","value":"$25.00","button":{"title":"Place order","to":"Order placed"}}

App: Stride, a running coach. Screen: Progress, see how training is going. Tabs: Today, Plan, Progress.
{"c":"nav-bar","title":"Progress","items":[{"icon":"share"}]}
{"c":"tabs","items":[{"title":"Week","on":true},{"title":"Month"},{"title":"Year"}]}
{"c":"bar-chart","title":"This week","value":"26.4 km","badge":"+8%","items":[{"title":"M","value":5.2},{"title":"T","value":0},{"title":"W","value":7.1,"on":true},{"title":"T","value":3.8},{"title":"F","value":0},{"title":"S","value":10.3},{"title":"S","value":0}]}
{"c":"stats","items":[{"value":"5:24","title":"pace per km"},{"value":"148","title":"heart rate"},{"value":"4","title":"runs"}]}
{"c":"progress","title":"Goals","items":[{"icon":"running","title":"100 km in June","value":"72 / 100"},{"icon":"mountain","title":"Climb 1,000 m","value":"640 / 1000"}]}
{"c":"achievements","title":"Badges","items":[{"icon":"sun","title":"Early bird","on":true},{"icon":"fire","title":"4 weeks","on":true},{"icon":"trophy","title":"First 10 km","on":false}]}
{"c":"tab-bar","items":[{"icon":"calendar","title":"Today","to":"Today"},{"icon":"list","title":"Plan","to":"Plan"},{"icon":"chart","title":"Progress","on":true}]}"""

# what screens of a kind are usually made of. Suggestions for the model, the first match counts
PATTERNS = []   # they are part of the design system: prototype/kit/system.js
def pattern(name, purpose=""):
    if not PATTERNS: catalogue()
    for t in (name, purpose):
        for r, p, x in PATTERNS:
            if re.search(r"\b(?:" + r + ")", t or "", re.I): return p + (f". {x}" if x else "")
    return "nav-bar, one lead component, 2 to 4 others that fit, button-bar if there is something to do"

def line(s):
    """One line of the answer -> a component, repairing small mistakes."""
    s = s.strip().strip("`").rstrip(",").strip()
    if s.startswith("["): s = s[1:]
    if not s.startswith("{"): return None
    for f in (s, re.sub(r",\s*([}\]])", r"\1", s), close(s), close(re.sub(r'(?<=[\w%"]) *"(?=[a-z]+":)', '","', s))):
        try:
            d = json.loads(f)
            if isinstance(d, dict) and (d.get("c") or d.get("component")): return known(d)
        except Exception: pass
    return None
def known(d):
    """"header" and "navbar" are the nav-bar. Put right here, before the rules look for a header: else the screen gets two."""
    zone = catalogue()[1]; n = name(d)
    if n not in zone: d["c"] = NAMES.get(n, d.get("c") or d.get("component")); d.pop("component", None)
    return d
def close(s):
    """Add the brackets that are missing at the end, drop those too many."""
    st, q, esc, out = [], False, False, ""
    for c in s:
        if q:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': q = False
        elif c == '"': q = True
        elif c in "{[": st.append("}" if c == "{" else "]")
        elif c in "}]":
            while st and st[-1] != c: out += st.pop()
            if not st: continue
            st.pop()
        out += c
        if not q and not st and c == "}": break
    return re.sub(r"[,:]\s*$", "", out + ('"' if q else "")) + "".join(reversed(st))
def read(text): return [d for d in (line(x) for x in text.split("\n")) if d]

def ask_screen(app, about, s, facts, tabs, screens, top, nxt="", near="", extra="", look="", like=False, rules=""):
    others = [x["name"] for x in screens if x["name"] != s["name"]]; q = f"App: {app}, {A.app_kind(about)}.\nScreen: {s['name']}"
    if s.get("purpose") and s["purpose"] != s["name"]: q += f", {s['purpose'].rstrip('.')}"
    q += "."
    if s.get("shows"): q += "\nMust show: " + "; ".join(map(str, s["shows"])) + "."
    if s.get("main_action"): q += f"\nMain action: {s['main_action']}." + (f" It opens \"{nxt}\"." if nxt else "")
    elif nxt: q += f"\nThe main action opens \"{nxt}\"."
    if s["name"] in tabs: q += "\nTabs: " + ", ".join(tabs) + f". This is {s['name']}."
    elif not like: q += "\nNo tab bar on this screen." + ("" if top else " It has a back button.")
    if near: q += f"\nOpened from: {near}."
    if others: q += "\nScreens that exist, for \"to\": " + ", ".join(others) + "."
    if facts and not like: q += "\nFacts to use the same way on every screen: " + "; ".join(map(str, facts)) + "."
    if not like and "as its main content. It is the first" not in extra: q += f"\nUsual components for such a screen: {pattern(s['name'], s.get('purpose'))}. Choose what fits this app best."
    q += extra_lines(" ".join(map(str, [s["name"], s.get("purpose") or "", *(s.get("shows") or []), s.get("main_action") or "", near])))
    if look: q += f"\nLook of the app: {look}."
    if rules: q += "\n" + rules.strip()
    if extra: q += "\n" + extra
    return q + "\nWrite the components now, one JSON object per line."

def write(llm, q, on=None, temp=0.5, max_tokens=1500):
    """The components of one screen. `on` gets the finished lines so far."""
    cat, _ = catalogue(); got = [0]
    def live(t):
        n = t.count("\n")
        if on and n != got[0]: got[0] = n; on(read(t.rsplit("\n", 1)[0]))
    def stop(t):   # the bar at the bottom is the end; so is a loop that repeats itself
        L = [x for x in t.split("\n") if x.strip()]
        return t.endswith("\n") and len(L) > 2 and (re.match(r'\{"c": ?"(tab-bar|chat-input)"', L[-1]) is not None or L[-1] == L[-2] or len(L) > 14)
    t = llm.text(HOW + cat + EXAMPLES, q, WRITER, '{"c":"', max_tokens, temp, until=stop, on=live, keep="kit"); return own_words(read(t), q)

name = lambda d: re.sub(r"[^a-z0-9]+", "-", str(d.get("c") or d.get("component") or "").lower()).strip("-")
BIG = {"onboarding", "success", "call", "logo", "map", "hero", "empty", "permission"}
TITLE = lambda v: str((v or {}).get("title", "") if isinstance(v, dict) else v or "")
C_num = lambda v: float((re.findall(r'[\d.]+', str(v or '')) or ['0'])[0].strip('.') or 0)
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()
def tidy_like(L, s, tab_icon, header):
    """A screen built after a drawing: the bars are the ones that were drawn, not the ones the app usually has."""
    bar = next((d for d in L if isinstance(d, dict) and name(d) == "tab-bar" and isinstance(d.get("items"), list)), None); T = [x for x in (bar or {}).get("items", []) if isinstance(x, dict) and x.get("title")]; names = [str(x["title"]) for x in T]
    if len(names) > 1:
        on = next((str(x["title"]) for x in T if x.get("on")), None) or next((n for n in names if norm(n) in norm(s["name"])), names[0]); had = any(name(d) == "nav-bar" for d in L if isinstance(d, dict)); L = tidy(L, {**s, "name": on}, names, True, "", tab_icon)
        if not had: L = [d for d in L if name(d) != "nav-bar"]
        for d in L:
            if name(d) == "nav-bar": d["items"] = [x for x in d.get("items") or [] if norm(x.get("to") or x.get("title")) not in {norm(n) for n in names + [s["name"]]}]
        return L
    L = tidy(L, s, [], False, "", tab_icon); return L if header else [d for d in L if name(d) != "nav-bar"]

POPUP = re.compile(r"\b(dialog|pop-?\s?up|modal|alert|sheet|overlay|toast|snackbar|confirm(s|ation)? (message|question)|are you sure|asks? (whether|if))\b", re.I)
def tidy(L, s, tabs, top, nxt, tab_icon, next_ask=""):
    """Rules of composition. The model picks and fills; these keep every screen a proper phone screen."""
    _, zone = catalogue(); z = lambda d: zone.get(name(d), "body"); me = s["name"]; L = [d for d in L if isinstance(d, dict)]
    head = next((d for d in L if z(d) == "head"), None); over = next((d for d in L if z(d) == "over"), None); foot = [d for d in L if z(d) == "foot"]; body = [d for d in L if z(d) == "body"]
    if over and len(body) > 1 and not POPUP.search(json.dumps(s, ensure_ascii=False)): over = None   # it would cover a page that says the same
    lone = {name(d) for d in body[:2]} & {"onboarding", "success", "call", "logo", "permission"}
    if not head and not (lone and (top or "back" not in json.dumps(body[:1]))): head = {"c": "nav-bar", "title": me}
    if head and lone & {"onboarding", "logo"} and top: head = None
    if head:
        if top: head.pop("back", None)
        elif not lone & {"success"}: head["back"] = True
        if name(body[0]) in ("hero", "product") and body[0].get("v", "cover" if name(body[0]) == "hero" else "full") in ("cover", "full") and (body[0].get("img") or name(body[0]) == "product") if body else False: head["v"] = "overlay"
        elif head.get("v") == "overlay": head.pop("v")
        if head.get("v") == "overlay" and top: head.pop("v"); head.setdefault("title", me)
        head["items"] = (head.get("items") or [])[:2] if isinstance(head.get("items"), list) else []
        if not head.get("title") and head.get("v") != "overlay": head["title"] = me
    # said once is enough: a heading that repeats the header, the same component with the same title
    seen, keep = {norm(TITLE(head))} if head and head.get("v") != "overlay" else set(), []
    for d in body:
        t = norm(TITLE(d)); k = name(d)
        if k in ("heading", "text", "spacer") and t and t in seen:
            if d.get("text") and k != "spacer": d.pop("title")
            else: continue
        key = (k, t, json.dumps(d.get("items"), sort_keys=True)[:200])
        if key in seen: continue
        seen |= {key, t} if t else {key}; keep.append(d)
    body = keep; T = {norm(t) for t in tabs}
    body = [d for d in body if not (name(d) == "tabs" and d.get("items") and len({norm(TITLE(x)) for x in d["items"]} & T) >= min(2, len(T)))]   # a second tab bar
    if len(body) > 1 and name(body[0]) == "heading" and re.search(r"fill in|below|enter the", json.dumps(body[0]), re.I): body = body[1:]
    kinds = {name(d) for d in body}
    if "form" in kinds: body = [d for d in body if not (name(d) in ("progress-ring", "gauge") and not C_num(d.get("value")))]
    if head:
        head["items"] = [x for x in head["items"] if isinstance(x, dict) and not re.search(r"chevron-?left|arrow-?left|^back$", str(x.get("icon", "")))]
        v = next((str(d.get("value")) for d in body if name(d) in ("balance", "stat-card") and d.get("value")), None)
        if v and v in str(head.get("text", "")): head.pop("text")
        if "success" in kinds and body and name(body[0]) == "success": head = None if not top else head
    for i, d in enumerate(body):
        if name(d) == "hero" and d.get("v", "cover") == "cover" and not (head and head.get("v") == "overlay" and i == 0) and not (not head and i == 0): d["v"] = "card"
        if name(d) == "card" and isinstance(d.get("items"), list) and d["items"] and not any(d.get(k) for k in ("title", "text", "img", "value", "badge")): d["c"] = "list"; d.pop("v", None)   # rows in a card that has no words of its own would be an empty box
        for x in d.get("items") if isinstance(d.get("items"), list) else []:
            if isinstance(x, dict) and x.get("value") and norm(x.get("text")) == norm(x["value"]): x.pop("text", None)
        if name(d) == "form" and isinstance(d.get("items"), list): d["items"] = [x for x in d["items"] if not isinstance(x, dict) or norm(TITLE(x))] or d["items"]
    bars = [d for d in foot if name(d) != "tab-bar"]
    # a floating button that says the same as the button at the bottom
    said = {norm(TITLE(b.get("button") if isinstance(b.get("button"), dict) else {"title": b.get("button")})) for b in bars if b.get("button")}
    body = [d for d in body if not (name(d) == "fab" and said and (norm(TITLE(d)) in said or not d.get("title")))]
    # the last big button belongs in the bar at the bottom, except above a tab bar
    is_btn = lambda d: name(d) == "button" and d.get("v", "primary") == "primary"
    if me in tabs:
        for b in bars:
            if name(b) == "button-bar" and b.get("button"): x = b["button"]; body.append({"c": "button", **(x if isinstance(x, dict) else {"title": x})})
        foot = [d for d in bars if name(d) not in ("button-bar", "chat-input", "keyboard")] + [{"c": "tab-bar", "items": [{"icon": tab_icon(n), "title": n, **({"on": True} if n == me else {"to": n})} for n in tabs]}]
        old = next((d for d in L if name(d) == "tab-bar"), None)   # keep the icons the model chose
        if old and isinstance(old.get("items"), list):
            ic = {norm(TITLE(x)): x.get("icon") for x in old["items"] if isinstance(x, dict)}
            for x in foot[-1]["items"]: x["icon"] = ic.get(norm(x["title"])) or x["icon"]
    else:
        foot = bars[-1:]
        if not foot and body and is_btn(body[-1]) and not lone & {"logo"}: x = body.pop(); foot = [{"c": "button-bar", "button": {k: v for k, v in x.items() if k in ("title", "icon", "to")}}]
        elif not foot and len(body) > 1 and name(body[-1]) == "button-row": x = body.pop(); foot = [{"c": "button-bar", **{k: x[k] for k in ("button", "button2", "items") if k in x}}]
        if foot and name(foot[0]) == "button-bar": body = [d for d in body if not (is_btn(d) and norm(TITLE(d)) == norm(TITLE(foot[0].get("button"))))]
        if foot and name(foot[0]) == "button-bar":
            for d in body:
                if isinstance(d.get("button"), (dict, str)) and norm(TITLE(d["button"])) == norm(TITLE(foot[0].get("button"))): d.pop("button")
        if not foot and s.get("main_action") and nxt and not any(name(d) in ("button", "button-row") for d in body) and not lone & {"call"}: foot = [{"c": "button-bar", "button": {"title": s["main_action"], "to": nxt}}]
    # the main button leads on
    b = foot[0].get("button") if foot and name(foot[0]) == "button-bar" else next((d for d in reversed(body) if is_btn(d)), None)
    if nxt and b is not None:
        if isinstance(b, str): foot[0]["button"] = b = {"title": b}
        if not b.get("to") or norm(b["to"]) == norm(me): b["to"] = nxt
    for d in body:
        for k in ("items", "lines"):
            if isinstance(d.get(k), list): d[k] = [x for x in d[k] if x not in (None, "", {})][:{"list": 7, "grid": 6, "carousel": 6, "gallery": 9}.get(name(d), 12)]
    def off(x):   # nothing opens the screen it is on
        if isinstance(x, dict):
            if isinstance(x.get("to"), str) and norm(x["to"]) == norm(me): x.pop("to")
            for v in x.values(): off(v)
        elif isinstance(x, list): [off(v) for v in x]
    out = [d for d in ([head] if head else []) + body + ([over] if over else []) + foot if d]; off([d for d in out if name(d) != "tab-bar"]); return out
SHOWN = {x for x in re.findall(r'"((?:[^"\\]|\\.){9,})"', EXAMPLES) if " " in x}
BAR = [5.2, 0, 7.1, 3.8, 0, 10.3, 0]   # the chart in the examples
UNIT = [("min", 4.3, r"\b\d+\s*(?:min|mins|minutes)\b", r"yoga|meditat|lesson|class|focus|sleep|breath|practice|timer|study|language"), ("$", 6.7, r"\$\s?\d", r"budget|spend|spent|expense|sales|revenue|income|saving|money|bill"),
        ("kcal", 61, r"\b\d[\d,]*\s*(?:kcal|cal|calories)\b", r"calorie|nutrition|diet|meal"), ("steps", 940, r"\b\d[\d,]*\s*steps\b", r"\bsteps\b|pedometer"), ("pages", 5.4, r"\b\d+\s*pages\b", r"\bread|book"),
        ("ml", 260, r"\b\d+\s*(?:ml|glasses)\b", r"water|hydrat"), ("km", 1.3, r"\b\d[\d.]*\s*km\b", r"\brun|walk|hik|cycl|bike|trail")]


def own_numbers(d, text):
    """The model sometimes copies the example chart with its kilometres. Then the bars get the unit of this app."""
    I = d.get("items"); V = [x.get("value") for x in I if isinstance(x, dict)] if isinstance(I, list) else []
    if name(d) not in ("bar-chart", "line-chart") or V != BAR[:len(V)] or len(V) < 4: return d
    text = text.lower().replace("26.4 km", ""); seen = [(len(re.findall(a, text)), len(re.findall(w, text)), u, k) for u, k, a, w in UNIT]; best = max(seen, key=lambda s: (s[0], s[1]))
    if not best[0] and not best[1]: return {k: v for k, v in d.items() if k not in ("value", "badge")}
    u, k = best[2:]; one = lambda v: round(v * k, 1) if u == "km" else int(round(v * k)); I = [{**x, "value": one(x["value"])} for x in I]; n = round(sum(x["value"] for x in I), 1); n = f"{n:,}"
    return {**d, "items": I, "value": "$" + n if u == "$" else f"{n} {u}"}


def own_words(new, old=()):
    """Take out sentences that were only copied from the examples in the prompt."""
    was = json.dumps(old, ensure_ascii=False)
    def f(x):
        if isinstance(x, dict) and x.get("c"): x = own_numbers(x, was)
        if isinstance(x, dict): return {k: f(v) for k, v in x.items() if not (isinstance(v, str) and v in SHOWN and v not in was and k in ("text", "badge", "hint"))}
        return [f(v) for v in x] if isinstance(x, list) else x
    return f(new)
# ---- from clean to crowded: what the person set with the slider (brand.much, 1 to 5; 3 is the usual)
MUCH = {1: ("very calm pages with a lot of empty space", 1, 2, 3), 2: ("calm pages", 2, 3, 4), 4: ("full pages that show a lot at once", 5, 7, 6), 5: ("very full pages, everything at a glance, like a tool for experts", 6, 9, 8)}
def level(brand):
    try: return max(1, min(5, int((brand or {}).get("much") or 3)))
    except (TypeError, ValueError): return 3
def much(brand):
    m = MUCH.get(level(brand)); return f"\nThe person wants {m[0]}: {m[1]} to {m[2]} components in the content, not counting the bars, and " + (f"at most {m[3]} rows in a list. Leave out everything this page can do without." if level(brand) < 3 else f"{m[3] - 2} to {m[3]} rows in a list. Use compact components: small numbers next to each other, tables, chips, lists with a second line.") if m else ""
BARS = ("nav-bar", "tab-bar", "button-bar", "button", "button-row", "chat-input", "fab", "sheet", "dialog")
def lacks(L, brand):
    """How many components a full page still needs."""
    m = MUCH.get(level(brand)); body = [d for d in L or [] if name(d) not in BARS + ("heading", "divider", "spacer")]
    return max(0, m[1] - len(body)) if m and level(brand) > 3 and body and not any(name(d) in BIG | {"chat", "player", "code-input", "form", "article"} for d in body) else 0
def fuller(llm, q, L, n, on=None):
    """A full page that came out half empty: the writer adds small components that the page does not have yet. They stand above the bars."""
    have = {name(d) for d in L}; ask = q.replace("\nWrite the components now, one JSON object per line.", "") + "\n\nOn the page already:\n" + "\n".join(json.dumps({k: v for k, v in d.items() if k in ("c", "title", "text")}, ensure_ascii=False)[:160] for d in L) + f"\n\nIt is still too empty. Write {n} more compact components that say something new about this page: stats, chips, a table, a small chart, a list with a second line. No pictures, no bars, no buttons, nothing that is there already. One JSON object per line."
    N = [d for d in own_words(read(llm.text(HOW + catalogue()[0] + EXAMPLES, ask, WRITER, '{"c":"', 700, .5, until=lambda t: t.count("\n") >= n + 1, keep="kit")), q) if isinstance(d, dict)]; out = []
    for d in N:
        if name(d) in have or name(d) in BARS or name(d) in BIG or name(d) in ("heading", "divider", "spacer", "text") or d.get("img") or not (d.get("items") or d.get("value") or d.get("title")): continue
        have.add(name(d)); out.append(d)
    at = len(L)
    while at and name(L[at - 1]) in BARS and name(L[at - 1]) != "nav-bar": at -= 1
    return L[:at] + out[:n] + L[at:]
def press(L):
    """A button says what it does, not how to press it: "Tap a path to see the tides" -> "See the tides"."""
    def say(v):
        t = TITLE(v); m = re.match(r"(?:tap|press|click|touch)\b.*?\bto\s+(\w.{3,})$", t, re.I) if len(t) > 22 else None
        if not m: return v
        t = m[1][:1].upper() + m[1][1:].rstrip("."); return {**v, "title": t} if isinstance(v, dict) else t
    return [{**d, **{k: say(d[k]) for k in ("title", "button", "button2") if d.get(k) and (k != "title" or name(d) in ("button", "button-bar"))}} for d in L]
def amount(L, brand):
    """Clean pages stay clean, whatever the model wrote: what matters least goes."""
    m = MUCH.get(level(brand))
    if not L or not m or level(brand) > 3: return L
    body = [d for d in L if name(d) not in BARS]; over = len(body) - m[2]
    weak = ("divider", "spacer", "text", "chips", "banner", "promo", "stats", "quote", "note", "link", "carousel", "category-grid", "avatars", "heading"); order = sorted(range(1, len(body)), key=lambda i: (0 if name(body[i]) in weak else 1, -i)) if over > 0 else []
    drop = {id(body[i]) for i in order[:max(0, over)]}; L = [d for d in L if id(d) not in drop]
    while any(name(a) == "heading" and (n + 1 == len(L) or name(L[n + 1]) in ("tab-bar", "button-bar", "heading")) for n, a in enumerate(L)): L.pop(next(n for n, a in enumerate(L) if name(a) == "heading" and (n + 1 == len(L) or name(L[n + 1]) in ("tab-bar", "button-bar", "heading"))))
    return [{**d, "items": d["items"][:m[3]]} if isinstance(d.get("items"), list) and re.search(r"^(list|table|timeline|agenda|own-)", name(d)) and len(d["items"]) > m[3] else d for d in L]
def thin(L, zone=None): return sum(1 for d in L if name(d) not in ("nav-bar", "tab-bar", "button-bar", "divider", "spacer", "text", "heading", "button")) < 2 and not any(name(d) in BIG | {"chat", "player", "timer", "code-input", "quiz", "flash-card", "form", "article", "field", "switch-list", "choice-list", "search-bar", "stepper", "text-area", "date-picker"} for d in L)
STOP = set("the a an and or of to for with in on at by from as is are be it its this that their your you user users people person page screen app see sees show shows open opens tap taps tapping can will what when where which then than each one two all new main button list text label title input field primary simple small large first last before after into out over more them they have has not no".split())
stems = lambda t: {re.sub(r"(ing|ies|es|s|ed|y|e)$", "", w) for w in re.findall(r"[a-z]{4,}", str(t).lower()) if w not in STOP}
def job_words(s, app="", about="", facts=(), extra=""):
    """What this page is about, and what the app is about."""
    return stems(" ".join([s.get("name", ""), s.get("purpose") or "", *map(str, s.get("shows") or []), s.get("main_action") or ""])), stems(" ".join([app, about or "", *map(str, facts or ())]))
def fits(L, s, job):
    """0 to 1: how much a screen is about its page. A wallet is not an answer to "collect the email address"."""
    page, whole = job; t = stems(re.sub(r'"(?:c|v|to|icon)": ?"[^"]*"', "", json.dumps(L, ensure_ascii=False)))
    if not page: return 1
    return min(1, len(page & t) / max(1, min(6, len(page))) + .5 * min(1, len(whole & t) / 5))

# ---- changing what is there
EDIT = """
You now change an existing screen. Return only the lines that change:
{"do":"replace","n":3,"c":"list","title":"Nearby","items":[...]} changes component 3. Write only the fields that change; the others stay. A list is written completely, with the items that stay. A field set to null is taken away. Another "c" turns it into that component
{"do":"after","n":3,"c":"stats","items":[...]} adds a component after component 3 (n 0 adds it at the top)
{"do":"remove","n":3} takes the whole component 3 out. Never use it for one thing in a component: set that field to null instead, as in {"do":"replace","n":3,"badge":null}
Any component may also have "style" with one or more of: "tint" (a colour as #hex for this component only), "buttons" (how big its buttons are: "small" is low and only as wide as the words, "medium", or "full" for the whole width), "size" (0.8 to 1.4, only the size of the words), "pad" (space inside in pixels, always a number: 16 is normal, 8 is tight, 24 is airy), "gap" (space between its items in pixels: 12 is normal, 24 is airy), "radius" (pixels), "align" ("left" or "center"), "back" ("none", "surface", "soft", "brand", "dark"), as in {"do":"replace","n":2,"style":{"tint":"#2f7d4f","size":1.2}} or, for buttons that are too big, {"do":"replace","n":4,"style":{"buttons":"small"}}. Use it only when the request is about looks.
Keep all words and numbers that the request does not mention. Never use words from the examples above."""
SIZES = {"small": "small", "smaller": "small", "compact": "small", "tiny": "small", "mini": "small", "narrow": "small", "medium": "medium", "regular": "medium", "full": "full", "full width": "full", "wide": "full", "large": "full", "big": "full"}
def buttons(d):
    """The words on the buttons of a component."""
    if not isinstance(d, dict): return []
    if name(d) in ("button", "split-button"): return [TITLE(d.get("title")) or "without words"]
    return [TITLE(d[k]) for k in ("button", "button2") if TITLE(d.get(k))]
def with_buttons(L, what="component"):
    """Which part holds which button. Without this line the small model looks for them in the wrong parts."""
    B = [f"{what} {i + 1} " + " and ".join(f'"{b}"' for b in buttons(d)) for i, d in enumerate(L) if buttons(d)]; return "\nButtons: " + ", ".join(B) + ".\n" if B else ""
def size_of(d): return (re.search(r"--btn:\s*(\w+)", str((d.get("_s") or {}).get("", ""))) or ["", ""])[1]
def sized(old, new):
    """Only the size of the buttons is another one: said with their words."""
    same = lambda d: {k: v for k, v in d.items() if k != "_s"}; z = size_of(new); off = lambda d: re.sub(r"--btn:\s*\w+;?", "", str((d.get("_s") or {}).get("", ""))).strip("; ")
    if not z or z == size_of(old) or same(old) != same(new) or off(old) != off(new): return ""
    B = buttons(new); return f"The button{'s' if len(B) > 1 else ''} {' and '.join(f'“{b[:40]}”' for b in B)} {'are' if len(B) > 1 else 'is'} now {SAID[z]}." if B else ""
SAID = {"small": "small, only as wide as the words", "medium": "medium-sized", "full": "as wide as the part it is in"}
WAYS = {"--primary": "colour", "--tz": "text size", "padding": "space inside", "border-radius": "corners", "text-align": "alignment", "--lg": "space between the items", "background": "background", "--btn": "size of the buttons"}
def fewer(old, new):
    """The rows that are gone, when that is all that changed in a list."""
    a, b = ([x for x in d.get("items") or []] for d in (old, new)); T = lambda L: [TITLE(x) for x in L]
    return [t for t in T(a) if t and t not in T(b)] if len(b) < len(a) and all(t in T(a) for t in T(b)) and len(a) - len(b) == len([t for t in T(a) if t and t not in T(b)]) else []
def looked(old, new):
    """What is another one about the look of a component, in words."""
    css = lambda d: {k.strip(): v.strip() for k, v in (x.split(":", 1) for x in str((d.get("_s") or {}).get("", "")).split(";") if ":" in x)}; a, b = css(old), css(new); return [w for k, w in WAYS.items() if a.get(k) != b.get(k)]
def meant(d, old=None):
    """A look that was written in the wrong place: inside the button, in a row, beside the style, or as one word."""
    I = d.get("items")
    if old is not None and not old.get("items") and isinstance(I, list) and len(I) == 1 and isinstance(I[0], dict) and TITLE(old.get("title")) and norm(TITLE(I[0].get("title"))) == norm(TITLE(old["title"])):   # the whole component again, wrapped into a list
        d = {**{k: v for k, v in I[0].items() if k not in ("c", "on")}, **{k: v for k, v in d.items() if k != "items"}}
    st = d.get("style"); st = dict(st) if isinstance(st, dict) else {"buttons": SIZES[st.lower()]} if isinstance(st, str) and st.lower() in SIZES else {}
    for k in ("button", "button2"):
        b = d.get(k)
        if not isinstance(b, dict) or not {"style", "size"} & set(b): continue
        b = dict(b); s = b.pop("style", None); z = b.pop("size", None); z = s.get("buttons", s.get("size", z)) if isinstance(s, dict) else s if isinstance(s, str) else z
        n = C_num(z) if re.search(r"\d", str(z)) else 0; w = SIZES.get(str(z).lower()) or ("small" if 0 < n < 1 else "full" if 1 < n < 3 else None)
        if w: st.setdefault("buttons", w)
        d[k] = b
        if not b: d.pop(k)
    for k in ("size", "tint", "radius", "pad", "gap", "buttons", "align"):
        if d.get("do") == "replace" and k in d: st.setdefault(k, d.pop(k))
    for x in d["items"] if isinstance(d.get("items"), list) else []:   # a row has no look of its own: a colour meant for it colours the part
        s = x.pop("style", None) if isinstance(x, dict) else None
        if isinstance(s, dict) and "tint" not in st and (c := hexed(s.get("tint") or s.get("back") or s.get("color"))): st["tint"] = c
    if "tint" in st: st["tint"] = hexed(st["tint"]) or st["tint"]
    if st: d["style"] = st
    else: d.pop("style", None)
    return d
def hexed(v):
    """"green" -> #2f9e44"""
    v = str(v or "").strip().lower(); return v if re.match(r"^#[0-9a-f]{6}$", v) else HD.NICE.get(v)
def change(llm, ask, L, app="", about="", me="", target=None, part="", names=(), on=None, rules=""):
    """ask + components of the screen -> list of {do, n, ...}. `target` is the number of the selected component."""
    cat, _ = catalogue(); show = "\n".join(f"{i + 1}. {json.dumps(slim(d), ensure_ascii=False, separators=(',', ':'))}" for i, d in enumerate(L))
    q = f"App: {app}, {A.app_kind(about)}. Screen: {me}." + (f"\nScreens that exist, for \"to\": {', '.join(names)}." if names else "") + f"\n\nThe components of this screen now:\n{show}\n" + with_buttons(L) + EDIT + rules + (f"\n\nThe person selected component {target}" + (f", in it this part: {part}" if part else "") + ". The request is about that." if target else "") + f"\n\nRequest: {ask}\n\nThe lines that change:"
    t = llm.text(HOW + cat + EXAMPLES, q, WRITER, '{"do":"', 1400, 0.2, until=lambda s: s.endswith("\n\n") or s.count("\n") > 12, on=on, keep="kit"); return ops(t, L, target)
def ops(t, L, target=None):
    """The lines of an answer -> the changes that make sense for these components."""
    out = []
    for x in t.split("\n"):
        d = None
        for f in (x.strip(), close(x.strip())):
            try: d = json.loads(f); break
            except Exception: pass
        if isinstance(d, dict) and isinstance(d.get("c"), dict): x = d.pop("c"); d = {**x, **d, "c": x.get("c") or x.get("component")}
        if isinstance(d, dict) and d.get("do") == "style":   # meant as a change of the look only
            st = d.get("style") if isinstance(d.get("style"), dict) else {k: d[k] for k in ("tint", "buttons", "size", "pad", "gap", "radius", "align", "back") if k in d}
            if st: d = {"do": "replace", "n": d.get("n", target or 0), "style": st}
        if not isinstance(d, dict) or d.get("do") not in ("replace", "after", "remove"): continue
        try: n = int(d.get("n", target or 0))
        except Exception: continue
        if d["do"] != "after" and not 1 <= n <= len(L): continue
        if d["do"] != "remove": d = meant(d, L[n - 1] if d["do"] == "replace" else None)
        if d["do"] != "remove" and not d.get("c"):
            if d["do"] == "replace": d["c"] = L[n - 1]["c"]
            else: continue
        if d["do"] == "replace" and name(d) == name(L[n - 1]) == "button" and isinstance(d.get("button"), dict):   # the button is the part itself
            b = d.pop("button"); d = {**d, **{k: v for k, v in b.items() if k in ("title", "icon", "to") and k not in d}}
        d["n"] = max(0, min(n, len(L))); out.append(own_words(d, L))
    return out
def apply(L, ops, at=0):
    """Carry the changes out. Numbers count in the old list, so they are used from the bottom up. What was made by hand stays."""
    if not ops: return None
    out = list(L)
    for o in sorted(ops, key=lambda o: -o["n"]):
        n = o["n"]; d = {k: v for k, v in o.items() if k not in ("do", "n")}; st = d.pop("style", None)
        if o["do"] == "remove": out.pop(n - 1); continue
        if o["do"] == "replace":
            old = L[n - 1]; same = name(old) == name(d); d = {**keep_pics(old, d)}
            if same and name(old) in ("draw", "frame"): d = {k: v for k, v in d.items() if k in ("c", "title", "to")}   # what was drawn by hand keeps its place, shape and children
            if same or not set(d) - {"c", "v", "style"}: d = {**{k: v for k, v in old.items() if k != "v" or same}, **d}
            else: d = {**{k: v for k, v in old.items() if k in ("title", "text", "items", "img", "button", "value", "action")}, **d}
            d = {k: v for k, v in d.items() if v is not None}
            for k in ("_s", "_x", "_name", "_k", "_hide"):
                if k in old: d[k] = json.loads(json.dumps(old[k]))
        if isinstance(st, dict):
            d["_s"] = {**d.get("_s", {}), "": looks(st, d.get("_s", {}).get("", ""))}
            if st.get("buttons"): d["_s"] = {k: ";".join(x for x in v.split(";") if x.strip() and not re.match(r"\s*(min-height|height|width|flex|align-self|margin-\w+|padding[\w-]*|font-size)\s*:", x)) if k.startswith("h:") else v for k, v in d["_s"].items()}   # a size given by hand to one button would hide it
        if o["do"] == "replace": out[n - 1] = d
        else: out.insert(max(n, 1) if out and name(out[0]) == "nav-bar" else n, d)
    return out
def keep_pics(old, new):
    """A picture that is still about the same thing keeps its photo."""
    have = {}
    def walk(x, f):
        if isinstance(x, dict): f(x); [walk(v, f) for k, v in x.items() if k != "_s"]
        elif isinstance(x, list): [walk(v, f) for v in x]
    def see(x):
        i = x.get("img")
        if isinstance(i, dict) and i.get("src"): have[norm(i.get("q"))] = i; have.setdefault("t:" + norm(TITLE(x)), i)
    def give(x):
        i = x.get("img")
        if i is True or i == "": x["img"] = have.get("t:" + norm(TITLE(x)), "")
        elif isinstance(i, str) and norm(i) in have: x["img"] = have[norm(i)]
        elif i is None and "img" not in x and "t:" + norm(TITLE(x)) in have and TITLE(x): x["img"] = have["t:" + norm(TITLE(x))]
    walk(old, see); new = json.loads(json.dumps(new)); walk(new, give); return new
def looks(st, old=""):
    """A few safe style words -> CSS on the component itself."""
    css = dict(x.split(":", 1) for x in old.split(";") if ":" in x); css = {k.strip(): v.strip() for k, v in css.items()}; px = lambda v, a, b: f"{max(a, min(b, C_num(v))):g}px"
    if re.match(r"^#[0-9a-fA-F]{6}$", str(st.get("tint", ""))): c = st["tint"]; css.update({"--primary": c, "--link": c, "--soft": f"color-mix(in srgb,{c} 16%,var(--surface))", "--onp": "#fff" if lum(c) < .36 else "#111"})
    if str(st.get("buttons", "")).lower() in SIZES: css["--btn"] = SIZES[str(st["buttons"]).lower()]
    if st.get("size"): css["--tz"] = f"{max(.8, min(1.4, C_num(st['size']))):g}"
    if st.get("pad") is not None: css["padding"] = px(st["pad"], 0, 48)
    if st.get("gap") is not None: css["--lg"] = px(st["gap"], 0, 64)
    if st.get("radius") is not None: css["border-radius"] = px(st["radius"], 0, 48); css["--rc"] = css["border-radius"]
    if st.get("align") in ("left", "center"): css["text-align"] = st["align"]
    b = {"none": "transparent", "surface": "var(--surface)", "soft": "var(--soft)", "brand": "var(--primary)", "dark": "#15161a"}.get(str(st.get("back")))
    if b: css["background"] = b; css["color"] = {"brand": "var(--onp)", "dark": "#fff"}.get(st["back"], css.get("color", "inherit"))
    return ";".join(f"{k}:{v}" for k, v in css.items())
def lum(c): r, g, b = (((int(c[i:i + 2], 16) / 255) + .055) / 1.055 for i in (1, 3, 5)); return .2126 * r ** 2.4 + .7152 * g ** 2.4 + .0722 * b ** 2.4
def state(L, kind, title, text, button, icon):
    """The empty, loading, error or offline version of a screen, from the same library."""
    _, zone = catalogue(); z = lambda d: zone.get(name(d), "body"); head = [d for d in L if z(d) == "head"][:1]; foot = [d for d in L if name(d) == "tab-bar"]; body = [d for d in L if z(d) == "body"]
    if kind == "loading":
        many = any(name(d) in ("grid", "carousel", "gallery", "category-grid") for d in body); return head + [{"c": "skeleton", "v": "cards" if many else "list"}] + foot
    if kind == "offline": return head + [{"c": "offline", "title": title, "text": text}] + body + [d for d in L if z(d) == "foot"]
    keep = [d for d in body if name(d) in ("search-bar", "tabs", "chips", "date-strip")][:1] if kind == "empty" else []
    return head + keep + [{"c": "empty", "icon": icon if kind == "empty" and icon not in ("grid", "home", "plus") else "sparkles" if kind == "empty" else "warning", "title": title, "text": text, "button": {"title": button}}] + foot
def slim(d):
    """Without the hand-made styles and picture addresses the model does not need."""
    if isinstance(d, dict): return {k: (v.get("q") or True if k == "img" and isinstance(v, dict) else slim(v)) for k, v in d.items() if k[0] != "_"}
    return [slim(x) for x in d] if isinstance(d, list) else d

BODY = "Inter|Figtree|Sora|Nunito Sans|DM Sans|Plus Jakarta Sans|Manrope|Outfit|Rubik|Quicksand|Space Grotesk|Archivo|Source Serif 4|JetBrains Mono".split("|"); HEADS = "Fraunces|Playfair Display|Bricolage Grotesque|Lora|Space Grotesk|Archivo".split("|")
STYLE_SYS = "You are Dizzy, a senior brand and interface designer. You turn a few words about a look into settings. You answer in JSON only."
def styles(llm, words, app, about, looks, n=4):
    """Words about a look -> n directions. Each starts from a ready style and changes its settings."""
    q = (f"App: {app or 'an app'}, {A.app_kind(about or 'not described yet')}.\nThe person describes the look they want: \"{words or 'surprise me with what fits this app'}\"\n\nReady styles:\n" + "\n".join(f"{l['id']}: {l['name']} ({l['say']})" for l in looks) +
         f"\n\nGive {n} clearly different directions that all answer the description, the best one first. For each: \"base\" one ready style id (each base only once), \"name\" 2 or 3 words, \"why\" one short sentence, \"primary\" the main colour as #hex (a colour named in the description must be used), \"dark\" true or false, \"corner\" 0 to 28, "
         '"font" one of Inter, Figtree, Sora, Nunito Sans, DM Sans, Plus Jakarta Sans, Manrope, Outfit, Rubik, Quicksand, Space Grotesk, Archivo, Source Serif 4, JetBrains Mono, "heading" the same or one of Fraunces, Playfair Display, Bricolage Grotesque, Lora, Space Grotesk, Archivo.\nReturn ONLY JSON: {"directions": [{...}]}')
    d = llm.json(STYLE_SYS, q, None, 150 * n + 100, temp=.4) or {}; ids = {l["id"] for l in looks}; out = []
    for x in d.get("directions") or []:
        if not isinstance(x, dict): continue
        x["base"] = x.get("base") if x.get("base") in ids else looks[min(len(out), len(looks) - 1)]["id"]; p = str(x.get("primary", ""))
        x["dark"] = x.get("dark") in (True, "true")
        if not re.match(r"^#[0-9a-fA-F]{6}$", p): x.pop("primary", None)
        elif not x["dark"] and lum(p) > .3:   # too pale for buttons on a light screen: the same colour, deeper
            while lum(p) > .2: p = "#" + "".join(f"{int(int(p[i:i + 2], 16) * .94):02x}" for i in (1, 3, 5))
            x["primary"] = p
        if x.get("font") not in BODY: x.update({"heading": x["font"]} if x.get("font") in HEADS and not x.get("heading") else {}); x.pop("font", None)
        if x.get("heading") not in BODY + HEADS: x.pop("heading", None)
        try: x["corner"] = max(0, min(28, int(x.get("corner"))))
        except Exception: x.pop("corner", None)
        out.append({k: x[k] for k in ("base", "name", "why", "primary", "dark", "corner", "font", "heading") if k in x})
    return out[:n]
