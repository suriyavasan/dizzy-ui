"""The agent uses the hand tools: a wish about layers becomes a short list of commands that the interface carries out and can undo in one step.
Also here: screens that are missing, a screen from a picture, and a sketch made of boxes turned into real parts."""
import json, re
SYS = "You are the hands of a design tool for phone screens. You answer with commands, one JSON object per line, and nothing else."
HOW = """The screen is 390 wide. x and y are the left top corner in pixels, counted inside the parent layer.

Commands:
{"do":"set","n":[1,2],...} changes layers. Use only the fields that change:
  "x","y","w","h" numbers; "text" new words; "fill" a colour; "gradient":["#from","#to",angle]; "color" colour of the text; "radius" number, 999 is fully round; "opacity" 0 to 1; "size" size of the text; "weight" 400 to 800; "align" left, center or right for the text; "line":[width,colour] an outline, "line":0 takes it away; "shadow" none, soft or strong; "rotate" degrees; "pad" space inside; "gap" space between children; "name" name of the layer
{"do":"align","n":[1,2,3],"to":"left"} lines layers up: left, center, right, top, middle or bottom. One layer alone lines up inside its parent
{"do":"spread","n":[1,2,3],"way":"row","gap":12} equal gaps, way row or column, gap is optional
{"do":"stack","n":[1,2,3],"way":"column","gap":12} puts layers into a frame with automatic layout
{"do":"group","n":[1,2]}   {"do":"copy","n":[1],"dx":0,"dy":60}   {"do":"remove","n":[3]}   {"do":"front","n":[1]}   {"do":"back","n":[1]}
{"do":"draw","kind":"rect","x":20,"y":100,"w":120,"h":80,"fill":"#ffcc00","in":4} a new layer: rect, ellipse, star, poly, line, text (with "text") or frame. "in" is the frame it goes into, leave it out for the screen. It takes the same fields as set
{"do":"add","c":"button","title":"Buy now","x":20,"y":600,"w":350} a finished part of the library: button, badges, search-bar, card, avatars, stats, field, chips

Full width means x 20 and w 350. Words that lie on a shape are layers of their own: set size, weight and color there, not on the shape. A request for a pill or a button is about the selected shape and the words on it.
Colours: a plain colour word the person used, such as yellow or red, a code like #2f7d4f, or one of the app's own: primary, primary-light, primary-dark, on-primary, accent, background, surface, soft, text, muted, line, success, warning, error. Prefer the app's own colours unless the request names a colour.

A small thing on the top right corner of a layer: x is its x + its w - 30, y is its y - 10.

Examples
Layers: 1 rectangle x20 y80 w100 h100 | 2 rectangle x140 y92 w100 h100 | 3 rectangle x250 y70 w100 h100
Request: line them up at the top and make them look like cards
{"do":"align","n":[1,2,3],"to":"top"}
{"do":"spread","n":[1,2,3],"way":"row"}
{"do":"set","n":[1,2,3],"fill":"surface","radius":16,"shadow":"soft"}

Layers: 1 text "Sale" x40 y200 w60 h22 size17
Request: turn this into a red sticker, a bit tilted
{"do":"draw","kind":"rect","x":28,"y":192,"w":84,"h":38,"fill":"error","radius":999,"rotate":-6}
{"do":"set","n":[1],"color":"#ffffff","weight":700,"rotate":-6}
{"do":"front","n":[1]}
"""
DO = {"set", "align", "spread", "stack", "group", "copy", "remove", "front", "back", "draw", "add"}; KIND = {"rect", "ellipse", "star", "poly", "line", "text", "frame"}
NUMS = {"x": (-400, 800), "y": (-400, 6000), "w": (1, 1200), "h": (1, 4000), "radius": (0, 999), "opacity": (0, 1), "size": (6, 160), "weight": (100, 900), "rotate": (-360, 360), "pad": (0, 200), "gap": (0, 400), "dx": (-800, 800), "dy": (-4000, 4000)}
COLOR = re.compile(r"^#[0-9a-fA-F]{6}$|^#[0-9a-fA-F]{3}$"); TOK = {"primary", "primary-light", "primary-dark", "on-primary", "accent", "background", "surface", "soft", "text", "muted", "line", "success", "warning", "error", "white", "black", "none", "transparent"}
NICE = {"yellow": "#f5c518", "gold": "#d4a017", "orange": "#f08c00", "red": "#dc2626", "pink": "#e64980", "purple": "#7c3aed", "blue": "#2563eb", "green": "#2f9e44", "teal": "#0f9488", "brown": "#8b5e3c", "grey": "#8a8f98", "gray": "#8a8f98"}
def lies(parts):
    """Which words lie on which shape: the smallest one that holds their middle."""
    B = [q for q in parts if q.get("kind") not in ("text", "line") and q.get("w") and q.get("h")]
    for p in parts:
        if p.get("kind") != "text" or p.get("x") is None: continue
        x, y = p["x"] + (p.get("w") or 0) / 2, p["y"] + (p.get("h") or 0) / 2
        H = [q for q in B if q.get("in") == p.get("in") and q["x"] <= x <= q["x"] + q["w"] and q["y"] <= y <= q["y"] + q["h"]]
        if H: p["over"] = min(H, key=lambda q: q["w"] * q["h"])["n"]
    return parts
