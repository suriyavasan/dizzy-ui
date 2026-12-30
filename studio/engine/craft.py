"""Components the local model writes itself for one app. The kit has a good list, a good card, a good summary, and they look the same in every app.
So the few that carry an app (its main thing, its rows, its next step) are written new: the model gets the content, the colours and one structure, and writes a small piece of HTML
with Tailwind classes, which is what it was trained on. engine/js/craft.js turns that into a part with fields and the app's own colours, the browser measures it, and what is not good enough is not used."""
import json, os, re, zlib
import agents as A, parts as PT
ONE = A.ONE
# the structure of a component: what stands where. Every app gets other ones, so two apps never share their cards
LAYOUTS = {
 "main": ["a giant value that starts at the left edge with the title small above it; the items stand under it as narrow columns, divided by thin lines",
          "a solid block in the main colour with title and value in it, and the items on a lighter block that is joined to it below",
          "two halves side by side: the left half is a tinted block with the value very large, the right half has title, text and the items as short lines",
          "a receipt-like strip: title and value on top, a dashed line, then the items as lines with the value at the right end",
          "the title as a large heading over two lines, the value in a round badge at the right, the items as small filled tiles in a row below",
          "a dark block in the text colour with the value in the second colour, and the items as quiet lines inside"],
 "rows": ["every row has a large value at the left in a fixed column, then title and text; only a thin line between rows, no boxes",
          "every row is its own tinted block with the icon in a filled square at the left and the value large at the right",
          "a timeline: a thick line at the left with a dot for every row, title and text beside it, the value in bold at the right",
          "a two-column grid of blocks: the icon on top, then the value large, then the title",
          "every row starts with a thick coloured edge at the left; title large, text small below it, the value in a rounded label at the right",
          "one block with a coloured head that has the title, and the rows below it with a lot of air and the values in the main colour"],
 "next": ["a solid block in the main colour: the badge on top, the title very large, text below, the value and the button side by side at the bottom",
          "a block in the second colour with the title large at the left and the value in a circle at the right, the button full width below",
          "a tinted block with a thick edge at the left: badge and value in one line, the title large, then text and a dark button",
          "a ticket: the upper part has title and text, a dashed line, the lower part has the value at the left and the button at the right",
          "no block at all: the title as a very large heading, text and value in one line below, a full width button in the main colour",
          "a dark block in the text colour, the badge in the second colour, the title large, and a light button at the right of the value"]}
KINDS = {"main": "the thing people open the app for, with its state", "rows": "the entries people see again and again", "next": "the one thing to do now, with a button"}
WANT_SYS = "You are a senior product designer. You decide which components of a phone app must be made for it, and fill them with real content. You answer with one JSON object and nothing else."
WANT = """App: {app}. {about}
{more}
Three components of this app are made new, everything else comes from a library. Fill them with real content of this app:
- "main": {main}
- "rows": {rows}
- "next": {next}

Rules:
- name: 2 or 3 words from this app, for example "Rent collected". use: one sentence under 14 words, what people read from it.
- title under 26 letters, text under 42 letters, value under 10 letters: one number with its unit, or one word. badge under 13 letters.
- items: "main" and "rows" have exactly 3 each. In "main" they are the three facts behind the big number. title under 18, text under 28 and value under 9 letters, and every item has a value. icon is one simple English word for that item, such as key, bus, leaf, never circle.
- The three components say different things. A name is not the name of the app.
- Real names, real numbers that fit together. Nothing about settings or sign-in.

Return ONLY this JSON:
{{"main": {{"name": "", "use": "", "title": "", "value": "", "text": "", "items": [{{"title": "", "value": ""}}, {{"title": "", "value": ""}}, {{"title": "", "value": ""}}]}}, "rows": {{"name": "", "use": "", "title": "", "items": [{{"title": "", "text": "", "value": "", "icon": ""}}, {{"title": "", "text": "", "value": "", "icon": ""}}, {{"title": "", "text": "", "value": "", "icon": ""}}]}}, "next": {{"name": "", "use": "", "title": "", "text": "", "value": "", "badge": "", "button": ""}}}}"""
SYS = "You are a senior product designer who writes one component of a phone app in HTML with Tailwind utility classes. You answer with the HTML only."
ASK = """App: {app}.{idea}
Component: {name}. {use}
Its content. Use every word of it once and exactly as it is, and add no other words:
{data}

Its structure: {layout}.

Write one <section class="w-full ..."> for a phone page. Rules:
- Colours: bg-[{bg}] is the page, bg-[{surface}] a card, [{primary}] main colour with text-[{onp}] on it, [{second}] second colour, bg-[{soft}] tint, text-[{text}] for text, text-[{muted}] for quiet text. No other colours, no gradients, no blur.
- Layout only with flex, grid, gap and padding. No absolute, no fixed heights for blocks, no negative margins, nothing wider than its parent.
- Strong differences in size: the most important word or number text-[34px] to text-[52px] font-bold, quiet text text-[14px]. Long words can wrap, so give text min-w-0.
- Items that belong together are written the same way, one after the other in one parent. None of them is larger or in another colour.
- Icons: <i data-lucide="name" class="w-6 h-6"></i>. No svg, no pictures, no script."""
TOK = {"bg": "#ffffff", "surface": "#ffffff", "primary": "#3355dd", "onp": "#ffffff", "second": "#ee9922", "soft": "#e8ecff", "text": "#111111", "muted": "#666666"}
def shape_of(app, kind, n=0): L = LAYOUTS[kind]; return L[(zlib.crc32(f"{str(app).strip().lower()} {kind}".encode()) + n) % len(L)]
def want_ask(app, about, more=""): return WANT.format(app=app, about=re.sub(r"\s+", " ", about or "").strip()[:1200], more=more.strip()[:900], **KINDS)
def cut(v, n):
    import made; return made.cut(v, n)
