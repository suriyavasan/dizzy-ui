"""Pages drawn freely. Nothing here fills a template: an art director (a free online model, or the model on this Mac) gives the app one idea and every page
its blocks in plain words, and the local designer draws the page as it was trained to: a brief in, a whole page out.

Measured (Dec 2026, engine/tests/real_free.py): the same model with a bare request draws decent pages that all look alike; with a direction made for the app
each one looks different. What decides is what it is told. It fails at loose, overlapping shapes and at drawings of real things, so the director may not ask for them.

The design system grows out of the pages. The first page is slow: two or three drawings, measured and compared. What is good in it (colours, letters, sizes, and the
HTML of its header, rows and buttons) is kept in `brand.art`, and later pages get that instead of being thought up again."""
import json, os, random, re
import agents as A, dz_html as H, home
ONE = A.ONE; HEX = re.compile(r"#[0-9a-fA-F]{6}\b"); HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = re.findall(r"(?:'([^']+)'|\b([A-Z]\w+)):'(?:sans-serif|serif|monospace)'", re.search(r"const FONTS=\{(.*?)\}", open(os.path.join(HERE, "..", "prototype", "design.js")).read()).group(1)); FONTS = [a or b for a, b in FONTS]

# ---------------------------------------------------------------- the deal: what this app is made to try, drawn by chance and not by the model
# A model that is asked for "something different" gives everybody the same different thing. So chance decides a few points, and what the last apps had is left out.
GROUND = {"deep": "one deep dark colour with a clear hue, neither black nor navy, and light text", "black": "pure black with very light text and one bright colour", "paper": "a warm paper tone with dark ink", "stark": "pure white and pure black with one loud colour in a large field",
          "flood": "one saturated colour over the whole page, with dark or white text on it", "mid": "a middle tone that is neither light nor dark, such as clay, sage, slate or ochre", "tint": "a pale tint with a clear hue, not grey and not beige", "split": "two fields: a strong colour fills the upper part, a light one the rest"}
LEAD = {"figure": "one number or word in very large letters, 80 to 120px, on a field of colour across the whole width, with what it means beside it", "photo": "one large photo across the whole width, 260 to 340px high, with the name and the key facts under it",
        "chart": "one large chart with the real values, 180 to 240px high, on a field of colour across the whole width, with its key figure above it", "board": "a table with columns that line up exactly, like a timetable: large times or figures on the left, names in the middle, a state on the right",
        "text": "one sentence in large letters, 30 to 36px, that says how things stand today with real names and numbers, the important words in the accent colour", "mosaic": "a mosaic of tiles in two columns with different heights: a tall photo, a field of colour with a figure, a small list", "map": "a large map with a route or pins across the whole width, 280px high, and a panel under it with what comes next",
        "row": "a row of large tall photo cards that goes on past the right edge, 200px wide and 260px high, each with a name and one fact", "days": "the days of this week in a row with large numerals, today filled, and under it what belongs to today", "ring": "a large ring, 200px, with the key figure in its middle, and three small figures beside or under it"}
LETTER = {"narrow": "tall narrow letters", "serif": "a serif with character", "mono": "letters of a typewriter or a terminal", "heavy": "very heavy letters set tight", "round": "soft round letters", "slab": "a slab serif", "fine": "large but light letters", "display": "one unusual display font, only for the largest words"}
EDGE = {"rule": "square corners and thin lines", "plane": "square corners, no lines at all: only fields of colour", "round": "very round shapes, 24px and more", "small": "small corners of 4 to 6px and generous empty space", "frame": "strong outlines of 2px around everything that can be tapped", "pill": "square fields, but everything that can be tapped is a pill"}
AXES = {"ground": GROUND, "lead": LEAD, "letter": LETTER, "edge": EDGE}
BARS = {"plain": "icons with names", "words": "only words, the chosen one underlined", "block": "the chosen tab is a filled field of the main colour", "float": "a dark floating pill with icons", "line": "words in capitals with a thick line above the chosen one", "dots": "only icons, a dot under the chosen one"}
LOG = lambda: home.inside("dealt.json", os.path.join(HERE, ".dealt.json"))
def past():
    try: return [x for x in json.load(open(LOG())) if isinstance(x, dict)][-14:]
    except Exception: return []
def deal(seed=None, fixed=()):
    """What the next app has to work with. fixed: points the person or the brand has decided already."""
    R = random.Random(seed); P = past(); out = {}
    for k, L in AXES.items():
        if k in fixed: continue
        late = [p.get(k) for p in P if p.get(k) in L][-(len(L) - 4):]; out[k] = R.choice([x for x in L if x not in late])
        if k != "lead": out[k + "2"] = R.choice([x for x in L if x not in late and x != out[k]])   # a second card, so that a bakery need not look like a terminal
    two = [x for x in LEAD if x != out["lead"] and x not in [p.get("lead") for p in P[-3:]]]; out["lead2"] = R.choice(two); return out
def deal_note(d):
    """For the guided start: the same chance, but what the person said comes first."""
    return "\nSo that this app does not look like the ones before it, chance has decided these points. Take of every pair the one that suits these people better, unless an answer of the person says otherwise:\n" + "\n".join(f"- {n}: {AXES[k][d[k]]}" + (f"; or {AXES[k][d[k + '2']]}" if d.get(k + "2") else "") for k, n in (("ground", "background"), ("letter", "headings"), ("edge", "edges"))) + "\n"
def keep_deal(d):
    try: json.dump((past() + [{k: v for k, v in d.items() if k in AXES}])[-14:], open(LOG(), "w"))
    except OSError: pass
def deal_lines(d):
    L = [f"- {n}: {AXES[k][d[k]]}" + (f"; or {AXES[k][d[k + '2']]}" if d.get(k + "2") else "") for k, n in (("ground", "ground"), ("letter", "letters"), ("edge", "edges")) if d.get(k)]
    return "\n".join(L + [f"- what leads the first page: {LEAD[d['lead']]}. Or, if that would make the page worse at its job: {LEAD[d['lead2']]}"])

# ---------------------------------------------------------------- the direction, once for each app
SYS = ("You are an art director for phone apps that win design awards. Your range is wide: bold sports apps, quiet reading apps, museum guides, magazines, instruments, packaging, signage. You never use a template. "
       "A small model draws the pages from your words alone and sees nothing else, so you write only what can be seen: parts, colours, real words and real numbers. Never a mood. You answer with one JSON object and nothing else.")
CAN = ("What the drawer can do well: photos in rectangles or circles, charts with real values (bars, line, area, ring), a map with a route or pins, plain outlined icons by name, fields of colour, large type, rows and columns that line up, buttons. "
       "What it cannot do, so never ask for it: shapes that overlap or stick out, torn or worn edges, textures, tilted things, drawings of real objects, people or animals, words on top of a drawing, a curve with labels on it.")
RICH = ("A page of nothing but words and lines looks unfinished. At least two blocks show something to look at: photos where the app has things, places, food, plants or people; a chart, a scale or a map where it has numbers or places; a large field of colour; rows with an icon or a small photo. "
        "Blocks differ in height, one is much larger than the others, and the page is well filled.\n")
def pages_line(plan, n=16): return "; ".join(f"{s['name']}" + (f" ({ONE(s.get('purpose') or s.get('about'), 70)})" if s.get("purpose") or s.get("about") else "") for s in plan[:n])
def page_facts(s, facts=(), world=""):
    return (f"Page “{s['name']}”: {ONE(s.get('purpose'), 220) or s['name']}\n" + (f"It has to show: {'; '.join(map(str, s['shows'][:8]))}\n" if s.get("shows") else "") + (f"Its main button: {s['main_action']}\n" if s.get("main_action") else "") +
            (f"Facts of the app, use those that belong here: {'; '.join(map(str, list(facts)[:10]))[:700]}\n" if facts else "") + (world.strip()[:1100] + "\nUse a name, a place or a date only where it tells the reader something. Never a line that just lists them.\n" if world else ""))
