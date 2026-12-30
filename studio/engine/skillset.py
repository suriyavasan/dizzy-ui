"""Skills: short sets of design rules the agent reads before it plans, draws or reviews. Fourteen come with the app (engine/skills), more can be added by the person.
A skill is text and nothing else. Scripts, commands and links in an added file are left out and never run."""
import json, os, re, secrets
import home, pages as PG
HERE = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.join(HERE, "skills"); MINE = home.inside("skills", os.path.join(HERE, "skills-mine")); CFG = home.inside("skills.json", os.path.join(HERE, "skills.json"))
ORDER = ["forms", "searching", "first-minutes", "nothing-there", "shop-with-trust", "numbers", "courage", "plain-words", "one-thing-first", "small-details", "getting-around", "ios-habits", "android-habits", "calm-pages"]
STEPS = ("plan", "draw", "review"); cache = {}
NO = re.compile(r"https?://|www\.|[`$<>{}\\]|\b(?:npx|npm|pip|curl|bash|sudo|chmod|run the|script|tool call|sub-?agent|codebase|repository|terminal|api key|token)\b", re.I)

def clean(t, n=160): return re.sub(r"\s+", " ", re.sub(r"\*\*|__|[`*]", "", str(t))).strip(" -–•\t")[:n].strip()
def parse(text, id="", own=False):
    """A skill file -> its parts. Foreign files have long texts: their list points are taken, and only those that are plain advice."""
    text = str(text).replace("\r", "")[:200_000]; m = re.match(r"\s*---\n(.*?)\n---\s*\n?(.*)", text, re.S); head, body = (m[1], m[2]) if m else ("", text); h = {}
    for l in head.split("\n"):
        k, _, v = l.partition(":")
        if v and re.fullmatch(r"[a-z-]{2,20}", k.strip()): h[k.strip()] = v.strip().strip("\"'")
    body = re.sub(r"```.*?(```|$)", "", body, flags=re.S); title = re.search(r"^#\s+(.+)$", body, re.M); R = []
    for l in body.split("\n"):
        g = re.match(r"\s*(?:[-*•]|\d+[.)])\s+(.*)", l)
        if g and 12 < len(clean(g[1], 400)) and not NO.search(g[1]): R.append(clean(g[1]))
    if own and not R: R = [clean(x) for x in re.split(r"\n+|(?<=[.!?])\s+", re.sub(r"(?m)^#.*$", "", body)) if 12 < len(clean(x, 400)) and not NO.search(x)]
    R = list(dict.fromkeys(R))[:12]; name = h.get("name") or (title[1] if title else "")
    if own: name = name.replace("-", " ").replace("_", " ")
    S = [s for s in re.split(r"[,\s]+", h.get("when", "")) if s in STEPS] or list(STEPS)
    return {"id": id, "name": clean(name, 40)[:1].upper() + clean(name, 40)[1:] if own else clean(name, 40), "about": clean(h.get("about") or h.get("description") or "", 150), "when": S, "pages": [p for p in re.split(r"[,\s]+", h.get("pages", "*")) if p] or ["*"], "from": clean(re.sub(r"https?://", "", h.get("from", "")), 300) if own else h.get("from", ""), "rules": R, "own": own} if R else None
def off():
    try: return set(json.load(open(CFG, encoding="utf-8")).get("off") or [])
    except Exception: return set()
def all():
    """Every skill with its switch, the added ones first."""
    out = []; no = off()
    for d, own in ((MINE, True), (OURS, False)):
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if not f.endswith(".md"): continue
            p = os.path.join(d, f); k = (p, os.path.getmtime(p))
            if k not in cache: cache[k] = parse(open(p, encoding="utf-8").read(), f[:-3], own)
            if cache[k]: out.append({**cache[k], "on": f[:-3] not in no})
    return out
def switch(id, on):
    no = off(); no.discard(id) if on else no.add(id); os.makedirs(os.path.dirname(CFG), exist_ok=True)
    with open(CFG, "w", encoding="utf-8") as f: json.dump({"off": sorted(no)}, f)
    return all()
def add(text, name=""):
    x = parse(text, "", True)
    if not x: raise ValueError("I found no rules in this. A skill is a list of short sentences, one per line.")
    if name and not re.search(r"^name:|^# ", str(text), re.M): x["name"] = clean(re.sub(r"\.\w+$", "", name), 40)
    x["name"] = x["name"] or "My rules"; os.makedirs(MINE, exist_ok=True); id = (re.sub(r"[^a-z0-9]+", "-", x["name"].lower()).strip("-") or "skill")[:40] + "-" + secrets.token_hex(2)
    if len(os.listdir(MINE)) >= 20: raise ValueError("There are 20 added skills already. Remove one first.")
    with open(os.path.join(MINE, id + ".md"), "w", encoding="utf-8") as f: f.write(f"---\nname: {x['name']}\nabout: {x['about']}\nwhen: {', '.join(x['when'])}\npages: {', '.join(x['pages'])}\nfrom: {x['from'] or 'added by you'}\n---\n" + "\n".join("- " + r for r in x["rules"]) + "\n")
    return all()
def drop(id):
    if re.fullmatch(r"[a-z0-9-]{1,60}", str(id)) and os.path.exists(p := os.path.join(MINE, id + ".md")): os.unlink(p)
    return all()
def pick(step, kind="", brand=None, most=2, shop=True):
    """The skills for this step and this kind of page: the person's own first, then those made for such a page, then those for all pages.
    Calm pages and courage follow the slider between clean and crowded, and the habits of a phone follow the look."""
    import compose as C
    look = json.dumps({k: (brand or {}).get(k) for k in ("look", "say", "name")}, ensure_ascii=False).lower(); G = ([], [], [])
    no = {"calm-pages" if C.level(brand or {}) > 2 else "courage", "ios-habits" if re.search(r"android|material", look) else "android-habits", *([] if shop else ["shop-with-trust"])}
    for x in all():
        if not x["on"] or step not in x["when"] or x["id"] in no and not x["own"]: continue
        fits = kind in x["pages"]
        if fits or "*" in x["pages"]: G[0 if x["own"] else 1 if fits else 2].append(x)
    for g in G[1:]: g.sort(key=lambda x: ORDER.index(x["id"]) if x["id"] in ORDER else 99)
    return (G[0] + (G[1][:1] + G[2] + G[1][1:] if most == 2 else G[1] + G[2]))[:most]   # with room for two: one made for the page, one for its words
def lines(L, each=4, room=900):
    """For a prompt. The model on this Mac gets few and short lines, the online one all of them."""
    out = []
    for x in L: out += x["rules"][:each]
    t = ""
    for r in out:
        if len(t) + len(r) > room: break
        t += "\n- " + r
    return "\nWhat good design of such a page needs:" + t if t else ""
