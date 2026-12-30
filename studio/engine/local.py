"""Changes that stay inside what the person selected.
The model never gets to write anything else: it sees the rest of the screen as context, answers about numbered selected things only,
and code puts the answer back in exactly those places. So a change cannot leak, whatever the model writes."""
import json, re
import agents as A, compose as C, dz_html as H, hands as HD

ADD = re.compile(r"\b(add|insert|include|put|place|append|new|another|one more|extra|more|with an?|duplicate|repeat|split)\b", re.I)
NEAR = re.compile(r"\b(below|under(?:neath)?|after|above|before|on top of|next to|beside|between)\b", re.I)
line1 = lambda d: C.name(d) + ("".join(f' "{C.TITLE(d.get(k))[:40]}"' for k in ("title",) if C.TITLE(d.get(k)))) + (f" ({len(d['items'])} items)" if isinstance(d.get("items"), list) else "") + (" with the button " + " and ".join(f'"{b[:24]}"' for b in C.buttons(d)) if C.buttons(d) and C.name(d) != "button" else "")
whole = lambda d: line1(d) + ": " + dump(d)[:700]   # the selected part with everything in it: with the name alone the plan guessed which button was meant
dump = lambda d: json.dumps(C.slim(d), ensure_ascii=False, separators=(",", ":"))

RULE = """
You now change one part of an existing screen. The person selected only the components with a number. Everything else is fixed: you see it only to know what is around.
Answer with these lines, nothing else:
{"do":"replace","n":1,"c":"list","title":"Nearby","items":[...]} changes selected component 1. Write only the fields that change; the others stay. A list is written completely, with the items that stay. A field set to null is taken away. Another "c" turns it into that component
{"do":"after","n":1,"c":"stats","items":[...]} adds a component directly after selected component 1, only when the person asks for something new
{"do":"remove","n":1} takes the whole selected component 1 out. Never use it for one thing in it: set that field to null instead, as in {"do":"replace","n":1,"badge":null}
{"do":"outside"} only when the request names a thing that is in none of the selected components. Looks, size, space, corners, colour, position and buttons of a selected component are never outside
A component may also have "style" with one or more of: "tint" (a colour as #hex for this component only), "buttons" (how big its buttons are: "small" is low and only as wide as the words, "medium", or "full" for the whole width), "size" (0.8 to 1.4, only the size of the words), "pad" (space inside in pixels, always a number: 16 is normal, 8 is tight, 24 is airy), "radius" (pixels), "align" ("left" or "center"), "back" ("none", "surface", "soft", "brand", "dark"). Use it only when the request is about looks.
Keep all words and numbers that the request does not mention. Never use words from the examples above."""

def system_note(brand): return "\n\n" + brand["rules"].strip() if brand and brand.get("rules") else ""

def comps(llm, ask, sel, around, app="", about="", me="", names=(), brand=None, facts=()):
    """Whole components are selected. -> (list of ops on `sel`, was it about something else?)"""
    cat, _ = C.catalogue(); L = [s["node"] for s in sel]
    q = (f"App: {app}, {A.app_kind(about)}. Screen: {me}." + (f"\nScreens that exist, for \"to\": {', '.join(names)}." if names else "") + (f"\nFacts of this app: {'; '.join(map(str, facts))}." if facts else "") +
         "\n\nThe screen from top to bottom, fixed:\n" + "\n".join("- " + x for x in around) + "\n\nSelected:\n" + "\n".join(f"{i + 1}. {dump(d)}" for i, d in enumerate(L)) + "\n" + C.with_buttons(L, "selected component") + RULE + system_note(brand) + f"\n\nRequest: {ask}\n\nThe lines that change:")
    t = llm.text(C.HOW + cat + C.EXAMPLES, q, C.WRITER, '{"do":"', 1400, 0.2, until=lambda s: s.endswith("\n\n") or s.count("\n") > 12, keep="kit")
    ops = [o for o in C.ops(t, L, 1 if len(L) == 1 else None)]; return ops, '"outside"' in t and not ops

