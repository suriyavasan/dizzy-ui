"""Parts invented for one app. The agent looks at the subject and says what people really want to see there (a starter that rises, a bed of soil in layers, a hike with its stops);
a living shape (prototype/kit/made.js) draws it. The model never draws, it chooses, names and fills, and that a small model does well too.
A part goes into brand.own like every made-to-order part, so it can be used, edited and coloured everywhere."""
import json, re, zlib
import agents as A, parts as PT
ONE = A.ONE
# shape: forms, what it says, what the data means, fewest and most items
SHAPES = {
 "vessel": ("jar bottle glass pot tank bag drop heart bowl backpack", "something that fills up or runs out", "level = how full; items = 0 to 3 marks on its side, each with title and level", 0, 4),
 "ring": ("ring flower sun clock", "a share of a goal, or a day with its parts (clock), or 4 to 7 sides of one thing (flower)", "level = how far; items = the parts, each with title, value and level", 0, 8),
 "path": ("road river rope ridge stairs metro", "a way with stops, one after the other", "items = the stops in order, with title and value; on = where people are now; ridge: level = height", 3, 6),
 "layers": ("earth cake sandwich sea", "things that lie on top of each other", "items = the layers from top to bottom, with title, value and level = thickness", 3, 6),
 "arc": ("sun moon tide", "something that rises and sets during a day or a night", "level = how much has passed; exactly 2 items: what starts it and what ends it, by their real names, with the time as value", 2, 2),
 "plots": ("seats beds hive shelf parking", "places that are taken, free or yours", "level = how many are taken; items = Yours, Taken, Free with their numbers, on = yours", 2, 3),
 "pattern": ("dots blocks frets knit", "a rhythm, a tab, a stitch or a weekly habit as a grid", "items = the rows with title and text; text is a row of x and - such as x--x--x-", 2, 5),
 "plant": ("sprout tree cactus vine", "something that grows step by step", "level = how tall; items = the steps with title and value, on = reached", 2, 5),
 "orbit": ("rings web solar", "who or what is close and what is far", "value = the middle; items = title, value, level = distance", 3, 7),
 "scales": ("scales seesaw tug", "two sides against each other", "exactly 2 items with title, value and level = weight", 2, 2),
 "gauge": ("thermometer ruler mast", "one measured value and what it means", "level = the value; items = the zones with title, value and level = where, on = now", 2, 4),
 "pile": ("books stones coins plates boxes", "a stack that is worked off or saved up", "items = from top to bottom with title and value, level = size, on = next", 3, 6),
 "stamps": ("stamps coins patches shells", "a collection with gaps", "items = title and icon, on = already there", 4, 6),
 "hang": ("cards flags bulbs keys", "days or things in a row on a line", "items = title, value and icon, on = today", 3, 5),
 "slices": ("pizza pie orange plate", "one whole that is shared", "items = title, value and level = size, on = yours", 2, 7),
 "bubbles": ("round drops pebbles", "many things of different weight", "items = title, value and level = size", 3, 7),
 "stars": ("stars", "nights or tries that make a figure together", "items = title and value, on = done", 4, 7),
 "wave": ("breath voice sea", "breathing, sound or swell", "level = how much has passed; items = 0 to 3 words under it", 0, 3),
 "fan": ("cards swatches tickets", "a few choices in the hand", "items = title, value and icon, on = the chosen one", 3, 5),
 "rooms": ("house train boat", "rooms or places inside something", "items = title, value and icon, on = in use", 3, 6),
 "shelf": ("jars bottles books pots", "a stock of several things, each more or less full", "items = title, value and level = how full, on = needs attention", 3, 8),
 "lanes": ("track pool road", "people or things on their way to one goal", "items = title, value and level = how far, on = you", 2, 6),
 "beads": ("beads tiles steps", "days or tries in a row", "count = all of them, level = how many are done; items = 0 to 3 numbers under it", 0, 4)}
