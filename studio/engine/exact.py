"""What needs no model, or where the model is not to be trusted with it: swapping words that are given for words that are there,
the ground of a part when a colour for it is named, and the look of an example without its content."""
import html as HT, re
import compose as C, hands as HD

LOOKS = re.compile(r"\b(bigger|larger|smaller|bolder|bold|italic|thin|light(er)?|dark(er)?|round(er|ed)?|wide(r)?|narrow(er)?|tall(er)?|short(er)?|longer|calmer|colou?rs?|size|style|font|px|pt|left|right|top|bottom|cent(er|re)|like|same|red|orange|yellow|gold|green|teal|blue|navy|purple|violet|pink|brown|black|white|gr[ae]y|list|grid|card|chart|icon|photo|picture|button|row|column|tabs?|something|another|other|mode)\b", re.I)
VERB = r"^\s*(?:please\s+|now\s+)?(?:change|rename|replace|swap|turn|set|update|make)\s+(?:the\s+)?"
Q = "\"'“”‘’«»"
SAYS = ("title", "text", "value", "badge", "label", "hint", "user", "name", "note", "price", "time", "from", "action", "button", "button2", "items", "old", "unit")
AND = re.compile(r"(?:,|\b(?:and|but|then))\s+(?:also\s+|then\s+)?(?:say|make|add|put|move|remove|take|show|use|give|set|turn|write|mark|let|keep|delete|tell|explain)\s")
flat = lambda t: re.sub(r"\s+", " ", HT.unescape(str(t))).strip()


def pairs(ask, words):
    """"Change Pizza dinner to Sushi night" -> [("Pizza dinner", "Sushi night")] when the first really stands there and the second is words, not a wish. Else None."""
    W = sorted({flat(w) for w in words if flat(w)}, key=len, reverse=True); out = []
    for one in re.split(r"(?<=[\w”\"'’])[.;]\s+(?=[A-Z])|\n+|,?\s+and\s+(?=(?:change|rename|replace|swap)\s)", ask.strip().rstrip(".")):
        m = re.match(VERB, one, re.I)
        if not m: return None
        hit = None
        for k in re.finditer(r"\s+(?:to|with|into|by)\s+", one):
            a = one[m.end():k.start()].strip(); b = one[k.end():].strip(); quoted = len(b) > 2 and b[0] in Q and b[-1] in Q; b = b.strip(Q).strip(); a1 = a.strip(Q).strip()
            if not b or len(b) > 90 or not quoted and (LOOKS.search(b) or not re.match(r"[A-Z0-9$€£₹¥+\-]", b)): continue
            if not quoted and AND.search(b): return None   # "to 138 and say it is a calm day" asks for more than a swap
            # the old words: all of what was said, or its end ("the title Pizza dinner")
            w = next((w for w in W if w.lower() == a1.lower()), None) or next((w for w in W if len(w) > 2 and re.search(rf"(?:^|[\s{Q}]){re.escape(w)}$", a1, re.I) and re.fullmatch(rf"(?:[a-z]+\s+){{0,4}}[{Q}]?", a1[:len(a1) - len(w)])), None) \
                or next((a1 for w in W if len(a1) > 2 and re.search(rf"(?<!\w){re.escape(a1)}(?!\w)", w)), None)
            if w and w != b: hit = (w, b); break
        if not hit: return None
        out.append(hit)
    return out or None


def swap(t, P):
    for a, b in P: t = re.sub(rf"(?<!\w){re.escape(a)}(?!\w)", lambda m: b, t) if re.search(rf"(?<!\w){re.escape(a)}(?!\w)", t) else t
    return t


BIT = re.compile(r"(<style\b.*?</style>|<script\b.*?</script>|<svg\b.*?</svg>|<[^>]+>)", re.S | re.I)
def texts(h): return [flat(x) for x in BIT.split(h) if x and x[0] != "<" and x.strip()]
def in_html(h, P):
    """Only the words change. Every tag stays as it is."""
    return "".join(x if not x or x[0] == "<" or not x.strip() else (lambda o: x if swap(o, P) == o else x[:len(x) - len(x.lstrip())] + HT.escape(swap(o, P), quote=False) + x[len(x.rstrip()):])(flat(x)) for x in BIT.split(h))


def words(node, top=True):
    """Everything a component says."""
    if isinstance(node, str): return [node]
    if isinstance(node, list): return [w for x in node for w in words(x)]
    return [w for k, v in node.items() if k in SAYS for w in words(v)] if isinstance(node, dict) else []