NEW = re.compile(r"\b(add|insert|include|put|place|draw|create|make (me )?(a|an|two|three|some)|new|another|more|with an?|give (it|them) an?|behind|under|around|on top|next to|below|above|duplicate|repeat)\b", re.I)
def keep_to(ops, parts, words):
    """Only what is selected changes, with what is inside it and the words on it. A colour the person named is the colour that is used."""
    ok = {p["n"] for p in parts if p.get("on")}
    for _ in range(4): ok |= {p["n"] for p in parts if p.get("in") in ok or p.get("over") in ok}
    out = []
    for o in ops:
        if o["do"] in ("set", "remove", "copy", "front", "back"):
            o = {**o, "n": [n for n in o["n"] if n in ok]}
            if not o["n"]: continue
        elif "n" in o and not set(o["n"]) & ok: continue
        elif o["do"] in ("draw", "add") and ok and not NEW.search(words): continue   # nothing new unless it was asked for
        out.append(o)
    by = {p["n"]: p for p in parts}; text = lambda n: by[n].get("kind") == "text"; res = []
    for o in out:
        if o["do"] in ("align", "spread") and len(o["n"]) > 1: o = {**o, "n": [n for n in o["n"] if by[n].get("over") not in o["n"]]}   # words follow their shape
        if o["do"] == "set" and any(map(text, o["n"])) and not all(map(text, o["n"])):   # a fill or a corner is meant for the shape, not for its words
            t = {k: v for k, v in o.items() if k not in ("fill", "gradient", "radius", "shadow", "line", "pad", "gap", "x", "y", "w", "h")}
            res.append({**o, "n": [n for n in o["n"] if not text(n)]}); o = {**t, "n": [n for n in o["n"] if text(n)]}
            if len(o) <= 2: continue
        if o.get("n") != []: res.append(o)
    out = res; big = [p["n"] for p in parts if p.get("on") and not text(p["n"]) and not p.get("in")]
    if re.search(r"\bfull[- ]?width\b", words, re.I) and big:
        for o in out:
            if o["do"] == "set" and set(o["n"]) & set(big): o.pop("w", None); o.pop("x", None)
        out = [o for o in out if o["do"] != "set" or len(o) > 2] + [{"do": "set", "n": big, "x": 20, "w": 350}]
    for o in out:   # nothing lands beside the phone
        if o["do"] in ("draw", "add") and not o.get("in"):
            o["w"] = min(o.get("w") or (350 if o["do"] == "add" else 80), 390); o["x"] = max(0, min(o.get("x", 20), 390 - o["w"]))
        elif o["do"] == "set" and not any(by[n].get("in") for n in o["n"]):
            if (o.get("w") or 0) > 390: o["w"] = 350; o["x"] = 20
            if o.get("x") is not None: o["x"] = max(0, min(o["x"], 390 - min(390, o.get("w") or min(by[n].get("w") or 40 for n in o["n"]))))
    said = [c for c in NICE if re.search(rf"\b{c}\b", words.lower())]
    if len(said) == 1 and NICE[said[0]] not in json.dumps(out):
        for o in out:
            if o.get("fill") in ("warning", "error", "success", "accent"): o["fill"] = NICE[said[0]]
    return out