def tidy(d):
    """-> [{kind, name, use, data}]"""
    out = []
    for k in KINDS:
        x = d.get(k) if isinstance(d, dict) else None
        if not isinstance(x, dict): continue
        v = {f: cut(x.get(f), n) for f, n in (("title", 34), ("value", 12), ("text", 52), ("badge", 16), ("button", 18))}; v = {f: w for f, w in v.items() if w}
        if k == "rows": v = {f: w for f, w in v.items() if f == "title"}
        if k == "main": v.pop("badge", 0); v.pop("button", 0)
        if k == "next": v.setdefault("button", "Open")
        I = [{f: w for f, n in (("title", 22), ("text", 34), ("value", 11), ("icon", 16)) if (w := cut(i.get(f), n))} for i in x.get("items") or [] if isinstance(i, dict)] if k != "next" else []; I = [i for i in I if i.get("title")][:3]
        if k == "rows": I = [{**i, "icon": (i.get("icon") or i["title"].split()[-1]).lower()} for i in I]
        if len({i["title"] for i in I}) != len(I) or not v.get("title") or k == "rows" and len(I) < 3 or k == "main" and (not v.get("value") or len(I) < 2): continue
        if I: v["items"] = I
        n = cut(re.sub(r"^(?:the|a|an|your|my)\s+", "", str(x.get("name") or v["title"]), flags=re.I), 30)
        if len(n) > 2: out.append({"kind": k, "name": n[:1].upper() + n[1:], "use": ONE(x.get("use"), 140) or KINDS[k], "data": v})
    return out
def ask(app, idea, w, tok, n=0, layout=""):
    data = json.dumps(w["data"], ensure_ascii=False)
    return ASK.format(app=app, idea=f" Its look: {ONE(idea, 220)}" if idea else "", name=w["name"], use=w["use"].rstrip(".") + ".", data=data, layout=(layout or shape_of(app, w["kind"], n)).rstrip("."), **{k: tok.get(k) or v for k, v in TOK.items()})
def section(t):
    """The one <section> of an answer, closed when it was cut off."""
    m = re.search(r"<section\b.*", t or "", re.S)
    if not m: return ""
    h = m[0].split("</section>")[0]; return PT.safe(re.sub(r"<[^>]*$", "", h)) + "</section>"
def wrong(got, bad=""):
    """What is wrong with a written component, or ''"""
    if not got: return "there was no section"
    if got.get("lost"): return "words are missing: " + ", ".join(map(str, got["lost"]))[:160]
    if not got.get("rows"): return "the items are not one row that repeats"
    return bad