def given_lines(g):
    """What is decided already: by the person, or in the design system."""
    if not g: return ""
    c = g.get("colors") or {}; f = g.get("fonts") or {}
    return ("Already decided, work with it and do not change it:\n" + (f"- colours: page {c['ground']}, second plane {c['surface']}, text {c['text']}, quiet text {c['muted']}, main colour {c['main']} with {c['onmain']} on it, accent {c['accent']}\n" if c else "") + (f"- fonts: {f['head']} for headings and figures, {f['text']} for text\n" if f else "") +
            (f"- shape: {g['shape']}\n" if g.get("shape") else "") + (f"- the idea: {g['idea']}\n" if g.get("idea") else "") + (f"- people remember: {g['signature']}\n" if g.get("signature") else "") + (f"- the person's rules: {g['rules'][:900]}\n" if g.get("rules") else ""))
BLOCKS = ('6 to 8 blocks from top to bottom. Each block is one sentence, as a designer tells it to a developer: the kind of part (photo, chart, figure, rows, tiles, chips, map, panel, button), how it is arranged, on which colour, and its real words and numbers in quotes. '
          'Never coordinates. A size in px only for the largest letters and for the height of a photo or chart. Good: Full-width photo of a juniper in a blue pot, 280px high. | Rows with a 56px photo, name in bold, second line, and days on the right: \\"Kiyohime\\", \\"Water today\\", \\"42 days\\"; ... | Area chart of the tide on the deep green field, 180px high, 06:00 0.4, 09:00 0.2, 12:00 0.8, 15:00 1.6 m')
MUCH = {1: '3 to 4', 2: '4 to 6', 3: '6 to 8', 4: '7 to 9', 5: '8 to 11'}
def full(q, brand):
    """How full the pages are is the person's own setting."""
    return q.replace("6 to 8 blocks", MUCH.get(int((brand or {}).get("much") or 3), MUCH[3]) + " blocks")
def ask_direction(app, about, s, plan, d, given=None, facts=(), world="", skip=""):
    g = given or {}
    return (f"App: {app}. {ONE(about, 900)}\nIts pages: {pages_line(plan)}\n\n{page_facts(s, facts, world)}\n{given_lines(g)}\n"
            f"1. Name to yourself the page that every generated app of this kind has: white cards on pale grey, round corners, small icon tiles, one accent. It is forbidden, and so is the same page in dark.\n"
            f"2. Think of the places, materials, light and printed things from the life of the people who use this app. Take one that others would not think of first. The app takes its colours, letters and one detail from it. It stays an app that anyone can use at once: it never imitates the object, and every part keeps the form people know (rows, tiles, photos, charts, buttons).\n"
            f"3. Direct the first page. Chance has decided these points for this app, take of every pair the one that suits these people better and make it work:\n{deal_lines(d)}\n{skip}\n{CAN}\n"
            + RICH + "Nothing stands on the page that a person would not need. Every number agrees with the others. No explaining sentences, no slogans.\n\n"
            "Return ONLY JSON:\n"
            '{"title": "2 or 3 words for the idea", "idea": "one sentence: the thing from their life and which colours, letters and detail the app takes from it", "signature": "the one thing on the page people remember: how it looks and the real content it carries", '
            + ("" if g.get("colors") else '"colors": {"ground": "#hex of the page", "surface": "#hex of a second plane", "text": "#hex", "muted": "#hex, still easy to read on the page", "main": "#hex of the main button, stands out from the page", "onmain": "#hex of the words on it", "accent": "#hex, used once or twice"}, ')
            + ("" if g.get("fonts") else f'"fonts": {{"head": "one of the fonts below", "text": "one of the fonts below, easy to read"}}, ')
            + '"shape": "corners in px, lines, how parts are separated", "type": "size and weight in px of the largest figure or title, of headings, of text, of small text (12 px at least)", '
            f'"bar": "how the tab bar looks, one of: {", ".join(f"{k} ({v})" for k, v in BARS.items())}", '
            f'"page": ["{BLOCKS}"], "rules": ["3 short rules for all other pages of this app: what always leads, how rows look, how much stands on a page"], "never": ["2 things this app must not look like"]}}'
            + ("" if g.get("fonts") else f"\nFonts: {', '.join(FONTS)}"))
def ask_page(app, about, s, plan, art, facts=(), world="", drawn=(), top=False, more=""):
    """One further page of an app that has its direction."""
    return (f"App: {app}. {ONE(about, 600)}\nIts pages: {pages_line(plan)}\n\nThe direction of this app:\n{art_lines(art)}\n" + (f"The first page was: {' | '.join(art.get('page') or [])[:1100]}\n" if art.get("page") else "") + (f"Pages drawn so far, do not repeat their arrangement: {'; '.join(drawn)[:900]}\n" if drawn else "") +
            f"\nNow direct this page:\n{page_facts(s, facts, world)}" + ("It is opened from the tab bar: no way back, and the tab bar is added by others.\n" if top else "It is opened from another page: it begins with a way back at the top left. Its main button stands at the bottom.\n") + more +
            f"\nIt belongs to the same app, so colours, letters, edges and rows are the same. Its arrangement comes from what this page is for: a form is a form, a list is a list, and what decides here is the largest. {CAN}\n{RICH}Nothing stands on the page that a person would not need. Every number agrees with the others.\n\n"
            f'Return ONLY JSON: {{"lead": "what is the largest here, in a few words", "page": ["{BLOCKS}"]}}')

# ---------------------------------------------------------------- what came back is made safe
def _lin(v): return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def lum(h): r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)); return .2126 * r + .7152 * g + .0722 * b
def contrast(a, b): x, y = lum(a), lum(b); return (max(x, y) + .05) / (min(x, y) + .05)
def dull(h): r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); return .045 < lum(h) < .58 and __import__("colorsys").rgb_to_hls(r, g, b)[2] < .62
def mix(a, b, t): return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))
def readable(c, ground, need):
    """The same colour, moved towards black or white until it can be read."""
    end = "#ffffff" if contrast("#ffffff", ground) > contrast("#000000", ground) else "#000000"; t = 0
    while contrast(mix(c, end, t), ground) < need and t < 1: t += .05
    return mix(c, end, min(t, 1))
def font(n, spare):
    n = re.sub(r"\s+", " ", str(n or "").split(",")[0]).strip(" '\""); low = n.lower(); hit = next((f for f in FONTS if f.lower() == low), None) or next((f for f in FONTS if low and (f.lower().startswith(low) or low.startswith(f.lower()))), None); return hit or spare
def blocks(L):
    out = []
    for b in L if isinstance(L, list) else []:
        if isinstance(b, dict): b = ". ".join(str(v) for v in b.values() if isinstance(v, (str, int, float)))
        b = ONE(b, 520)
        if len(b) > 8 and not re.search(r"(?i)^\W*(bottom )?(tab bar|status bar|spacer|empty space|home indicator)\b", b): out.append(b)
    return out[:7]