def spread(L, ops, ask):
    """ops -> what happens to every selected component: [{at, node | remove, add: []}]"""
    out = [{"at": i, "add": []} for i in range(len(L))]; new = bool(ADD.search(ask))
    for o in ops:
        if o["do"] == "after":
            if new: n = max(1, o["n"]); out[min(n, len(L)) - 1]["add"].append(C.apply([], [{**o, "n": 0}])[0])
            continue
        x = out[o["n"] - 1]
        if o["do"] == "remove": x["remove"] = True
        else: x["node"] = hold(L[o["n"] - 1], C.apply([L[o["n"] - 1]], [{**o, "n": 1}])[0], o)
    return [x for x in out if x["add"] or x.get("remove") or x.get("node") not in (None, L[x["at"]])]

def hold(old, new, said):
    """What the person made by hand, and links nobody asked to change, survive when the model writes a list again."""
    if C.name(old) != C.name(new): return new
    A1, B1 = old.get("items"), new.get("items")
    if isinstance(A1, list) and isinstance(B1, list) and "items" in said:
        by = {C.norm(C.TITLE(x)): x for x in A1 if isinstance(x, dict) and C.TITLE(x)}; out = []
        for i, x in enumerate(B1):
            if not isinstance(x, dict): out.append(x); continue
            o = by.get(C.norm(C.TITLE(x))); y = A1[i] if o is None and len(A1) == len(B1) and isinstance(A1[i], dict) else None
            if o: x = {**{k: v for k, v in o.items() if k != "c" or not x.get("c")}, **x}
            elif y: x = {**{k: v for k, v in y.items() if k in ("to", "on", "kind", "tr")}, **x}
            out.append({k: v for k, v in x.items() if v is not None})
        new = {**new, "items": out}
    return new

# ---- a text, an icon, a picture, one row
BIT_SYS = "You are Dizzy, a senior mobile product designer. A person points at single elements of a phone screen. You change exactly these elements and nothing else. You answer only with JSON lines, one for each element that changes."
KINDS = {"t": 'text, change it with "text"', "ic": 'icon, change it with "icon" (one plain word: bell, coffee, wallet)', "im": 'picture, change it with "img" (2 to 4 words that say what the photo shows)', "n": 'item, change it with "set": an object with any of title, text, value, badge, icon, img, on, to. A field set to null is taken away', "h": 'button, change it with "set": an object with any of title, icon, to'}
STYLE = 'Looks are changed with "style": an object with any of color, back (colour behind it), size (pixels), weight (400 to 800), align (left, center, right), radius, pad, opacity (0 to 1), caps (true or false), italic, underline. Colours: primary, accent, text, muted, on-primary, soft, surface, background, line, success, warning, error, white, black, or #hex when the person names a colour.'
def bits(llm, ask, sel, around, app="", about="", me="", names=(), brand=None, facts=()):
    show = []
    for i, s in enumerate(sel):
        k = s["key"].split(":")[0]; v = s.get("value"); w = v if isinstance(v, str) else dump(v) if isinstance(v, dict) else "" if v is None else str(v)
        show.append(f'{i + 1}. {KINDS.get(k, KINDS["t"])}. Now: {json.dumps(w, ensure_ascii=False) if isinstance(v, str) else w}' + (f", {s['now']}" if s.get("now") else "") + f'. It is the {s.get("label", "part")} of: {dump(s["node"])[:600]}')
    q = (f"App: {app}, {A.app_kind(about)}. Screen: {me}." + (f"\nScreens that exist, for \"to\": {', '.join(names)}." if names else "") + (f"\nFacts of this app: {'; '.join(map(str, facts))}." if facts else "") + "\n\nSelected elements:\n" + "\n".join(show) + "\n\n" + STYLE + system_note(brand) +
         '\n\nExamples of lines:\n{"n":1,"text":"See you at six"}\n{"n":1,"style":{"color":"primary","size":20}}\n{"n":2,"set":{"title":"Oat milk","value":"$3.20"}}\n{"n":1,"remove":true}\n{"n":1,"outside":true} when the request cannot be done with this element alone, for example adding things next to it\n'
         f"Change only what the request asks for.\n\nRequest: {ask}\n\nThe lines:")
    t = llm.text(BIT_SYS, q, None, '{"n":', 160 + 120 * len(sel), .1, until=lambda s: s.endswith("\n\n") or s.count("\n") > len(sel) + 2); out, wide = [], False
    for x in t.split("\n"):
        d = None
        for f in (x.strip().rstrip(","), C.close(x.strip())):
            try: d = json.loads(f); break
            except Exception: pass
        try: n = int(d["n"])
        except Exception: continue
        if not 1 <= n <= len(sel): continue
        if d.get("outside"): wide = True; continue
        c = bit(d, sel[n - 1])
        if c: out.append({"at": n - 1, **c})
    return out, wide and not out