def again(node, name, words=""):
    """A component that stands on a page, as something to write new: its words and its items. None when there is too little in it, or a picture."""
    n = node or {}; w = lambda v: S(v.get("title")) if isinstance(v, dict) else S(v)
    if n.get("img") or any(isinstance(i, dict) and (i.get("img") or i.get("items")) for i in n.get("items") or []): return None
    d = {f: x for f, k in (("title", 44), ("value", 14), ("text", 90), ("badge", 18)) if (x := cut(w(n.get(f)), k))}
    b = next((w(n[k]) for k in ("button", "action") if n.get(k) and w(n[k])), "")
    if b: d["button"] = cut(b, 20)
    I = [{f: x for f, k in (("title", 30), ("text", 44), ("value", 13), ("icon", 18)) if (x := cut(w(i.get(f)), k))} for i in n.get("items") or [] if isinstance(i, dict)]; I = [i for i in I if i.get("title")][:6]
    if len({i["title"] for i in I}) != len(I): return None
    for f in ("text", "value", "icon"):   # the rows are one row that repeats: a word that only some of them have is left to those that come from the page
        if I and 0 < sum(f in i for i in I) < len(I): [i.pop(f, 0) for i in I]
    if len(I) > 1: d["items"] = I
    if len(d) < 2 and not d.get("items"): return None
    kind = "main" if d.get("value") and d.get("items") else "rows" if d.get("items") else "next"
    return {"kind": kind, "name": cut(d.get("title") or name, 28) or "Part", "use": "Shows " + (d.get("title") or name) + (" as this app does it" if not words else ""), "data": d}
FORM = re.compile(r"\b(bigger|larger|smaller|tighter|bolder|quieter|calmer|louder|simpler|stand out|largest|biggest|layout|form|shape|columns?|side by side|in a row|below each other|under each other|different look|another look|looks? (?:better|different|nicer))\b", re.I)
def about_form(ask, node, own):
    """A wish about how a part of its own is built: it is written new with the wish. The words of the part are not what is meant."""
    o = next((o for o in own or [] if o["c"] == (node or {}).get("c") and o.get("wrote")), None)
    return bool(o and FORM.search(ask) and not re.search(r"[\"“”]|\b(?:to|with|into)\s+[A-Z0-9$€£₹]|\b(?:add|remove|delete|rename|replace|swap|translate|button|page|screen)\b", ask))
def same(new, old, ask):
    """A part of its own stays one, and keeps what the answer left out, unless another kind of part was asked for."""
    if not str(old.get("c", "")).startswith("own-") or new.get("c") == old["c"] or re.search(r"\b(?:into|as|like|turn|use)\b.*\b(?:list|cards?|chart|table|chips|tabs|grid|carousel|banner)\b", ask, re.I): return new
    a, b = old.get("items") or [], new.get("items") or []; new = {**{k: v for k, v in old.items() if k not in new}, **new, "c": old["c"]}; new.pop("v", None)
    if a and len(a) == len(b): new["items"] = [{**x, **y} for x, y in zip(a, b) if isinstance(x, dict) and isinstance(y, dict)]
    return new
def part(w, got, have=()):
    s = re.sub(r"[^a-z0-9]+", "-", w["name"].lower()).strip("-")[:34] or w["kind"]; c = "own-" + s; k = 2
    while c in have: c = f"own-{s}-{k}"; k += 1
    d = dict(got["demo"])
    return {"c": c, "title": w["name"], "use": w["use"], "say": " ".join(dict.fromkeys(re.findall(r"[a-z]{4,}", (w["name"] + " " + w["use"]).lower())))[:120], "demo": d, "html": got["html"], "kind": w["kind"], "wrote": 1}

# ---- the pages wear what was written
ROWS = {"list", "table", "timeline", "agenda", "receipt", "details", "spark-list", "leaderboard", "steps"}; MAIN = {"balance", "hero", "stat-card", "progress", "ring", "gauge", "stats", "goal", "progress-ring", "split-bar", "kpi"}; NEXT = {"banner", "promo", "card"}
S = lambda v: str(v).strip() if isinstance(v, (str, int, float)) and not isinstance(v, bool) else ""
def slots(o, items=False):
    m = re.search(r"\{\{#items\}\}(.*?)\{\{/items\}\}", o.get("html", ""), re.S); h = (m[1] if m else "") if items else re.sub(r"\{\{#items\}\}.*?\{\{/items\}\}", "", o.get("html", ""), flags=re.S)
    return {k for k in ("title", "text", "value", "badge", "icon", "level", "button") if "{{" + k + "}}" in h}
