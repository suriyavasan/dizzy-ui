"""What is the same on every page of an app: its things with their prices and pictures, the person who uses it, one day, one order.
It is decided once, kept in the project (plan.world), and written into the pages by the app itself. So the shoe in the list is the shoe in the cart, and every sum is right."""
import datetime, json, re
import agents as A, compose as C

CUR = "$€£₹¥₩"; DIAL = {"₹": "+91", "£": "+44", "$": "+1", "€": "+49", "¥": "+81", "₩": "+82"}
def hour_of(t):
    """An app for the night does not play at half past ten in the morning."""
    return next((h for r, h in ((r"\b(nights?|midnight|after dark)\b", "23:40"), (r"\b(evenings?|dinner|sunset|cinema|theatre)\b", "18:45"), (r"\b(sunrise|dawn|breakfast|early morning)\b", "07:40")) if re.search(r, t, re.I)), "10:30")
WD_ = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]; MO = "January February March April May June July August September October November December".split()
S = lambda v: re.sub(r"\s+", " ", str(v if v is not None and not isinstance(v, (dict, list)) else "")).strip()
MONEY = re.compile(r"[$€£₹¥₩]\s?\d[\d.,]*|\d[\d.,]*\s?[$€£₹¥₩]")
def shop(W): return (W or {}).get("kind") == "shop"
def num(v):
    m = re.search(r"\d[\d.,]*", str(v or ""))
    if not m: return None
    t = m[0].rstrip(".,"); t = re.sub(r"[.,](?=\d{3}(\D|$))", "", t) if not re.fullmatch(r"\d+[.,]\d{1,2}", t) else t; t = re.sub(r",(?=\d\d,|\d{3})", "", t).replace(",", ".")
    try: return float(t)
    except ValueError: return None
def cash(n, W):
    """A sum the way this app writes money: ₹1,29,999, €12.50"""
    c = W.get("cur") or "$"; two = W.get("cents") and c not in "₹¥₩"; n = round(n, 2); s = f"{abs(n):,.2f}" if two else f"{round(abs(n)):,}"
    if c == "₹" and abs(n) >= 100000: a = str(round(abs(n))); s = re.sub(r"(?<=\d)(?=(\d\d)+$)", ",", a[:-3]) + "," + a[-3:]
    return ("-" if n < 0 else "") + c + s

# ---------------------------------------------------------------- made once
KINDS = {"shop": "sells things that are put into a cart", "booking": "books appointments, tables, rooms, classes or services", "money": "money, bank, budget", "health": "sport, food, sleep, habits, medicine", "media": "reading, listening, watching, learning", "other": "anything else"}
SYS = "You prepare example content for a phone app: real, specific, believable. You answer in exactly the form that is asked for and write nothing else."
def things_ask(app, about, facts, pages, word=""):
    P = "\n".join(f"- {s['name']}: " + "; ".join(map(str, s.get("shows") or s.get("points") or []))[:420] for s in pages if s.get("shows") or s.get("points"))
    return (f"App: {app}, {about}\n" + (f"Facts: {'; '.join(facts)}\n" if facts else "") + (f"What was planned for its pages:\n{P[:3800]}\n" if P else "") +
            "\nWrite the 8 main things of this app: what its lists and cards show, such as its products, dishes, places, services, classes, recipes or songs. All of one kind, all different: what people choose, buy, book, do or read, never a part of the screen such as a button, a title, a timer or a summary. Take the names and prices that stand above first, then add more of the same kind.\n"
            "Every line has exactly these 6 fields: name | detail | price | old price | rating | photo\n"
            "name: 1 to 4 words, what it is called on a sign, as in \"Morning flow\": never a day, a time, a room or who gives it. detail: 2 to 5 words about it, never a price. price: one number with the currency, or -. old price: what it cost before a discount, or -. rating: like 4.3. photo: what the picture shows, 2 to 4 words: the kind of thing and its colour, never a name or a brand.\n"
            "How a line looks, from three other apps, never to be used here:\nCopper kettle no. 2 | 1.2 litres, steel | €89 | €120 | 4.6 | copper tea kettle\nMill Bridge walk | 6 km, easy | - | - | 4.8 | river path trees\nPaneer bowl | With mint rice | ₹240 | - | 4.5 | rice bowl cheese\n\nFirst write in one line what all 8 are, as in \"Kind: shoes\". Every line must be one of that kind: when the first is a dish, all are dishes and none is an ingredient. No thing twice, not even in another colour. Then write the 8 lines, nothing else.")
