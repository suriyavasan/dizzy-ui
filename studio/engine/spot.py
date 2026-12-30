"""Small changes on a page that was drawn freely.
The model gets the page as numbered lines and answers with steps: add this left of line 4, take line 7 away, these words instead of those.
Code carries the steps out. Only for a larger new block does the designer write HTML, and then only that block. What nobody asked about stays byte for byte the same,
and nothing here ever draws a page again."""
import html as HT, json, re
import agents as A, browser as BR, dz_html as H, exact as X, free as F, links as K, llm as M, local as LO
from drawn import named
from drawn.expand import find, svg

GONE = re.compile(r"\b(remove|delete|hide|drop|without|get rid|take (?:\w+ ){0,4}(?:out|away|off)|no longer|not need|don'?t need|do not need|replace|instead|swap|clean|less|fewer|only|simpl\w+|too (?:many|much)|un\w+)\b", re.I)
WHOLE = re.compile(r"\b(re-?design|re-?draw|re-?do|start (?:over|again|fresh|from scratch)|from scratch|(?:whole|entire|full|complete) (?:page|screen|design|layout|thing)|(?:different|new|another|other|fresh|better) (?:layout|design|version|direction|look|style|arrangement|page|screen)|(?:little|bit|completely|totally|very|more|be|look|feel) different(?:ly)?|(?:this|the) (?:page|screen|design) (?:to )?(?:be|look|feel|is|looks|feels)|everything)\b", re.I)
PIECE = re.compile(r"\b(add|put|insert|include|place|set|remove|delete|hide|move|swap|rename|icon|button|label|text|word|title|next to|below|above|between|beside|left|right|top|bottom|corner)\b", re.I)
HERE = re.compile(r"\b(below|under(?:neath)?|after|above|before|on top of|over)\b(?:\s+(?:to|of))?\s*(?:this|it|that|here|these|the select\w+)?\s*(?:[,.:;]|\bi\b|\badd\b|\bplease\b|\bneed\b|\bput\b|$)|\b(below|under|after|above|before)\b(?:\s+(?:to|of))?\s+(?:this|it|that|here)\b", re.I)
LINK = re.compile(r"\b(link|plain|only text|text button|without (?:a )?(?:box|border|background))\b", re.I); QUIET = re.compile(r"\b(notes?|small|tiny|hint|caption|subtitle|footnote|explain\w*)\b", re.I); EACH = re.compile(r"\b(each|every|all|both)\b", re.I)
AT = ("before", "after", "first", "last", "left", "right")
q1 = lambda s, n=60: re.sub(r"\s+", " ", str(s or "")).strip()[:n]

# ---------------------------------------------------------------- the page as numbered lines
def outline(st, html, brand, within=None): return st.c.b.eval(BR._js(BR.PAGE) + f"\ndzOutline({json.dumps(within)})", st.c.page(html, brand))
def lines(o, most=80):
    """What the model reads. Rows that look alike are shown once in full."""
    L = o["L"]; deep = 9
    while deep > 1 and sum(x["d"] <= deep for x in L) > most: deep -= 1
    out = []; o["show"] = S = [x for x in L if x["d"] <= deep][:most]
    for n, x in enumerate(S, 1):
        w = {"icon": f"icon {x.get('icon') or ''}".strip(), "photo": f'photo of {x.get("t") or "something"}', "text": f'text "{x.get("t", "")}"', "button": f'button "{x.get("t", "")}"'}.get(x["k"]) or x["k"] + (f' with {x["n"]} parts' if x.get("n") else "") + (f': "{x["t"][:60]}"' if x.get("t") else "")
        out.append("  " * x["d"] + f"{n}. {w} [x {x['x']}, y {x['y']}, {x['w']} wide, {x['h']} high" + (f", letters {x['size']}" if x.get("size") else "") + "]")
    return "\n".join(out)