TOK = {"primary": "primary", "accent": "s300", "text": "text", "muted": "muted", "on-primary": "onp", "soft": "soft", "surface": "surface", "background": "bg", "line": "line", "success": "ok", "warning": "warn", "error": "bad", "primary-light": "p100", "primary-dark": "p700"}
def paint(v):
    v = HD.colour(v) if isinstance(v, str) else None
    return None if not v else f"var(--{TOK[v]})" if v in TOK else "transparent" if v == "none" else v
def css(st, kind):
    """Style words -> a few safe declarations. Anything unknown is dropped."""
    o = {}
    if not isinstance(st, dict): return o
    def px(v, a, b):
        try: return f"{max(a, min(b, float(re.sub(r'(px|pt)$', '', str(v).strip())))):g}px"
        except ValueError: return None
    if paint(st.get("color")): o["color"] = paint(st["color"])
    if paint(st.get("back")): o["background"] = paint(st["back"])
    if st.get("size") is not None and (v := px(st["size"], 9, 96)): o.update({"width": v, "height": v} if kind in ("ic", "im") else {"font-size": v, "line-height": "1.25"})
    if str(st.get("weight", "")).isdigit(): o["font-weight"] = str(max(100, min(900, int(st["weight"]))))
    if st.get("align") in ("left", "center", "right"): o["text-align"] = st["align"]
    if st.get("radius") is not None and (v := px(st["radius"], 0, 999)): o["border-radius"] = v
    if st.get("pad") is not None and (v := px(st["pad"], 0, 80)): o["padding"] = v
    try:
        if st.get("opacity") is not None: x = float(str(st["opacity"]).rstrip("%")); o["opacity"] = f"{max(0, min(1, x / 100 if x > 1 else x)):g}"
    except ValueError: pass
    if isinstance(st.get("caps"), bool): o["text-transform"] = "uppercase" if st["caps"] else "none"
    if isinstance(st.get("italic"), bool): o["font-style"] = "italic" if st["italic"] else "normal"
    if isinstance(st.get("underline"), bool): o["text-decoration"] = "underline" if st["underline"] else "none"
    return o
def bit(d, s):
    k = s["key"].split(":")[0]; o = {}; st = css(d.get("style"), k)
    if d.get("remove") is True: return {"remove": True}
    if k == "t":
        v = d.get("text", (d.get("set") or {}).get("title") if isinstance(d.get("set"), dict) else None)
        if isinstance(v, (str, int, float)) and not isinstance(v, bool) and str(v) != str(s.get("value")): o["value"] = str(v)[:400]
    elif k in ("ic", "im"):
        v = d.get("icon" if k == "ic" else "img")
        if isinstance(v, str) and v.strip(): o["value"] = v.strip()[:80] if k == "ic" else {"q": v.strip()[:80]}
    else:
        v = d.get("set") if isinstance(d.get("set"), dict) else {}
        if isinstance(d.get("text"), str) and k == "h": v = {**v, "title": d["text"]}
        v = {a: b for a, b in v.items() if a in ("title", "text", "value", "badge", "icon", "img", "on", "to") and (b is None or isinstance(b, (str, int, float, bool)))}
        if v: o["set"] = {a: {"q": b} if a == "img" and isinstance(b, str) else b for a, b in v.items()}
    if st: o["style"] = st
    return o or None

