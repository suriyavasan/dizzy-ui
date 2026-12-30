"""Two kinds of wishes a small model often gets wrong, read here in code: how big the buttons should be, and taking one thing out of a part.
The model still writes everything else. Its lines are put right with this, or not needed at all when the wish is only that."""
import re
import compose as C

BUTTON = re.compile(r"\b(buttons?|btns?|ctas?)\b", re.I)
# other things the size could be meant for, and wishes that are about something new
OTHER = re.compile(r"\b(text|words?|labels?|fonts?|letters?|icons?|corners?|colou?rs?|radius|round\w*|spac\w+|gaps?|padding|margins?|above|below|under|next to|between|around|beside|add|insert|new|create|remove|delete|replace|swap|rename)\b|\bput (?:me )?an?\b", re.I)
SMALL = re.compile(r"\btoo (?:big|large|huge|wide|tall|long|fat)\b|\b(?:is|are|looks?|seems?|feels?) (?:still |just |all )?(?:very |so |really |quite |super |extremely |much |way )*(?:big|large|huge|giant|oversized|wide|tall|long|fat)\b|\b(?:smaller|small|tiny|tinier|compact|reduced?|shrink|decrease|narrow(?:er)?|slim(?:mer)?|less (?:wide|tall|big|large|high))\b"
                   r"|\bnot (?:be )?(?:so |that |this |as )?(?:big|wide|large|tall|full[- ]?width)\b|\b(?:doesn'?t|don'?t|does not|do not|needn'?t|shouldn'?t|should not)(?: need)?(?: to)?(?: be)? (?:so |that |this |as )?(?:big|wide|large|tall|full[- ]?width)\b", re.I)
FULL = re.compile(r"\b(?:full|whole|entire)[- ]?(?:screen )?width\b|\bas wide as the (?:screen|card)\b|\bwider\b|\bedge to edge\b", re.I)
TOO_SMALL = re.compile(r"\btoo (?:small|tiny|narrow)\b|\bbigger\b|\blarger\b", re.I)
NOT = re.compile(r"\b(?:don'?t|do not|never) (?:make|reduce|shrink|change)\b", re.I)
SPAN = re.compile(r"\b(?:occup(?:y|ies|ying)|tak(?:e|es|ing)|fill(?:s|ing)?|span(?:s|ning)?|stretch(?:es|ing|ed)?|cover(?:s|ing)?|go(?:es|ing)?|runs?)\b(?: all the way| up| out| across| over)* (?:the |a |an )?(?:full|whole|entire|complete|all)\b", re.I)
WANT = re.compile(r"\b(?:should|must|make|let|want|needs?|has to|have to|can|could|please|to|set|give)\b", re.I)
NEG = re.compile(r"n't\b|\b(?:not|never|no|stop|without|cannot)\b", re.I)
OUT = re.compile(r",?\s*\b(?:except(?: for)?|apart from|other than|excluding|but not)\b((?:(?!\b(?:full|width|wide|big|large|small|tall)\b)[^.;!?,])+)(?=[.;!?,]|$)", re.I)
IDLE = re.compile(r"^(?:\W|i mean|please|pls|do something|something|about (?:it|that|this)|can you|could you|now|ok(?:ay)?|hey|hi|also|and|but|then|why|(?:it |this |that |they )?looks?|it'?s|this is|that'?s|they'?re|they are|which is|really|just|so|very|not (?:good|nice|great|right|pretty|ok(?:ay)?)|bad|wrong|odd|ugly|weird|awful|terrible|i (?:don'?t|do not) like (?:it|that|this)|i hate (?:it|that|this)|fix (?:it|that|this)|thanks?|thank you|not full width)*$", re.I)


def wide(p):
    """"make them full width" -> full. "they take up the whole row" is a complaint -> small."""
    m = SPAN.search(p) or FULL.search(p)
    if not m: return None
    a = p[:m.start()]; return "small" if NEG.search(a) or not WANT.search(a) and (m.re is SPAN or re.search(r"\b(?:is|are|looks?)\b", a, re.I)) else "full"