SYS = "You are Dizzy, a product designer who changes phone screens with care. A person asks for a change. You choose the smallest steps that do exactly this, and leave everything else as it is. You answer with one JSON object."
STEPS = '''The steps you can use. "n" is always a line number from above:
{"do":"add","at":"left","n":4,"kind":"icon","icon":"map-pin"} puts something new on the page. "at" is one of before, after (above or below line n), left, right (beside line n, in the same row), first, last (inside line n). "kind" is one of:
  "icon": only a symbol. "icon" is one plain word: bell, bus, map-pin, share, user
  "text": a few words, with "words" exactly as they appear, and with "icon" if a symbol stands before them
  "button": with "words", "icon" if wanted, "size" small, normal or full (the whole width), "look" filled, outline or plain
  "block": everything larger, such as a card, a list, a field, a chart, a map or a photo. "what" describes it completely, with its real words and numbers
  "align" left, center or right says where it stands when it has a row of its own
{"do":"words","n":4,"to":"New words"} other words in a text or a button
{"do":"icon","n":5,"icon":"bus"} another symbol in place of this one
{"do":"style","n":4,"style":{"size":20,"color":"primary"}} the look of one line: color, back (colour behind it), size (pixels), weight (400 to 800), align, radius, pad. Colours: primary, accent, text, muted, surface, background, white, black or #hex
{"do":"move","n":7,"at":"before","to":3} takes a line to another place
{"do":"remove","n":7} takes a line away
{"do":"change","n":6,"what":"show the times as chips in one row"} arranges the inside of one block anew. Only when no other step can do it
{"do":"nav","act":"remove","tab":"Share"} the navigation at the bottom, for all pages at once: "act" is remove, add, rename (with "to") or look (with "to": "icons with names", "icons beside names", "only icons" or "only names")
'''
RULES = '''Rules:
- Something new is added. It never replaces what is there, and what is there is never repeated.
- "top left", "at the top" means "before" the first line, with "align". If the first line is a row with room at that side, use "left" or "right" of it.
- "next to X" with an icon means "left" of the text X, unless the person says right. The text itself, not the block around it.
- "each", "every", "all": one step for every line that fits.
- New words are the person's own words, short, without "add" or "saying". Never invent names or numbers. Correct spelling mistakes in names of places and in common words.
- Prefer few steps.'''
SHOTS = '''Examples:
Request: put a bell at the top right -> {"say":"I put a bell at the right of the title row.","steps":[{"do":"add","at":"right","n":1,"kind":"icon","icon":"bell"}]}
Request: I need Oslo with a location icon on the top left -> {"say":"I add Oslo with a location icon above the title.","steps":[{"do":"add","at":"before","n":1,"kind":"text","words":"Oslo","icon":"map-pin","align":"left"}]}
Request: below this I need a small button to invite friends -> {"say":"I add a small button below it.","steps":[{"do":"add","at":"after","n":3,"kind":"button","words":"Invite friends","icon":"user-plus","size":"small","look":"outline"}]}'''
ALL = 'If, and only if, the person wants the whole page to be different, answer {"say":"...","steps":[{"do":"redraw"}]}.'
ONLY = "The person selected this. Only these lines, or something new directly beside them, may change."

def plan(st, app, me, ask, o, tabs=(), past=(), chosen=False, place=None, note="", whole=True, temp=.1):
    """The words of the person -> steps, or None when the answer cannot be used."""
    t = lines(o); nav = f'\nThe navigation at the bottom, the same on all pages: {", ".join(tabs)}.' if tabs else ""
    q = (f'App: {app}. Screen: {me}, 390 px wide, from top to bottom' + (". " + ONLY if chosen else "") + f"\n{t}{nav}\n\n{STEPS}\n{RULES}\n{SHOTS}\n" + (ALL + "\n" if whole else "") + (f"\nWhat happened before: {' | '.join(q1(p, 160) for p in past[-2:])}\n" if past else "") +
         (f"\nThe person marked the empty place directly {({"left": "left of", "right": "right of", "first": "inside, at the top of", "last": "inside, at the end of"}).get(place, place)} line 1. Answer with one add step for this place.\n" if place else "") + (f"\n{note}\n" if note else "") + f'\nRequest: {q1(ask, 900)}\n\nReturn ONLY JSON: {{"say": "one short sentence that says what you do", "steps": [...]}}')
    d = st.llm.json(SYS, q, None, 700, "{", temp) or {}
    return tidy(d, o, ask, chosen, place, whole)
def above(L, x):
    """The lines that hold this line, from the outside to the inside."""
    i = next((k for k, y in enumerate(L) if y["i"] == x["i"]), None); out = []; d = x["d"]
    while i is not None and i > 0:
        i -= 1
        if L[i]["d"] < d: out.insert(0, L[i]); d = L[i]["d"]
    return out
def pair(L, x, y):
    """"Swap the two buses" means their rows, also when only the names in them were given: the two alike boxes that hold them at the same place."""
    A, B = above(L, x) + [x], above(L, y) + [y]; k = next((k for k in range(min(len(A), len(B))) if A[k]["i"] != B[k]["i"]), None)
    if k is None or len(A) != len(B) or A[k] is x or A[k].get("k") != B[k].get("k") or A[k].get("n") != B[k].get("n"): return x, y
    at = lambda box, z: [q["i"] for q in L if any(b["i"] == box["i"] for b in above(L, q))].index(z["i"])
    try: return (A[k], B[k]) if at(A[k], x) == at(B[k], y) else (x, y)
    except ValueError: return x, y
NAMES = re.compile(r"(?<![.!?]\s)(?<!^)\b[A-Z][\w’'-]*\.?(?:\s+[A-Z0-9][\w’'-]*)*")
def must(ask):
    """The names and figures a person gave: a new part has to show them."""
    return [w.strip(" .") for w in dict.fromkeys(NAMES.findall(ask)) if len(w.strip(" .")) > 1 and w.split()[0] not in ("I", "The", "This", "It", "And", "A")][:8]