# ---- an empty place between two parts
def here(llm, ask, before, after, around, app="", about="", me="", names=(), brand=None, facts=()):
    cat, _ = C.catalogue()
    q = (f"App: {app}, {A.app_kind(about)}. Screen: {me}." + (f"\nScreens that exist, for \"to\": {', '.join(names)}." if names else "") + (f"\nFacts of this app: {'; '.join(map(str, facts))}." if facts else "") + "\n\nThe screen from top to bottom, fixed:\n" + "\n".join("- " + x for x in around) +
         f"\n\nThe person marked the empty place " + (f"after {before}" if before else "at the top") + (f" and before {after}" if after else "") + f". Write only what goes there: one component, or two if the request needs it. No header and no bar at the bottom.{system_note(brand)}\n\nRequest: {ask}\n\nThe new component, as one JSON line:")
    zone = C.catalogue()[1]; t = llm.text(C.HOW + cat + C.EXAMPLES, q, C.WRITER, '{"c":"', 700, .3, until=lambda s: s.count("\n") >= 2 or s.endswith("\n\n"), keep="kit"); return [d for d in C.own_words(C.read(t), q) if zone.get(C.name(d), "body") == "body"][:2]

# ---- in words: made by comparing, so it is always true
SAYS = {"title": "the title", "text": "the second line", "value": "the value", "badge": "the badge", "icon": "the icon", "img": "the picture", "items": "the items", "button": "the button", "button2": "the second button", "action": "the link at the right", "v": "the look", "_s": "the style", "c": "the kind of component", "to": "where it leads", "hint": "the hint", "on": "what is chosen", "user": "the person", "lines": "the lines"}
def join(L): return L[0] if len(L) == 1 else ", ".join(L[:-1]) + " and " + L[-1]
def said(changes, sel):
    out = []
    for c in changes:
        s = sel[c["at"]] if sel else {}; n = s.get("label") or "part"; old = s.get("node") or {}
        if c.get("remove"): out.append(f"Removed {n}.")
        if c.get("node"):
            if C.name(c["node"]) != C.name(old): out.append(f"{n} is now a {C.name(c['node']).replace('-', ' ')}.")
            elif (z := C.sized(old, c["node"])): out.append(z)
            else:
                D = [k for k in {**old, **c["node"]} if old.get(k) != c["node"].get(k)]; w = list(dict.fromkeys(SAYS.get(k, k.strip("_")) for k in D))
                a, b = len(old.get("items") or []), len(c["node"].get("items") or []); w = [f"the items, from {a} to {b}" if x == "the items" and a != b else x for x in w]; w = [y for x in w for y in (["the " + z for z in C.looked(old, c["node"])] or [x] if x == "the style" else [x])]
                if D == ["items"] and (g := C.fewer(old, c["node"])): out.append(f"Removed {join([f'“{x[:40]}”' for x in g])} from {n}.")
                elif D and all(k in SAYS and old.get(k) and not c["node"].get(k) for k in D): out.append(f"Removed {join([SAYS[k] for k in D])} from {n}.")
                elif w: out.append(f"Changed {join(w)} of {n}.")
        if isinstance(c.get("value"), str) and s: out.append(f"“{str(s.get('value') or n)[:40]}” is now “{c['value'][:60]}”.")
        if isinstance(c.get("value"), dict): out.append(f"New picture: {c['value'].get('q', '')}.")
        if c.get("set"): out.append(f"Changed {join([SAYS.get(k, k) for k in c['set']])} of {n}.")
        if c.get("style"): out.append(f"Changed the look of {n}.")
        for a in c.get("add") or []: out.append(f"Added {C.name(a).replace('-', ' ')}{' “' + C.TITLE(a.get('title'))[:40] + '”' if C.TITLE(a.get('title')) else ''}.")
    return " ".join(dict.fromkeys(out))[:400]