def size(ask):
    """-> (small | full, is the wish only that?) or None when it is not about how big buttons are."""
    ask = OUT.sub(" ", re.sub(r"[’`]", "'", str(ask))); P = [p for p in re.split(r"[,;.!?\n]+|\s+(?:and|but|then)\s+", ask) if p.strip()]; got = None; rest = False
    for p in P:
        if IDLE.match(p.strip()): continue
        s = None
        if (BUTTON.search(p) or got) and not OTHER.search(p) and not NOT.search(p): s = "small" if SMALL.search(p) and not TOO_SMALL.search(p) else wide(p)
        if s: got = got or s
        else: rest = True
    return (got, not rest) if got else None


STOP = set("the this that these those all every each both and make please button buttons btn cta screen page small smaller big bigger very too much size width wide full compact reduce need want should with here they are its for from more less look looks".split())
GENERAL = set("main primary secondary bottom top first last second other only two three four current existing selected blue green red black white dark light grey gray full-width action call submit put use get still just get much less thinner tinier tiny huge large narrow narrower slim slimmer entire whole same such your our edit-able".split())
words = lambda t: {w for w in re.findall(r"[a-z0-9]{3,}", str(t).lower()) if w not in STOP}
HERE = re.compile(r"\b(?:on|in|of|for) (?:the |this |that |my |our )?(?:(?!on\b|in\b|of\b|for\b|the\b|this\b|and\b)\w+ ){0,3}(?:page|screen|app)\b")
NTH = {"first": 0, "top": 0, "second": 1, "third": 2, "last": -1, "bottom": -1}
flat = lambda s: " ".join(C.norm(re.sub(r"[’`']s\b", "", str(s))).split())


def hits(t, names):
    """Which of the names stand in the text, word for word. The longest first, and each word counts once: "edit details" is not also "edit". -> ({name}, the text without them)"""
    t = f" {t} "; H = set()
    for n in sorted({n for n in names if n}, key=len, reverse=True):
        if f" {n} " in t: H.add(n); t = t.replace(f" {n} ", "  ")
    return H, " ".join(t.split())


def best(W, names):
    """The numbers whose name shares the most words with W."""
    S = {n: len(W & words(x)) for n, x in names}; top = max(S.values(), default=0); return [n for n in S if S[n] == top] if top else []


def pick(t, L, T):
    """The components with the buttons this text names: by the words on the button, by the title of the part, by its kind, by its place. None when it names none, [] when it names one that is not there."""
    t = HERE.sub(" ", flat(t)); lab = {n: [flat(b) for b in C.buttons(L[n - 1])] for n in T}; tit = {i + 1: flat(C.TITLE(d.get("title"))) for i, d in enumerate(L) if C.name(d) not in ("nav-bar", "button", "split-button")}
    H, t = hits(t, [b for B in lab.values() for b in B if words(b) - GENERAL] + [x for x in tit.values() if words(x)]); near = lambda: words(" ".join(re.findall(r"((?:\w+ ){1,3})(?:buttons?|btns?|ones?)\b", t))) - GENERAL
    named = [n for n in T if H & set(lab[n])]; named += [n for n in T if n not in named and any(near() & words(b) for b in lab[n])]
    if not named: named = [n for n in T if any((words(t) - GENERAL) & words(b) for b in lab[n])]
    place = [n for n, x in tit.items() if x in H and not (n in named and x in lab.get(n, ()))]; after = " ".join(re.findall(r"\b(?:in|on|of|inside|at|under|below|from) (?:the |this |these |all |every )*((?:\w+ ?){1,3})", t))
    if place:
        for n in list(place):   # a heading stands over the parts that follow it
            if C.name(L[n - 1]) in ("heading", "section-header"):
                for m in range(n + 1, len(L) + 1):
                    if C.name(L[m - 1]) in ("heading", "section-header", "button-bar", "tab-bar"): break
                    place.append(m)
        if not set(place) & set(T): return []
    else: place = [n for n in best(words(after) | (near() if not named else set()), tit.items()) if n in T]
    kind = {w.rstrip("s") for w in re.findall(r"\w+", after)} | {w.rstrip("s") for w in re.findall(r"(\w+) buttons?\b", t)}; kind = [n for n in T if kind & (set(C.name(L[n - 1]).split("-")) - {"button", "bar"})]
    R = named or T
    if place: R = [n for n in R if n in place]
    if kind and set(kind) & set(R): R = [n for n in R if n in kind]
    if not named and not place and not kind and near(): return []   # "the save button", and there is none
    m = re.search(r"\b(first|second|third|last|top|bottom)\b(?: \w+){0,2} (?:button|btn)\b|\b(?:button|btn) (?:at|on) the (?:very )?(top|bottom)\b", t)
    if m and R: i = NTH[m[1] or m[2]]; R = [R[i]] if i < len(R) else []; return R
    return R if named or place or kind or not R else None