def tidy(d, o, ask, chosen=False, place=None, whole=True):
    """Only steps that can be carried out, with ids in place of line numbers."""
    S = o["show"]; out = []; new = LO.ADD.search(ask) and not GONE.search(ask)
    def ln(v):
        try: v = int(str(v).split(".")[0]); return S[v - 1] if 1 <= v <= len(S) else None
        except Exception: return None
    for s in d.get("steps") if isinstance(d.get("steps"), list) else []:
        if not isinstance(s, dict): continue
        do = str(s.get("do") or ("add" if s.get("kind") else "")).lower(); x = S[0] if place and S else ln(s.get("n"))
        if place and do != "add": continue   # an empty place was marked: something new goes there, whatever else the answer says
        if do == "redraw": return {"say": q1(d.get("say"), 200), "steps": [{"do": "redraw"}]} if whole and not chosen else None
        if do == "nav":
            a = str(s.get("act") or "").lower()
            if a in ("remove", "add", "rename", "look"): out.append({"do": "nav", "act": a, "tab": q1(s.get("tab"), 40), "to": q1(s.get("to"), 40)})
            continue
        if do == "add":
            k = str(s.get("kind") or "block").lower(); at = str(s.get("at") or "after").lower(); at = {"above": "before", "below": "after", "beside": "right", "inside": "last"}.get(at, at); at = place or (at if at in AT else "after")
            if not x and at in ("before", "first") and S: x = S[0]
            if not x and at in ("after", "last") and S: x = [y for y in S if y["d"] == 0][-1]
            if not x: continue
            e = {"do": "add", "at": at, "n": x["i"], "line": x, "kind": k if k in ("icon", "text", "button") else "block", "words": q1(s.get("words"), 160), "icon": q1(s.get("icon"), 40).lower().replace(" ", "-"), "size": str(s.get("size") or "").lower(), "look": (lambda v: "outline" if v == "plain" and not LINK.search(ask) else v)(str(s.get("look") or "").lower()), "quiet": bool(QUIET.search(ask)), "corner": bool(re.search(r"(?i)\b(?:top|upper|far)[ -]+right\b|\bright (?:corner|edge|end|side of the (?:screen|page|header))\b", ask)), "align": str(s.get("align") or "").lower(), "what": q1(s.get("what") or s.get("words"), 900), "style": s.get("style") if isinstance(s.get("style"), dict) else {}}
            if e["kind"] == "icon" and not e["icon"] or e["kind"] in ("text", "button") and not e["words"] or e["kind"] == "block" and not e["what"]: continue
            if e["kind"] == "text" and len(e["words"]) > 90: e["kind"] = "block"; e["what"] = e["words"]
            if e["kind"] == "block":
                e["must"] = must(ask); tall = max((y["y"] + y["h"] for y in o["L"]), default=844); up = [y for y in above(o["L"], x) if y["h"] < .6 * tall]
                if up and at in ("before", "after") and not chosen and not place and not any(w in ask.lower() for w in [" ".join((x.get("t") or "~").lower().split()[:2])]): e.update(n=up[0]["i"], line=up[0])   # a new card stands beside the cards, not among the rows of one
            out.append(e); continue
        if not x: continue
        if do == "words" and q1(s.get("to"), 400) and x["k"] in ("text", "button", "row", "block"): out.append({"do": do, "n": x["i"], "line": x, "to": q1(s["to"], 400)})
        elif do == "icon" and q1(s.get("icon")): out.append({"do": do, "n": x["i"], "line": x, "icon": q1(s["icon"], 40).lower().replace(" ", "-")})
        elif do == "style" and isinstance(s.get("style"), dict): out.append({"do": do, "n": x["i"], "line": x, "style": s["style"]})
        elif do == "remove" and not new: out.append({"do": do, "n": x["i"], "line": x})
        elif do == "move" and ln(s.get("to")) and ln(s["to"])["i"] != x["i"]: x, y = pair(o["L"], x, ln(s["to"])); at = str(s.get("at") or "before").lower(); out.append({"do": do, "n": x["i"], "line": x, "at": {"above": "before", "below": "after"}.get(at, at) if at in AT + ("above", "below") else "before", "to": y["i"], "line2": y})
        elif do == "change" and q1(s.get("what"), 600): out.append({"do": do, "n": x["i"], "line": x, "what": q1(s["what"], 600)})
    if EACH.search(ask):   # "next to each ...": the lines that say the same get the same
        for s in [*out]:
            if s["do"] in ("add", "icon", "style", "remove") and s["line"].get("t") and s["line"]["k"] == "text" and s.get("kind", "icon") == "icon":
                for y in o["L"]:
                    if y["k"] == "text" and y.get("t") == s["line"]["t"] and y["i"] != s["line"]["i"]: out.append({**s, "n": y["i"], "line": y})
    if sum(s["do"] == "add" for s in out) > 1 and not re.search(r"(?i)\bbuttons?\b|\blink\b", ask): out = [s for s in out if s["do"] != "add" or s["kind"] != "button" or s["words"].lower() in ask.lower()] or out   # no button that nobody asked for
    says = lambda y: bool(y.get("t")) and " ".join(y["t"].lower().split()[:2]) in ask.lower(); MV = [s for s in out if s["do"] == "move"]
    if any(says(s["line"]) for s in MV): out = [s for s in out if s["do"] != "move" or says(s["line"])]   # only what was named moves
    seen = []
    for s in out:   # the same step twice is one step
        k = json.dumps({a: b for a, b in s.items() if a not in ("line", "line2")}, sort_keys=True)
        if k not in seen: seen.append(k)
        else: s["do"] = ""
    out = [s for s in out if s["do"]][:24]
    return {"say": q1(d.get("say"), 200), "steps": out} if out else None