PIECE = re.compile(r"(?i)\b(button|title|timer|countdown|row|tab|screen|page|summary|chart|graph|progress|icon|field|picker|text|header|menu|toggle|switch|slider|calendar|(next|daily|weekly) reminder|(start|finish|end|pause|set|open|view) (session|workout|lesson|reminder|order|list))$")   # a piece of a page is no thing of the app
P0 = lambda l: bool(MONEY.search(l))
EX = ("copper kettle no. 2", "mill bridge walk", "paneer bowl")   # the examples of the question: a small model likes to hand them back
def leads(w, W):
    """May this part of the app's own stand at the top of the home page? Not when it is about an order or a payment, and not with a price that no page knows."""
    t = " ".join([w["name"], w.get("use") or ""]); d = json.dumps(w.get("data") or {}, ensure_ascii=False); T = (W or {}).get("things") or []; ok = {x[k] for x in T for k in ("price", "was") if x.get(k)}
    if re.search(r"(?i)\b(cart|bag|basket|checkout|payment|summary|receipt|invoice|sign.?in|settings)\b", w["name"]) or (W or {}).get("kind") == "shop" and re.search(r"(?i)\b(order|total|deliver)", t): return False
    return not ok or all(num(x) in ok for x in MONEY.findall(d))
def bare(n): return re.sub(r"\W+$", "", re.sub(r"(?i)[\s,(-]*\b(?:size\s*(?:uk|eu|us)?\s*\w{1,4}|(?:uk|eu|us)\s*\d+(?:\.5)?|\d+(?:[.,]\d+)?\s?(?:g|kg|ml|l|oz|cm))\b\)?\s*$", "", n.lower())) or n.lower()   # the same shoe in another size is no other shoe
WHEN = re.compile(r"(?i)\b(?:mon|tues?|wed(?:nes)?|thu(?:rs)?|fri|sat(?:ur)?|sun)(?:day)?\b\.?,?\s+(?:\d|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|·|at\b)|\b(?:[01]?\d|2[0-3]):[0-5]\d\b|^(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day|today|tomorrow)$")
def read_things(t, app=""):
    """8 lines -> things. Prices are found wherever they stand in the line: the lower one is what it costs, a higher one is what it cost before."""
    out = []; no = lambda v: "" if re.fullmatch(r"[-–—\s]*|n/?a|none|free of charge", v, re.I) else v; sign = lambda v: [num(x) for x in MONEY.findall(re.sub(r"[^,|]*(?:%|\boff\b|\bsave)[^,|]*", "", v))]
    for l in str(t).split("\n"):
        B = [S(x) for x in re.sub(r"^\s*(?:\d+[.)]|[-*])\s+", "", l).split("|")]
        if len(B) < 4 or len(B[0]) < 2 or re.match(r"(?i)name$", B[0]): continue
        n = B[0]; n = re.sub(r"(?i)^" + re.escape(app) + r"\s+(?=\w{3})", "", n) if app else n
        if WHEN.search(n):   # a class is not called "Mon Jun 2, 08:00": what is left without the day and the time is its name, or it has none
            L = [y for y in re.split(r"\s*[·,|;–—]\s*|\s-\s", n) if y and not WHEN.search(y)]; n = L[0] if len(L) == 1 else ""
            if len(n) < 3: continue
        if any(bare(x["name"]) == bare(n) for x in out) or n.lower() in EX or PIECE.search(n) or PIECE.search(B[-1]) and not P0(l): continue
        P = [x for x in sign("|".join(B[1:])) if x]; top = max(P, default=0); P = [x for x in P if x >= top * .2]; cur = next((c for c in l if c in CUR), ""); low = min(P, default=None); tx = no(B[1])
        if MONEY.search(tx) or re.search(r"(?i)\bmrp\b|struck", tx): tx = ""
        img = no(B[-1]) if len(B) > 4 and not re.search(r"\d|[$€£₹¥₩]", B[-1]) else ""; r = next((m[0] for b in B[2:-1] or B[2:] if not MONEY.search(b) and (m := re.search(r"(?<![\d.])[1-5][.,]\d(?!\d)", b))), "")
        out.append({"name": n[:40], "text": tx[:44], "price": low, "was": top if low and top > low else None, "rating": r.replace(",", "."), "img": (img or n)[:48], "cur": cur})
    return out[:8]
BASE = ('{{"kind": one of {kinds}, "cats": ["4 groups to filter these things by, 1 word each, as a shop for shoes has Sneakers, Sandals, Boots, Kids"], "word": "what the things are called, plural, one word", "me": {{"name": "first and last name of the person who uses the app", "street": "", "city": "", "code": "postal code", "phone": "without the country code"}}, "other": {{"name": "someone who works there or helps", "job": "2 or 3 words"}}, "place": "name of the shop, studio or place"}}')
def base_ask(app, about, facts, T): return f"App: {app}, {about}\n" + (f"Facts: {'; '.join(facts)}\n" if facts else "") + f"Its things: {'; '.join(x['name'] for x in T)}\n\nThe example content that all pages share. Use the names and places of the facts where there are any, and a street and a phone number as they are written in that country.\nKinds: " + "; ".join(f"{k} = {v}" for k, v in KINDS.items()) + "\nReturn ONLY JSON: " + BASE.format(kinds=", ".join(KINDS))
def english(t): return not re.search(r"[^\x00-\u024f\u2000-\u20ff]", t) and not re.search(r"\b(und|der|die|das|für|les|des|pour|avec|que|para|los|las|con|una|gli|della|het|een|voor|och|att)\b", t.lower())
def day_of(text, today=None):
    """The day the app speaks of. One that stands in the facts counts, otherwise it lies a week ahead."""
    m = re.search(r"\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*,?\s+(?:the\s+)?(\d{1,2})(?:st|nd|rd|th)?\.?\s+(?:of\s+)?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", text, re.I) or None; today = today or datetime.date.today()
    if m:
        w = [x[:3].lower() for x in WD_].index(m[1].lower()); mo = [x[:3].lower() for x in MO].index(m[3].lower()) + 1; n = int(m[2])
        for y in range(today.year - 1, today.year + 7):
            try:
                if datetime.date(y, mo, n).weekday() == w: return datetime.date(y, mo, n).isoformat()
            except ValueError: pass
    d = today + datetime.timedelta(days=5)
    while d.weekday() not in (1, 2, 3): d += datetime.timedelta(days=1)
    return d.isoformat()