def line(p):
    """One layer as a line of text for the prompt."""
    s = f"{p['n']} {p.get('kind', 'layer')}"
    if p.get("text"): s += f' "{str(p["text"])[:70]}"'
    if p.get("name"): s += f" named {str(p['name'])[:30]}"
    s += "".join(f" {k}{p[k]}" for k in ("x", "y", "w", "h") if p.get(k) is not None)
    s += "".join(f" {k} {p[k]}" for k in ("fill", "color", "line") if p.get(k)) + "".join(f" {k}{p[k]}" for k in ("size", "radius", "rotate") if p.get(k))
    if p.get("in"): s += f" inside {p['in']}"
    if p.get("over"): s += f", lies on {p['over']}"
    return s + ("" if p.get("on") else " (not selected)")
def ask(words, parts, name, app, height=844):
    return HOW + f"\nNow the real request.\nApp: {app}. Screen: {name}, 390 wide.\nLayers, from back to front:\n" + "\n".join(line(p) for p in parts) + f"\n\nRequest about the selected layers: {words}\nCommands:"
def colour(v):
    v = str(v).strip().lower()
    if v in NICE: return NICE[v]
    return v if COLOR.match(v) or v in TOK or re.match(r"^[a-z]{3,20}$", v) else None
def check(d, known):
    """Only fields and layers we know, inside sensible limits. None when nothing useful is left."""
    if not isinstance(d, dict) or d.get("do") not in DO: return None
    o = {"do": d["do"]}; n = d.get("n"); n = n if isinstance(n, list) else [n] if isinstance(n, (int, str)) else []
    ids = []
    for x in n:
        try: x = int(x)
        except (TypeError, ValueError): continue
        if x in known and x not in ids: ids.append(x)
    if d["do"] not in ("draw", "add"):
        if not ids: return None
        o["n"] = ids
    for k, (a, b) in NUMS.items():
        if d.get(k) is None or isinstance(d[k], bool): continue
        try: v = float(re.sub(r"(px|deg|°|%)$", "", str(d[k]).strip()))
        except ValueError: continue
        if k == "opacity" and v > 1: v /= 100
        o[k] = max(a, min(b, round(v, 2)))
    for k in ("fill", "color"):
        if d.get(k) is not None and (c := colour(d[k])): o[k] = c
    g = d.get("gradient")
    if isinstance(g, list) and len(g) >= 2 and colour(g[0]) and colour(g[1]): o["gradient"] = [colour(g[0]), colour(g[1]), int(g[2]) if len(g) > 2 and str(g[2]).lstrip("-").isdigit() else 180]
    l = d.get("line")
    if l in (0, "none", "0", False): o["line"] = 0
    elif isinstance(l, list) and len(l) == 2 and str(l[0]).replace(".", "", 1).isdigit() and colour(l[1]): o["line"] = [min(40, float(l[0])), colour(l[1])]
    elif isinstance(l, str) and colour(l): o["line"] = [1, colour(l)]
    for k, ok in (("shadow", ("none", "soft", "strong")), ("align", ("left", "center", "right")), ("way", ("row", "column")), ("to", ("left", "center", "right", "top", "middle", "bottom"))):
        if d.get(k) in ok: o[k] = d[k]
    for k in ("text", "name", "title", "c"):
        if isinstance(d.get(k), (str, int, float)) and not isinstance(d.get(k), bool): o[k] = str(d[k])[:400]
    if d["do"] == "draw":
        if d.get("kind") not in KIND: return None
        o["kind"] = d["kind"]
        try: o["in"] = int(d["in"]) if int(d.get("in")) in known else None
        except (TypeError, ValueError): pass
    if d["do"] == "add" and not o.get("c"): return None
    if d["do"] == "align" and "to" not in o: return None
    if d["do"] == "set" and len(o) <= 2: return None
    return o