def rows_in(I, o, least, most=6):
    """Items that fit into the rows of this part, or None"""
    k = slots(o, True); I = [i for i in I or [] if isinstance(i, dict) and S(i.get("title"))]
    if not k or len(I) < least or any(len(S(i["title"])) > 26 or len(S(i.get("value"))) > 12 for i in I): return None
    if "value" in k and sum(bool(S(i.get("value"))) for i in I) < len(I) or "text" not in k and sum(bool(S(i.get("text"))) for i in I) > len(I) / 2: return None
    return [{**i, **({"icon": S(i.get("icon")) or S(i["title"]).split()[-1].lower()} if "icon" in k else {})} for i in I[:most]]
def apart(L, own, s=None):
    """A drawing stands on the page the plan gave it to. On other pages it would only say the same again."""
    import compose as C, made as MD
    mine = MD.of(s or {}, own or []); D = {o["c"] for o in own or [] if o.get("shape") and o is not mine}; rest = [d for d in L or [] if d.get("c") not in D]
    return rest if any(C.name(d) not in C.BARS for d in rest) else L
def wear(L, own, s=None, first=False, much=3):
    """Puts the written components where the library's own would stand: at most one of each on a page."""
    import compose as C, made as MD
    P = {o["kind"]: o for o in own or [] if o.get("wrote") and o.get("kind") in KINDS}
    if not L or not P or s and MD.STANDARD.search(s.get("name", "")): return L
    have = {d.get("c") for d in L}; star = any(o.get("shape") and o["c"] in have for o in own); L = list(L); done = {k for k, o in P.items() if o["c"] in have}
    keep = lambda d: {k: d[k] for k in ("to", "_s", "tr") if k in d}
    for o in P.values():   # a part that the writer placed without what it is there to say would stand empty
        for d in [d for d in L if d.get("c") == o["c"]]:
            dm = o.get("demo") or {}; need = {k for k in slots(o) & {"title", "value"} if not S(d.get(k)) and S(dm.get(k))}; kr = slots(o, True) & {"value", "text"}; known = {S(i.get("title")).lower(): i for i in dm.get("items") or []}
            d2 = {**d, "items": [{**{k: known[t][k] for k in kr if k in known[t]}, **i} if isinstance(i, dict) and (t := S(i.get("title")).lower()) in known else i for i in d["items"]]} if isinstance(d.get("items"), list) else dict(d)
            thin = kr and (I := [i for i in d2.get("items") or [] if isinstance(i, dict)]) and sum(any(S(i.get(k)) for k in kr) for i in I) < len(I)
            if "value" in need and d.get("items") and not first or thin or not d2.get("items") and "{{#items}}" in o.get("html", ""): d2 = None
            if d2 is None and sum(C.name(x) not in C.BARS + ("heading", "divider") for x in L) > 2: L.remove(d); done.discard(o["kind"]) if first else done.add(o["kind"]); continue
            if d2 is None or need: d2 = {**json.loads(json.dumps(dm)), **{k: v for k, v in (d if d2 is None else d2).items() if k != "items" or d2 is not None}}
            L[next(n for n, x in enumerate(L) if x is d)] = d2
    o = P.get("main")
    if o and "main" not in done and not star:
        for n, d in enumerate(L):
            if C.name(d) not in MAIN: continue
            I = d.get("items") or []; head = d
            if C.name(d) == "stats" and len(I) > 2 and isinstance(I[0], dict): head, I = I[0], I[1:]
            near = L[n + 1].get("items") if n + 1 < len(L) and C.name(L[n + 1]) == "stats" else None; R = rows_in(I, o, 2, 4); pair = R is None and near is not None and (R := rows_in(near, o, 2, 4)) is not None
            t, v = S(head.get("title")), S(head.get("value"))
            if t and v and len(v) <= 10 and len(t) <= 34 and (R or not slots(o, True)):
                L[n] = {**keep(d), "c": o["c"], "title": t, "value": v, **({"text": x} if (x := S(head.get("text")) or S(d.get("text"))) else {}), **({"items": R} if R else {})}
                if pair: L.pop(n + 1)
                acts = [i for i in d.get("items") or [] if isinstance(i, dict) and S(i.get("title")) and not S(i.get("value")) and (i.get("to") or C.name(d) == "balance")][:2] if not R or pair else []
                if acts and not any(C.name(x) in ("button-row", "button", "button-bar") for x in L): L.insert(n + 1, {"c": "button-row", **{k: {f: i[f] for f in ("title", "to") if i.get(f)} for k, i in zip(("button", "button2"), acts)}})   # what could be done from here stays
                done.add("main"); break
        if first and "main" not in done:   # the page that is opened every day starts with it
            at = 1 if C.name(L[0]) == "nav-bar" else 0; new = {"c": o["c"], **json.loads(json.dumps(o["demo"]))}
            if at < len(L) and C.name(L[at]) in MD.LOUD: L[at] = new
            else: L.insert(at, new)
            done.add("main")
    if o and first and (m := next((d for d in L if d.get("c") == o["c"]), None)):   # and it stays there, wherever the writer had put it
        L.remove(m); L.insert(1 if L and C.name(L[0]) == "nav-bar" else 0, m)
    o = P.get("rows")
    if o and "rows" not in done:
        for n, d in enumerate(L):
            if C.name(d) in ROWS and (R := rows_in(d.get("items"), o, 2)): L[n] = {**keep(d), "c": o["c"], **({"title": S(d.get("title"))} if S(d.get("title")) else {}), "items": R, **({"action": d["action"]} if d.get("action") else {})}; done.add("rows"); break
    o = P.get("next")
    if o and "next" not in done:
        k = slots(o)
        for n, d in enumerate(L):
            b = next((d[x] for x in ("button", "action") if isinstance(d.get(x), dict) and S(d[x].get("title"))), None)
            if C.name(d) in NEXT and b and not d.get("img") and S(d.get("title")) and len(S(d["title"])) <= 36 and (S(d.get("value")) or "value" not in k):
                L[n] = {**keep(d), "c": o["c"], **{f: S(d[f]) for f in ("title", "text", "value", "badge") if S(d.get(f))}, "button": b}; done.add("next"); break
        if first and "next" not in done and len(L) < 7 and much > 1:
            at = next((n for n, d in enumerate(L) if n and C.name(d) in MD.FOOT), len(L)); new = {"c": o["c"], **json.loads(json.dumps(o["demo"]))}; one = next((d for d in L if C.name(d) == "button" and S(d.get("title"))), None)
            if one and isinstance(new.get("button"), dict):   # it has a button itself: the single one below would be the same step twice
                L.remove(one); at = next((n for n, d in enumerate(L) if n and C.name(d) in MD.FOOT), len(L)); new["button"] = {"title": S(one["title"]) if len(S(one["title"])) <= 20 and not re.match(r"(open|continue|next|view|show|go|start)$", S(one["title"]), re.I) else new["button"].get("title"), **({"to": one["to"]} if one.get("to") else {})}
            L.insert(min(at, 2 + (C.name(L[0]) == "nav-bar") - 1), new)
    m = o and next((d for d in L if d.get("c") == o["c"] and isinstance(d.get("button"), dict)), None); one = m and next((d for d in L if C.name(d) == "button" and S(d.get("title"))), None)
    if one:   # it has a button itself, so a single one next to it is the same step twice
        L.remove(one); L[L.index(m)] = {**m, "button": {**({"to": one["to"]} if one.get("to") else {}), **m["button"]}}
    return L
def line(o):
    """How the writer of a page is told about it."""
    k = lambda x: ",".join(f for f in ("title", "text", "value", "badge", "icon", "button") if f in x); i = slots(o, True)
    return f"{o['c']}({k(slots(o))}{',items[' + k(i) + ']' if i else ''}) {o['use']} Example: " + json.dumps({"c": o["c"], **(o.get("demo") or {})}, ensure_ascii=False)[:480]