def make(llm, app, about, facts=(), pages=(), cur="", say=lambda t: None, far=None):
    """The world of an app, by the model on this Mac. far(question, good): the larger model online, which knows the things of a trade better; None when it does not answer."""
    import pages as PG
    facts = [S(f) for f in facts or () if S(f)]; have = {PG.by_name(p["name"]) for p in pages}; text = " ".join([about, *facts, *(S(x) for p in pages for x in (p.get("shows") or p.get("points") or []))]); T = []
    say("Deciding on the things, people and prices that all pages share"); q = things_ask(app, about, facts, pages) + ("" if english(about) else f"\nWrite in the language of this sentence: {about[:160]}")
    done = "Kind: "; T_text = [""]
    if far and (x := far(q, lambda t: t if len(read_things(t, app)) >= 6 else None)): T = read_things(x, app); T_text[:] = [x]
    for t in (.3, .7, .8) if not T else ():   # it likes to stop early: then it goes on from what is there
        x = llm.text(SYS, q, None, done, 60 * (8 - len(T)) + 20, t, until=lambda x: len(read_things(done + x[:x.rfind("\n") + 1], app)) >= 8); N = read_things(x, app); T_text[:] = [x]
        if len(N) >= len(T): T = N
        if len(T) >= 8: break
        if len(T) < 3: q = things_ask(app, about, facts, []); done = "Kind: "; continue   # it took the pieces of the pages: asked again without them
        L, seen = [], 0
        for l in x.split("\n")[1:]:   # what was good so far, line by line
            if (n := len(read_things("\n".join(L + [l]), app))) > seen: L.append(l); seen = n
        done = "\n".join([x.split("\n")[0], *L, ""])
    b = llm.json(SYS, base_ask(app, about, facts, T) + ("" if english(about) else f"\nWrite in the language of this sentence: {about[:160]}"), None, 420) or {}; me = b.get("me") if isinstance(b.get("me"), dict) else {}; o = b.get("other") if isinstance(b.get("other"), dict) else {}
    kind = "shop" if have & {"cart", "checkout"} else b.get("kind") if b.get("kind") in KINDS else "other"; kind = "" if kind == "other" or kind == "shop" and english(about) and not have & {"cart", "checkout", "product"} else kind
    seen = re.findall(r"[" + CUR + r"]", text) or [x["cur"] for x in T if x["cur"]]; cur = cur or (max(set(seen), key=seen.count) if seen else "₹" if re.search(r"\b(india|rupees?|upi|pincode)\b", text, re.I) else "$")
    W = {"v": 1, "kind": kind, "about": about[:300], "cur": cur, "en": english(about), "day": day_of(text), "time": (re.search(r"(?i)\b([01]?\d|2[0-3]):[0-5]\d\b(\s?[ap]m\b)?", text) or [hour_of(text)])[0], "word": S(b.get("word"))[:20] or "things", "place": S(b.get("place"))[:30],
         "cats": list(dict.fromkeys(c[:1].upper() + c[1:] for c in (S(x)[:16] for x in b.get("cats") or [] if not isinstance(x, (dict, list))) if c and not re.search(r"(?i)^all$|deliver|payment|return|\bcart|service$|price|\btime|equipment|account|order|^(?:sizes?|colou?rs?|brands?|types?|styles?|sales?|new|deals?|offers?|items?|products?|things?|categor\w*)$", c) and c.lower() != S(b.get("word")).lower()))[:5],
         "me": {"name": S(me.get("name"))[:28] or "Maya Lind", "street": S(me.get("street"))[:44], "city": S(me.get("city"))[:24], "code": S(me.get("code"))[:10], "phone": re.sub(r"^\+\d{1,3}[\s-]*", "", S(me.get("phone")))[:16]}, "other": {"name": S(o.get("name"))[:28], "job": S(o.get("job"))[:28]}}
    for x in T: x.pop("cur", None)
    W["cats"] = [c for c in W["cats"] if c.lower() not in {S(p["name"]).lower() for p in pages}]   # a page is no group
    if len(W["cats"]) < 3 and W["en"] and kind == "shop":   # the things themselves say which kinds there are
        own = [w for x in T if (w := (re.findall(r"[a-z]{4,}", x["img"].lower()) or [""])[-1])]; own = [w.capitalize() + ("" if w[-1] == "s" else "es" if w[-2:] in ("sh", "ch") or w[-1] == "x" else w[-1:] and "s") for w in dict.fromkeys(own)]
        W["cats"] = list(dict.fromkeys(W["cats"] + [c for c in own if c.lower().rstrip("s") != W["word"].lower().rstrip("s")]))[:5]
    if kind not in ("shop", "booking") and not MONEY.search(text):   # an app that sells nothing shows no prices
        for x in T: x["price"] = x["was"] = None
    W["cents"] = any(x["price"] and x["price"] % 1 for x in T)
    if kind == "shop":   # a thing without a price cannot be sold
        known = [x["price"] for x in T if x["price"]] or [24.0]
        for n, x in enumerate(T): x["price"] = x["price"] or known[n % len(known)]
    W["things"] = T; m = re.search(r"(?:delivery|shipping)\D{0,24}?" + f"[{CUR}]" + r"\s?(\d[\d.,]*)|" + f"[{CUR}]" + r"\s?(\d[\d.,]*)\s*(?:for )?(?:delivery|shipping)", text, re.I) if kind == "shop" else None
    low = re.search(r"(?:above|over|from|orders? of)\s*[" + CUR + r"]\s?(\d[\d.,]*)", text, re.I); W["fee"] = num(m[1] or m[2]) if m else 0
    W["cents"] = W["cents"] or bool(W["fee"] and W["fee"] % 1)   # 4.99 is not 5
    photos(W, (re.search(r"Kind:\s*([\w -]{3,30})", x) or ["", ""])[1] if (x := T_text[0]) else "")
    if low and W["fee"] == num(low[1]) or T and W["fee"] and W["fee"] > .3 * min(x["price"] or 1e9 for x in T): W["fee"] = 0   # "free delivery above ₹499" names a limit, not a fee
    return W