def holders(ask, L):
    """The numbers of the components whose buttons are meant: the named ones, or all that have one, without those that are left out."""
    T = [i + 1 for i, d in enumerate(L) if C.buttons(d)]; ask = re.sub(r"[’`]", "'", str(ask)); R = pick(OUT.sub(" ", ask), L, T); R = T if R is None else R
    no = {n for m in OUT.finditer(ask) for n in pick(m[1], L, T) or []}; return [n for n in R if n not in no]


def aim(ask, ops, L):
    """What the model wrote for a wish about the size of buttons: put on the right parts, in the right direction. Other changes stay unless the wish was only that."""
    w = size(ask); T = holders(ask, L) if w else []
    if not T: return ops
    want, only = w; out = []; by = {n: {"do": "replace", "n": n, "c": L[n - 1]["c"], "style": {"buttons": want}} for n in T}
    for o in ops or []:
        st = dict(o["style"]) if isinstance(o.get("style"), dict) else {}
        if only: continue
        if o["do"] != "replace": out.append(o); continue
        st.pop("buttons", None)
        if o["n"] in by:
            st.pop("size", None); by[o["n"]] = {**o, "style": {**st, "buttons": want}}
        elif set(o) - {"do", "n", "c", "style"} or st: out.append({**{k: v for k, v in o.items() if k != "style"}, **({"style": st} if st else {})})
    return out + list(by.values())


FIELD = [("badge", "badge|tag|pill|chip"), ("icon", "icon|symbol"), ("img", "picture|photo|image|avatar"), ("button", "button|btn|cta"), ("action", "link"), ("value", "price|value|amount|number"), ("text", "subtitle|second line|description"), ("title", "title|heading|headline")]
PART = r"(?!\s+(?:card|list|row|section|header|bar|part|block|component|grid|button))"


def field(ask):
    """"remove the verified badge" -> badge. None when a whole part is named."""
    m = re.search(r"\b(?:remove|delete|hide|drop|get rid of|take (?:out|away|off)|without)\b((?:(?!\b(?:with|that has|card|list|section|component)\b)[^,.;]){0,50})", str(ask), re.I)
    if not m: return None
    H = [(x.start(), k) for k, w in FIELD for x in re.finditer(rf"\b(?:{w})s?\b{PART}", m.group(1) + str(ask)[m.end():][:12], re.I) if x.start() < len(m.group(1)) + 1]
    return min(H)[1] if H else None


GO = r"(?:remove|delete|hide|drop|erase|scrap|get rid of|take (?:out|away|off))"
TILL = r"((?:(?!\b(?:and|then|but) (?:then )?(?:make|change|add|put|set|move|rename|replace|give|keep|leave)\b)[^;.!?])*)"
OBJ = re.compile(rf"\b{GO}\b{TILL}|\btake\b([^;.!?]*?)\b(?:out|away|off)\b{TILL}", re.I)
ROW = re.compile(r"\b(?:rows?|items?|lines?|entry|entries|fields?|options?|tabs?|chips?|steps?|slides?|points?)\b")
PIECE = re.compile(r"\b(?:cards?|lists?|sections?|blocks?|components?|parts?|headers?|bars?|box|panels?|banners?|carousels?|grids?|tables?|charts?|forms?)\b")
MANY = {"two": 2, "2": 2, "three": 3, "3": 3}


def wish(ask):
    """"remove the age row from the details card" -> ("the age row", "the details card")"""
    A = []; B = []
    for m in OBJ.finditer(re.sub(r"[’`]", "'", str(ask))):
        x = re.split(r"\b(?:except(?: for)?|apart from|but not)\b", m[1] or (m[2] or "") + (m[3] or ""), flags=re.I)[0]; a, _, b = re.sub(r"\b(?:from|in|on|of|inside|at|under|within)\b", "\0", x, count=1, flags=re.I).partition("\0"); A.append(flat(a)); B.append(flat(b))
    return " ".join(A).strip(), " ".join(B).strip()