def tidy(d, given=None, dealt=None):
    """-> the direction, or None when it cannot be used"""
    g = given or {}
    if not isinstance(d, dict): return None
    P = blocks(d.get("page"))
    if len(P) < 3 or not ONE(d.get("idea"), 20): return None
    c = {k: (lambda m: m[0].lower() if m else None)(HEX.search(str((d.get("colors") or {}).get(k, "")))) for k in ("ground", "surface", "text", "muted", "main", "onmain", "accent")} if isinstance(d.get("colors"), dict) else {}
    if g.get("colors"): c = dict(g["colors"])
    if not c.get("ground") or not c.get("main"): return None
    if not g.get("colors") and dull(c["ground"]):   # a page is light, dark or a strong colour; brown and grey in the middle look like mud
        was, to = c["ground"], "#000000" if lum(c["ground"]) < .17 else "#ffffff"
        for _ in range(20):
            if not dull(c["ground"]): break
            c["ground"] = mix(c["ground"], to, .12)
        c["surface"] = mix(c["ground"], was, .22)
    c["surface"] = c.get("surface") or mix(c["ground"], "#ffffff", .08); c["text"] = readable(c.get("text") or "#111111", c["ground"], 7)
    r, g_, b_ = (int(c["surface"][i:i + 2], 16) for i in (1, 3, 5)); far = 1.32 if lum(c["ground"]) > .18 else 1.7   # a grey plane that is far from the page looks like dirt; a coloured one may be strong
    if max(r, g_, b_) - min(r, g_, b_) < 40:
        for _ in range(12):
            if contrast(c["ground"], c["surface"]) <= far: break
            c["surface"] = mix(c["surface"], c["ground"], .2)
    if lum(c["ground"]) < .18 and not g.get("colors"):   # a card on a dark page has to be seen
        for _ in range(12):
            if contrast(c["ground"], c["surface"]) >= 1.14: break
            c["surface"] = mix(c["surface"], "#ffffff", .03)
    if contrast(c["text"], c["surface"]) < 4.5: c["surface"] = mix(c["ground"], c["surface"], .3)
    c["muted"] = readable(c.get("muted") or mix(c["text"], c["ground"], .35), c["ground"], 4.6)
    if contrast(c["main"], c["ground"]) < 1.6 and not g.get("colors"): c["main"] = c["text"]
    c["onmain"] = readable(c.get("onmain") or "#ffffff", c["main"], 4.5); c["accent"] = c.get("accent") or c["main"]
    f = d.get("fonts") if isinstance(d.get("fonts"), dict) else {}; f = dict(g["fonts"]) if g.get("fonts") else {"text": font(f.get("text"), "Hanken Grotesk")}; f["head"] = f.get("head") or font((d.get("fonts") or {}).get("head"), f["text"])
    L = lambda k, n, m: [x for x in (ONE(y, m) for y in (d.get(k) if isinstance(d.get(k), list) else [d.get(k)])) if len(x) > 5][:n]
    bar = str(d.get("bar") or "").lower(); bar = next((k for k in BARS if re.search(rf"\b{k}\b", bar)), "plain")
    return {"title": ONE(d.get("title"), 40) or "A look of its own", "idea": g.get("idea") or ONE(d.get("idea"), 320), "signature": ONE(d.get("signature"), 320), "colors": c, "fonts": f, "shape": ONE(d.get("shape"), 300), "type": ONE(d.get("type"), 300), "bar": bar, "page": P, "rules": L("rules", 4, 180), "never": L("never", 3, 120), **({"deal": dealt} if dealt else {})}
def tidy_page(d): P = blocks((d or {}).get("page")) if isinstance(d, dict) else []; return {"lead": ONE(d.get("lead"), 120), "page": P} if len(P) >= 2 else None
def dark(c):
    """The same border as in design.js: lightness in OKLab under one half."""
    r, g, b = (_lin(int(c["ground"][i:i + 2], 16) / 255) for i in (1, 3, 5)); return .2104542553 * (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3) + .793617785 * (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3) - .0040720468 * (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3) < .5
def brand_of(art):
    """The direction as settings of the design system, so that every colour, letter and corner can still be changed in the interface."""
    c, f = art["colors"], art["fonts"]; m = re.search(r"(\d+)\s*px", art.get("shape") or ""); r = min(28, int(m.group(1))) if m else 0 if re.search(r"(?i)square|\bno (round|corner)", art.get("shape") or "") else 10
    return {"primary": c["main"], "accent": c["accent"], "tok": {"of": {"primary": c["main"], "paper": c["ground"], "dark": dark(c)}, "p": {"primary": c["main"], "onp": c["onmain"]}, "g": {"muted": c["muted"]}}, "hw": 700, "paper": c["ground"], "panel": c["surface"], "txt": c["text"], "dark": dark(c), "font": f["text"], "hfont": f["head"], "corner": r}
def given(b, t):
    """What the project's design system has decided. t: its colours as they are shown."""
    return {"colors": {"ground": t["bg"], "surface": t["surface"], "text": t["text"], "muted": t["muted"], "main": t["primary"], "onmain": t["onp"], "accent": b.get("accent") or t["s500"]}, "fonts": {"head": b.get("hfont") or b.get("font"), "text": b.get("font")},
            "idea": ONE(((b.get("ds") or {}).get("from") or {}).get("idea"), 260), "signature": ONE(((b.get("ds") or {}).get("from") or {}).get("signature"), 200)}

# ---------------------------------------------------------------- what the designer is told
def art_lines(a, short=False):
    c, f = a["colors"], a["fonts"]
    return (f"- Idea: {a['idea']}\n" + (f"- Remembered for: {a['signature']}\n" if a.get("signature") and not short else "") +
            f"- Colours: page {c['ground']}, second plane {c['surface']}, text {c['text']}, quiet text {c['muted']}, main button {c['main']} with {c['onmain']} words on it, accent {c['accent']}. No other colours.\n"
            f"- Fonts: '{f['head']}' for figures and headings, '{f['text']}' for everything else.\n- Shape: {a['shape']}\n- Type: {a['type']}\n" + (f"- Always: {' '.join(a['rules'])}\n" if a.get("rules") and short else ""))
FLOW = ("Every block stands in the normal flow, one under the other, with flex or grid and gaps inside; only a bar at the bottom may be fixed. Nothing overlaps and no words leave the page. Words on a field of colour can be read easily. "
        "Large figures fit their column. Let the parts differ in size and fill the page, and make it beautiful. The main button comes last. Icons by name with <i data-lucide=\"name\">.")
CH = r"\b(charts?|graph|curve|sparkline|bars|donut)\b"; RG = r"\b(ring|gauge|dial)\b"; PH = r"\b(photos?|pictures?|portraits?|images?|covers?)\b"
def _pairs(b):
    """The labels and values a block names for its chart: "Mon 12, Tue 30" or "06:00 0.4"."""
    P = re.findall(r"(?:^|[\s,;(\"“/:])([A-Z][a-z]{1,8}|[MTWFS]|\d{1,2}:\d\d|\d{1,2}(?:am|pm)|W\d+|20\d\d)[:\s\"”]+[£$€₹]?(\d+(?:[.,]\d+)*)(k?)(?=[\s,;.)\"”%a-z]|$)", b); return [(a, v.replace(",", "") if not k else str(round(float(v.replace(",", "")) * 1000))) for a, v, k in P]
def NAMED(t, most=44):
    """The name of a picture, whole words only, and without a small word left hanging at the end."""
    t = ONE(t, 200).strip(); t = t if len(t) <= most else t[:most + 1].rsplit(" ", 1)[0]
    while (w := t.rsplit(" ", 1)) and len(w) == 2 and (w[1].lower() in ("a", "an", "the", "at", "on", "in", "of", "with", "and", "or", "to", "by", "for", "from")): t = w[0]
    return t.strip(" ,;:'\"“”")