def ready(W): return isinstance(W, dict) and W.get("v") == 1 and len(W.get("things") or []) >= 2

# ---------------------------------------------------------------- as text, for the person and for the model
def lines(W): return [" | ".join([x["name"], x["text"] or "-", cash(x["price"], W) if x.get("price") else "-", cash(x["was"], W) if x.get("was") else "-", x["rating"] or "-", x["img"]]) for x in W["things"]]
def date(W): return datetime.date.fromisoformat(W["day"])
def spoken(W, short=False): d = date(W); return f"{WD_[d.weekday()][:3]}, {d.day} {MO[d.month - 1][:3]}" if short else f"{WD_[d.weekday()]}, {d.day} {MO[d.month - 1]}"
def order(W):
    """The one order: what is in it and what it costs."""
    T = W["things"][:2]; sub = sum(x["price"] or 0 for x in T); fee = W.get("fee") or 0; return T, sub, fee, sub + fee
def short(x, W):
    """RapidBox Court Classic -> Court Classic, where every thing starts with the same word"""
    f = [y["name"].split()[0] for y in W["things"]]; return x["name"].split(" ", 1)[1] if len(f) > 2 and len(set(f)) == 1 and " " in x["name"] else x["name"]
def brief(W):
    """The same in one line, for a change on a page."""
    t = f"{W['word'].capitalize()} of this app: " + "; ".join(" ".join(filter(None, [short(x, W), cash(x["price"], W) if x.get("price") else ""])) for x in W["things"])
    if shop(W): T, _, _, tot = order(W); t += f". The order: {' and '.join(short(x, W) for x in T)}, total {cash(tot, W)}"
    return t
def told(W, k=""):
    """For the writer of a page."""
    L = [f"- {short(x, W)}: " + ", ".join(filter(None, [x["text"], cash(x["price"], W) if x.get("price") else "", f"rating {x['rating']}" if x["rating"] else "", f"img \"{x['img']}\""])) for x in W["things"]]
    o = W["other"]; me = W["me"]; t = f"\nWhat all pages share. Use these names, numbers and pictures and never others.\n{W['word'].capitalize()}:\n" + "\n".join(L) + f"\nThe person who uses the app: {me['name']}" + (f", {me['city']}" if me["city"] else "") + "." + (f" {o['name']}: {o['job']}." if o["name"] else "") + (f" Place: {W['place']}." if W["place"] else "") + f" The day: {spoken(W)}, {W['time']}."
    if shop(W): T, sub, fee, tot = order(W); t += f" The order: {' and '.join(short(x, W) for x in T)}, total {cash(tot, W)}, arrives {spoken(W)}."
    return t