def rows(t, d):
    """The rows of a component that are named in the text, or None when the text is about the whole component."""
    I = d.get("items"); own = flat(C.TITLE(d.get("title")))
    if not isinstance(I, list) or not t: return []
    N = [flat(C.TITLE(x)) for x in I]; H, left = hits(t, N + ([own] if own not in N else [])); row = ROW.search(left)
    if not row and (own in H and own not in N or PIECE.search(left)): return None
    R = [i for i, n in enumerate(N) if n in H]
    m = re.search(r"\b(first|second|third|last|top|bottom)\b(?: (two|three|2|3))?\b", left)
    if not R and row and m: i = NTH[m[1]]; k = MANY.get(m[2], 1); J = list(range(len(I))); R = J[-k:] if i < 0 else J[i:i + k]
    if not R: b = best(words(left), list(enumerate(N))) or alike(words(left), list(enumerate(N))); R = b if len(b) == 1 else []
    return R
def alike(W, names): return [n for n, x in names if any(a[:5] == b[:5] for a in W for b in words(x) if min(len(a), len(b)) > 4)]
AWAY = re.compile(r"n't\b|\b(?:not|no|never|without|hidden|private|secret|unnecessary|pointless|useless|redundant|obsolete|irrelevant|outdated|clutter|too much|lose|gone|go|away|off|out|nobody|none|nothing|stop\w*|hide\w*|conceal\w*|discontinued|ended)\b", re.I)


def inside(ask, d):
    """What a wish without a word like "remove" names in a part: rows by their title or value, or one thing such as the badge. -> (rows, key)"""
    t = flat(ask); I = d.get("items") if isinstance(d.get("items"), list) else []; own = flat(C.TITLE(d.get("title"))); N = [flat(C.TITLE(x)) for x in I]; V = [flat(x.get("value")) if isinstance(x, dict) and x.get("value") else "" for x in I]
    H, left = hits(t, N + [v for v in V if len(v) > 2] + ([own] if own not in N else [])); R = [i for i in range(len(I)) if N[i] in H or V[i] in H and len(V[i]) > 2]
    if not R: b = best(words(left), list(enumerate(N))) or alike(words(left), list(enumerate(N))); R = b if len(b) == 1 else []
    k = next((k for k, w in FIELD if k not in ("title", "value", "text") and d.get(k) and re.search(rf"\b(?:{w})s?\b", left)), None); return R, k


POLITE = re.compile(r"^(?:\W|please|pls|can you|could you|i want to|i want you to|i'd like to|let'?s|just|now|ok(?:ay)?|hey|hi|also|completely|entirely|thanks?|thank you|it'?s not needed|i don'?t need (?:it|that|them))*$", re.I)


def placed(b, L):
    """The parts a place names: "the details card" -> by the whole title, else by most of its words, else by the kind of part."""
    W = {}; [W.setdefault(flat(C.TITLE(d.get("title"))), set()).add(i + 1) for i, d in enumerate(L) if words(flat(C.TITLE(d.get("title"))))]
    return {n for x in hits(b, list(W))[0] for n in W[x]} or set(best(words(b), [(i + 1, flat(C.TITLE(d.get("title")))) for i, d in enumerate(L)])) or {i + 1 for i, d in enumerate(L) if set(C.name(d).split("-")) & {w.rstrip("s") for w in b.split()}}


def gone(ask, L):
    """"remove the age row", "take the email out of the details": the rows are known, so they go exactly. -> ({number: rows}, is the wish only that?). Empty when it is not sure which rows are meant."""
    ask = re.sub(r"[’`]", "'", str(ask)); a, b = wish(ask); k = field(ask)
    if not a or k and k not in ("title", "value") or re.search(r"\b(?:except|apart from|but not|if|unless|when|don'?t|do not|never)\b", ask, re.I): return {}, False
    R = {}
    for i, d in enumerate(L):
        if C.name(d) in ("nav-bar", "tab-bar", "button-bar"): continue
        r = rows(a, d)
        if r and (ROW.search(a) or hits(a, [flat(C.TITLE(x)) for x in d["items"]])[0]): R[i + 1] = r
    b = HERE.sub(" ", b + " ").strip()
    if len(R) > 1 or b:   # which part: the one that is named with it
        H = placed(b, L) if b else {n for n in placed(a, L) if flat(C.TITLE(L[n - 1].get("title"))) in a}
        if H: R = {n: r for n, r in R.items() if n in H}
        elif b and words(b) and len(L) > 1: return {}, False
    if len(R) != 1: return {}, False
    n, r = next(iter(R.items()))
    if len(r) >= len(L[n - 1]["items"]): return {}, False
    return R, bool(POLITE.match(OBJ.sub(" ", ask)))