def slots(P, c):
    """How a photo, a chart or a map is written, only when this page has one: the drawing itself is made afterwards (drawn/). With the page's own numbers: an example with others would be copied."""
    L = []; find = lambda r: next((b for b in P if re.search(r, b.lower())), None)
    if b := find(PH):
        m = re.search(r"(?i)\b(?:photos?|picture|portrait|image)\b (?:of |with |showing )([^,.;\"“]{4,48})", b); h = re.search(r"(\d{2,3})\s*px (?:high|tall)", b)
        L.append(f'a photo: <div data-photo="{NAMED(m[1]) if m else "what it shows in 2 to 5 words"}" class="w-full h-[{h[1] if h else 220}px]"></div>')
    if b := find(RG):
        t = re.sub(r"\d+\s*px|#[0-9a-fA-F]{6}", "", b); q = re.search(r"\d[\d.,:]*\s?(?:%|min|hours?|h|km|kg|m|ft|days?|weeks?|°C?|kcal|of \d+)?(?![\w])", t); n = re.search(r"(\d+)\s*%", t); w = next((x.strip() for x in re.findall(r"[\"“]([^\"”]*)[\"”]", t) if re.fullmatch(r"[^\d]{3,22}", x)), ""); part = re.search(r"(?<![\d:.])(\d+)\s*(?:of|/)\s*(\d+)(?![\d:])", t)
        if q: L.append(f'the ring with its figure in the middle, never drawn by hand: <div data-chart="ring" data-values="{min(100, int(n[1])) if n else min(100, round(100 * int(part[1]) / max(1, int(part[2])))) if part else 70}" data-center="{(part[0] if part else q[0]).strip()}{"|" + w if w else ""}" class="w-[200px] h-[200px] text-[{c["accent"]}]"></div>')
    if b := find(CH):
        V = _pairs(b); N = re.findall(r"\d+(?:\.\d+)?", (re.search(r"\d+(?:\.\d+)?(?:\s*(?:,|and)\s*\d+(?:\.\d+)?){2,}", b) or [""])[0]); kind = next((k for k in ("area", "line", "donut", "bar") if k in b.lower()), "bar")
        L.append((f'the chart, never drawn by hand: <div data-chart="{kind}" data-values="{",".join(v for _, v in V)}" data-labels="{",".join(a for a, _ in V)}"' if len(V) >= 3 else f'the chart, never drawn by hand: <div data-chart="{kind}" data-values="{",".join(N) if len(N) >= 3 else "12,30,18,24"}"') + f' class="w-full h-[150px] text-[{c["accent"]}]"></div>')
    if find(r"\bmaps?\b"): b = find(r"\bmaps?\b"); Q = [q for q in re.findall(r"[\"“]([A-Z][^\"”\d]{2,18})[\"”]", b)] + ["Here", "Home"]; L.append(f'the map: <div data-map="route" data-from="{Q[0]}" data-to="{Q[1]}" class="w-full h-[260px] text-[{c["main"]}]"></div> (data-map="pins" for places)')
    return (" Write " + "; ".join(L) + ".") if L else ""
def ask_draw(app, about, s, art, P, top=False, tabs=(), first=False, extra=""):
    """The brief in the form the designer was trained on, then the direction and the blocks."""
    known = kept(art, s) if not first else ""
    return (f"iOS app '{app}'. {ONE(about, 260)} Design the {s['name']} screen in a style of its own" + (f": {ONE(s.get('purpose'), 160)}" if s.get("purpose") and s["purpose"] != s["name"] else "") + ".\n\nStyle:\n" + art_lines(art, not first) +
            "\nThe page shows, in this order:\n" + "\n".join("- " + b for b in P) + (f"\nThe main button says “{s['main_action']}”." if s.get("main_action") and not any(norm(s["main_action"]) in norm(b) for b in P) else "") +
            "\n\n" + FLOW + slots(P, art["colors"]) + (" It is a main page: no back arrow. Do not draw a tab bar: leave the last 90px free." if top and tabs else " It begins with a way back at the top left. No tab bar." if not top else " It is the first page: no back arrow and no tab bar.") + (extra and "\n" + extra) + known)
norm = lambda t: re.sub(r"[^a-z0-9]+", " ", str(t).lower()).strip()

# ---------------------------------------------------------------- the design system that grows out of the pages
def kept(art, s):
    """Parts of the pages before, word for word, so that rows and buttons look the same everywhere and need not be thought up again."""
    P = art.get("parts") or {}; want = [k for k in ("header", "title", "button", "row", "field", "card") if P.get(k)]
    return ("\n\nParts of this app that exist already. Where this page needs such a part, build it in exactly this way, with other words:\n" + "\n".join(f"{k}: {relabel(P[k], s.get('main_action')) if k == 'button' else rename(P[k], s['name']) if k in ('header', 'title') else P[k]}" for k in want)) if want else ""
WAYB = re.compile(r"<(button|a|div|span)\b([^>]*)>\s*(?:[‹←<]|&lt;|&larr;)\s*[^<>]{0,40}</\1>")
def arrow(h):
    """A way back that is a small square holds an arrow, not a sentence that breaks into four lines."""
    small = lambda c: re.search(r"(?<![\w-])w-(?:[89]|1[0-4]|\[(?:3|4|5)\d(?:px)?\])(?![\w.])", c)
    return WAYB.sub(lambda m: f'<{m[1]}{m[2] if "flex" in m[2] or "grid" in m[2] else re.sub(chr(39) + "$|" + chr(34) + "$", lambda q: " flex items-center justify-center" + q[0], m[2].rstrip(), count=1)} aria-label="Back"><i data-lucide="chevron-left" class="w-6 h-6"></i></{m[1]}>' if small(m[2]) else m[0], h)
HOLE = re.compile(r'<div class="([^"]*\bbg-\[#[0-9a-fA-F]{3,8}\][^"]*)">\s*</div>(\s*<(p|div|span|h[2-4])\b[^>]*>\s*([A-Za-z][^<>]{1,28}?)\s*</\3>)')
def holes(h):
    """Three or more empty coloured shapes of one kind, each with a name below: pictures that were not marked as such. They become places for a picture."""
    n = {}
    for m in HOLE.finditer(h): n[m[1]] = n.get(m[1], 0) + 1
    tall = lambda c: any(int(x) >= 48 for x in re.findall(r"(?<![\w-])h-\[(\d+)px\]", c)) or any(int(x) >= 12 for x in re.findall(r"(?<![\w-])h-(\d+)(?![\w.])", c)); slim = lambda c: re.search(r"(?<![\w-])w-(?:\d|1[01]|\[[1-4]?\dpx\])(?![\w.])", c)
    return HOLE.sub(lambda m: f'<div data-photo="{m[4]}" class="{re.sub(r" *bg-.#[0-9a-fA-F]+.", "", m[1]).strip()}"></div>{m[2]}' if n[m[1]] >= 3 and tall(m[1]) and not slim(m[1]) and "absolute" not in m[1] else m[0], h)
SIZES = {"xs": 12, "sm": 14, "base": 16, "lg": 18, "xl": 20, "2xl": 24, "3xl": 30, "4xl": 36, "5xl": 48}
def _texts(part):
    """The words of a part outside its buttons, each with its size and place."""
    P = re.sub(r"<(button|a)\b.*?</\1>", lambda m: " " * len(m[0]), part, flags=re.S)
    return [(max([int(x) for x in re.findall(r"text-\[(\d+)px\]", m[2])] + [SIZES[x] for x in re.findall(r"(?<![\w-])text-(xs|sm|base|lg|[2-5]?xl)(?![\w-])", m[2])] + [0]), m[3].strip(), m.span()) for m in re.finditer(r"<(h[1-6]|p|span|div|b|strong)\b([^>]*)>([^<>]*[^\s<>][^<>]*)</\1>", P) if len(m[3].strip()) > 2 and not re.match(r"[‹←]", m[3].strip())]
def head_of(part):
    """The words of a page's heading: the largest text of the part that is no button."""
    T = _texts(part); return max(T, key=lambda x: x[0])[1] if T else ""
def rename(part, name):
    """The part with another heading. What else stood there belonged to the other page: a small model would copy it."""
    T = _texts(part); old = head_of(part)
    if not T or len(old) > 40: return arrow(part)
    k = next(i for i, x in enumerate(T) if x[1] == old)
    for i, (_, t, (a, b)) in reversed(list(enumerate(T))): part = part[:a] + (part[a:b].replace(t, name, 1) if i == k else "") + part[b:]
    return arrow(part)