COLOURS = set("white black red blue green yellow brown grey gray navy tan beige olive cream silver gold pink purple orange dark light big small round tall thick metal wooden fresh hot cold creamy leather canvas new old".split())
def IMG(x):
    """The one photo of a thing, the same on every page. Without one the interface looks for it by the words."""
    return {"q": x["img"], **{k: v for k, v in x["pic"].items() if k != "near"}} if x.get("pic") else x["img"]
def photos(W, kind=""):
    """Every thing gets its own photo of the starter pack. Where none shows it, one of the same kind of thing stands in, but only when the thing cannot be seen at all otherwise."""
    import pics
    used = set(); T = W["things"]
    def give(x, asks, near=False):
        for q in asks:
            g = next((g for g in pics.local(q, 9, used) if g["id"] not in used), None) if q else None
            if g: x["pic"] = {**g, **({"near": True} if near else {})}; used.add(g["id"]); return True
    left = [x for x in T if not give(x, [x["img"], x["name"]])]
    if pics.config().get("pexels"): return W   # a real photo of it will be found
    words = lambda x: [w for w in dict.fromkeys(re.findall(r"[a-z]{3,}", x["img"].lower())[::-1] + re.findall(r"[a-z]{3,}", x["name"].lower())[::-1]) if w not in pics.WEAK and w not in COLOURS]   # the last word says what it is: a lime green shoe is a shoe
    if W["kind"] == "shop":   # in a shop one of the same kind of thing stands in: every product is seen, and none is seen as something else
        for x in left: give(x, [*words(x)[:1], kind, kind.split()[-1] if kind else "", W["word"]], True)
    else: [give(x, words(x)) for x in left]
    return W

# ---------------------------------------------------------------- written into the parts of a page
SKIP = "skip"; PRE = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))[:-1]
CLEAN = {"payment": "Payment", "checkout1": "Checkout", "sizes": "Size guide", "code": "Enter the code", "editprofile": "Edit profile"}
ASKED = [("UPI", "smartphone", r"\bupi\b", "Any UPI app"), ("Card", "card", r"\bcards?\b|visa|mastercard", "Visa ending 4821"), ("Net banking", "bank", r"net ?banking", "All large banks"), ("Cash on delivery", "banknote", r"\bcod\b|cash on delivery|pay on delivery", "Pay when it arrives"), ("Apple Pay", "apple-logo", r"apple pay", "Quick and safe"), ("Google Pay", "wallet", r"google pay|gpay", "Quick and safe"), ("PayPal", "wallet", r"paypal", "With your account"), ("Klarna", "calendar", r"klarna|pay later", "Pay in 30 days"), ("Bank transfer", "bank", r"bank transfer|sepa|ideal", "1 to 2 days")]
LABEL = {"product": "Add to cart", "cart": "Checkout", "checkout": "Continue to payment", "payment": "Pay", "checkout1": "Place order", "booking": "Book", "filters": "Show results", "login": "Log in", "signup": "Create account", "code": "Confirm", "editprofile": "Save", "addresses": "Save address", "review": "Send review", "return": "Send return", "add": "Save", "order": "Get help", "plans": "Start now", "details": "Book", "event": "Get a ticket", "send": "Send", "sizes": "Got it", "lesson": "Start lesson", "workout": "Start workout", "recipe": "Start cooking", "quiz": "Check"}
WANT = {"states": "3 states to filter by, All is on", "hero": "img, its name as title, one line of text", "photo": "img", "find": "a hint: what people look for here", "facts": "3 facts: number or name, day, place or address", "steps": "4 steps with a short text, the first ones on", "pay": "3 ways to pay with icon and a short text, one on", "address": "5 fields for a name and an address, with values", "flow": "3 steps", "sums": "2 costs and the total", "days": "5 days, one on", "me": "name and email", "cats": "4 groups to filter by, the first on", "coupon": "a hint and the button", "reach": "a hint for the postal code, and the button", "month": "month and year, the chosen day as value"}
def action(s, k):
    """The words on the main button, without the sum: that stands next to it."""
    t = S(s.get("main_action")); t = re.sub(r"\s*[-–—:(]*\s*(?:pay\s+)?(?:" + MONEY.pattern + r")\)?", "", t).strip(" -–—:,") if MONEY.search(t) else t
    t = re.sub(r"(?i)\s*[-–—:|]+\s*(pay|total|now)?\s*$", "", t)
    if k == "success" and t.lower() == "back": return "Back to home"
    if LABEL.get(k) and re.fullmatch(r"(?i)(refresh|reload|retry|try again|undo|cancel|back|close|edit|filters?|sort|search|menu|more|view|open|ok|done|next|update)", t): return LABEL[k]   # that is something small beside it, not what the page is for
    return t if 1 < len(t) <= 24 else LABEL.get(k, "")
def other(s, k, W):
    """A page about something else than the things of the app: the workshop, not the repair. The model fills it."""
    a = {x.rstrip("s") for x in re.findall(r"[a-z]{4,}", s["name"].lower())} - {"detail", "page", "view", "item", "info", "about", "product"}; b = {x.rstrip("s") for x in re.findall(r"[a-z]{4,}", (W["word"] + " " + " ".join(W["cats"])).lower())}
    return k in ("details", "event") and bool(a) and W.get("en", True) and not a & b and not any(w in x["name"].lower() for w in a for x in W["things"])