def out_of(R, L): return [{"do": "replace", "n": n, "c": L[n - 1]["c"], "items": [x for i, x in enumerate(L[n - 1]["items"]) if i not in r]} for n, r in R.items()]


def sure(ask, ops, L):
    """A row that was named goes, also when the model kept it while it changed something else."""
    R, _ = gone(ask, L); out = []; seen = set()
    for o in ops or []:
        if o["n"] in R and o["do"] == "replace":
            d = L[o["n"] - 1]; seen.add(o["n"]); N = {flat(C.TITLE(x)) for i, x in enumerate(d["items"]) if i in R[o["n"]]}
            o = {**o, "items": [x for x in o["items"] if flat(C.TITLE(x)) not in N]} if isinstance(o.get("items"), list) else {**o, "items": out_of({o["n"]: R[o["n"]]}, L)[0]["items"]}
        elif o["n"] in R and o["do"] == "remove": seen.add(o["n"])
        out.append(o)
    return out + out_of({n: r for n, r in R.items() if n not in seen}, L)


def spare(ask, ops, L, at=0):
    """One thing or one row in a part should go, and the model took out the whole part: only that goes. A line that takes out a part and also says what stays in it does not take it out either. at: the number of the selected part, -1 when all of L is selected."""
    k = field(ask); a, b = wish(ask); out = []; b = HERE.sub(" ", b + " ").strip(); H = placed(b, L) if b else set()
    for o in ops or []:
        if o["do"] != "remove": out.append(o); continue
        n = o["n"]; d = L[n - 1]; put = lambda n, **x: out.append({"do": "replace", "n": n, "c": L[n - 1]["c"], **x}); R = rows(a, d); whole = R is None
        if C.name(d) in ("button", "split-button") and at <= 0 and len(L) > 1 and BUTTON.search(str(ask)) and (T := pick(re.sub(r"[’`]", "'", str(ask)), L, [i + 1 for i, x in enumerate(L) if C.buttons(x)])) and n not in T: continue   # the wish names other buttons
        def less(n, R):
            d = L[n - 1]; I = [x for i, x in enumerate(d["items"]) if i not in R]
            if I or C.TITLE(d.get("title")): put(n, items=I or None)
            else: out.append({"do": "remove", "n": n})
        I = d.get("items") if isinstance(d.get("items"), list) else []
        if words(b) - GENERAL and not whole and n not in H and not words(b) & words(C.json.dumps(d, ensure_ascii=False)):   # the wish names another place than the model took
            X = [m for m in H if rows(a, L[m - 1])]
            if len(X) == 1: less(X[0], rows(a, L[X[0] - 1]))
            continue
        if not a:   # no word like "remove": a whole part only goes when the wish is about it
            r, f = inside(ask, d); t = flat(ask); off = AWAY.search(re.sub(r"[’`]", "'", str(ask))); E = isinstance(o.get("items"), list) and I
            if r or f:
                if off and r and len(r) < len(I): less(n, r)
                elif off and f and not r: put(n, **{f: None})
                continue
            own = flat(C.TITLE(d.get("title"))); about = at == -1 or at == n or own and f" {own} " in f" {t} " or PIECE.search(t) or set(C.name(d).split("-")) & set(t.split()) or re.search(r"\b(?:this|it|that|these|those|them)\b", t)
            if not about and not E and I:
                F = [m + 1 for m, x in enumerate(L) if m != n - 1 and isinstance(x.get("items"), list) and hits(t, [flat(C.TITLE(i)) for i in x["items"]])[0]]
                if len(F) == 1 and off and len(r := inside(ask, L[F[0] - 1])[0]) < len(L[F[0] - 1]["items"]): less(F[0], r)
                continue
            if not E and set(o) <= {"do", "n", "c", "title"}: out.append(o); continue
        J = (R or rows(b, d) or []) if k and k not in ("title", "value") else []; J = [i for i in J if isinstance(I[i], dict) and I[i].get(k)]
        if J and (R or not d.get(k)): put(n, items=[{x: y for x, y in r.items() if x != k} if i in J else r for i, r in enumerate(I)]); continue   # "the icon of the email row"
        if R: less(n, R); continue
        mine = flat(C.TITLE(d.get("title")))
        if k and not (whole and mine and f" {mine} " in f" {a} ") and not (k in C.name(d).split("-") or C.name(d) == {"img": "image", "title": "heading"}.get(k)):
            if d.get(k) not in (None, "", False): put(n, **{k: None}); continue
            if len(I) > 1 and any(isinstance(x, dict) and x.get(k) for x in I): put(n, items=[{x: y for x, y in r.items() if x != k} if isinstance(r, dict) else r for r in I]); continue
        if whole or re.fullmatch(r"(?:please )?(?:this|it|that|these|them)(?: \w+)?", a): out.append(o); continue
        F = [m + 1 for m, x in enumerate(L) if m != n - 1 and rows(a, x) and (ROW.search(a) or hits(a, [flat(C.TITLE(i)) for i in x["items"]])[0])]; own = flat(C.TITLE(d.get("title")))
        named = own and words(own) & words(a) or set(C.name(d).split("-")) & set(a.split())
        if len(F) == 1 and not named: less(F[0], rows(a, L[F[0] - 1])); continue   # the row is in another part
        E = {x: y for x, y in o.items() if x not in ("do", "n", "c", "title", "style", "on")}
        if isinstance(E.get("items"), list) and I:
            N = [flat(C.TITLE(x)) for x in I]; W = {flat(C.TITLE(x)) for x in E["items"]}; M = [i for i, x in enumerate(N) if x in W]
            if M and len(M) < len(I): less(n, [i for i in range(len(I)) if (i in M) == (len(M) * 2 < len(I))]); continue   # most of the rows: those stay. A few: those go
            if not M and W: continue
        elif E and not named and any(x in d or y is None for x, y in E.items()) and set(E) < set(d) - {"c", "title"}: put(n, **{x: None for x in E}); continue
        if ROW.search(a) and not named: continue   # a row that is not there: better nothing than the whole part
        out.append(o)
    return out