# ---------------------------------------------------------------- pieces made without the model
def look_of(st, brand, o):
    t = st.tokens(brand); r = o.get("r"); c = brand.get("corner"); return {"t": t, "r": r if r is not None else 999 if brand.get("btn") == "pill" else int(c or 0) if str(c or "0").isdigit() else 12}
def ico(name, px): n, ok = find(name); n = n if ok is not None else "circle"; return re.sub(r'\sclass="[^"]*"', "", svg(n, f'data-icon="{n}" aria-hidden="true"'), count=1).replace("<svg", f'<svg style="display:inline-block;width:{px};height:{px};flex:none;vertical-align:-.12em"', 1)
def piece(s, w, id, row=False, ground=None):
    """An icon, a few words or a button, in the colours and corners of the app. Plain styles: they need no compiling and nothing on the page can change them."""
    e = lambda v: HT.escape(v, quote=False); css = LO.css({k: v for k, v in s["style"].items() if k not in ("align",)}, {"icon": "ic", "text": "t"}.get(s["kind"], "h")); more = "".join(f";{k}:{v}" for k, v in css.items()); al = {"center": "center", "right": "flex-end"}.get(s["align"], "flex-start"); t = w["t"]
    if s["kind"] == "icon":
        z = css.get("width", "24px"); i = ico(s["icon"], z).replace("<svg ", f'<svg data-i="{id}" ', 1).replace("flex:none;", "flex:none;" + "".join(f"{k}:{v};" for k, v in css.items() if k not in ("width", "height")), 1)
        return i if row else f'<div data-i="{id}" style="display:flex;width:100%;justify-content:{al}">{i.replace(f"""data-i="{id}" """, f"""data-i="{id + 1}" """, 1)}</div>'
    if s["kind"] == "text":
        b = f'<span data-i="{{0}}" style="display:inline-flex;align-items:center;gap:6px;{"font-size:14px;line-height:1.4;font-weight:400;opacity:.78" if s.get("quiet") else "font-size:16px;line-height:1.35;font-weight:600"}{more}">{ico(s["icon"], "1.2em").replace("<svg ", """<svg data-i="{1}" """, 1) if s["icon"] else ""}<span data-i="{{2}}">{e(s["words"])}</span></span>'
    else:
        size = s["size"] if s["size"] in ("small", "full") else "normal"; hue = {"filled": f"background:var(--primary);color:var(--onp);border:1.5px solid var(--primary)", "plain": "background:transparent;color:inherit;border:0;text-decoration:underline;text-underline-offset:4px"}.get(s["look"], "background:transparent;color:inherit;border:1.5px solid currentColor")
        b = (f'<button type="button" data-i="{{0}}" style="display:{"flex" if size == "full" else "inline-flex"};{"width:100%;" if size == "full" else ""}align-items:center;justify-content:center;gap:8px;min-height:{"44px" if size == "small" else "52px"};padding:{"6px 16px" if size == "small" else "10px 22px"};border-radius:{w["r"]:g}px;font-family:inherit;font-size:{"15px" if size == "small" else "16px"};line-height:1.2;font-weight:600;white-space:nowrap;cursor:pointer;{hue}{more}">'
             + (ico(s["icon"], "1.2em").replace("<svg ", """<svg data-i="{1}" """, 1) if s["icon"] else "") + f'<span data-i="{{2}}">{e(s["words"])}</span></button>')
    k = id if row else id + 1; b = re.sub(r"\{([012])\}", lambda m: str(k + int(m[1])), b)
    return b if row else f'<div data-i="{id}" style="display:flex;width:100%;justify-content:{al}">{b}</div>'

WRITE = "You are Dizzy, a senior mobile product designer who writes front-end code. You write ONE new part for an existing phone screen. The rest of the screen is finished and stays as it is. The new part looks as if it had always been there."
def bare(h):
    """HTML as an example for the model: drawings by name, no ids."""
    h = re.sub(r'<svg\b[^>]*?(?:data-icon="([\w-]*)")?[^>]*>.*?</svg>', lambda m: f'<i data-lucide="{m[1] or "circle"}" class="w-5 h-5"></i>', h, flags=re.S); h = re.sub(r'(<[^>]*\bdata-ph="([^"]*)"[^>]*>)', r'<div data-photo="\2">', h)
    return re.sub(r'\sdata-(?!lucide|photo|chart|map)[\w-]+(="[^"]*")?|\s(role|tabindex|aria-[\w-]+|style)="[^"]*"', "", h)