def go(name, ctx): return {"to": name} if name and name != ctx["me"] else {}
def cell(x, W, ctx, price=True):
    T = ctx["types"]; to = T.get("product") or T.get("details") or next((T[k] for k in ("recipe", "event", "workout", "lesson", "article", "booking") if k in T), "")
    d = {"img": IMG(x), "title": short(x, W)}
    if x["rating"] and x.get("price"): d["text"] = "★ " + x["rating"]
    elif x["text"]: d["text"] = x["text"]
    if price and x.get("price"): d["value"] = cash(x["price"], W)
    elif x["rating"]: d["value"] = "★ " + x["rating"]
    if x.get("was"): d["was"] = cash(x["was"], W)
    if x.get("was") and price: d["badge"] = f"-{round(100 - 100 * x['price'] / x['was'])}%"
    return {**d, **go(to, ctx)}
def bind(p, W, s, ctx, seen, llm=None):
    """One part filled from the world -> the component, or None when the model has to write it. ctx: kind, types {kind of page: its name}, me, tabs, app, nxt, top"""
    b, c, k, T = p["bind"], p["c"], ctx["kind"], ctx["types"]; en = W.get("en", True); X = W["things"]; out = lambda **d: {"c": c, **({"v": p["v"]} if p["v"] else {}), **p["fix"], **{a: v for a, v in d.items() if v not in (None, "", [])}}
    pick = lambda n: [X[(seen.get("at", 0) + i) % len(X)] for i in range(min(n, len(X)))]
    def head(n):
        """A title from the model for a part that stands among others"""
        t = llm(PRE(out()) + ',"title":"', 16) if llm else ""; t = "Popular" if en and re.search(r"(?i)\b(cart|bag|basket|checkout|orders?|total|payment)\b", t) else t   # these are things to look at, nothing one has bought
        t = t if 1 < len(t) <= 26 and t.lower() not in seen.setdefault("said", set()) else ""; seen.setdefault("said", set()).add(t.lower()); return t
    more = lambda: {"action": {"title": "See all", "to": T["listing"]}} if en and T.get("listing") and T["listing"] != ctx["me"] else {}
    if b == "nav": return nav(W, s, ctx, out)
    if b[:4] == "grid":
        n = min(int(b[4:]), len(X) - len(X) % 2); I = pick(n); t = head(n) if k not in ("listing", "saved", "search") else ""; seen["at"] = seen.get("at", 0) + n; return out(title=t, items=[cell(x, W, ctx) for x in I], **(more() if t else {}))
    if b[:4] == "rows":
        n = int(b[4:]); I = pick(n); t = head(n) if k not in ("listing", "saved") else ""; seen["at"] = seen.get("at", 0) + n; return out(title=t, items=[{a: v for a, v in cell(x, W, ctx).items() if a != "badge"} for x in I], **(more() if t else {}))
    if b == "more":
        if k in ("product", "cart"): seen["at"] = 2
        I = pick(5); t = head(5); seen["at"] = seen.get("at", 0) + 5; return out(title=t, items=[{a: v for a, v in cell(x, W, ctx).items() if a != "was"} for x in I], **more())
    if b == "cats":
        if len(W["cats"]) < 3: return None
        L = (["All"] if en else []) + W["cats"][:4]; return out(items=[{"title": x, **({"on": True} if n == 0 else {})} for n, x in enumerate(L)])
    if b == "states": return out(items=[{"title": "All", "on": True}, {"title": "On the way"}, {"title": "Delivered"}]) if en and shop(W) else None
    if b == "kinds":
        import pics
        if len(W["cats"]) < 3: return None
        L = W["cats"][:4]; I, used = [], set()
        for x in L:
            g = pics.local(x, 1, used); stem = x.lower().rstrip("s")[:6]; P_ = [y for y in X if y.get("pic") and y["pic"]["id"] not in used]
            z = None if g else next((y for y in P_ if stem in f"{y['name']} {y['text']} {y['img']}".lower()), P_[0] if P_ else None)   # nothing shows the word: the thing of that kind does, or another one
            f = x if g else None; used.add(g[0]["id"] if g else z["pic"]["id"] if z else "")
            I.append({"title": x, **({"img": f} if f else {"img": IMG(z)} if z else {"icon": x.split()[-1].lower()}), **go(T.get("listing"), ctx)})
        if not all("img" in i for i in I): I = [{a: v for a, v in i.items() if a != "img"} | {"icon": i["title"].split()[-1].lower()} for i in I]
        return out(items=I)
    Y, sub, fee, tot = order(W)
    if b == "cart": return out(items=[{"img": IMG(x), "title": short(x, W), "text": x["text"], "value": cash(x["price"] or 0, W), "qty": 1} for x in Y])
    if b == "ordered": return out(title="Your order" if en else "", items=[{"img": IMG(x), "title": short(x, W), "text": x["text"], "value": cash(x["price"] or 0, W)} for x in Y])
    if b == "sums":
        if not tot: return None
        return out(lines=[{"title": "Subtotal", "value": cash(sub, W)}, {"title": "Delivery", "value": cash(fee, W) if fee else "Free"}], value=cash(tot, W)) if en else None
    if b == "total":
        t = action(s, k); to = ctx["nxt"] or T.get({"cart": "checkout", "checkout": "payment", "payment": "success", "checkout1": "success"}.get(k, ""), "") or T.get("checkout1" if k == "cart" else "", ""); return out(title="Total" if en else "", value=cash(tot, W), button={"title": t or LABEL.get(k, "Continue"), **go(to, ctx)})
    if b == "price":
        t = action(s, k); x = X[0]; to = T.get("cart") if k == "product" and re.search(r"cart|bag|basket", t + LABEL["product"], re.I) else ctx["nxt"] or T.get("booking"); d = {"button": {"title": t or LABEL.get(k, "Continue"), **go(to, ctx)}}; return out(**d, **({"title": "Price" if en else "", "value": cash(x["price"], W)} if x.get("price") and not other(s, k, W) else {}))
    if b == "go":
        t = action(s, k)
        if not t: return SKIP
        return out(button={"title": t, **go(ctx["nxt"], ctx)})
    if b == "done":
        if re.fullmatch(r"(?i)\W*(done|ok|okay|close|finish|got it|great)\W*", s.get("main_action") or "") and T.get("home"): return out(button={"title": "Done", **go(T["home"], ctx)})
        t = action(s, k); to = T.get("track") or T.get("order") or T.get("orders"); home = T.get("home"); one = {"title": t or ("Track order" if to and shop(W) else "Done"), **go(ctx["nxt"] if ctx["nxt"] and ctx["nxt"] != home else to or home, ctx)}
        two = {"title": "Keep shopping" if shop(W) else "Back to home", **go(home, ctx)} if home and one.get("to") != home and en else None; return out(button=one, button2=two)
    if b == "find":
        t = llm(PRE(out()) + ',"hint":"', 14) if llm else ""; return out(hint=t[:34] or ("Search " + W["word"].lower() if en else ""))
    if b == "facts":
        if not en or not shop(W): return None
        n = "#" + str(48000 + int(tot * 7) % 1999); return out(items=[{"title": "Order", "value": n}, {"title": "Arrives", "value": spoken(W, True)}, {"title": "Deliver to", "value": W["me"]["street"] or W["me"]["name"]}])
    if b == "coupon": return out(hint="Promo code", button={"title": "Apply"}) if en else None
    if b == "reach": return out(hint="Enter your pincode" if W["cur"] == "₹" else "Enter your postcode", icon="map-pin", button={"title": "Check"}) if en else None
    if b == "flow": return out(title="Address" if k != "payment" else "Payment", value=2 if k == "payment" else 1, max=3, items=[{"title": t} for t in ("Address", "Payment", "Done")]) if en else None
    if b == "pay":
        if not en: return None
        t = " ".join([W["about"], *map(str, s.get("shows") or []), *ctx.get("facts", [])]); L = [x for x in ASKED if re.search(x[2], t, re.I)]
        if len(L) < 2: L = [x for x in ASKED if x[0] in (("UPI", "Card", "Cash on delivery") if W["cur"] == "₹" else ("Card", "Apple Pay", "PayPal"))]
        return out(title="Pay with", items=[{"icon": i, "title": n, **({"text": t} if c != "x" else {}), **({"on": True} if j == 0 else {})} for j, (n, i, _, t) in enumerate(L[:4])])
    me = W["me"]; me = {**me, "phone": re.sub(r"^(\d{5})(\d{5})$", r"\1 \2", me["phone"])} if W["cur"] == "₹" or not me["phone"] else {**me, "phone": re.sub(r"^\D*(\d{3})\D*(\d{3})\D*(\d{4})\D*$", r"(\1) \2-\3", me["phone"])} if W["cur"] == "$" else me; phone = f"{DIAL.get(W['cur'], '')} {me['phone'] or '98765 43210'}".strip()
    if b == "address":
        if not en: return None
        F = [("Full name", me["name"]), ("Mobile number", phone), ("Pincode", me["code"]), ("Address", me["street"]), ("City", me["city"])] if W["cur"] == "₹" else [("Full name", me["name"]), ("Phone", phone), ("Street", me["street"]), ("ZIP code" if W["cur"] == "$" else "Postcode", me["code"]), ("City", me["city"])]; return out(items=[{"title": a, "value": v} for a, v in F if v])
    if b == "deliver": return out(title="Deliver to" if en and p["v"] != "card" else "", items=[{"icon": "map-pin", "title": me["name"], "text": ", ".join(filter(None, [me["street"], me["city"]])), "value": "Change" if en else "", **go(T.get("addresses") or T.get("checkout"), ctx)}])
    if b == "one": x = X[0]; return out(items=[{"img": IMG(x), "title": short(x, W), "text": x["text"], **({"value": cash(x["price"], W)} if x.get("price") else {})}])
    if b == "thing": x = X[0]; return out(img=IMG(x), title=short(x, W), text=x["text"], value=cash(x["price"], W) if x.get("price") else "", was=cash(x["was"], W) if x.get("was") else "", badge=f"-{round(100 - 100 * x['price'] / x['was'])}%" if x.get("was") else "", rating=f"{x['rating']} (212)" if x["rating"] else "")
    if b in ("hero", "photo") and other(s, k, W): return None
    if b == "hero": x = X[0]; return out(**({"img": IMG(x)} if c != "heading" else {}), title=short(x, W), text=x["text"], **({"badge": "★ " + x["rating"]} if x["rating"] and c != "heading" else {}))
    if b == "photo": return out(img=IMG(X[0]))
    if b == "me":
        mail = re.sub(r"[^a-z.]", "", me["name"].lower().replace(" ", ".")) + "@example.com"
        if c == "form": return out(items=[{"title": "Full name", "value": me["name"]}, {"title": "Email", "value": mail}, {"title": "Phone", "value": phone}]) if en else None
        return out(title=me["name"], text=mail)
    D = date(W)
    if b == "days": a = D - datetime.timedelta(days=min(2, D.weekday())); return out(items=[{"title": WD_[d.weekday()][:3], "value": d.day, **({"on": True} if d == D else {})} for d in (a + datetime.timedelta(days=i) for i in range(6))]) if en else None
    if b == "month": return out(title=f"{MO[D.month - 1]} {D.year}", value=D.day) if en else None
    if b == "steps":
        if not en or not shop(W): return None
        now = 3 if k == "track" else 2 if k == "order" else 1; L = [("Order placed", ""), ("Packed", ""), ("On the way", ""), ("Delivered", spoken(W, True))]; return out(title="Delivery" if k != "track" else "", items=[{"title": t, **({"value": v} if v else {}), **({"on": True} if n < now else {})} for n, (t, v) in enumerate(L)])
    if b == "orders":
        if not en: return None
        L = [("On the way", 0), ("Delivered", 23), ("Delivered", 51), ("Delivered", 88)] if shop(W) else [("Coming up", 0), ("Done", 23), ("Done", 51)]; to = T.get("order") or T.get("track") or T.get("details") or T.get("product"); I = []
        for n, (st, ago) in enumerate(L):
            d = D - datetime.timedelta(days=ago); x = X[n * 2 % len(X)]; price = tot if n == 0 and shop(W) else x["price"]; I.append({"img": IMG(x), "title": short(x, W) + (" and 1 more" if n == 0 and shop(W) else ""), "text": f"{d.day} {MO[d.month - 1][:3]}", **({"value": cash(price, W)} if price else {}), "badge": st, **go(to, ctx)})
        return out(items=I)
    return None