LOOKS = re.compile(r"\b(?:text|words?|labels?|icons?|corners?|colou?rs?|borders?|shadows?|backgrounds?|outlines?)\b", re.I)


def cut(ask, L):
    """"remove the edit buttons": which buttons is known, so they go exactly and nothing else is written again. -> (changes, is the wish only that?)"""
    ask = re.sub(r"[’`]", "'", str(ask)); t = " ".join((m[1] or (m[2] or "") + (m[3] or "")) for m in OBJ.finditer(ask))
    if field(ask) != "button" or not BUTTON.search(t) or LOOKS.search(t) or re.search(r"\b(?:if|unless|when|don't|do not|never)\b", ask, re.I): return [], False
    T = holders(t, L); out = []
    if len(T) > 1 and not re.search(r"\b(?:buttons|btns|ctas|all|every|each|both)\b", t, re.I): return [], False
    for n in T:
        d = L[n - 1]; K = [k for k in ("button", "button2") if C.TITLE(d.get(k))]; H = hits(flat(t), [flat(C.TITLE(d[k])) for k in K])[0]; X = [k for k in K if flat(C.TITLE(d[k])) in H] or K
        out.append({"do": "remove", "n": n} if C.name(d) in ("button", "split-button") or X == K and C.name(d) in ("button-row", "button-bar") else {"do": "replace", "n": n, "c": d["c"], **{k: None for k in X}})
    return out, bool(out and POLITE.match(OBJ.sub(" ", ask)))


def exact(ask, L):
    """Wishes that only take something out, when it is certain what: done without the model. [] otherwise."""
    R, only = gone(ask, L)
    if R: return out_of(R, L) if only else []
    X, only = cut(ask, L); return X if only else []