def write(st, app, me, s, near, brand, o, note="", temp=.3, on=None):
    art = brand.get("art"); t = st.tokens(brand); look = "The look of this app:\n" + F.art_lines(art, True) if art else A.system_text(t, brand.get("dark")); side = s["at"] in ("left", "right"); x = s["line"]
    q = (f'App: {app}. Screen: {me}.\n{look}{LO.system_note(brand)}\n\nThis part is already on the screen. It shows you the letters, corners and spacing that the screen uses. Do not repeat it:\n{bare(near)[:2600]}\n\nThe new part goes {({"before": "directly above it", "after": "directly below it", "first": "inside it, as the first thing", "last": "inside it, as the last thing", "left": "to the left of it, in the same row", "right": "to the right of it, in the same row"})[s["at"]]}. '
         f'It is {max(60, 390 - x["w"] - 60) if side else min(390, max(120, x["w"]))} px wide at most.\n\nThe new part: {s["what"]}\n{"It shows each of these: " + ", ".join(s["must"]) + chr(10) if s.get("must") else ""}{note}\nWrite only this new part, as one <div> with Tailwind utility classes. It stands in the normal flow: no absolute or fixed position, no bar at the bottom. It is this one thing and nothing more: no heading, no example results and no buttons that were not asked for. Icons by name with <i data-lucide="name">, photos with <div data-photo="what it shows" class="w-full h-40 rounded-xl">, a barcode or QR code with <div data-code="bar"></div> or <div data-code="qr"></div>.')
    h = st.llm.text(WRITE, q, "design", "<div", 1500, temp, until=H.closes(1), on=on); a, b = H.element_at(h, 0); h = h[a:b]
    return h if h.endswith("</div>") else H.close_all(h) if h.count("<") > 4 else None

# ---------------------------------------------------------------- carrying the steps out
top_id = lambda html: max((int(x) for x in re.findall(r'data-i="(\d+)"', html)), default=0)
def spot_at(html, s):
    """Where in the text of the page the new piece goes, and whether it stands in a row there."""
    a, b = H.find_part(html, s["n"]); gt = H.TAG.match(html, a).end()
    if s["at"] == "first" or s["at"] == "last": return (gt if s["at"] == "first" else html.rfind("</", a, b)), None
    return (a if s["at"] in ("before", "left") else b), None
def put(html, at, part): return html[:at] + part + html[at:]
def swap(html, id, part): a, b = H.find_part(html, id); return html[:a] + part + html[b:]
def seat(st, html, brand, ids, o, keep=False): return st.c.b.eval(BR._js(BR.PAGE) + f"\ndzSeat({json.dumps(ids)},{json.dumps({'edge': o['edge'], 'gap': o['gap'], 'keep': keep})})", st.c.page(html, brand))
def words_of(h): return [w for w in re.findall(r"[\w’']+", HT.unescape(re.sub(r"<[^>]+>", " ", h)).lower()) if len(w) > 2]
def linked(html, id, words, screens, sid, x, wide):
    """What a tap on a new button does: the page with this name, or it is marked as open."""
    ln, left = K.rules([{"i": id, "kind": "button", "text": words, "x": x["x"], "y": x["y"], "w": 80, "h": 44, "fill": "", "bar": False, "on": False}], screens, sid, None); l = ln.get(id) or {"do": "missing", "name": ""}
    return K.apply(html, {id: l}), l