def in_node(node, P):
    if isinstance(node, str): return swap(node, P)
    if isinstance(node, list): return [in_node(x, P) for x in node]
    return {k: in_node(v, P) if k in SAYS else v for k, v in node.items()} if isinstance(node, dict) else node


# ---- the ground of a part
GROUND = {**HD.NICE, "dark": "#17181c", "black": "#0b0b0d", "white": "#ffffff", "navy": "#14213d"}
COL = "|".join(GROUND); ITEM = r"card|block|box|background|section|panel|tile|row|area|banner|header|part|this|it|them"; THING = r"text|words?|letters?|titles?|headings?|labels?|prices?|borders?|lines?|icons?|buttons?|numbers?|amounts?|names?|links?|photos?|pictures?|shadows?"
def ground(ask):
    """The colour a request names for the part itself, not for the words, lines or icons in it."""
    m = re.search(rf"\b(?:{ITEM})\b(?:(?!\b(?:{THING})\b)[^.,]){{0,16}}?\b({COL})\b(?!\s+(?:{THING}|and\b.*\btext))", ask, re.I) or re.search(rf"\b({COL})\s+(?:{ITEM})\b", ask, re.I)
    return GROUND[m.group(1).lower()] if m and not re.search(r"\b(less|not|no|than|instead of)\b", ask[:m.end()], re.I) else None
def on_ground(new, old, ask):
    """A part that was asked for in a colour gets it, also when the model only changed the words on it."""
    g = ground(ask); m = re.match(r"\s*<[\w-]+[^>]*>", new)
    if not g or not m: return new
    tag = m.group(0); had = re.search(r'class="([^"]*)"', re.match(r"\s*<[^>]*>", old).group(0)); cls = re.search(r'class="([^"]*)"', tag); now = cls.group(1).split() if cls else []
    bg = [c for c in now if c.startswith("bg-")]
    if bg and set(bg) != {c for c in (had.group(1).split() if had else []) if c.startswith("bg-")}: return new   # the model did it
    now = [c for c in now if not c.startswith("bg-")] + [f"bg-[{g}]"]
    if not any(re.match(r"p[xy]?-", c) for c in now): now += ["p-3"]
    if not any(c.startswith("rounded") for c in now): now += ["rounded-2xl"]
    if C.lum(g) < .3 and not any(c.startswith("text-white") for c in now): now += ["text-white"]
    c = 'class="' + " ".join(now) + '"'; return new[:m.start()] + (tag.replace(cls.group(0), c) if cls else re.sub(r"<([\w-]+)", rf"<\1 {c}", tag, count=1)) + new[m.end():]


# ---- an example
def look(h, n=8):
    """How the words of a part look, line by line: sizes and colours to take over, without anything that could be copied by mistake."""
    out = []
    for m in re.finditer(r'<[\w-]+[^>]*class="([^"]*)"[^>]*>([^<]{1,60})<', h):
        c = " ".join(x for x in m.group(1).split() if re.match(r"(text|font|tracking|leading|uppercase|italic|bg|rounded|border|shadow)", x))
        if c and flat(m.group(2)): out.append(("an amount" if re.search(r"[$€£₹¥]\s?\d|\d[.,]\d\d\b", m.group(2)) else "a line of text") + f": {c}")
    r = re.match(r'\s*<[\w-]+[^>]*class="([^"]*)"', h); return "\n".join(([f"the block itself: {r.group(1)[:140]}"] if r else []) + out[:n])
WORDY = re.compile(r"[\"“”]|\b(say|says|write|wording|words?|copy|text to|rename|replace|translate|short(er|en)?|longer|rewrite|add|remove|delete|drop|swap|name|content|data|new|another|different|real|numbers?|dates?|times?|currency)\b", re.I)
def keep_words(new, old, ask):
    """A request about looks only: the words are the ones that were there."""
    if WORDY.search(ask) or not LOOKS.search(ask): return new
    a = [x for x in BIT.split(old) if x and x[0] != "<" and x.strip()]; b = [x for x in BIT.split(new) if x and x[0] != "<" and x.strip()]
    if len(a) != len(b) or [flat(x) for x in a] == [flat(x) for x in b]: return new
    if sorted(map(flat, a)) == sorted(map(flat, b)): return new   # only another order
    it = iter(a); return "".join(next(it) if x and x[0] != "<" and x.strip() else x for x in BIT.split(new))
MORE = re.compile(r"\b(add|insert|include|append|another|new|icon|badge|below|underneath|next to|beside)\b", re.I)   # wishes that need more than the line itself
line = lambda h: not re.search(r"<\w", re.sub(r"^\s*<[^>]*>", "", h))   # one piece of text, nothing inside