def calm(ask, ops, L):
    """A wish about buttons does not change the rows of a part, unless it names them."""
    if not BUTTON.search(str(ask)) or ROW.search(flat(ask)): return ops
    out = []; W = words(hits(flat(ask), [flat(b) for d in L for b in C.buttons(d)])[1]) - GENERAL; all_ = lambda I: {C.json.dumps(x, sort_keys=True): x for x in I}
    for o in ops or []:
        d = L[o["n"] - 1] if o["do"] == "replace" and o["n"] else {}
        if isinstance(o.get("items"), list) and isinstance(d.get("items") or [], list) and C.name(o) == C.name(d) and (d.get("button") or C.name(d) in ("nav-bar", "tab-bar")):
            a, b = all_(d.get("items") or []), all_(o["items"]); D = [a[x] for x in a if x not in b] + [b[x] for x in b if x not in a]
            if not W & words(" ".join(str(v) for x in D for v in (x.values() if isinstance(x, dict) else [x]))): o = {k: v for k, v in o.items() if k != "items"}
            if set(o) <= {"do", "n", "c"}: continue
        out.append(o)
    X = {x["n"]: x for x in cut(ask, L)[0]}
    out = [{**o, **{k: v for k, v in X.pop(o["n"]).items() if v is None}} if o["do"] == "replace" and o["n"] in X and X[o["n"]]["do"] == "replace" else o for o in out]; return out + [x for n, x in X.items() if not any(o["n"] == n and o["do"] != "after" for o in out)]


def room(ask, ops):
    """"Less space inside" answered without a number."""
    less = re.search(r"\b(less|smaller|reduce|tight\w*|too much|fewer|remove)\b", str(ask), re.I); out = []
    for o in ops or []:
        st = o.get("style")
        if isinstance(st, dict) and "pad" in st and not re.search(r"\d", str(st["pad"])): o = {**o, "style": {**st, "pad": 8 if less else 24}}
        out.append(o)
    return out


# wishes that may touch every row
BROAD = re.compile(r"\b(?:all|every\w*|each|both|lists?|items?|rows?|lines?|entries|others?|different|instead|replace|translate\w*|short\w*|long\w*|rewrite|sort\w*|order\w*|move|swap|switch|above|below|under|before|after|first|last|top|bottom|real\w*|content|data|names|only|just|except|rest|convert|turn|merge|split|group\w*|in \w+(?:ish|ese|ench|man))\b")
ADDS = re.compile(r"\b(?:add|insert|include|also show|put|a new|another)\b")


def keep(ask, ops, L):
    """The wish names one thing in a part, and the model wrote the whole list again: the rows nobody named stay as they were."""
    out = []; away = AWAY.search(re.sub(r"[’`]", "'", str(ask))) or OBJ.search(str(ask))
    for o in ops or []:
        d = L[o["n"] - 1] if o["do"] == "replace" and o["n"] else {}; I = d.get("items"); X = o.get("items")
        if d and not I and isinstance(X, list) and C.name(o) == C.name(d) and not ADDS.search(flat(ask)) and not BROAD.search(flat(ask)) and (inside(ask, d)[1] or any(isinstance(d.get(k), str) and words(d[k]) and words(d[k]) <= words(ask) for k in ("badge", "text", "value"))):   # rows for a part that has none, and the wish is about something else in it
            o = {k: v for k, v in o.items() if k != "items"}
            if not set(o) <= {"do", "n", "c"}: out.append(o)
            continue
        if not (isinstance(I, list) and I and isinstance(X, list) and C.name(o) == C.name(d) and all(isinstance(x, dict) and flat(C.TITLE(x)) for x in I + X)): out.append(o); continue
        t = flat(ask); r, f = inside(ask, d); one = f or next((k for k in ("badge", "text", "value", "title") if words(C.TITLE(d.get(k)) if k == "title" else d.get(k)) and f" {flat(C.TITLE(d.get(k)) if k == 'title' else d.get(k))} " in f" {t} "), None) if not r else None
        left = hits(t, [flat(C.TITLE(I[i])) for i in r])[1]
        if not r and (not one or one == "title") or BROAD.search(left): out.append(o); continue
        T = [flat(C.TITLE(x)) for x in I]; new = {flat(C.TITLE(x)): x for x in X}; more = [x for x in X if flat(C.TITLE(x)) not in T]; adds = ADDS.search(left); items = []
        for i, x in enumerate(I):
            y = new.get(T[i])
            if y and i in r and away and len(r) < len(I) and x.get("value") and y.get("value") in (None, ""): y = None   # emptied: that is how it was taken away
            if i in r: z = y or (None if away else more.pop(0) if more and not adds else x)
            else: z = {**{k: v for k, v in x.items() if k != "on"}, **({"on": y["on"]} if y.get("on") else {})} if y else x
            if z: items.append(z)
        for x in more if adds else []:   # a new row stays where the model put it
            k = next((j for j, y in enumerate(X) if y is x), len(X)); p = next((flat(C.TITLE(y)) for y in reversed(X[:k]) if flat(C.TITLE(y)) in [flat(C.TITLE(z)) for z in items]), None); at = next((j + 1 for j, z in enumerate(items) if flat(C.TITLE(z)) == p), 0 if k == 0 else len(items)); items.insert(at, x)
        o = {**o, "items": items} if items != I else {k: v for k, v in o.items() if k != "items"}
        if not set(o) <= {"do", "n", "c"}: out.append(o)
    return out