def relabel(part, act):
    """The same button with the words of this page: a small model copies the words along with the shape."""
    old = words(part); return part.replace(">" + old + "<", ">" + act + "<") if act and old and part.count(">" + old + "<") == 1 else part
def own_words(raw, s, art):
    """A page whose main button still carries the words of the page before gets its own."""
    was = [head_of((art.get("parts") or {}).get(k) or "") for k in ("header", "title")]; i = max(0, raw.find("<body")); m = re.search(r"<(h1|h2|div|span|p|b)\b[^>]*>\s*([^<>\s][^<>]{2,39}?)\s*</\1>", re.sub(r"\b\d{1,2}:\d\d\b", lambda q: " " * len(q[0]), raw[i:]))
    if m and m[2] in was and norm(m[2]) != norm(s["name"]) and len(words(raw[i:i + m.start()])) < 12: raw = raw[:i + m.start(2)] + s["name"] + raw[i + m.end(2):]
    act = s.get("main_action"); old = words((art.get("parts") or {}).get("button") or "")
    if not act or not old or norm(old) == norm(act) or norm(act) in norm(words(raw)): return raw
    return re.sub(rf"(<(button|a|div)\b[^>]*>\s*(?:<i[^>]*></i>\s*)?){re.escape(old)}(\s*</\2>)", lambda m: m[1] + act + m[3], raw)
BIG = 900   # letters of one part: more would fill the memory of the small model
def _parts(raw):
    body = raw.split("<body", 1)[-1]; at = 0
    for m in re.finditer(r"<(button|div|header|a|section|li|input|form)\b[^>]*>", body):
        s, e = H.element_at(body, m.start())
        if e - s < BIG * 2: yield body[s:e], m.start() / max(1, len(body))
words = lambda h: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()
def distil(raw, art, s, top=False):
    """What a finished page (as the designer wrote it) adds to the design system. -> the new `parts`. Only what was drawn, never something invented."""
    P = dict(art.get("parts") or {}); c = art["colors"]; act = norm(s.get("main_action") or ""); L = list(_parts(raw)); main = c["main"].lower()
    good = lambda h: len(h) <= BIG and h.count("<div") == h.count("</div") and not re.search(r"(?i)absolute|<svg|<script", h)
    if not P.get("button"):
        B = [h for h, _ in L if good(h) and main in h[:h.index(">")].lower() and 2 < len(words(h)) < 34]; B.sort(key=lambda h: (act not in norm(words(h)) if act else 0, len(h)))
        if B: P["button"] = squeeze(B[0])
    if not P.get("header") and not top:
        B = [h for h, at in L if good(h) and at < .3 and re.search(r'data-lucide="(chevron|arrow)-left"|‹|←', h) and len(words(h)) < 60]
        if B: P["header"] = squeeze(max(B, key=len))
    if not P.get("title"):
        B = [m.group(0) for m in re.finditer(r"<(h2|h3)\b[^>]*>[^<]{3,40}</\1>", raw)]
        if B: P["title"] = squeeze(B[0])
    if not P.get("field"):
        B = [h for h, _ in L if good(h) and "<input" in h and len(h) < 600]
        if B: P["field"] = squeeze(max(B, key=len))
    if not P.get("row"):
        shape = lambda h: re.sub(r">[^<]+<", "><", re.sub(r'data-lucide="[^"]*"', "", h)); by = {}
        for h, _ in L:
            if good(h) and 120 < len(h) and len(words(h)) > 6 and "<div" == h[:4]: by.setdefault(shape(h), []).append(h)
        B = [v for v in by.values() if len(v) >= 2]
        if B: P["row"] = squeeze(max(B, key=lambda v: (len(v), len(v[0])))[0])
    return P
def squeeze(h): return re.sub(r">\s+<", "><", re.sub(r"\s+", " ", re.sub(r"<!--.*?-->", "", h, flags=re.S))).strip()

# ---------------------------------------------------------------- the drawing itself
def looping(t):
    """The model has begun to write the same block again and again: what follows would only be more of it."""
    if len(t) < 2600: return False
    tail = re.sub(r"\d+", "0", t[-2400:]); k = tail[-160:]; return tail.count(k) >= 5
def seen(raw, P, plane=""):
    """An empty box with a height is a photo the model forgot to name: it gets the name from the page, or goes."""
    names = [ONE(m[1], 40).strip() for b in P for m in [re.search(r"(?i)\b(?:photos?|picture|portrait|image)\b (?:of |with |showing )(?:a |an |the )?([^,.;\"“]{4,60})", b)] if m]; names = [n for n in names if n.lower() not in raw.lower()]
    def f(m):
        c = m[1]
        dull = plane and int(re.search(r"\bh-\[(\d+)px", c)[1]) >= 140 and f"bg-[{plane.lower()}]" in c.lower()   # a tall plane in the second colour with nothing on it is a forgotten photo too
        if re.search(r"\b(bg|border|divide)-", c) and not dull: return m[0]
        return f'<div data-photo="{names.pop(0)}" class="{c}"></div>' if names else ""
    def thumb(m):   # an empty little square at the start of a row is the picture of what the row names
        side = lambda k: (lambda v: int(v[1] or int(v[2]) * 4) if v else 0)(re.search(rf"(?:^|\s){k}-(?:\[(\d+)px\]|(\d+)(?=\s|$))", m[1])); w = words(raw[m.end():m.end() + 260].split("</b>")[0].split("</p>")[0].split("</span>")[0]); a = side("size") or side("w"); b = side("size") or side("h")
        n = NAMED(w, 30)
        return f'<div data-photo="{n}" class="{" ".join(c for c in m[1].split() if not c.startswith("bg-"))}"></div>' if 36 <= a == b <= 96 and plane and f"bg-[{plane.lower()}]" in m[1].lower() and 2 < len(n) else m[0]
    raw = re.sub(r'<div class="([^"]*)">\s*</div>', thumb, raw)
    return re.sub(r'<div class="([^"]*\b(?:min-)?h-\[(?:[1-9]\d\d)px\][^"]*)">\s*</div>', f, raw)
BACK = re.compile(r'<(button|a|div|span)\b[^>]*>\s*<i data-lucide="(?:arrow|chevron)-left"[^>]*>\s*</i>\s*</\1>|<i data-lucide="(?:arrow|chevron)-left"[^>]*>\s*</i>')
PERSON = re.compile(r"^[A-Z][a-z]+ [A-Z][a-z]+$"); DAY = re.compile(r"\b(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day \d")
def no_roll(raw):
    """A line that only lists the names, places and dates of the app says nothing: small models like to end a page with it."""
    def f(m):
        L = [x.strip() for x in re.split(r"\s*[·,|•]\s*", words(m[0])) if x.strip()]; n = sum(bool(PERSON.match(x)) for x in L); return "" if len(L) >= 3 and n and any(DAY.search(x) for x in L) and (n > 1 or len(L) > 3) else m[0]
    return re.sub(r"<(p|div|span|small)\b[^>]*>[^<]{12,160}</\1>", f, raw)
def sane(raw):
    """Classes that never do what the small model meant: a full width next to side margins, and rings as wide as a hand."""
    def f(m):
        c = m[1]; c = re.sub(r"(?<!\S)ring-\[\d{2,}px\]", "", c); x = re.search(r"(?<!\S)mx-(?:\[(\d+)px\]|(\d+(?:\.5)?))(?!\S)", c)
        if x and re.search(r"(?<!\S)w-full(?!\S)", c): c = re.sub(r"(?<!\S)w-full(?!\S)", f"w-[calc(100%-{round(2 * (float(x[1]) if x[1] else float(x[2]) * 4))}px)]", c)
        return f'class="{c}"'
    return re.sub(r'class="([^"]*)"', f, raw)
def main_page(raw):
    """A page of the tab bar is where one starts: no way back at its top."""
    i = raw.find("<body"); m = BACK.search(raw, max(i, 0)); return raw[:m.start()] + raw[m.end():] if m and len(words(raw[max(i, 0):m.start()])) < 30 else raw