def add(st, html, meta, s, brand, sid, app, me, screens, o, w):
    """-> (html, id of the new part, what was done) or None"""
    x = s["line"]; id = top_id(html) + 1; side = s["at"] in ("left", "right"); q = f"“{(x.get('t') or x.get('icon') or x['k'])[:40]}”"; where = {"before": f"above {q}", "after": f"below {q}", "first": f"at the top of {q}", "last": f"at the end of {q}", "left": f"left of {q}", "right": f"right of {q}"}[s["at"]]
    if s["at"] == "before" and o.get("top") and o["show"] and x["i"] == o["show"][0]["i"] and x["d"] == 0 and not s.get("fixed"): s = {**s, "n": o["top"]}; where = "at the top"
    if s["kind"] == "icon" and s["at"] in ("right", "last") and H.find_part(html, x["i"]):   # the head has an empty place at its end that keeps the title in the middle: that is where it goes
        a, b = H.find_part(html, x["i"]); slot = r'<div\b(?=[^>]*\bclass="[^"]*\bw-(?:8|9|10|11|12|\[(?:3[2-9]|4\d)px\])(?![\w.])[^"]*")[^>]*(?=>\s*</div>)'; m = re.compile(r"\s*" + slot).match(html, b) or re.compile(slot + r"(?=>\s*</div>\s*</div>\s*$)").search(html[:b], a)
        if m: z = LO.css(s["style"], "ic").get("width", "24px"); i = ico(s["icon"], z).replace("<svg ", f'<svg data-i="{id}" ', 1); tag = re.sub(r'\sstyle="[^"]*"', "", m[0]) + ' style="display:flex;align-items:center;justify-content:center;min-height:44px"'; return html[:m.start()] + tag + ">" + i + html[m.end() + 1:], id, f"Added the icon “{s['icon'].replace('-', ' ')}” {where}."
    if s["kind"] == "icon" and side and x["k"] in ("text", "button"):   # a symbol beside words is part of the line, so it always sits right
        a, b = H.find_part(html, x["i"]); gt = H.TAG.match(html, a).end(); end = html.rfind("</", a, b); css = LO.css(s["style"], "ic"); z = css.get("width", "1.05em")
        if s.get("corner") and s["at"] == "right" and x["k"] == "text" and x["w"] >= 280 and x["y"] < 200:   # a title over the whole width: the corner is its far end, not the place after its last letter
            z = css.get("width", "24px"); i = ico(s["icon"], z).replace("<svg ", f'<svg data-i="{id}" ', 1).replace("flex:none;", "float:right;margin-top:max(0px,calc((1lh - " + z + ")/2));" + "".join(f"{k}:{v};" for k, v in css.items() if k not in ("width", "height")), 1); return put(html, gt, i), id, f"Added the icon “{s['icon'].replace('-', ' ')}” at the top right."
        i = ico(s["icon"], z).replace("<svg ", f'<svg data-i="{id}" ', 1).replace("flex:none;", f'flex:none;margin-{"right" if s["at"] == "left" else "left"}:.35em;' + "".join(f"{k}:{v};" for k, v in css.items() if k not in ("width", "height")), 1)
        return put(html, gt if s["at"] == "left" else end, i), id, f"Added the icon “{s['icon'].replace('-', ' ')}” {where}."
    if s["at"] in ("before", "after") and x.get("row") and not s.get("fixed"):   # above and below are meant by eye: in a row that is outside of the row
        L = o["L"]; i = L.index(x)
        while x.get("row") and i > 0:
            i -= 1
            if L[i]["d"] < x["d"]: x = L[i]
        if x.get("row"):   # what holds it is outside of what was selected
            L = (outline(st, html, brand) or {}).get("L") or []; me1 = next((y for y in L if y["i"] == x["i"]), None); x = next((y for y in reversed(above(L, me1)) if not y.get("row")), x) if me1 else x
        if not x.get("row"): s = {**s, "n": x["i"], "line": x}
    at, _ = spot_at(html, s); row = side or bool(x.get("row")) and s["at"] in ("before", "after")
    if side and not x.get("row"):   # not in a row yet: line n and the new piece get one
        a, b = H.find_part(html, x["i"]); old = html[a:b]; g = re.search(r"(?<![\w-])p[xrl]?-(?:\[(\d+)px\]|(\d+))(?![\w.])", re.match(r"<[^>]*>", old)[0]); g = g and (int(g[1]) if g[1] else int(g[2]) * 4)   # a line with its own distance to the edges: the new piece keeps the same
        box = f'<div data-i="{id}" style="display:flex;align-items:center;gap:12px;width:100%;box-sizing:border-box{f";padding-{'left' if s['at'] == 'left' else 'right'}:{g}px" if g and 8 <= g <= 40 else ""}{";justify-content:space-between" if s["align"] == "right" or s["at"] == "right" and s["kind"] != "text" else ""}">'; html = html[:a] + box + old + "</div>" + html[b:]; at = a + len(box) + (0 if s["at"] == "left" else len(old)); id += 1
    if s["kind"] != "block":
        part = piece(s, w, id, row); new = put(html, at, part); r = seat(st, new, brand, [str(id)], o, row)[0]; new = swap(new, id, r["part"]) if not r.get("gone") else new; kind = {"text": f"“{s['words'][:50]}”", "button": f"the button “{s['words'][:40]}”", "icon": f"the icon “{s['icon'].replace('-', ' ')}”"}[s["kind"]]; said = f"Added {kind} {where}."
        if r.get("gone") or r["wide"] or r["w"] < 4: return None
        if s["kind"] == "button":
            b = int(re.search(r'<button[^>]*?data-i="(\d+)"', new[H.find_part(new, id)[0]:])[1]); new, l = linked(new, b, s["words"], screens, sid, x, w)
            if l["do"] == "go": said += f" It opens {next(z['name'] for z in screens if z['id'] == l['to'])}."
        return new, id, said
    a, b = H.find_part(html, s["n"]); near = html[a:b]; have = set(words_of(near)); want = set(words_of(s["what"])); note = ""
    for n in range(3):
        st.step("Drawing the new part" if not n else "Drawing it once more", screen=sid, phase="draw", target=s["n"]); h = write(st, app, me, s, near, brand, o, note, .3 + .2 * n)
        if st.llm.stop.is_set(): raise M.Stopped()
        if not h: note = "Keep it short."; continue
        gone = [z for z in s.get("must") or [] if z.lower() not in HT.unescape(re.sub(r"<[^>]+>", " ", h)).lower()]
        if gone and n < 2: note = f"Your last answer did not show {', '.join(gone)}. Show each of them."; continue
        W = words_of(h); copy = [z for z in W if z in have and z not in want]
        if len(W) >= 3 and len(copy) > .6 * len(W): note = "Your last answer repeated the part that is there already. Write only what is new."; continue
        h = re.sub(r"(?<![\w-])(?:fixed|sticky)(?![\w-])", "", named(h)); h = re.sub(r"\sdata-(?:i|go|tr|toggle|pick|on|ok|miss|k|m)(?:=\"[^\"]*\")?", "", h); h = re.sub(r"^\s*<([\w-]+)", rf'<\1 data-i="{id}"', h, count=1)
        import orchestrator as OR
        full = put(html, at, h); r = st.finish(OR.wrap(OR.inner(full), meta, brand), brand, sid, app, screens, None, meta=meta)["html"]; got = H.find_part(r, id)
        if not got: continue
        part = LO.tied(r[got[0]:got[1]], str(id)); css = LO.at_home("".join(re.findall(r"<style[^>]*>(.*?)</style>", r, re.S)), r, html); rule = f"/*cz{id}*/{LO.only(re.sub(r'/[*]cz.*?[*]/', '', css), LO.classes(part), str(id))}/*cz*/"
        new = put(html, at, part); m = re.search(r"<style[^>]*>", new)
        if m: e = new.index("</style>", m.end()); new = new[:e] + rule + new[e:]
        else: new = f"<style>{rule}</style>" + new
        q2 = seat(st, new, brand, [str(id)], o, row)[0]
        if q2.get("gone") or q2["w"] < 8 or q2["h"] < 4: note = "Your last answer was empty."; continue
        if q2["wide"]: note = "Your last answer was wider than the screen. Let things wrap or shrink."; continue
        if q2["h"] > 620: note = "Your last answer was much too high. Keep it compact."; continue
        return swap(new, id, q2["part"]), id, f"Added a new part {where}."
    return None