def nav(W, s, ctx, out):
    k, T, x = ctx["kind"], ctx["types"], W["things"][0]; name = s["name"]; tabs = ctx["tabs"]; t = CLEAN.get(k) or re.sub(r"(?i)\s+(page|screen)$", "", name)
    if k == "home":
        if not shop(W) and W["kind"] != "media" and W.get("en", True) and ctx["top"]: t = "Hi, " + W["me"]["name"].split()[0]
        else: t = ctx["app"]
    elif k == "checkout": t = "Delivery address"
    elif k in ("product", "details", "recipe", "event", "workout", "lesson") and re.search(r"(?i)detail|page|view|^(product|recipe|event|workout|lesson|item)$", name): t = short(x, W)
    elif k in ("listing", "search") and re.search(r"(?i)listing|result|products?$|page|catalog", name): t = W["word"][:1].upper() + W["word"][1:] if W.get("en", True) and W["word"] not in ("", "things") else name
    elif k == "cart" and len(name) > 12: t = "Your cart"
    icon = lambda i, key: [{"icon": i, "to": T[key], **({"on": True} if i in ("bag", "bell") and k == "home" else {})}] if T.get(key) and T[key] != name and T[key] not in tabs else []
    I = {"home": icon("bell", "notifications") + icon("heart", "saved") + icon("bag", "cart") + icon("search", "search"), "listing": icon("search", "search") + icon("bag", "cart"), "search": icon("bag", "cart"), "saved": icon("bag", "cart"), "product": [{"icon": "heart"}] + (icon("bag", "cart") or [{"icon": "share"}]), "details": [{"icon": "heart"}, {"icon": "share"}], "recipe": [{"icon": "heart"}], "event": [{"icon": "share"}], "article": [{"icon": "bookmark"}], "profile": icon("settings", "settings"), "order": [{"icon": "help"}]}.get(k, [])
    return out(title=t[:28], items=I[:2])