# ---- freehand screens: HTML the designer wrote. One element is taken from the new page, the rest of the old page stays as it is, byte for byte
def rules(css):
    out, d, a, q = [], 0, 0, ""
    for i, ch in enumerate(css):
        if q:
            if ch == q and css[i - 1] != "\\": q = ""
        elif ch in "\"'": q = ch
        elif ch == "{": d += 1
        elif ch == "}":
            d -= 1
            if d == 0: out.append(css[a:i + 1].strip()); a = i + 1
    return out
CLS = re.compile(r"\.((?:\\[0-9a-fA-F]{1,6} ?|\\.|[\w-])+)")
unesc = lambda s: re.sub(r"\\(?:([0-9a-fA-F]{1,6}) ?|(.))", lambda m: chr(int(m.group(1), 16)) if m.group(1) else m.group(2), s)
def only(css, classes, pid):
    """The rules one element needs, tied to that element. They also win over the rules of the page."""
    tie = f':is([data-cz="{pid}"],[data-cz="{pid}"] *)'; out = []
    for r in rules(css):
        i = r.index("{"); head, body = r[:i], r[i:]
        if head.startswith("@"):
            if head.startswith("@media") or head.startswith("@supports"):
                inner = only(body[1:-1], classes, pid)
                if inner: out.append(head + "{" + inner + "}")
            elif head.startswith("@keyframes"): out.append(r)
            continue
        S = []
        for s in split(head):
            m = CLS.search(re.sub(r"(?<!\\)\[(?:\\.|[^\]\\])*\]", lambda x: "\0" * len(x.group(0)), s))
            if m and unesc(m.group(1)) in classes: S.append(s[:m.end()] + tie + s[m.end():])
        if S: out.append(",".join(S) + body)
    return "".join(out)
def split(s):
    out, d, a = [], 0, 0
    for i, c in enumerate(s):
        if c == "\\": continue
        if c in "([" and s[i - 1:i] != "\\": d += 1
        elif c in ")]" and d and s[i - 1] != "\\": d -= 1
        elif c == "," and not d and s[i - 1] != "\\": out.append(s[a:i]); a = i + 1
    return out + [s[a:]]
def classes(part): return {c for m in re.findall(r'\sclass="([^"]*)"', part) for c in re.sub("&amp;", "&", re.sub("&gt;", ">", re.sub("&#39;", "'", m))).split()}
def kids(part):
    p = part.index(">") + 1; end = part.rindex("<"); out = []
    while True:
        m = re.compile(r"<[a-zA-Z]").search(part, p, end)
        if not m: return out
        a, e = H.element_at(part, m.start()); out.append(part[a:e]); p = max(e, m.end())
def home_of(html): m = re.search(r'<div class="m[^>]*\bdata-m="([^"]*)"', html); return m.group(1) if m else ""
def at_home(css, new, old):
    """Rules are tied to the number of a page. A page that was copied keeps the number of the first one, so rules from elsewhere take over the number of the page they go to."""
    a, b = home_of(new), home_of(old); return css.replace(f'[data-m="{a}"]', f'[data-m="{b}"]') if a and b and a != b else css
