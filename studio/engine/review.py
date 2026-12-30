"""The agent looks at its own page, puts right what it sees, and looks again, until the page is good or a round brings nothing.
Measured on this model (Dec 2026, engine/tests/real_review.py): asked for a score it says 6 to 8 for everything, and it finds something to say about good pages too.
But it names the fault of a bad page exactly, and of two pages side by side it picks the better one nearly always. So it is never asked "is this good now?":
it names a fault, a new version is made, and the old and the new one are held side by side, twice, with their places changed. Only a version that wins both times is kept.
Everything happens on this computer: no picture of a page is sent anywhere."""
import json, os, re
import agents as A, compose as C, llm as M, pc
MOST = 4   # rounds, whatever is asked for
TITLE, name, norm = C.TITLE, C.name, C.norm
SYS = "You are Dizzy, a senior mobile UX critic. You judge only what you see in the picture. You answer with one JSON object."
OUT = re.compile(r"(?i)^\s*(skip|not now|later|maybe later|cancel|close|dismiss|back|go back|no,? thanks|discard)\b.{0,14}$")   # a way out, never what a page is for
QUIET = "Coloured fields with a small icon are places for photos that are put in later; that is no fault. What goes on below the edge can be scrolled to; that is no fault either."

# ---------------------------------------------------------------- what needs no eye: rules that are always right
def loud(d): return name(d) == "button" and d.get("v", "primary") in ("primary", "dark", "danger") and d.get("state") != "disabled"
def swapped(L, d):
    """The button d of the page becomes the main one at the bottom, and what stood there the second one."""
    bar = next(x for x in L if name(x) == "button-bar"); was = bar["button"]; bar["button"] = {k: v for k, v in d.items() if k in ("title", "icon", "to")}; bar["button2"] = {k: v for k, v in was.items() if k in ("title", "to")}; bar.pop("v", None); return [x for x in L if x is not d]
LONE = C.BIG | {"code-input", "timer", "player", "chat", "camera", "social-login", "article", "keypad", "document", "sketch-pad"}   # pages that live from their calm
def hollow(L): return not {name(d) for d in L} & LONE
def swap(L, fault):
    """The fault says that the button at the bottom is not what the page is for: another button takes its place."""
    L = json.loads(json.dumps(L)); bar = next((d for d in L if name(d) == "button-bar" and isinstance(d.get("button"), dict)), None); f = norm(fault)
    if not bar or norm(TITLE(bar["button"])) not in f or not re.search(r"(?i)main|bright|strong|promin|largest|loud|only control|stands out|dominant|emphas", fault): return None
    d = next((d for d in L if name(d) == "button" and not OUT.match(TITLE(d))), None)
    if d: return swapped(L, d)
    two = bar.get("button2") if isinstance(bar.get("button2"), dict) else None
    if not two or OUT.match(TITLE(two)): return None
    bar["button"], bar["button2"] = two, bar["button"]; return L
def settle(L, s):
    """Two buttons of the same strength, or a way out as the strongest one. -> (components, what was done in words)"""
    L = json.loads(json.dumps(L)); did = []; act = str(s.get("main_action") or "").strip(); bar = next((d for d in L if name(d) == "button-bar" and isinstance(d.get("button"), dict)), None)
    if bar and OUT.match(TITLE(bar["button"])):
        out = bar["button"]; two = bar.get("button2") if isinstance(bar.get("button2"), dict) else None; same = lambda d: act and norm(act)[:12] and norm(act)[:12] in norm(TITLE(d) + " " + TITLE(d.get("button")))
        real = two if two and not OUT.match(TITLE(two)) else next((d for d in L if loud(d) and not OUT.match(TITLE(d))), None)
        if real is None and act and not OUT.match(act) and len(act) <= 28: real = {"title": act, **({"to": out["to"]} if out.get("to") and out["to"] != "back" else {})}
        if real:
            bar["button"] = {k: v for k, v in real.items() if k in ("title", "icon", "to")}; bar["button2"] = {k: v for k, v in out.items() if k in ("title", "to")}; bar.pop("v", None)
            L = [d for d in L if not (name(d) in ("button", "slide-confirm", "unlock") and (d is real or same(d)))]; did.append(f"“{TITLE(real)}” is the main button now, not “{TITLE(out)}”")
    big = [d for d in L if loud(d)]; mine = lambda x: act and norm(act)[:14] in norm(TITLE(x))
    if bar and act and not mine(bar["button"]):   # the plan says what the page is for: that button stands at the bottom
        d = next((d for d in big if mine(d)), None)
        if d: L = swapped(L, d); did.append(f"“{TITLE(d)}” is the main button now"); big = [d for d in L if loud(d)]
    for d in big if bar else big[1:]:
        d["v"] = "outline"; did.append(f"“{TITLE(d)}” is quieter, so there is one main button")
    face = lambda d: {(norm(TITLE(x)), str(x.get("value"))) for x in d.get("items") or [] if isinstance(x, dict) and x.get("value") not in (None, "")}
    for d in [d for d in L if name(d) == "stats" and len(face(d)) > 1]:   # the same numbers in two places
        if any(x is not d and face(d) <= face(x) for x in L): L = [x for x in L if x is not d]; did.append("The same numbers stood there twice")
    seen = {}; out = []
    for d in L:   # the same words in two places of one page
        k = (name(d), norm(TITLE(d)), str(d.get("value") or ""), json.dumps(C.slim(d.get("items") or []), sort_keys=True)[:300])
        if k[0] not in ("divider", "spacer") and (k[1] or len(k[3]) > 4) and k in seen: did.append(f"“{TITLE(d) or k[0]}” stood there twice"); continue
        seen[k] = 1; out.append(d)
    return out, did