PINNED = re.compile(r"^(?:absolute|fixed|sticky)$"); PLACE = re.compile(r"^-?(?:absolute|fixed|sticky|(?:inset|inset-x|bottom|top|left|right|z|translate-x|mx|mb|mt|m)-\S+|w-\S+)$")
def dock(raw, art, tabs, force=False):
    """The main button that the page pins to the bottom: a bar of its own with the colour of the page behind it, or, above a tab bar, the last thing on the page. force: also one that stands in the page."""
    B = [m for m in re.finditer(r'<(button|a|div)\b[^>]*?class="([^"]*)"[^>]*>', raw)]; main = art["colors"]["main"].lower(); held = lambda m: any(p[2].split() and any(PINNED.match(c) for c in p[2].split()) and H.element_at(raw, p.start())[1] >= H.element_at(raw, m.start())[1] and words(raw[slice(*H.element_at(raw, p.start()))]) == words(raw[slice(*H.element_at(raw, m.start()))]) for p in re.finditer(r'<(div|footer|nav|section)\b[^>]*?class="([^"]*)"[^>]*>', raw[:m.start()]))
    B = [m for m in B if m[1] != "div" or main in m[2].lower() and (any(PINNED.match(c) for c in m[2].split()) or held(m)) and len(words(raw[slice(*H.element_at(raw, m.start()))])) in range(3, 34)]; B = [m for m in B if main in m[2].lower()] or B[-1:]
    if not B: return raw
    m = B[-1]; at, end = H.element_at(raw, m.start()); cls = m[2].split(); pin = any(PINNED.match(c) for c in cls) and any(c.startswith(("bottom-", "inset-x")) for c in cls); clean = lambda c, w: " ".join([x for x in c if not PLACE.match(x)] + ([w] if w else []))
    P = [p for p in re.finditer(r'<(div|footer|nav|section)\b[^>]*?class="([^"]*)"[^>]*>', raw[:at]) if H.element_at(raw, p.start())[1] >= end]; box = P[-1] if P else None; bc = box[2].split() if box else []
    if not pin and box and any(PINNED.match(c) for c in bc) and any(c.startswith("bottom-") for c in bc):   # the box around it is pinned
        if not tabs: return raw
        return raw[:box.start(2)] + clean(bc, "w-full px-4 pt-5") + raw[box.end(2):]
    last = m[1] in ("button", "a") and not words(raw[end:].split("</body>")[0])   # the button that ends a page without tabs stands at the bottom of the phone, in a bar with room around it
    if not pin and not ((force or last) and not tabs): return raw
    btn = raw[at:m.start(2)] + clean(cls, "w-full") + raw[m.end(2):end]; rest = raw[:at] + ("" if not tabs else f'<div class="w-full px-4 pt-5 pb-4">{btn}</div>') + raw[end:]
    if tabs: return rest
    i = rest.rfind("</body>"); i = i if i > 0 else len(rest); return rest[:i] + f'<div data-part="bottom-bar" class="absolute bottom-0 left-0 w-full px-5 pt-3 pb-[34px] bg-[{art["colors"]["ground"]}]">{btn}</div>' + rest[i:]
def draw(llm, q, temp=.6, on=None, room=4200):
    """-> (the page as it was written, is it whole?)"""
    n = [0]; loop = [False]
    def until(new):
        n[0] += 1
        if "</html>" in new[-40:]: return True
        if n[0] % 60 == 0 and looping(new): loop[0] = True; return True
        return False
    t = llm.text(A.BUILD_SYS, q, "design", "<!DOCTYPE html>", room, temp, until=until, on=on); t = re.sub(r"^<!DOCTYPE html>[^<]*", "<!DOCTYPE html>\n", t); whole = "</html>" in t and not loop[0]
    return H.extract(t) if whole else H.close_all(H.extract(t)), whole

# ---------------------------------------------------------------- the bar at the bottom, in the letters and shapes of the app
KNOWN = {"bread": "croissant", "bakery": "croissant", "vet": "stethoscope", "doctor": "stethoscope", "room": "bed", "rooms": "bed", "kick": "dumbbell", "class": "dumbbell", "classes": "dumbbell", "ride": "bike", "rides": "bike", "tide": "waves", "tides": "waves", "surf": "waves", "menu": "utensils", "table": "utensils", "tables": "utensils"}
LESS = ("next", "my", "the", "all", "your", "new", "now", "of", "and")
def tab_icons(tabs, icon):
    """One drawing for each tab, never the same twice: first our own word list, then the icon library by the words of the tab."""
    from drawn.expand import LIB; out, used = {}, set(); spare = iter(("list", "layers", "compass", "circle-dot", "sparkles", "bookmark"))
    for n in tabs:
        d, k = icon(n)
        if k == "grid" or k in used:
            W = [w for w in re.findall(r"[a-z]+", n.lower()) if w not in LESS]; W += [w[:-1] for w in W if w.endswith("s") and len(w) > 3]
            hit = next((x for x in [KNOWN.get(w, w) for w in W] if x in LIB and x not in used), None) or min((x for x in LIB if x not in used and LIB[x][2:] and set(W) & set(LIB[x][2].split()[:8])), key=lambda x: (min(LIB[x][2].split().index(w) for w in W if w in LIB[x][2].split()), len(x)), default=None) or next((x for x in spare if x in LIB and x not in used), None)
            if hit: d, k = LIB[hit][0], hit
        used.add(k); out[n] = (d, k)
    return out
def bar(kind, tabs, me, t, ids, art, icon):
    """icon(name) -> the drawing inside a 24x24 svg, and its name."""
    m = re.search(r"(\d+)\s*px", art.get("shape") or ""); r = min(24, int(m.group(1))) if m else 0; on, off, onp = t["link"] if contrast(t["primary"], t["surface"]) < 3 else t["primary"], t["muted"], t["onp"]; esc = lambda s: re.sub(r"[<>&\"]", " ", s)
    I = tab_icons(tabs, icon)
    def ic(n, z=24): d, k = I[n]; return f'<svg viewBox="0 0 24 24" class="w-[{z}px] h-[{z}px] shrink-0" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" data-icon="{k}">{d}</svg>'
    def one(n):
        a = n == me; to = f'data-to="{ids.get(n, "")}"'; w = f'<span class="max-w-full truncate">{esc(n)}</span>'
        if kind == "words": return f'<div {to} class="flex-1 min-w-0 h-[48px] flex items-center justify-center px-1 text-[14px] font-semibold text-[{t["text"] if a else off}]"><span class="max-w-full truncate pb-1 border-b-2 border-[{on if a else t["surface"]}]">{esc(n)}</span></div>'
        if kind == "block": return f'<div {to} class="flex-1 min-w-0 h-[58px] flex flex-col items-center justify-center gap-1 px-1 text-[12px] font-semibold rounded-[{r}px] ' + (f'bg-[{t["primary"]}] text-[{onp}]' if a else f'text-[{off}]') + f'">{ic(n, 22)}{w}</div>'
        if kind == "float": return f'<div {to} class="flex-1 min-w-0 h-[52px] flex items-center justify-center rounded-full ' + (f'bg-[{t["primary"]}] text-[{onp}]' if a else f'text-[{t["bg"]}]') + f'" aria-label="{esc(n)}">{ic(n)}</div>'
        if kind == "line": return f'<div {to} class="flex-1 min-w-0 h-[52px] flex items-center justify-center px-1 border-t-[3px] border-[{on if a else t["line"]}] text-[12px] tracking-[0.06em] uppercase font-bold text-[{t["text"] if a else off}]">{w}</div>'
        if kind == "dots": return f'<div {to} class="flex-1 min-w-0 h-[52px] flex flex-col items-center justify-center gap-[5px] text-[{t["text"] if a else off}]" aria-label="{esc(n)}">{ic(n, 25)}<i class="w-[5px] h-[5px] rounded-full bg-[{on if a else t["surface"]}]"></i></div>'
        if kind == "beside": return f'<div {to} class="{"flex-auto" if a or len(tabs) < 4 else "flex-1"} min-w-0 h-[48px] flex items-center justify-center gap-[7px] px-2 rounded-full text-[14px] font-semibold ' + (f'bg-[{t["soft"]}] text-[{t["onsoft"]}]' if a else f'text-[{off}]') + f'">{ic(n, 22)}{w if a or len(tabs) < 4 else ""}</div>'
        return f'<div {to} class="flex-1 min-w-0 flex flex-col items-center gap-1 pt-2 text-[12px] font-semibold text-[{on if a else off}]">{ic(n)}{w}</div>'
    it = "".join(one(n) for n in tabs); box = {"float": f'<div class="w-full flex items-center gap-1 p-[6px] rounded-full bg-[{t["text"]}]">{it}</div>'}.get(kind, it)
    cls = {"float": "px-5 pt-2", "block": f'px-3 pt-[6px] gap-1 bg-[{t["surface"]}]', "line": f'bg-[{t["bg"]}]', "words": f'px-2 pt-1 bg-[{t["surface"]}]', "dots": f'px-2 pt-1 bg-[{t["bg"]}]', "beside": f'px-3 pt-[6px] gap-1 bg-[{t["surface"]}]'}.get(kind, f'bg-[{t["surface"]}] border-t border-[{t["line"]}]')
    return f'\n<nav data-part="tab-bar" class="absolute bottom-0 left-0 w-full flex items-start h-[84px] {cls}">{box}</nav>'