def tied(part, pid): return re.sub(r"^\s*<([\w-]+)", rf'<\1 data-cz="{pid}"', re.sub(r'\sdata-cz="[^"]*"', "", part), count=1)
def graft(old, new, pid, how=None):
    """`old` with element `pid` as it is in `new`. how "after"/"before": `new` wraps the old element together with something added; only the added part is taken."""
    a, b = H.find_part(old, pid), H.find_part(new, pid)
    if not a or not b: return None
    css = re.search(r"<style[^>]*>(.*?)</style>", new, re.S); css = at_home(css.group(1) if css else "", new, old); part = new[b[0]:b[1]]
    if how:
        K = kids(part)
        if len(K) < 2: return None
        K = K[1:] if how == "after" else K[:-1]; P = []
        for k in K[:3]:
            i = re.search(r'\sdata-i="(\d+)"', k[:k.index(">") + 1])
            if i: P.append((i.group(1), tied(k, i.group(1))))
        if not P: return None
        at = a[1] if how == "after" else a[0]; out = old[:at] + "".join(p for _, p in P) + old[at:]
    else: P = [(str(pid), tied(part, pid))]; out = old[:a[0]] + P[0][1] + old[a[1]:]
    m = re.search(r"<style[^>]*>", out)
    if not m: return out
    end = out.index("</style>", m.end()); sheet = out[m.end():end]; have = {p for p, _ in P}; body = out[end:]
    sheet = re.sub(r"/\*cz(\d+)\*/.*?/\*cz\*/", lambda x: "" if x.group(1) in have or f'data-cz="{x.group(1)}"' not in body else x.group(0), sheet, flags=re.S)
    return out[:m.end()] + sheet + "".join(f"/*cz{i}*/{only(re.sub(r'/[*]cz.*?[*]/', '', css), classes(p), i)}/*cz*/" for i, p in P) + body
def rest(html, pid):
    """The page without this element and without the added styles, to prove that nothing else changed."""
    a = H.find_part(html, pid); h = html[:a[0]] + html[a[1]:] if a else html; return re.sub(r"/\*cz\d+\*/.*?/\*cz\*/", "", h, flags=re.S)

# ---- comments
READ_SYS = "You are Dizzy, a senior mobile product designer who works through review comments on an app. You answer in JSON only."
def read(llm, app, about, screen, on, thread, around, screens, facts=()):
    """What does this comment want? change it, answer it, ask back, make a screen, or set where a tap leads."""
    talk = "\n".join(f"{'You' if m.get('agent') else m.get('by') or 'Person'}: {m['text']}" for m in thread); last = next((m["text"] for m in reversed(thread) if not m.get("agent")), "")
    q = (f"App: {app}, {A.app_kind(about)}. Screens: {', '.join(screens)}.\nThe comment is on the screen \"{screen}\", " + (f"on this part: {on}" if on else "on the screen as a whole") + ".\nThe screen from top to bottom:\n" + "\n".join("- " + x for x in around[:14]) + (f"\nFacts of this app: {'; '.join(map(str, facts))}." if facts else "") + f"\n\nThe comment:\n{talk}\n\n"
         "Decide what it wants. Return ONLY JSON, one of these:\n"
         '{"act":"change","request":"what to change, as one clear instruction"} for any wish or complaint about how this part or screen looks, reads or is arranged\n'
         '{"act":"screen","name":"1 to 3 words","purpose":"one sentence"} only if it asks for a new screen that does not exist yet\n'
         '{"act":"link","to":"exact name of a screen that exists","button":"words on the button, if the comment names one"} if it says where a tap should lead\n'
         '{"act":"answer","say":"one or two short sentences"} if it is only a question. Say only what the screen above shows\n'
         '{"act":"ask","say":"one short question"} only if nobody could tell what to do')
    d = llm.json(READ_SYS, q, None, 220) or {}; act = d.get("act"); say = str(d.get("say") or "").strip()[:300]
    if act == "screen" and d.get("name"): return {"act": "screen", "name": str(d["name"])[:28], "purpose": str(d.get("purpose") or last)[:240]}
    if act == "link":
        to = next((s for s in screens if C.norm(s) == C.norm(d.get("to"))), None)
        if to: return {"act": "link", "to": to, "button": str(d.get("button") or "")[:60]}
    if act in ("answer", "ask") and say and (act == "ask" or "?" in last): return {"act": act, "say": say}
    mine = [m for m in thread if not m.get("agent")]; return {"act": "change", "request": last if len(mine) == 1 or not d.get("request") else str(d["request"])[:400]}   # the person's own words, unless the wish is spread over several messages