FORM = {f: s for s, (F, *_) in SHAPES.items() for f in F.split()}   # a form named in place of its shape
FORM |= {"cards": "fan", "coins": "pile", "books": "shelf", "ring": "ring", "shelf": "shelf", "road": "path", "seats": "plots"}
def shape_lines(): return "\n".join(f"- {k} ({', '.join(v[0].split())}): {v[1]}. {v[2]}." for k, v in SHAPES.items())
SYS = "You are a senior product designer who invents the one part of an app that people remember. You look for it in the subject: what these people hold in their hands, watch and wait for. You answer with one JSON object and nothing else."
ASK = """App: {app}. {about}
{more}
Invent {n} parts that exist only in this app. Each one shows what people of this app care about most as a thing from their own world, not as a chart, a card or a list. Somebody who sees it knows at once which app this is.

The drawing is done for you. You choose the shape and fill it with real content. The shapes, each with its forms in brackets:
{shapes}

Rules:
- Start from the subject: first the thing people look at, then the shape that is closest to it. Do not take a shape only because it is pretty.
- Every part has another shape and answers another question of the user.
- The first part is the most important one: it belongs on the home page.
- name: 2 or 3 words, a thing from this subject. shows: one sentence under 18 words, what people read from it.
- title: under 24 letters. value: the one number with its unit, or the one word, that counts, under 11 letters, or "". text: under 30 letters.
- items: title under 15 letters, value under 9 letters. Real names, real numbers that fit together. level is a number from 0 to 100. icon is one simple English word.
- No part for settings, sign-in or payment.{skip}

Return ONLY this JSON:
{{"parts": [{{"name": "", "shape": "one of the shapes", "form": "one of its forms", "shows": "", "title": "", "value": "", "text": "", "level": 0, "items": [{{"title": "", "value": "", "level": 0, "icon": "", "on": false}}]}}]}}"""
def ask(app, about, more="", n=6, skip=()):
    return ASK.format(app=app, about=re.sub(r"\s+", " ", about or "").strip()[:1500], more=(more.strip() + "\n") if more else "", n=n, shapes=shape_lines(), skip=("\n- The person has already seen these and wants others: " + "; ".join(map(str, skip)) + ". Use other shapes too.") if skip else "")
def said(answers, direction):
    """What onboarding found out, short."""
    L = [f"{a.get('q')} {a.get('a')}" for a in answers or [] if isinstance(a, dict) and a.get("a")] if isinstance(answers, list) else []; d = direction or {}
    return "\n".join(x for x in ("What the person said: " + "; ".join(L)[:900] if L else "", f"Idea of the design: {d.get('idea')}" if d.get("idea") else "", f"What people should remember: {d.get('signature')}" if d.get("signature") else "") if x)
ONE_ASK = """App: {app}. {about}
Fill one part for it: "{name}". It shows: {shows}

The drawing is done for you. You choose the shape and fill it with real content. The shapes, each with its forms in brackets:
{shapes}

If none of the shapes looks like this thing, answer {{"parts": []}}. A guitar fretboard is a pattern with the form frets. A chess board, a tooth chart, a floor plan or a family tree is none of them.
Otherwise return ONLY this JSON, with title under 24 letters, value under 11 letters, items with title under 15 and value under 9 letters:
{{"parts": [{{"name": "{name}", "shape": "", "form": "", "shows": "", "title": "", "value": "", "text": "", "level": 0, "items": [{{"title": "", "value": "", "level": 0, "icon": "", "on": false}}]}}]}}"""
def one_ask(app, about, need): return ONE_ASK.format(app=app, about=A.app_kind(about), name=need["name"], shows=need["shows"], shapes=shape_lines())

def cut(v, n):
    """Short enough for its place in the drawing, never in the middle of a word."""
    s = ONE(v if not isinstance(v, (list, dict)) else "", 200) or ""
    if len(s) <= n: return s
    s = s[:n + 1].rsplit(" ", 1)[0] if " " in s[:n + 1] else s[:n]; return re.sub(r"(?:[\s,;:(–-]|\b(?:and|or|of|the|a|to|in|for|with|at))+$", "", s)
def pct(v):
    m = re.search(r"-?\d+(?:\.\d+)?", str(v)) if v is not None and not isinstance(v, bool) else None; return max(0, min(100, round(float(m[0])))) if m else None
def item(x, shape):
    if isinstance(x, str): x = {"title": x}
    if not isinstance(x, dict): return None
    d = {"title": cut(x.get("title") or x.get("name"), 22), "value": cut(x.get("value"), 13), "icon": cut(x.get("icon"), 18).lower()}
    d["text"] = (m[0] if (m := re.search(r"[xX.\-_oO|\s]{3,30}", str(x.get("text") or x.get("value") or ""))) else "").replace("|", "").replace(" ", "") if shape == "pattern" else cut(x.get("text"), 32)
    if shape == "pattern": d["value"] = ""
    d = {k: v for k, v in d.items() if v}; l = pct(x.get("level"))
    if l is not None: d["level"] = l
    if x.get("on") in (True, "true", 1) or shape == "stamps" and x.get("on") in (False, "false", 0) or shape == "plant" and "on" in x: d["on"] = x.get("on") in (True, "true", 1)
    return d if d.get("title") else None
