"""A new app, guided: questions made for this app, then a direction, then one decision after the other for the design system.
The way of working follows DESIGN.md files (github.com/VoltAgent/awesome-design-md, MIT): one idea from the subject's own world, few colours with a job each,
letters with a character, and plain rules for what to do and what not to do. refs.json holds what 134 of those files say, short enough for a prompt.
A brand is never copied: the agent borrows one way of thinking from each of three."""
import json, os, re
import agents as A
REFS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "refs.json"))); BY = {r["id"]: r for r in REFS}
ONE = A.ONE; HEX = re.compile(r"^#[0-9a-fA-F]{6}$")

# ---- the questions
TOPICS = [("who", "Who", False, "which kind of person it is mainly for: people who would really use this app"), ("job", "First", False, "what people must be able to do first when they open it: this decides the home page"), ("when", "When", False, "the situation in which it is opened: place, hands, light, time pressure"),
          ("must", "Must have", True, "what has to be in the first version: functions this app could have, the less obvious ones too"), ("feel", "Feeling", True, "how it should feel to use: a feeling that fits the subject, put in a concrete picture instead of one bare adjective"),
          ("look", "Look", False, "what it should look like: clearly different visual worlds from the subject's own surroundings (materials, places, print, tools), each with 3 colours that belong to it"), ("avoid", "Avoid", True, "what it must not turn into: typical mistakes of apps of this kind")]
KEYS = [t[0] for t in TOPICS]
ASK_SYS = "You are a senior product designer who starts with good questions. You ask what changes the design, in everyday words, and offer answers people can recognise themselves in. You answer with one JSON object and nothing else."
def ask_text(name, about):
    return (f"App: {name}\nWhat it does, in the person's own words: {about}\n\nWrite 7 multiple-choice questions for this person, in this order:\n" + "\n".join(f'{i + 1}. topic "{k}": {w}' for i, (k, _, _, w) in enumerate(TOPICS)) +
            "\n\nEach question is about THIS app: name its things and people, not \"your app\" or \"users\". Do not ask what the person already said; go one step further instead. A question is one short, friendly, complete sentence that a person without design knowledge understands. "
            "4 options each, clearly different from each other, no \"other\", \"all of them\" or \"not sure\". \"t\" is the answer in a few words, \"d\" a short half sentence: what it would mean for the app. Do not count words, write straight away.\n"
            'Return ONLY JSON: {"questions": [{"topic": "who", "q": "", "options": [{"t": "", "d": ""}]}]}. Only the options of topic "look" also have "colors": [background, text, main colour] as #hex; colours a designer would pick for that world, not the usual blue or violet.')
def tidy_questions(d):
    out = []
    for x in (d or {}).get("questions") or [] if isinstance(d, dict) else []:
        if not isinstance(x, dict): continue
        k = str(x.get("topic", "")).lower().strip(); q = ONE(x.get("q") or x.get("question"), 150)
        if k not in KEYS or not q or any(o["k"] == k for o in out): continue
        O = []
        for o in x.get("options") or []:
            o = o if isinstance(o, dict) else {"t": o}; t = ONE(o.get("t") or o.get("title") or o.get("label"), 60).rstrip(".")
            if not t or re.match(r"(?i)(other|something else|all of (them|the above)|not sure|none)\b", t) or any(t.lower() == y["t"].lower() for y in O): continue
            c = [str(h).lower() for h in o.get("colors") or [] if HEX.match(str(h))][:3] if isinstance(o.get("colors"), list) else []
            O.append({"t": t, "d": ONE(o.get("d") or o.get("text") or o.get("description"), 120), **({"colors": c} if len(c) == 3 and k == "look" else {})})
        if len(O) >= 2: t = TOPICS[KEYS.index(k)]; out.append({"k": k, "short": t[1], "many": t[2], "q": q, "options": O[:5]})
    return sorted(out, key=lambda o: KEYS.index(o["k"]))

# ---- the direction: three design files that think in a way that fits, and one idea
DESIGN_SYS = ("You are the design lead of a small studio known for apps that look made for their subject, never generated. You decide like this: find one idea in the subject's own world and follow it everywhere; few colours, each with one job; letters with a character; one thing people remember, and calm around it. "
              "You avoid what every generated app has: blue or violet on white, Inter for everything, 12 px corners with a soft shadow on every card, gradients without a reason, everything centred. A plain choice is right when the subject asks for it, and then you say why. You answer with one JSON object and nothing else.")