# ---------------------------------------------------------------- the eye
def about(s, app, kind=""):
    P = "; ".join(map(str, (s.get("shows") or [])[:6]))
    return f"The page “{s['name']}” of the app {app}. " + (f"What it is for: {A.ONE(s.get('purpose'), 200)}. " if s.get("purpose") and s["purpose"] != s["name"] else "") + (f"It should show: {P[:420]}. " if P else "") + (f"Its main button: {s['main_action']}. " if s.get("main_action") else "")
def ask(s, app, skills="", tried=()):
    return (about(s, app) + QUIET + skills + ("\nAlready tried, name another one: " + "; ".join(tried) if tried else "") +
            "\n\nLook at the page as a person who opens it for the first time. Say what stands on it from top to bottom. Then the one fault that person would notice first: the wrong thing is largest or on top, the wrong button is the strongest, something needed for this page is missing, something is said twice, a large part is empty, parts lie on top of each other, or things do not belong here."
            "\n\"serious\" is true when the page does not do its job well because of it, and false when it is only a matter of taste. When the page is good, leave \"fault\" empty."
            '\nReturn ONLY JSON: {"sees": ["..."], "fault": "one short sentence", "serious": true or false, "change": "what to change in the components of the page, one sentence that begins with a verb"}')
def eye(llm, png, s, app, skills="", tried=()):
    d = A.mend(llm.look(SYS, ask(s, app, skills, tried), [png], "critic", 380)); d = d if isinstance(d, dict) else {}
    f = A.ONE(d.get("fault"), 220); c = A.ONE(d.get("change"), 220)
    if len(f) < 9 or re.match(r"(?i)(none|no (clear |real |obvious )?(fault|problem|issue)|nothing)\b", f): return None
    return {"fault": f, "serious": d.get("serious") is True, "change": c}
def side(a, b, path):
    """Two pages next to each other in one picture."""
    from PIL import Image
    I = [Image.open(p).convert("RGB") for p in (a, b)]; g = 40; S = Image.new("RGB", (I[0].width + I[1].width + g, max(i.height for i in I)), "#808080"); S.paste(I[0], (0, 0)); S.paste(I[1], (I[0].width + g, 0)); S.save(path); return path
def better(llm, new, old, s, app, path):
    """Is the new page better? It has to win on the right and on the left."""
    q = about(s, app) + QUIET + '\n\nTwo designs of this page side by side. First compare what a person can do and find there: which one lets them do what the page is for, and shows more of what it should show? A plain page that does the job beats a pretty one that does not. Only when both do the job equally well: the right thing on top and largest, one clear main button, nothing twice, no large empty part, tidy. Return ONLY JSON: {"why": "one short sentence", "better": "left" or "right"}'
    why = ""
    for left, right, mine in ((old, new, "right"), (new, old, "left")):
        d = A.mend(llm.look(SYS, q, [side(left, right, path)], "critic", 110)); d = d if isinstance(d, dict) else {}
        if str(d.get("better", "")).strip().lower() != mine: return False, A.ONE(d.get("why"), 160)
        other = "left" if mine == "right" else "right"
        if not why: why = A.ONE(d.get("why"), 160); [why := re.sub(rf"(?i)\b(the )?{a} (design|one|page|version|side)?\s*", b + " ", why) for a, b in ((mine, "the new one"), (other, "the old one"))]
    return True, re.sub(r"\s+", " ", why).strip()