# ---------------------------------------------------------------- one page, from the idea to the finished screen
LEFT = 60   # how much of the phone may stay empty is measured; below this share of the height the page counts as half empty
def read(t): d = A.mend(t); return d if isinstance(d, dict) else None
def direct(st, app, about, s, plan, brand, facts, world, d):
    """The direction of the app. The larger model on the internet first, then the one on this Mac. -> the direction, or None"""
    g = given(brand, st.tokens(brand)) if brand.get("primary") else None
    if g: g["rules"] = "; ".join((brand.get("ds") or {}).get("rules") or []); g["shape"] = f"corners {int(brand.get('corner') or 0)} px, buttons {({'pill': 'as pills', 'square': 'with square corners'}).get(brand.get('btn'), 'with the same corners')}"
    q = full(ask_direction(app, about, s, plan, d, g, facts, world), brand); good = lambda t: tidy(read(t), g, d)
    v, who = st.online(f"Looking for an idea that only fits {app}", q, SYS, 7000, good=good, limit=90)
    if not v:
        st.step(f"Working out an idea for {app}", screen=s.get("id"), phase="think")
        for temp in (.6, .8):
            v = good(st.llm.text(SYS, q, None, "{", 1900, temp, until=_whole)); who = "this Mac"
            if v: break
    if v: v["by"] = who
    if v and g: v["shape"] = g["shape"] + (". " + re.sub(r"(?i)\bcorners?[^,.;]*[,.;]?\s*", "", v["shape"]).strip() if v.get("shape") else "")
    return v
def _whole(s): return __import__("llm").balanced_json(s)
def page_plan(st, app, about, s, plan, art, facts, world, top, more="", brand=None):
    q = full(ask_page(app, about, s, plan, art, facts, world, art.get("drawn") or (), top, more), brand); good = lambda t: tidy_page(read(t))
    v, who = st.online(f"Thinking about how {s['name']} should be laid out", q, SYS, 6000, good=good, limit=60)
    if v: return v
    st.step(f"Working out the layout of {s['name']}", phase="think"); v = good(st.llm.text(SYS, q, None, "{", 1100, .5, until=_whole))
    return v or {"lead": "", "page": [str(x) for x in s.get("shows") or []][:6] or [s.get("purpose") or s["name"]]}
ONLY = ("clipped_right", "text_cut", "overlap", "overflow_x", "low_contrast")
def weight(r):
    """What is wrong with a drawing, as one number. Smaller is better."""
    I = r["issues"]; return sum(4 for i in I if i["severity"] == "major") + sum(1 for i in I if i["severity"] != "major" and i["kind"] in ONLY) + (0 if r["whole"] else 6) + (8 if r["words"] < 6 else 0) + max(0, 24 - r["words"]) * .15 + max(0, .85 - r["full"]) * 14 + max(0, r.get("hole", 0) - 130) / 18 + max(0, 10 - r.get("first", 10)) * .8 + max(0, r.get("pic", 0) - .46) * 30
def faults(r):
    """The same in words, for the next drawing."""
    L = []; K = {i["kind"] for i in r["issues"] if i["severity"] == "major"}
    if K & {"overlap"}: L.append("words lay on top of each other: give every line its own row and enough height")
    if K & {"clipped_right", "overflow_x", "text_cut"}: L.append("words ran out of the phone at the right: make the largest letters smaller and let rows wrap")
    if r.get("pic", 0) > .46: L.append("one picture or map took most of the page: give it at most 280px, and show the facts right under it")
    if r.get("first", 10) < 8: L.append("almost nothing could be read before scrolling: the most important facts come first")
    if K & {"low_contrast"}: L.append("some words could not be read on their colour")
    if r["full"] < LEFT / 100: L.append("the lower part of the page stayed empty: make the blocks as tall as described, and the page complete")
    if r.get("hole", 0) > 170: L.append("a large part in the middle stayed empty: every block has its content, photos and charts are written as shown")
    if not r["whole"]: L.append("the page had no end: write every block once, short, and close the page")
    return L
def mend(raw, s, art, P, tab):
    """Everything that is put right in a drawing before it is measured."""
    raw = holes(arrow(sane(no_roll(own_words(raw, s, art)))))
    # a block pinned to the bottom would lie on the page: above a tab bar it comes last instead
    if tab:
        for m in reversed([m for m in re.finditer(r'<div class="([^"]*)">', raw) if {"bottom-0"} & set(m[1].split()) and {"absolute", "fixed"} & set(m[1].split()) and {"inset-x-0", "w-full"} & set(m[1].split())]):
            rest = raw[H.element_at(raw, m.start())[1]:]
            if words(raw[m.start():len(raw) - len(rest)]) and re.fullmatch(r"(?:\s*</(?:div|main|section|body|html)>)*\s*", rest): raw = raw[:m.start(1)] + " ".join(c for c in m[1].split() if c not in ("absolute", "fixed", "bottom-0", "inset-x-0")) + " mt-4" + raw[m.end(1):]
    if tab: raw = re.sub(r'<div class="(?=[^"]*\b(?:absolute|fixed)\b)(?=[^"]*\bbottom-0\b)[^"]*">\s*</div>', "", raw)   # an empty plane where the tab bar comes
    return dock(seen(main_page(raw) if tab else raw, P, art["colors"]["surface"]), art, tab)