def lift(html, i):
    """The page without this element; a box that would stand empty after it goes too. -> (page, element)"""
    a, b = H.find_part(html, i); part = html[a:b]
    while True:
        up = [m for m in re.finditer(r'<([a-zA-Z][\w-]*)([^>]*)\bdata-i="(\d+)"[^>]*>', html[:a]) if H.element_at(html, m.start())[1] >= b]
        if not up or "dz-b" in up[-1].group(0) or "dz-bar" in up[-1].group(0): break
        s, e = H.element_at(html, up[-1].start())
        if html[up[-1].end():a].strip() or html[b:html.rfind("</", s, e)].strip(): break
        a, b = s, e
    return html[:a] + html[b:], part
def named_line(x): return f"“{x['t'][:40]}”" if x.get("t") else "the icon" if x["k"] == "icon" else "the " + x["k"]
def run(st, app, about, sid, me, html, meta, brand, screens, o, P, ask):
    """All steps, one after the other. -> {html, meta, issues, missing, said, touched, nav, left} . A step that does not work is told, the others stay."""
    from orchestrator import inner, same
    now = html; said = []; bad = []; touched = []; nav = []; w = look_of(st, brand, o); done = set(); miss = []
    for k, s in enumerate(P["steps"]):
        if st.llm.stop.is_set(): raise M.Stopped()
        if s["do"] == "nav": nav.append({k: v for k, v in s.items() if k != "do"}); continue
        x = s["line"]
        if not H.find_part(now, s["n"]): continue   # it went with a box around it
        st.step({"add": "Adding it", "remove": f"Taking {named_line(x)} away", "move": f"Moving {named_line(x)}", "words": "Changing the words", "icon": "Changing the icon", "style": "Changing the look", "change": "Changing this part"}[s["do"]], screen=sid, phase="fix", target=s["n"])
        if s["do"] == "add":
            r = add(st, now, meta, s, brand, sid, app, me, screens, o, w)
            if r: now, id, t = r; said.append(t); touched.append(str(id)); re.search(r'data-miss', now[slice(*H.find_part(now, id))]) and miss.append({"text": s["words"] or "", "name": s["words"] or ""})
            else: bad.append("the new part did not fit")
        elif s["do"] == "remove": now, _ = lift(now, s["n"]); said.append(f"Removed {named_line(x)}.")
        elif s["do"] == "move":
            at = H.find_part(now, s["to"]); me2 = H.find_part(now, s["n"])
            if not at or me2[0] <= at[0] and at[1] <= me2[1]: continue
            t, part = lift(now, s["n"]); at = H.find_part(t, s["to"])
            if not at: continue
            gt = H.TAG.match(t, at[0]).end(); p = {"before": at[0], "left": at[0], "after": at[1], "right": at[1], "first": gt, "last": t.rfind("</", *at)}[s["at"]]; now = put(t, p, part); touched.append(str(s["n"])); said.append(f"Moved {named_line(x)} {'above' if s['at'] in ('before', 'left') else 'below' if s['at'] in ('after', 'right') else 'into'} {named_line(s['line2'])}.")
        elif s["do"] == "words":
            a, b = H.find_part(now, s["n"]); old = now[a:b]; V = [m for m in re.finditer(r">([^<>]*[^\s<>][^<>]*)<", re.sub(r"<svg\b.*?</svg>", lambda m: "\0" * len(m[0]), old, flags=re.S)) if "\0" not in m[1]]
            if not V: bad.append("there are no words in it"); continue
            v = max(V, key=lambda m: len(m[1])); new = old[:v.start(1)] + HT.escape(s["to"], quote=False) + old[v.end(1):]
            if len(V) > 1 and " ".join(HT.unescape(m[1]).strip() for m in V) != HT.unescape(v[1]).strip() and x["k"] in ("row", "block"): r = st.change(now, meta, s["n"], f"The words become: {s['to']}", brand, sid, app, screens, None); new = None; now = r["html"] if r else now
            if new: now = now[:a] + new + now[b:]
            touched.append(str(s["n"])); said.append(f"“{(x.get('t') or '')[:40]}” is now “{s['to'][:60]}”.")
        elif s["do"] == "icon":
            a, b = H.find_part(now, s["n"]); m = re.search(r"<svg\b([^>]*)>.*?</svg>", now[a:b], re.S)
            if not m: bad.append("there is no icon in it"); continue
            n, ok = find(s["icon"]); head = re.sub(r'\sdata-(icon|ask)="[^"]*"', "", m[1]); keep = " ".join(re.findall(r'(?:class|style|data-[\w-]+|width|height|role|tabindex|stroke-width)(?:="[^"]*")?', head)); body = re.search(r">(.*)</svg>", svg(n, ""), re.S)[1]
            now = now[:a + m.start()] + f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" data-icon="{n}" {keep if "stroke-width" in keep else keep + " stroke-width=" + chr(34) + "1.75" + chr(34)}>{body}</svg>' + now[a + m.end():]; touched.append(str(s["n"])); said.append(f"The icon is now “{n.replace('-', ' ')}”.")
        elif s["do"] == "style":
            css = LO.css(s["style"], {"icon": "ic", "photo": "im", "button": "h"}.get(x["k"], "t"))
            if not css: bad.append("this look is not possible here"); continue
            a, b = H.find_part(now, s["n"]); gt = H.TAG.match(now, a).end(); tag = now[a:gt]; st1 = re.search(r'\sstyle="([^"]*)"', tag); had = [d for d in (st1[1].split(";") if st1 else []) if d.strip() and d.split(":")[0].strip() not in css and not ("background" in css and d.strip().startswith("background"))]
            v = ";".join(had + [f"{k}:{z}" for k, z in css.items()]).replace('"', "'"); tag = (tag[:st1.start()] + tag[st1.end():]) if st1 else tag; i = re.match(r"<[\w-]+", tag).end(); now = now[:a] + tag[:i] + f' style="{v}"' + tag[i:] + now[gt:]; touched.append(str(s["n"])); said.append(f"Changed the look of {named_line(x)}.")
        elif s["do"] == "change":
            a, b = H.find_part(now, s["n"]); r = st.change(now, meta, s["n"], s["what"] if len(P["steps"]) > 1 else ask, brand, sid, app, screens, None) if b - a < 14000 else None
            if r and not same(r["html"], now): now = r["html"]; touched.append(str(s["n"])); said.append(f"Changed {named_line(x)}.")
            else: bad.append(f"{named_line(x)} could not be changed this way")
    if inner(now) == inner(html): return {"html": None, "nav": nav, "said": " ".join(said), "bad": bad}
    au = st.c.audit(now, brand); st.checked(sid, au["issues"]); return {"html": now, "meta": meta, "issues": au["issues"], "missing": miss, "said": gather(said) + (f" Not done: {bad[0]}." if bad else ""), "touched": touched, "nav": nav, "bad": bad}