def look(app):
    """The ground the parts stand on and the way they are drawn: one choice for a whole app, another one for the next app."""
    h = zlib.crc32(str(app).strip().lower().encode()); return {"ground": ["stage", "poster", "stage", "poster", "stage", "poster", "panel"][h % 7], "ink": ["solid", "cut", "solid", "line"][h // 7 % 4]}
def tidy(v, app="", have=(), most=6, twice=False):
    """The answer -> parts for brand.own. A shape is used once, a part without enough content is left out."""
    L = v.get("parts") if isinstance(v, dict) else v if isinstance(v, list) else None; out = []; used = set(); names = {h.lower() for h in have}
    for x in L if isinstance(L, list) else []:
        if not isinstance(x, dict): continue
        s = re.sub(r"[^a-z]", "", str(x.get("shape") or "").lower().split("(")[0]); f = re.sub(r"[^a-z]", "", str(x.get("form") or "").lower())
        if s not in SHAPES: f, s = (s, FORM.get(s)) if s in FORM else (f, FORM.get(f))
        if not s or s in used and not twice: continue
        F = SHAPES[s][0].split(); f = f if f in F else next((g for g in F if g.rstrip("s") == f.rstrip("s")), F[0]); lo, hi = SHAPES[s][3:]
        n = cut(re.sub(r"^(?:the|a|an|your|my)\s+", "", str(x.get("name") or x.get("title") or ""), flags=re.I), 32); slug = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")[:34]
        I = [i for i in (item(i, s) for i in (x.get("items") if isinstance(x.get("items"), list) else [])) if i][:hi]
        if len(slug) < 3 or n.lower() in names or len(I) < lo or s == "pattern" and sum(len(i.get("text", "")) > 2 for i in I) < 2: continue
        if s in ("arc", "scales"): [i.pop("on", None) for i in I]
        on = [i for i in I if i.get("on")]
        if s in ("path", "fan", "hang", "gauge", "pile", "slices", "arc") and len(on) > 1: [i.pop("on") for i in on[1:]] if s != "path" else [i.pop("on") for i in on[:-1]]
        d = {"title": cut(x.get("title"), 28) or n, "value": cut(x.get("value"), 13), "text": cut(x.get("text"), 40), "badge": cut(x.get("badge"), 14)}; d = {k: w for k, w in d.items() if w}
        l = pct(x.get("level"))
        if l is not None: d["level"] = l
        if s == "beads": d["count"] = max(5, min(42, int(re.search(r"\d+", str(x.get("count") or (re.search(r"(?:of|/)\s*(\d+)", str(x.get("value"))) or ["", "21"])[1]) or "21")[0])))
        if s == "beads" and 1 <= (d.get("level") or 0) <= d["count"] and "%" not in str(x.get("level")) and d["level"] * d["count"] < 100: d["level"] = round(100 * d["level"] / d["count"])   # "2" of 21 is how many are done, not two percent
        if s != "pattern":   # a rhythm written in signs means nothing on another shape
            for i in (d, *I):
                if re.fullmatch(r"[x.o\-_ ]*(?:x-|-x|--|\.\.)[x.o\-_ ]*", str(i.get("text", "")), re.I): i.pop("text")
        if I: d["items"] = I
        if len(d) < 2: continue
        names.add(n.lower()); used.add(s)
        out.append({"c": "own-" + slug, "title": n[:1].upper() + n[1:], "use": ONE(x.get("shows"), 150) or n, "say": " ".join(dict.fromkeys(re.findall(r"[a-z]{4,}", (n + " " + str(x.get("shows") or "")).lower())))[:120], "demo": d, "shape": s, "form": f, **look(app)})
        if len(out) >= most: break
    return out

# ---- which page gets which part
STANDARD = re.compile(r"\b(settings?|preferences|profile|account|sign|log ?in|register|password|payment|checkout|pay|edit|add|new|create|permission|notifications?|alerts?|terms|help|support|chat|messages?|search|filter|welcome|onboarding|intro|splash|confirm\w*|success|done|error)\b", re.I)
PLACE_SYS = "You decide which page of a phone app is built around which part. You answer with one JSON object and nothing else."
PLACE = """App: {app}.
Parts that were made for this app:
{parts}

Its pages:
{pages}

Each part belongs on the page where it is the main thing people look at. A page has at most one part, a part is on one page, on two only when both are really about it. Settings, forms, sign-in and payment get none.
Answer for example {{"places": [{{"part": 1, "page": 3}}, {{"part": 2, "page": 1}}]}}."""
def place(llm, app, p, own):
    """Writes "special" into the pages of a plan. -> how many pages are built around a part"""
    lead1 = any(isinstance(o, dict) and o.get("kind") == "main" for o in own or []); own = [o for o in own or [] if isinstance(o, dict) and o.get("title") and o.get("shape") and str(o.get("c", "")).startswith("own-")][:8]; S = [s for f in p["flows"] for s in f["screens"]]
    if not own or not S: return 0
    ask1 = PLACE.format(app=app, parts="\n".join(f"{i + 1}. {o['title']}: {o.get('use', '')}" for i, o in enumerate(own)), pages="\n".join(f"{i + 1}. {s['name']}: {ONE(s.get('purpose'), 110)}" for i, s in enumerate(S)))
    try: d = llm.json(PLACE_SYS, ask1, None, 260, '{"places": [') or {}
    except Exception as e:
        if type(e).__name__ == "Stopped": raise
        d = {}
    import compose as C
    got = {}; times = {}; words = [C.stems(" ".join([s["name"], s.get("purpose") or "", *map(str, s.get("shows") or [])])) for s in S]; about = [C.stems(o["title"] + " " + str(o.get("use")) + " " + json.dumps(o.get("demo") or {})) for o in own]
    first = next((j for j, s in enumerate(S) if s["name"] in (p.get("tabs") or [])[:1]), 0)
    ok = lambda j: not STANDARD.search(S[j]["name"]) and not S[j].get("deep") and not (lead1 and j == first and len(S) > 1)   # the home page starts with the component that was written for it
    def put(i, j): got[j] = i; times[i] = times.get(i, 0) + 1
    for x in d.get("places") if isinstance(d.get("places"), list) else []:
        try: i, j = int(x["part"]) - 1, int(x["page"]) - 1
        except Exception: continue
        if 0 <= i < len(own) and 0 <= j < len(S) and j not in got and times.get(i, 0) < 2 and ok(j): put(i, j)
    if first not in got and ok(first): put(next((i for i in range(len(own)) if not times.get(i)), 0), first)   # the page that is opened every day never goes without
    for i in range(len(own)):   # a part that was chosen is used
        L = sorted((j for j in range(len(S)) if j not in got and ok(j)), key=lambda j: -len(about[i] & words[j]))
        if not times.get(i) and L: put(i, L[0])
    for j, i in got.items(): S[j]["special"] = f"{own[i]['title']}: {own[i].get('use') or own[i]['title']}"
    return len(got)
def of(s, own):
    """The part a page is built around, by what the plan says."""
    t = str(s.get("special") or "").lower(); return next((o for o in own if t.startswith(str(o.get("title", "")).lower() + ":")), None) if t else None

# ---- a page built around its part
def brief(o):
    """What the writer of such a page is told."""
    return (f'\nThis screen shows the part "{o["c"]}" as its main content. It is the first thing under the nav-bar and the largest thing on the page, filled with content for this page: every field it has in the example, in the same form.'
            "\nAfter it come 2 or 3 small components, never only a button: one list with 2 to 4 real rows (what comes next, what came before, or what belongs to it), and one more small thing that helps here. No hero, no stats, no chart, no progress, no card with a picture, and nothing twice that the part already says.")
LOUD = {"hero", "stats", "stat", "chart", "progress", "ring", "rings", "gauge", "map", "banner", "promo", "carousel", "gallery", "bar-chart", "line-chart", "heatmap", "streak", "goal", "level", "kpi", "image", "logo", "stat-card", "balance", "progress-ring", "donut", "spark-list", "split-bar", "habit-grid", "timer", "countdown", "weather", "bank-card", "leaderboard"}
FIGURES = {"balance", "stats", "stat-card", "progress", "split-bar", "spark-list"}
FOOT = {"button", "button-row", "button-bar", "tab-bar", "chat-input", "fab", "link", "spacer", "divider"}
def lead(L, o, own=()):
    """Holds a page to it: the part right after the header and complete, at most three calm components after it."""
    import compose as C
    if not L: return L
    mine = next((d for d in L if d.get("c") == o["c"]), None); demo = json.loads(json.dumps(o.get("demo") or {})); lo = SHAPES[o["shape"]][3] if o.get("shape") in SHAPES else 0
    if mine is None: mine = {"c": o["c"], **demo}
    else:
        if lo and len([i for i in mine.get("items") or [] if isinstance(i, dict)]) < lo:   # better the rows of this page than the example
            rows = [i for d in L if C.name(d) in ("list", "card", "table", "receipt", "timeline", "agenda", "details") for i in d.get("items") or [] if isinstance(i, dict) and i.get("title") and i.get("value")]
            if len(rows) >= lo: mine = {**mine, "items": [{k: v for k, v in i.items() if k in ("title", "value", "icon", "level", "on")} for i in rows[:6]]}
        good = tidy({"parts": [{**mine, "name": o["title"], "shape": o["shape"], "form": o.get("form"), "shows": "x"}]}, twice=True) if o.get("shape") else None
        keep = {k: v for k, v in mine.items() if k in ("c", "to", "_s")}
        if good: mine = {**keep, **{k: v for k, v in demo.items() if k in ("level", "count") and k not in good[0]["demo"]}, **good[0]["demo"]}; mine["items"] = like(mine.get("items"), demo.get("items"), o["shape"]) if mine.get("items") else demo.get("items", [])
        elif o.get("shape"): mine = {**demo, **{k: mine[k] for k in ("title",) if isinstance(mine.get(k), str)}, **keep}
        elif not mine.get("items") and demo.get("items"): mine = {**demo, **mine}
    if o.get("shape") and mine.get("items") == []: mine.pop("items")
    if o.get("shape") == "beads" and not mine.get("level") and not re.search(r"[1-9]\d*\s*(?:of|/)", str(mine.get("value", ""))): mine["level"] = demo.get("level") or 60   # a row with nothing done yet shows nothing
    head = [d for d in L if C.name(d) == "nav-bar"][:1]; W = {x["c"] for x in own if x.get("wrote") and x.get("kind") != "main"}; rest = [d for d in L if d not in head and (not str(d.get("c", "")).startswith("own-") or d["c"] in W) and C.name(d) != "nav-bar"]   # one big thing on a page
    foot = [d for d in rest if C.name(d) in FOOT]; foot = [d for d in foot if C.name(d) != "fab" or not any(C.name(x) in ("button", "button-row", "button-bar") for x in foot)]; body = [d for d in rest if C.name(d) not in FOOT]; calm = [d for d in body if C.name(d) not in LOUD and not (C.name(d) == "card" and d.get("img"))]
    said = {str(i.get("title", "")).lower() for i in mine.get("items") or []}
    echo = lambda d: len(said) > 1 and (T := [str(i.get("title", "")).lower() for i in d.get("items") or [] if isinstance(i, dict)]) and sum(t in said for t in T) >= max(2, len(T) * .6)
    calm = [d for d in calm if not echo(d) and not (C.name(d) in ("heading", "text") and str(d.get("title") or d.get("text") or "").lower() == str(mine.get("title", "")).lower())][:3] or figures([d for d in body if C.name(d) in FIGURES]) or [d for d in body if not echo(d)][:1]
    while calm and C.name(calm[-1]) == "heading": calm.pop()
    return [*head, mine, *calm, *foot]
def figures(L):
    """Big numbers one under the other fight with the part: the same content as quiet rows."""
    R = []
    for d in L:
        for i in d.get("items") if isinstance(d.get("items"), list) and d["items"] else [d]:
            if isinstance(i, dict) and str(i.get("title") or "").strip() and str(i.get("value") or "").strip(): R.append({"title": str(i["title"]), "value": str(i["value"]), **({"text": str(i["text"])} if i.get("text") else {}), **({"to": i["to"]} if i.get("to") else {})})
    return [{"c": "list", "items": R[:4]}] if len(R) > 1 else []
def single(L, own=None):
    """At most one drawing made for the app on a page: the first."""
    seen = []; W = {o["c"] for o in own or [] if o.get("wrote")}; return [d for d in L or [] if not str(d.get("c", "")).startswith("own-") or d["c"] in W or not (seen or seen.append(1))] if L else L
def bare(L):
    """Nothing under the part but buttons: a page that looks unfinished."""
    import compose as C
    return bool(L) and not any(C.name(d) not in FOOT and C.name(d) != "nav-bar" and not str(d.get("c", "")).startswith("own-") for d in L)
def like(I, demo, shape):
    """What the shape needs to be drawn (levels, icons, where we are) and the writer left out."""
    demo = demo or []
    for k in ("level", "icon", "text") if shape == "pattern" else ("level", "icon"):
        if any(k in d for d in demo) and not any(k in i for i in I):
            for n, i in enumerate(I):
                if n < len(demo) and k in demo[n]: i[k] = demo[n][k]
    if any(d.get("on") for d in demo) and not any("on" in i for i in I): I[min(len(I) - 1, next(n for n, d in enumerate(demo) if d.get("on")))]["on"] = True
    return I