def commands(llm, words, parts, name, app, height=844, on=None, temp=.2):
    parts = lies([dict(p) for p in parts])
    t = llm.text(SYS, ask(words, parts, name, app, height), None, '{"do":"', 900, temp, until=lambda s: s.endswith("\n\n") or s.count("\n") > 24, on=on)
    return keep_to(read(t, {p["n"] for p in parts}), parts, words)
def read(t, known):
    out = []
    for x in t.split("\n"):
        x = x.strip().rstrip(",")
        for f in (x, x + "}", x[:x.rfind("}") + 1]):
            try: d = json.loads(f)
            except Exception: continue
            d = check(d, known)
            if d and (not out or d != out[-1]): out.append(d)
            break
    return out[:24]

# ---- screens that are missing
def missing(llm, app, about, start, screens):
    have = "\n".join(f"- {s['name']}: {s.get('about') or ''}" + (f" Buttons without a screen: {', '.join(s['miss'])}." if s.get("miss") else "") for s in screens)
    q = (f"App: {app}. {about}\nScreens that exist:\n{have}\n\nThe person looks at the screen \"{start}\". Name 5 screens that a first version of this app still needs, the most important first. Buttons that lead nowhere come first. Do not repeat a screen that exists under another name. "
         'Return ONLY JSON: {"screens":[{"name":"1 to 3 words","purpose":"one sentence: what the person does or sees there","from":"name of the existing screen that opens it"}]}')
    d = llm.json("You are Dizzy, a senior mobile product designer. You answer in JSON only.", q, None, 600, temp=.3) or {}; norm = lambda s: re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip(); old = {norm(s["name"]): s["name"] for s in screens}; seen = set(old); out = []
    for x in d.get("screens") or []:
        if not isinstance(x, dict) or not x.get("name") or norm(x["name"]) in seen: continue
        seen.add(norm(x["name"])); out.append({"name": str(x["name"])[:28], "purpose": str(x.get("purpose") or "")[:200], "from": old.get(norm(x.get("from")), "")})
    return out[:5]

# ---- a picture or a sketch
def see(llm, path, note=""):
    """What is on the picture, from top to bottom, in words the designer can build from."""
    return llm.look("You describe pictures of app screens exactly, for a designer who cannot see them.",
        "This picture shows a phone app screen, or a sketch of one. In a sketch a box with a cross in it is a picture. List everything on it from top to bottom, one line each: what it is (header, picture, card, list row, chart, input field, chips, button, bottom tabs ...) and the exact words and numbers on it. For a card or a row also say where its picture is: small picture on the left, big picture on top, or no picture. Say which things stand side by side. Do not describe colours, the phone, or the status bar. At most 14 lines." + (f"\nThe person adds: {note}" if note else ""), [path], None, 600)
def told(saw, note=""):
    """The description as a task for the screen writer."""
    return ("The person gave a picture of the screen. This is on it, from top to bottom:\n" + saw[:1800] + "\n\nBuild the same screen: the same things in the same order, nothing left out and nothing added, with exactly these words and numbers. "
            "Rows or cards with a small picture on the left are one list with v \"separate\" and an img on each item. Bottom tabs are a tab-bar with these titles." + (f" The person adds: {note}" if note else ""))
def buttons(saw, L):
    """A button that is on the picture and that the writer left out comes back."""
    have = re.sub(r"[^a-z0-9]+", " ", json.dumps(L).lower()); add = [w.strip(' ".')[:30] for w in re.findall(r"^\W*(?:big |main |wide )?button\W+(.+)$", saw, re.I | re.M)]
    add = [w for w in add if w and re.sub(r"[^a-z0-9]+", " ", w.lower()).strip() not in have][:2]; i = next((k for k, d in enumerate(L) if d.get("c") == "tab-bar"), len(L))
    return L[:i] + [{"c": "button", "title": w} for w in add] + L[i:]