def right(ask, ops, L, at=0):
    """All repairs. at: the number of the selected part, -1 when all of L is selected."""
    if at <= 0 and (X := exact(ask, L)): return X
    o = keep(ask, spare(ask, room(ask, ops), L, at), L); return o if at > 0 else aim(ask, calm(ask, sure(ask, o, L), L), L)
SMALLEST = "These buttons are already small, 36 px high and only as wide as their words. Write a height, for example “make the button 32 px high”, to go lower."


# ---- the space between the items of a part
SPACE = re.compile(r"\b(?:a?spac(?:e|es|ing|eing)|gaps?|breathing room|(?:further |more )?apart|too (?:close|near|tight)|touch(?:ing|es)?|stuck together|cramped|crammed|sticking together)\b", re.I)
NOT_SPACE = re.compile(r"\b(?:letters?|lines? ?(?:height|spac\w+)|words?|padding|inside|above|below|under|around|top|bottom|left|right|margins?|header|title|icons?|photos?|pictures?|storage|free space|parking|workspace)\b|\b(?:add|insert|put|show|make|create)\s+(?:me\s+)?(?:an?|another|new)\s+(?!(?:bit|little|lot|small|big|bigger|larger|wider|smaller|\d+|gap|space|spacing)\b)\w+", re.I)
LESS = re.compile(r"\b(?:less|smaller|reduce|decrease|tighter|closer|too (?:much|big|wide|large|far)|remove|no (?:gap|space|spacing)|without)\b", re.I)
def space(ask):
    """"Leave spacing in between the containers" -> "more", "less" or a number of pixels. None: the request is about something else."""
    t = str(ask).strip()
    if len(t) > 140 or not SPACE.search(t) or NOT_SPACE.search(t) or re.search(r"[.;]\s+\S+\s+\S+|\b(?:and|then|also)\s+(?:make|change|add|remove|use|turn|set|move)\b", t): return None
    m = re.search(r"\b(\d{1,2})\s*(?:px|pixels?|points?|pt)?\b(?!\s*(?:items?|cards?|rows?|boxes|containers?|columns?|parts?))", t)
    if m: return int(m[1])
    if re.search(r"\b(?:remove|no|without|delete)\s+(?:the |any |all |this |that )*(?:extra )?(?:gaps?|spac\w+)\b", t, re.I) and not re.search(r"\bthere (?:is|are|'?s)\b|\bhas no\b", t, re.I): return 0
    if re.search(r"\b(?:there (?:is|are)|there'?s|has|have|with|got|see) (?:no|not? (?:any|enough)|too little|zero|without)\b|\b(?:isn'?t|aren'?t|not) (?:enough|any)\b|\btoo (?:close|near|tight|little)\b", t, re.I): return "more"
    return "less" if LESS.search(t) else "more"
def spaced(want, have):
    """What the gap becomes: a first gap is 12, after that a step that can be seen."""
    if isinstance(want, int): return min(want, 64)
    return min(64, max(12, have + 8)) if want == "more" else max(0, have - 8 if have > 8 else 0)
