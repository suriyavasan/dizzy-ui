"""A component that the library does not have. The agent notices that it is missing, makes it once with the app's own colours and sizes, measures it, and from then on uses it like any other.
The part is stored in the project (brand.own). kit/own.js lets only plain drawing elements through and fills the gaps."""
import json, re
import agents as A, compose as C

NEED_SYS = """You look after the component library of a phone app design tool. You only say whether a page needs a part that the library does not have.
The library has:
{list}

Nearly every page can be made from these. A part is only missing when its shape carries the meaning and nothing in the library draws it, for example a guitar fretboard, a chess board, a seating plan, a tooth chart, a constellation, a family tree, a plant bed layout. Text, pictures, lists, cards, forms, charts, maps, calendars, players and buttons are never missing.
Answer with one JSON object: {{"missing": ""}} or {{"missing": "2 to 4 words", "shows": "one sentence: what it draws, with real content"}}."""
def need(llm, app, about, page, want):
    """-> {name, shows} or None"""
    names = ", ".join(c.replace("-", " ") for c in [*C.catalogue()[1]] if not c.startswith("own-"))
    d = llm.json(NEED_SYS.format(list=names), f"App: {app}, {A.app_kind(about)}.\nPage or request: {page}. {want}\nIs a part missing?", None, 110, '{"missing": "') or {}; n = re.sub(r"\s+", " ", str(d.get("missing") or "")).strip(" .")
    return {"name": n[:40], "shows": str(d.get("shows") or "")[:240]} if known(n) is None and 3 <= len(n) <= 40 and not re.match(r"(?i)(none|nothing|no\b|n/a)", n) else None
def split(t):
    """"Fretboard: six strings with dots" -> {name, shows}"""
    m = re.match(r"\s*([^:.,(]{3,44})\s*[:.,(-]\s*(.+)", str(t), re.S); return {"name": (m[1] if m else str(t))[:40].strip(), "shows": (m[2] if m else str(t)).strip(" )")[:260]}
FILLER = set("a an the of for with view widget component part custom interactive simple small big mini visual display element panel section card diagram chart graph picker".split())
EVERYDAY = {"field": "field", "input": "field", "textbox": "field", "form": "form", "button": "button", "buttons": "button-row", "switch": "switch-list", "toggle": "switch-list", "toggles": "switch-list", "checkbox": "checklist", "checkboxes": "checklist", "slider": "slider", "dropdown": "dropdown", "list": "list", "row": "list", "header": "nav-bar", "tabs": "tabs", "chips": "chips", "banner": "banner", "link": "link", "icon": "nav-bar", "icons": "nav-bar", "bell": "nav-bar", "avatar": "avatars", "image": "card", "message": "text"}
def known(n):
    """A name that the library already covers -> that component."""
    zone = C.catalogue()[1]; W = [w for w in re.findall(r"[a-z]+", str(n).lower())]; k = "-".join(W)
    if W and W[-1] in EVERYDAY: return EVERYDAY[W[-1]]   # an "email field" is a field, whatever goes into it
    if len(W) > 1 and W[0] == "toggle": return "switch-list"
    if k in zone: return k
    if k in C.NAMES: return C.NAMES[k]
    S = {w for w in W if w not in FILLER}
    if not S: return next((c for c in zone if W and W[-1] in c.split("-")), "card")
    return next((c for c in zone if not c.startswith("own-") and S <= {x for w in c.split("-") for x in (w, w + "s", w.rstrip("s"))}), None)

MAKE_SYS = "You are a senior interface designer who draws one component for a phone app as a small piece of HTML with inline styles and inline SVG. You answer with one JSON object and nothing else."
MAKE = """Make the component "{name}" for the app {app} ({about}).
What it shows: {shows}
{look}
Rules:
- The part is 350 px wide and as high as it needs, 90 to 420 px. One root <div style="...">. Use percentages or flex for widths, never more than 350 px. For drawings use one inline <svg viewBox="0 0 350 H" style="width:100%;display:block">.
- Colours only from these variables: var(--primary) main colour, var(--onp) on the main colour, var(--soft) tint, var(--onsoft) on the tint, var(--surface) card, var(--text), var(--muted) quiet text, var(--line) thin lines, var(--s500) second colour, var(--ok), var(--warn), var(--bad). In SVG write style="fill:var(--primary)".
- Corners var(--r) or var(--rl), shadow var(--sh). Text 13 to 20 px, titles weight 700. No font-family. No <style>, no <script>, no pictures, no links, no classes, no ids.
- It must be readable, complete and correct: draw the real thing with real content, not an empty frame. Label what needs a label. Nothing overlaps, nothing is cut off.
- Boxes never touch: a row or a column of boxes is display:flex with gap:12px. Three cards that look the same are one card between {{{{#items}}}} and {{{{/items}}}}, never written out three times.
- Words that change from page to page are gaps: {{{{title}}}}, {{{{text}}}}, {{{{value}}}}. What repeats goes between {{{{#items}}}} and {{{{/items}}}} with {{{{title}}}}, {{{{text}}}}, {{{{value}}}} inside. Something to tap gets the attribute data-tap and is at least 44 px high. The drawing itself can be fixed.
- "demo" has the content for the gaps.

Return ONLY this JSON: {{"title": "2 to 3 words", "use": "when to use it, under 10 words", "say": "5 to 8 single words that people use for it", "demo": {{"title": "", "text": "", "items": [{{"title": "", "value": ""}}]}}, "html": "<div style='...'>...</div>"}}
Use single quotes inside the html."""
def ask(app, about, need, look="", wrong=""):
    return MAKE.format(name=need["name"], app=app, about=A.app_kind(about), shows=need["shows"], look=f"The look of the app: {look}." if look else "") + (f"\n\nYour last version had problems: {wrong}. Make it again without them." if wrong else "")