def lost(parts, L):
    """Drawn words that did not come back in the components. Small changes of wording are fine."""
    has = set(re.findall(r"\w+", json.dumps(L, ensure_ascii=False).lower())); out = []
    for p in parts:
        w = re.findall(r"\w+", str(p.get("text") or "").lower())
        if w and sum(x in has for x in w) < len(w) * .6: out.append(p["text"])
    return out
def sketch(parts):
    """Drawn boxes and words -> the same in sentences, row by row."""
    P = [dict(p) for p in parts if p.get("w")]; flat = ("text", "line", "picture", "ellipse", "star", "polygon", "triangle", "path", "pen")
    big = [b for b in P if b.get("kind", "box") not in flat and b["w"] > 90]
    P = [p for p in P if not (p.get("kind") in flat[4:] and p["w"] < 90 and any(b["x"] - 20 <= p["x"] + p["w"] / 2 <= b["x"] + b["w"] + 20 and b["y"] - 20 <= p["y"] + p["h"] / 2 <= b["y"] + b["h"] for b in big))]   # a small ornament on a card is not a part of its own
    for p in list(P):   # words lying on a box belong to that box, not beside it
        if p.get("kind") != "text" or not p.get("text"): continue
        cx, cy = p["x"] + p["w"] / 2, p["y"] + p.get("h", 20) / 2
        on = [b for b in P if b.get("kind", "box") not in flat and b["w"] >= p["w"] and b["x"] <= cx <= b["x"] + b["w"] and b["y"] <= cy <= b["y"] + b["h"]]
        if on: b = min(on, key=lambda b: b["w"] * b["h"]); b.setdefault("words", []).append((p["y"], p["x"], p["text"])); P.remove(p)
    P.sort(key=lambda p: (p["y"], p["x"])); rows = []
    for p in P:
        r = rows[-1] if rows else None
        if r and min(max(q["y"] + q["h"] for q in r), p["y"] + p["h"]) - max(min(q["y"] for q in r), p["y"]) > min(p["h"], min(q["h"] for q in r)) * .5: r.append(p)
        else: rows.append([p])
    def one(p):
        k, w, h = p.get("kind", "box"), p["w"], p["h"]; t = f' that says "{p["text"]}"' if p.get("text") else ""; nm = f" (named {p['name']})" if p.get("name") and str(p["name"]).lower() not in ("rectangle", "frame", "ellipse", "text", "group", "stack", "path", "line", "star") else ""
        if k == "text": return ("a large heading" if (p.get("size") or 0) >= 22 else "text") + t + nm
        if k == "picture": return "a picture" + nm
        if k in ("star", "polygon", "triangle", "path", "pen"): return "a small icon" + nm if w < 90 else "a drawn shape" + nm
        if k == "line": return "a dividing line"
        if k == "ellipse": return ("a small round picture or icon" if w < 90 else "a large circle") + nm
        W = [x[2] for x in sorted(p.get("words", []))]
        if W and not p.get("text"):
            if len(W) == 1 and h <= 64: return f'a button that says "{W[0]}"'
            return ("a card with the title " + f'"{W[0]}"' + (" and under it " + ", ".join(f'"{x}"' for x in W[1:]) if W[1:] else "")) + nm
        size = "a small box" if w < 130 and h < 130 else "a wide button-sized box" if h <= 64 and w > 200 else "a wide box" if w > 250 and h < 260 else "a tall box" if h >= 260 else "a box"
        return size + t + nm
    out = []; row = []
    def close():   # the same row drawn again and again is a list
        if len(row) > 1: out[-len(row):] = [f"a list with {len(row)} rows, one under the other, each with a small picture or icon: " + ", ".join(row)]
        row.clear()
    for r in rows:
        r.sort(key=lambda p: p["x"]); T = [p["text"] for p in r if p.get("kind") == "text" and p.get("text")]
        lead = len(r) > 1 and r[0].get("kind") != "text" and r[0]["w"] < 130 and len(T) == len(r) - 1
        if not lead: close()
        S = [one(p) for p in r]
        out.append(S[0] if len(S) == 1 else f"{len(S)} side by side, each {S[0]}" if len(set(S)) == 1 else "side by side: " + ", ".join(S))
        if lead: row.append('"' + " - ".join(T) + '"')
    close(); return out