def run(st, app, about, s, facts, tabs, screens, nxt, brand, sid, first=False, looks=0, frm="", more="", again=None, temp=None):
    """again: a finished page to do better, {html, ...}. -> the page {html, meta, issues, missing, looks, story}"""
    import review as RV, world as WD
    from drawn import named
    plan = [{"name": x["name"], "about": x.get("about")} for x in screens]; top = s["name"] in tabs or first; W = None if again else st.shared(app, about, facts, [{**x, "shows": s["shows"] if x["id"] == sid else []} for x in screens], brand)
    if W and W.get("kind") not in ("shop", "booking", "media", "food", "travel"): W = {**W, "things": [{**x, "rating": ""} for x in W.get("things") or []]}   # nobody rates an exercise or an invoice
    world = WD.told(W) if W and W.get("things") else ""; world = re.sub(r', img "[^"]*"', "", world); art = brand.get("art"); new = not art
    if new:
        d = deal(fixed=("ground", "letter", "edge") if brand.get("primary") else ()); art = direct(st, app, about, {**s, "id": sid}, plan, brand, facts, world, d)
        if not art: return None
        keep_deal(d)
        more_b = {} if brand.get("primary") else brand_of(art); brand = {**brand, **more_b, "art": art}; st.emit("art", screen=sid, art=art, brand=more_b, idea=True)
    P = []; lead = ""
    def lay():
        nonlocal P, lead
        if first and art.get("page") and not more and again is None: P, lead = art["page"], art["signature"]
        else: v = page_plan(st, app, about, s, plan, art, facts, world, top, more, brand); P, lead = v["page"], v["lead"]
        st.emit("layout", screen=sid, page=s["name"], lead=lead, blocks=P)
    t = st.tokens(brand); ids = {x["name"]: x["id"] for x in screens}; r = None; best = None; name = s["name"]
    def one(n, note="", temp=.6):
        P or lay()
        st.step(f"Drawing {name}" + (f", attempt {n}" if n > 1 else ""), screen=sid, phase="draw"); live = st.live(sid); q = ask_draw(app, about, s, art, P, top, tabs if name in tabs else (), new, note and "\nIn an earlier drawing " + note + ".")
        raw, whole = draw(st.llm, q, temp, lambda x: live(named(x)))
        if st.llm.stop.is_set(): raise __import__("llm").Stopped()
        raw = mend(raw, s, art, P, name in tabs); html = named(raw); i = html.rfind("</body>")
        if name in tabs:
            b = bar(art.get("bar") or "plain", tabs, name, t, ids, art, st.tab_drawing); html = html[:i] + b + html[i:] if i > 0 else html + b
        st.step(f"Measuring {name}", screen=sid, phase="check"); x = st.finish(html, brand, sid, app, screens, nxt, first, top=top)
        if name not in tabs and any(i["kind"] == "cta_below_fold" for i in x["issues"]): raw = dock(raw, art, (), True); x = st.finish(named(raw), brand, sid, app, screens, nxt, first, top=top)
        for i in x["issues"]:   # above a tab bar the main button may stand at the end of the page
            if i["kind"] == "cta_below_fold" and name in tabs: i["severity"] = "minor"
        x.update(raw=raw, whole=whole, **st.c.depth(x["html"], brand)); x["html"] = st.photos_in(x["html"], brand); os.environ.get("DIZZY_KEEP") and json.dump({**x, "brand": brand}, open(f"{os.environ['DIZZY_KEEP']}/{app}-{name}-{n}.json", "w")); print(f"  drawn: {name} {n} weight {weight(x):.1f} full {x['full']:.2f} {[i['kind'] for i in x['issues'] if i['severity'] == 'major']}", flush=True); return x
    def try_(*a):
        """One more drawing. If it fails, what is there already stays."""
        try: return [one(*a)]
        except __import__("llm").Stopped: raise
        except Exception as e: print("  attempt failed:", repr(e)[:300], flush=True); return []
    L = [{"html": again, "meta": {}, "issues": st.c.audit(again, brand)["issues"], "whole": True, "raw": "", **st.c.depth(again, brand)}] if again else try_(1, "", temp or .6) or [one(1, "", .5)]
    if again: pass
    elif new or faults(L[0]) or weight(L[0]) > 5: L += try_(2, "; ".join(faults(L[0])), .75)
    if not again and min(map(weight, L)) >= 8: L += try_(3, "; ".join(faults(min(L, key=weight))), .5)
    L.sort(key=weight); r = L[0]; story = []
    pic = lambda x, k: (lambda p: (st.c.picture(x["html"], brand, p, h=max(844, min(1400, st.c.tall(x["html"], brand))), scale=1), p)[1])(_temp(k))
    T = []
    try:
        if len(L) > 1 and weight(L[1]) - weight(r) < 3 and not faults(L[1]):   # both can be used: the eye decides
            st.step(f"Comparing two drawings of {name}", screen=sid, phase="look"); T = [pic(r, "a"), pic(L[1], "b"), _temp("c")]; ok, why = RV.better(st.llm, T[1], T[0], s, app, T[2])
            if ok: r = L[1]
            story.append({"n": 1, "fault": "", "did": f"I drew it twice and took the {'second' if r is L[1] and ok else 'better'} one.", "kept": True, "why": why if ok else ""}); st.emit("look", screen=sid, round=1, **{k: v for k, v in story[-1].items() if k != "n"})
        if not again and any(i["severity"] == "major" for i in r["issues"]): keep = {k: r[k] for k in ("raw", "whole", "full", "words", "big", "hole", "first", "pic") if k in r}; r = {**keep, **st.repair(r, brand, sid, app, screens, nxt, 2)}
        for n in range(1, min(looks, 2) + 1):   # the agent looks at its page as a person would
            st.step(f"Looking at {name} as a person would", screen=sid, phase="look"); p = pic(r, "a"); T.append(p); f = RV.eye(st.llm, p, s, app)
            if not f or not f["serious"]: k = {"n": n + 1, "fault": f["fault"] if f else "", "did": "That is a matter of taste, so I leave it." if f else "I see nothing left to put right.", "kept": True, "why": "", "end": True}; story.append(k); st.emit("look", screen=sid, round=k["n"], **{a: b for a, b in k.items() if a != "n"}); break
            x = one(len(L) + n, f"this was wrong: {f['fault'].rstrip('.')}. {f['change'].rstrip('.')}", .7); ok = False; why = ""
            if weight(x) <= weight(r) + 2:
                st.step(f"Comparing the old and the new {name}", screen=sid, phase="look"); q = pic(x, "b"); T += [q, _temp("c")]; ok, why = RV.better(st.llm, q, p, s, app, T[-1])
            k = {"n": n + 1, "fault": f["fault"], "did": "Drew it again. The new one is better." if ok else "The new one was not better, so the old one stays.", "kept": ok, "why": why}; story.append(k); st.emit("look", screen=sid, round=k["n"], **{a: b for a, b in k.items() if a != "n"})
            if ok: r = x
            else: break
    except Exception as e:
        if type(e).__name__ == "Stopped": r["halted"] = True
        else: print("  look:", str(e)[:200], flush=True)
    finally:
        for p in T:
            try: os.unlink(p)
            except OSError: pass
    if again and r is L[0]: return {"same": True, "story": story, "looks": RV.summary(story)}
    old = art.get("parts") or {}; parts = distil(r["raw"], art, s, top); fresh = {k: [re.match(r"<(\w+)", h).group(1), words(h)] for k, h in parts.items() if old.get(k) != h}
    try: see = st.c.pieces(r["html"], brand, fresh) if fresh else {}
    except Exception as e: see = {}; print("  parts:", str(e)[:120], flush=True)
    art = {**art, "parts": parts, "see": {**(art.get("see") or {}), **see}, "drawn": [x for x in art.get("drawn") or [] if not x.startswith(name + ":")][-9:] + [f"{name}: {lead or ONE(P[0], 90)}"]}; st.emit("art", screen=sid, art=art)
    return {"html": r["html"], "meta": {**r["meta"], "free": True}, "issues": r["issues"], "missing": r.get("missing") or [], "story": story, "looks": RV.summary(story)}
def improve(st, app, about, s, facts, tabs, screens, nxt, brand, sid, html, first=False, looks=2):
    """The agent looks at a page that is there already and draws it again when it sees a real fault."""
    txt = words(re.sub(r"<style.*?</style>", "", html, flags=re.S))[:900]; return run(st, app, about, s, facts, tabs, screens, nxt, brand, sid, first, looks, more=f"The page stands already with these words. Keep its facts, names and numbers: {txt}\n", again=html)
def _temp(k): return __import__("pc").temp(f"dizzy-free-{os.getpid()}-{k}.png")