# ---------------------------------------------------------------- the loop
def run(st, r, L, s, app, about_, screens, tabs, brand, sid, facts=(), rounds=3, top=False, nxt="", other=None, old=(), icon=None, skills="", rules="", page=""):
    """st: the studio. r: the finished page {html, issues, ...}, L: its components. other(n): the same page put together in another way, or None. page: the question this page was written from.
    -> (the best page, its components, the story: [{n, fault, did, kept, why}])"""
    story = []; T = [pc.temp(f"dizzy-look-{os.getpid()}-{k}.png") for k in "abc"]; nm = s["name"]; tried = []; lost = 0; seed = 0; bare = False
    hard = lambda r: sum(i["severity"] == "major" for i in r["issues"])
    def shot(r, p): st.c.picture(r["html"], brand, p, h=max(844, min(1400, st.c.tall(r["html"], brand))), scale=1); return p
    def tell(**k): story.append(k); st.emit("look", screen=sid, round=k["n"], **{a: b for a, b in k.items() if a != "n"})   # "n" is the number of the event itself
    def make(new, was, calm=True):
        new = C.tidy(json.loads(json.dumps(new)), s, tabs, top, nxt, icon) if icon else new; new = settle(new, s)[0] if calm else new
        return st.kit_screen(new, brand, sid, screens, was, facts), new
    try:
        N, did = settle(L, s)
        if did: r2 = st.kit_screen(N, brand, sid, screens, L, facts); ok = hard(r2) <= hard(r); (r, L) = (r2, N) if ok else (r, L); ok and tell(n=0, fault="", did=". ".join(did) + ".", kept=True, why="")
        shot(r, T[0])
        for n in range(1, min(rounds, MOST) + 1):
            st.step(f"Looking at {nm} as a person would" if n == 1 else f"Looking at {nm} again, round {n}", screen=sid, phase="look"); empty = not bare and page and hollow(L) and st.c.filled(r["html"], brand) < .6
            f = {"fault": "A large part of the page is empty.", "serious": True, "change": ""} if empty else eye(st.llm, T[0], s, app, skills, tried); bare = bare or empty   # what can be measured needs no eye, and is tried once
            if not f: tell(n=n, fault="", did="I see nothing left to put right.", kept=True, why="", end=True); break
            if not f["serious"] and n > 1: tell(n=n, fault=f["fault"], did="That is a matter of taste, so I leave it.", kept=True, why="", end=True); break
            tried.append(f["fault"]); made = None; how = ""
            whole = bool(other) and f["serious"] and lost > 0   # a repair already lost: put the page together in another way
            if not whole:
                st.step(f"Putting right: {f['fault']}"[:150], screen=sid, phase="fix"); q = f"{f['fault']} {f['change']} Change only what is needed for this. Keep all prices, dates, names and totals exactly as they are, and use only facts that stand on the page or in the plan." + (f" The page should show: {'; '.join(map(str, s['shows'][:6]))}." if s.get("shows") else "") + (f" Its main button is “{s['main_action']}”." if s.get("main_action") else "")
                C.OWN = [o["c"] for o in brand.get("own") or []]; new = C.fuller(st.llm, page, L, 2) if empty else swap(L, f["fault"]); sure = bool(new)
                ops = None if new or empty else C.change(st.llm, q, L, app, about_, nm, None, "", [x["name"] for x in screens if x["id"] != sid], rules=rules); new = C.apply(L, ops) if ops else new
                if new and new != L and len(new) > 1:
                    try: made = make(new, L, not sure or empty)
                    except Exception as e:
                        if type(e).__name__ == "Stopped": raise
                    how = "repair"
                    if made and st.same_to_the_eye(made[1], L, brand, sid, screens): made = None
                if not made and other and f["serious"] and not empty: whole = True
            if whole and not made:
                seed += 1; st.step(f"Trying {nm} in another arrangement", screen=sid, phase="draw"); r3 = other(seed, f["fault"])
                if r3: N, _ = settle(st.c.read(r3["html"], None, brand)["list"], s); made = (st.kit_screen(N, brand, sid, screens, (), facts), N); how = "arrangement"
            if not made: tell(n=n, fault=f["fault"], did="I found no better way, so the page stays.", kept=False, why=""); lost += 1
            elif hard(made[0]) > hard(r): tell(n=n, fault=f["fault"], did="My change made something overlap, so I took it back.", kept=False, why=""); lost += 1
            else:
                st.step(f"Comparing the old and the new {nm}", screen=sid, phase="look"); shot(made[0], T[1]); ok, why = better(st.llm, T[1], T[0], s, app, T[2])
                tell(n=n, fault=f["fault"], did=("Changed it. The new one is better." if how == "repair" else "Arranged the page in another way. The new one is better.") if ok else "The new one was not better, so the old one stays.", kept=ok, why=why, how=how)
                if ok: r, L = made; os.replace(T[1], T[0]); lost = 0; st.emit("live", screen=sid, kit=L)
                elif not empty: lost += 1
            if lost > (1 if other else 0): break
    except M.Stopped: r["halted"] = True   # what is good so far is kept, and the stop is passed on by the caller
    finally:
        for p in T:
            try: os.unlink(p)
            except OSError: pass
    return r, L, story
def summary(story):
    """The story in one or two sentences, for the session."""
    k = [x for x in story if x["kept"] and not x.get("end")]; looks = sum(1 for x in story if x["n"])
    if not looks and not k: return ""
    times = "once" if looks == 1 else f"{looks} times"; saw = next((x["fault"] for x in story if x["fault"] and not x["kept"]), "")
    if not k: return f"I looked at it {times} and kept it as it was." + (f" I noticed this, but no new version was better: {saw.rstrip('.')}." if saw else "")
    return f"I looked at it {times} and improved it{'' if len(k) == 1 else ' twice' if len(k) == 2 else f' {len(k)} times'}. What I put right: " + " ".join((x["fault"] or x["did"]).rstrip(".") + "." for x in k)[:420]