def said(answers): return "\n".join(f"- {ONE(a.get('q'), 150)} {ONE(a.get('a'), 400)}" for a in answers or [] if ONE(a.get("a"), 400)) or "- (nothing answered)"
def brief(name, about, answers): return f"App: {name}\nWhat it does: {about}\n\nWhat the person answered:\n{said(answers)}\n"
def words(t): return {w for w in re.findall(r"[a-z]{4,}", t.lower())}
def shortlist(text, n=134):
    """The design files closest to what was said first, then one of every kind."""
    if n >= len(REFS): return REFS
    W = words(text); S = sorted(REFS, key=lambda r: -len(W & words(r["line"] + " " + r["about"] + " " + r["kind"]))); out = S[:n // 2]; kinds = [r["kind"] for r in out]
    for r in S[n // 2:]:
        if len(out) >= n: break
        if kinds.count(r["kind"]) < 3: out.append(r); kinds.append(r["kind"])
    return out
def direction_text(name, about, answers, n=134, skip=()):
    t = brief(name, about, answers)
    return (t + "\nDesign files you know (id: what is special about it):\n" + "\n".join(f"{r['id']}: {r['line']}" for r in shortlist(t, n) if r["id"] not in skip) +
            "\n\nChoose the direction for this phone app.\n\"idea\": one sentence, the visual idea, taken from the subject's own world and from the answers. \"title\": 2 or 3 words for it. \"signature\": the one thing people will remember. It must be possible with colour, paper, a quiet pattern, letters, shapes, photo treatment and icons, or be one special component of this app, such as its own way to show the most important number, state or progress. "
            "\"refs\": 3 ids from the list, from different fields, whose way of thinking helps here. For each \"take\": the one principle you borrow, at most 14 words, about design and not about the brand. Never copy a brand's colours or logo.\n"
            + (f"The person has already seen these directions and wants a different one: {', '.join(skip)}.\n" if skip else "") +
            'Return ONLY JSON: {"title": "", "idea": "", "signature": "", "refs": [{"id": "", "take": ""}]}')
def tidy_direction(d):
    if not isinstance(d, dict) or not ONE(d.get("idea"), 300): return None
    R = []
    for r in d.get("refs") or []:
        i = str(r.get("id") if isinstance(r, dict) else r).strip().lower(); i = i if i in BY else next((x["id"] for x in REFS if x["name"].lower() == i), None)
        if i and not any(x["id"] == i for x in R): R.append({"id": i, "name": BY[i]["name"], "take": ONE(r.get("take") if isinstance(r, dict) else "", 140) or BY[i]["line"], "colors": [c[1] for c in BY[i]["colors"][:5]]})
    return {"title": ONE(d.get("title"), 40) or "A look of its own", "idea": ONE(d.get("idea"), 260), "signature": ONE(d.get("signature"), 200), "refs": R[:3]}

# ---- one decision after the other
def study(d):
    """What the three chosen design files say, for the prompt."""
    out = []
    for r in d.get("refs") or []:
        x = BY.get(r["id"])
        if x: out.append(f"{x['name']} (borrow: {r['take']})\n  {x['about'][:300]}\n  Does: {' | '.join(x['do'][:3])}\n  Never: {' | '.join(x['dont'][:3])}")
    return "\n".join(out)
OWN = {"color": 'or a colour of your own as #hex', "accent": 'or a colour of your own as #hex', "back": 'or a paper colour of your own as #hex, very light or very dark', "font": "or another name from the fonts below", "hfont": "or another name from the fonts below"}
def option_line(o): return f'{o["k"]} ({o["n"]}): ' + "; ".join(o["options"]) + (f" ({OWN[o['k']]})" if o["k"] in OWN else "")
def frame(name, about, answers, d): return brief(name, about, answers) + f"\nThe direction: {d['title']}. {d['idea']}\nWhat people will remember: {d['signature']}\n" + (f"\nDesign files you learn from. Borrow the thinking, not the brand:\n{study(d)}\n" if d.get("refs") else "")
HOWTO = ("Everything must belong to the same idea: name the reason in the answers or in the idea, never \"modern\", \"clean\" or \"user-friendly\". Use the first, most ordinary option only when it is really right. Make at most three strong decisions (for example colour, headings, one shape) and keep the rest quiet around them. "
         "No strong pattern behind text that is read a lot, no hard shadow together with thin elegant letters. The main colour fills buttons, so it has to stand out clearly from the background; the second colour must be seen on it too and is never white or grey. Text must stay easy to read for the people who use it.")
RULES = '"rules": 6 lines for whoever draws the pages of this app, each one sentence: 4 about what to always do and 2 about what to never do. About what comes first on a page, pictures, numbers, words, how much stands on a page and the signature; concrete for this app, not about colours or fonts. Every rule must be right on every page of the app, the settings and lists too, so name the page when a rule is about one page ("On the home page ..."), and do not forbid maps, cards, lists or second actions as such.'
def choices_text(name, about, answers, d, options, fonts):
    return (frame(name, about, answers, d) + "\nNow decide the design system, one point after the other, in this order. Use the option names exactly as written:\n" + "\n".join(option_line(o) for o in options) + f"\nFonts: {', '.join(fonts)}\n\n{HOWTO}\n\n" + RULES +
            '\nReturn ONLY JSON: {"choices": [{"k": "color", "pick": "", "why": "one sentence, at most 18 words, said to the person"}], "rules": [""]}')
def tidy_choice(x, options, fonts):
    if not isinstance(x, dict): return None
    o = next((o for o in options if o["k"] == str(x.get("k", "")).strip()), None); p = ONE(x.get("pick"), 60)
    if not o or not p: return None
    low = lambda s: re.sub(r"[^a-z0-9#]+", " ", s.lower()).strip(); hit = next((n for n in o["options"] if low(n) == low(p)), None); own = None
    h = re.search(r"#[0-9a-fA-F]{6}\b", p)
    if not hit and o["k"] in ("color", "accent", "back") and h: own = h[0].lower()
    if not hit and not own and o["k"] in ("font", "hfont"): own = next((f for f in fonts if low(f) == low(p)), None)
    if not hit and not own: hit = next((n for n in sorted(o["options"], key=len, reverse=True) if len(n) > 3 and low(n) in low(p)), None)
    return {"k": o["k"], **({"pick": hit} if hit else {"own": own}), "why": ONE(x.get("why"), 170)} if hit or own else None
def tidy_choices(d, options, fonts):
    out = []
    for x in (d or {}).get("choices") or [] if isinstance(d, dict) else []:
        c = tidy_choice(x, options, fonts)
        if c and not any(y["k"] == c["k"] for y in out): out.append(c)
    return out
def tidy_rules(d):
    out = []
    for x in A.LISTED((d or {}).get("rules"), 400, 7):
        if len(x) > 200: k = max(x[:200].rfind(c) for c in (". ", "; ", ", ")); x = x[:k if k > 60 else x[:200].rfind(" ")]   # never in the middle of a word
        x = x.rstrip(" .,;"); out += [x + "."] if len(x) > 12 else []
    return out
def step_text(o, done, fonts, wrong=""):
    return ("Decided so far:\n" + ("\n".join(f'- {c["n"]}: {c.get("pick") or c.get("own")}' for c in done) or "- nothing yet") + f'\n\nDecide only this one now, so that it fits what is decided. {o["q"]}\nOptions, use the name exactly as written: ' + "; ".join(o["options"]) + (f" ({OWN[o['k']]})" if o["k"] in OWN else "") +
            (f"\nFonts: {', '.join(fonts)}" if o["k"] in ("font", "hfont") else "") + f'\nReturn ONLY JSON: {{"k": "{o["k"]}", "pick": "", "why": "one sentence, at most 18 words, said to the person: the reason in the answers or the idea"}}' + (f'\n"{wrong}" is not one of the options. Take the one that comes closest' + (' or give a #hex.' if o['k'] in ('color', 'accent', 'back') else '.') if wrong else ''))
def step_sys(name, about, answers, d): return DESIGN_SYS + "\n\n" + frame(name, about, answers, d) + "\n" + HOWTO