OUT = re.compile(r"<(script|style|iframe|object|embed|template|noscript)\b.*?(</\1\s*>|$)|<!--.*?(-->|$)|</?(script|style|iframe|object|embed|link|meta|base|template|noscript)\b[^>]*>|\son[a-z]+\s*=\s*(\"[^\"]*\"|'[^']*'|[^\s>]+)", re.S | re.I)
def safe(h):
    """No script of any kind is stored with a project. The interface cleans the rest, tag by tag, before it draws."""
    while True:
        n = OUT.sub("", h)
        if n == h: return h
        h = n
def tidy(d, need):
    """The answer -> a part for brand.own, or None"""
    if not isinstance(d, dict): return None
    h = d.get("html")
    h = safe(h) if isinstance(h, str) else h
    if not isinstance(h, str) or "<" not in h or len(h) < 60 or len(h) > 14000: return None
    s = re.sub(r"[^a-z0-9]+", "-", need["name"].lower()).strip("-")[:36]; demo = d.get("demo") if isinstance(d.get("demo"), dict) else {}
    return {"c": "own-" + (s or "part"), "title": (A.ONE(d.get("title"), 40) or need["name"]).capitalize(), "use": A.ONE(d.get("use"), 140) or need["shows"][:140], "say": A.ONE(d.get("say") if not isinstance(d.get("say"), list) else " ".join(map(str, d["say"])), 120), "demo": {k: v for k, v in demo.items() if k in ("title", "text", "value", "badge", "items")}, "html": h.strip()}
def line(o):
    """How the writer of a page is told about it."""
    if o.get("wrote"): return __import__("craft").line(o)
    if o.get("shape"):
        d = o.get("demo") or {}; k = list(dict.fromkeys(k for i in d.get("items") or [] for k in i)); return f"{o['c']}({','.join([k for k in d if k != 'items'] + ([f'items[{chr(44).join(k)}]'] if k else []))}) {o['use']}. Example: " + json.dumps({"c": o["c"], **d}, ensure_ascii=False)[:700]
    f = [k for k in ("title", "text", "value", "badge") if "{{" + k in re.sub(r"\{\{\s*#items.*?/items\s*\}\}", "", o["html"], flags=re.S)]; i = re.search(r"\{\{\s*#items\s*\}\}(.*?)\{\{\s*/items\s*\}\}", o["html"], re.S)
    if i: f.append("items[" + ",".join(k for k in ("title", "text", "value") if "{{" + k in i[1]) + "]")
    return f"{o['c']}({','.join(f)}) {o['use']}. Example: " + json.dumps({"c": o["c"], **o.get("demo", {})}, ensure_ascii=False)[:420]
def lines(own, text=""):
    return "\nParts made for this app. Use one where it fits:\n" + "\n".join(line(o) for o in own[-6:]) + "\n" if own else ""
# asks for something new. "Make the text friendlier" and "say it instead" do not
WANTS = re.compile(r"\b(?:add|draw|insert|include|create|component|widget)\b|\b(?:make|show|need|want|with|put|use|into|replace)\s+(?:me\s+|us\s+|it\s+|this\s+)?(?:an?|another|some|new|two|three|\d+)\b(?!\s+(?:bit|little|lot|touch|more\b))", re.I)
# only about words: nothing is added then, whatever the model writes
WORDY = re.compile(r"\b(?:text|wording|words?|title|heading|label|sentence|copy)\b.*\b(?:friendl|short|long|clear|simpl|formal|warm|better|other|polite|funn)|\b(?:rewrite|rephrase|reword|translate|rename|spelling)\b|\bsay it\b", re.I)
def near(name, o):
    """The app already has a part for this."""
    a = {w for w in re.findall(r"[a-z]{3,}", name.lower()) if w not in FILLER}; b = set(re.findall(r"[a-z]{3,}", (o["c"] + " " + o.get("title", "")).lower())) - FILLER
    return bool(a) and len(a & b) / len(a) >= .5
