"""The walk-through: the model plays the prototype as a new user who knows only what is on the screen.
The model chooses taps. What happens next, and what counts as a problem, is worked out by code from the prototype itself."""
import re
from html.parser import HTMLParser
from collections import deque
import dz_html as H
WHO = {"new": "You are using this app for the first time. You read what is on the screen and tap what looks most likely to help.",
       "hurry": "You are using this app for the first time and you are in a hurry. You skim: you notice big words and buttons first and skip small text.",
       "careful": "You are using this app for the first time and you are not used to apps. You avoid symbols without words and take the safest looking step."}
LIMIT = 14

class _View(HTMLParser):
    """Screen HTML -> the words on it in reading order, and the things that look tappable, each with its own words."""
    def __init__(self): super().__init__(convert_charrefs=True); self.st = []; self.skip = 0; self.lines = []; self.taps = []
    def handle_starttag(self, tag, a):
        a = {k: v or "" for k, v in a}
        if tag in ("style", "script"): self.skip += 1
        if tag == "svg" and self.st: self.st[-1][2] and self._icon(a.get("data-icon", ""))
        t = None
        if any(k in a for k in ("data-go", "data-toggle", "data-pick", "data-miss")) or a.get("data-k") == "field":
            k = "go" if "data-go" in a else "pick" if "data-pick" in a else "toggle" if "data-toggle" in a else "field" if a.get("data-k") == "field" else "miss"
            t = {"i": a.get("data-i"), "do": k, "to": a.get("data-go"), "miss": a.get("data-miss", ""), "kind": a.get("data-k", ""), "on": "data-on" in a, "words": [a["aria-label"]] if a.get("aria-label") else [], "icons": []}; self.taps.append(t); self.lines.append(t)
        if tag == "input" and a.get("placeholder"): self.handle_data(a["placeholder"])
        if tag not in H.VOID: self.st.append((tag, t, any(x[1] for x in self.st) or bool(t)))
    def _icon(self, n):
        t = next((x[1] for x in reversed(self.st) if x[1]), None)
        if t is not None and n: t["icons"].append(n.replace("-", " "))
    def handle_endtag(self, tag):
        if tag in ("style", "script"): self.skip = max(0, self.skip - 1)
        for k in range(len(self.st) - 1, -1, -1):
            if self.st[k][0] == tag: del self.st[k:]; break
    def handle_data(self, d):
        d = re.sub(r"\s+", " ", d).strip()
        if not d or self.skip or any(x[0] == "svg" for x in self.st): return
        t = next((x[1] for x in reversed(self.st) if x[1]), None)
        if t is not None: t["words"].append(d)
        else: self.lines.append(d)
def view(html):
    v = _View(); v.feed(html); v.close()
    for t in v.taps: t["text"] = " ".join(dict.fromkeys(t["words"]))[:90] or (f"{t['icons'][0]} symbol, no words" if t["icons"] else "a symbol, no words")
    return v.lines, [t for t in v.taps if t["i"]]

def shortest(screens, start, goal):
    """Fewest taps from one screen to another, or None when no taps lead there."""
    go = {s["id"]: {t["to"] for t in view(s["html"])[1] if t["do"] == "go" and t["to"] != "back"} for s in screens}; seen = {start: 0}; q = deque([start])
    while q:
        a = q.popleft()
        if a == goal: return seen[a]
        for b in go.get(a, ()):
            if b in go and b not in seen: seen[b] = seen[a] + 1; q.append(b)
    return None

SYS = "You take part in a usability test of a phone app. You only know what is written on the screen in front of you. You answer in JSON only."
def choose(llm, app, who, goal, name_seen, lines, taps, past, dead, can_finish):
    L = [chr(65 + n) if n < 26 else "A" + chr(65 + n - 26) for n in range(len(taps))]; mark = {id(t): l for l, t in zip(L, taps)}
    def row(x):
        if isinstance(x, str): return x
        if id(x) not in mark: return None
        return f"[{mark[id(x)]}] {'back arrow' if x['to'] == 'back' and 'symbol' in x['text'] else x['text']}" + (" (text field)" if x["do"] == "field" else " (chosen)" if x["on"] else "") + (" (you tapped this, nothing happened)" if x["i"] in dead else "")
    q = (f"{WHO[who]}\n\nApp: {app}\nYour goal: {goal}\n\n" + ("What you did so far:\n" + "\n".join(f"{n+1}. {p}" for n, p in enumerate(past[-8:])) + "\n\n" if past else "") +
         "The screen now, from top to bottom. Things in [brackets] can be tapped:\n" + "\n".join(r for r in map(row, lines) if r)[:3500] +
         "\n\nWhat do you do next? \"tap\" is one letter" + (", or \"done\" if this screen clearly shows that your goal is reached" if can_finish else "") + ", or \"stuck\" if nothing here helps and going back would not help either. Do not repeat something that did nothing. "
         "\"why\" is one short sentence in your own words, at most 14 words. Return ONLY JSON: {\"tap\": \"A\", \"why\": \"...\"}")
    d = llm.json(SYS, q, None, 90) or {}; k = str(d.get("tap", "")).strip().strip("[]"); why = re.sub(r"\s+", " ", str(d.get("why") or "")).strip()[:140]
    if k.lower() in ("done", "stuck"): return k.lower() if k.lower() == "stuck" or can_finish else "stuck", why
    return (taps[L.index(k.upper())] if k.upper() in L else None), why