def gather(said):
    """Many times the same is said once."""
    out = {}
    for t in said: k = re.sub(r" (left|right|above|below) (?:of )?“.*$", "", t); out.setdefault(k, []).append(t)
    return " ".join(L[0] if len(set(L)) == 1 and len(L) == 1 else f"{k}, in {len(L)} places." if len(L) > 2 else " ".join(dict.fromkeys(L)) for k, L in out.items())
def edit(st, app, about, facts, tabs, screens, sid, me, html, meta, ask, brand, T=(), how=None, ctx=None):
    """-> the result of run(), {"redraw": True}, or None when the request was not understood"""
    if not T and not how and WHOLE.search(ask) and not PIECE.search(ask): return {"redraw": True}   # "I want it a little different": nobody has to look for a spot
    st.step("Finding the exact spot", screen=sid, phase="plan", target=T[0] if T else None); o = outline(st, html, brand, list(T) or None)
    if not o or not o["L"]: return None
    ui = bool(how)
    if len(T) == 1 and not how and LO.ADD.search(ask) or len(T) == 1 and not how and re.search(r"\bneed\b", ask, re.I):   # "below this I need ...": the selected part stays, the new thing goes next to it
        m = HERE.search(ask); how = m and ("before" if (m[1] or m[2]).lower() in ("above", "before", "on top of", "over") else "after") or None
    marked = how if ui else None
    past = [str(p) for p in ((ctx or {}).get("past") or []) if p]; whole = not T and not how and bool(WHOLE.search(ask) or not PIECE.search(ask)); P = None
    for n in range(2):
        P = plan(st, app, me, ask, o, tabs, past, bool(T), how, "Your last answer could not be used. Use only the steps above and line numbers that exist." if n else "", whole, .1 + .3 * n)
        if P: break
    if not P and how and o["show"]: x = o["show"][0]; P = {"say": "", "steps": [{"do": "add", "at": how, "n": x["i"], "line": x, "kind": "block", "words": "", "icon": "", "size": "", "look": "", "align": "", "what": ask[:900], "style": {}}]}   # the place is known and so is the wish
    if not P: return None
    if marked: P["steps"] = [{**s, "fixed": True} for s in P["steps"]]
    if P["say"] and ctx is not None: st.emit("think", screen=sid, done=True, think=P["say"], do="", keep="Everything else stays as it is.")
    if P["steps"][0]["do"] == "redraw": return {"redraw": True}
    r = run(st, app, about, sid, me, html, meta, brand, screens, o, P, ask)
    return r