def play(llm, app, screens, start, goal, who="new", target=None, on=lambda **k: None, stop=lambda: False):
    """-> {ok, end, taps, best, steps, finds}. `on` hears every step before it is taken."""
    S = {s["id"]: s for s in screens}; cur = start; back = []; past = []; steps = []; finds = []; dead = {}; again = {}; chosen = {}; who = who if who in WHO else "new"; ok = False; end = ""
    best = shortest(screens, start, target) if target else None
    def find(kind, sc, t, text): any((x["kind"], x["screen"], x["i"]) == (kind, sc, t and t["i"]) for x in finds) or finds.append({"kind": kind, "screen": sc, "i": t and t["i"], "text": text, "miss": (t or {}).get("miss", "")})
    if target and best is None: find("route", start, None, f"No series of taps leads from “{S[start]['name']}” to “{S[target]['name']}”.")
    for n in range(LIMIT):
        if stop(): break
        if cur == target: ok = True; end = f"Reached “{S[cur]['name']}”."; break
        lines, taps = view(S[cur]["html"]); D = dead.setdefault(cur, set())
        for t in taps:
            if t["i"] in chosen.get(cur, {}): t["on"] = chosen[cur][t["i"]]
        on(screen=cur, i=None, why="", n=n); t, why = choose(llm, app, who, goal, S[cur]["name"], lines, taps[:40], past, D, not target)
        if t in ("done", "stuck") or t is None:
            if t == "done": ok = True; end = f"Says the goal is reached on “{S[cur]['name']}”."
            else: end = f"Got stuck on “{S[cur]['name']}”."; find("stuck", cur, None, f"Stuck here: {why or 'nothing looked right.'}")
            steps.append({"screen": cur, "i": None, "text": "", "why": why, "then": end}); break
        on(screen=cur, i=t["i"], why=why, n=n); k = (cur, t["i"]); again[k] = again.get(k, 0) + 1; here = cur; then = ""
        if t["do"] == "go" and t["to"] == "back":
            if back: cur = back.pop(); then = f"Went back to “{S[cur]['name']}”."
            else: then = "Nothing happened."; D.add(t["i"])
            last = steps[-1] if steps else None
            if last and cur != here and last["screen"] == cur and last.get("to") == here: find("turn", cur, {"i": last["i"]}, f"“{last['text']}” led to “{S[here]['name']}”, and they came straight back.")
        elif t["do"] == "go" and t["to"] in S:
            if t["to"] == here: then = "Stayed on the same screen."; D.add(t["i"])
            else: back.append(here); cur = t["to"]; then = f"Opened “{S[cur]['name']}”."
        elif t["do"] == "pick":
            c = chosen.setdefault(here, {}); [c.__setitem__(x["i"], False) for x in taps if x["do"] == "pick"]; c[t["i"]] = True; then = "It is now chosen."
        elif t["do"] == "toggle": c = chosen.setdefault(here, {}); c[t["i"]] = not t["on"]; then = "It switched " + ("on." if c[t["i"]] else "off.")
        elif t["do"] == "field": then = "They typed something."
        else: then = "Nothing happened."; D.add(t["i"]); again[k] < 2 and find("dead", here, t, f"“{t['text']}” does nothing when tapped.")
        steps.append({"screen": here, "i": t["i"], "text": t["text"], "why": why, "then": then, "to": cur}); past.append(f"On {S[here]['name']} you tapped \"{t['text']}\". {then}")
        if again[k] >= 3 or len(D) >= 4: end = f"Went round in circles on “{S[here]['name']}”."; find("circle", here, t, f"Kept coming back to “{t['text']}”."); break
    else:
        if cur == target: ok = True; end = f"Reached “{S[cur]['name']}”."
        else: end = f"Gave up after {LIMIT} taps, on “{S[cur]['name']}”."; find("circle", cur, None, f"Still not there after {LIMIT} taps.")
    return {"ok": ok, "end": end or "Stopped.", "taps": sum(1 for s in steps if s["i"]), "best": best, "steps": steps, "finds": finds, "last": cur}
