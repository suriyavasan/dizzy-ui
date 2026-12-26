"""The interaction agent: gives every tappable thing a job. Rules first; the model only picks from existing screens."""
import json, re
SYN = [{"home", "today", "feed", "dashboard", "overview", "main"}, {"search", "explore", "discover", "browse", "find"}, {"profile", "account", "me", "you", "avatar"}, {"cart", "bag", "basket"}, {"checkout", "payment", "pay"}, {"settings", "preferences"},
       {"saved", "favourites", "favorites", "wishlist", "likes"}, {"notifications", "alerts", "inbox"}, {"messages", "chat", "chats"}, {"trips", "bookings", "orders", "history", "activity", "transactions"}, {"login", "signin", "sign", "log"}, {"signup", "register", "create", "join"}, {"send", "transfer"}, {"stats", "insights", "progress", "analytics"}, {"done", "success", "confirmed", "confirmation", "complete", "booked", "receipt"}, {"details", "detail"}]
STOP = {"the", "a", "an", "to", "of", "and", "for", "your", "my", "screen", "page", "in", "on", "with", "all", "see", "view", "go", "open", "new"}
def words(s): return {re.sub(r"s$", "", w) if len(w) > 4 else w for w in re.findall(r"[a-z]{2,}", str(s).lower()) if w not in STOP}
def sim(a, b):
    A, B = words(a), words(b)
    if not A or not B: return 0
    if A & B: return len(A & B) / min(len(A), len(B)) * (.7 + .3 * len(A & B) / max(len(A), len(B)))
    x = lambda W: {i for i, g in enumerate(SYN) for w in W if w in g or w + "s" in g}
    return .6 if x(A) & x(B) else 0
BACK = re.compile(r"^(back|close|cancel|‹|<|←|×|✕|✖|x)$", re.I); FWD = re.compile(r"^(continue|next|get started|start|confirm|place order|pay|book|checkout|check out|add to|save|done|sign in|log in|create|submit|send|choose|select|finish|proceed|review|let.s go|buy|order|request)", re.I)

LIKE = re.compile(r"^(♡|♥|❤️?|🤍|☆|★|🔖|like|save|saved|favou?rite|bookmark|follow)$", re.I); OUT = re.compile(r"\b(log|sign) ?out\b", re.I); SLOT = re.compile(r"^\s*\d{1,2}([:.]\d{2})?\s*(am|pm)?\s*(–|-|to)\s*\d{1,2}([:.]\d{2})?\s*(am|pm)?\s*$|^\s*\d{1,2}[:.]\d{2}\s*(am|pm)?\s*$", re.I)
def rules(taps, screens, cur, nxt, first=False):
    """-> {i: {"do": go|toggle|pick|back|none, "to": id, "by": rule}}, and what is left for the model."""
    others = [s for s in screens if s["id"] != cur]; me = next(s for s in screens if s["id"] == cur); out, left = {}, []
    names = lambda t: sorted(((sim(t, s["name"]), s["id"]) for s in others), reverse=True)
    filled = [t for t in taps if t["kind"] == "button" and t["w"] >= 140 and t.get("fill")]; primary = max(filled, key=lambda t: (t["bar"], t["w"] * t["h"], t["y"]), default=None)
    for t in taps:
        k, x = t["kind"], t["text"]
        if k in ("switch",): out[t["i"]] = {"do": "toggle", "by": "switch"}
        elif k == "choice": out[t["i"]] = {"do": "pick", "by": "one of a group", "on": t.get("on", False)}
        elif k == "field": out[t["i"]] = {"do": "field", "by": "text field"}
        elif k == "tab":
            n = [z for z in names(x) if not re.search(r"detail", next(s["name"] for s in others if s["id"] == z[1]), re.I)]
            if not x: left.append(t); continue
            if sim(x, me["name"]) >= .5 and sim(x, me["name"]) >= (n[0][0] if n else 0): out[t["i"]] = {"do": "here", "by": "current tab"}
            elif n and n[0][0] >= .5: out[t["i"]] = {"do": "go", "to": n[0][1], "tr": "none", "by": "tab name"}
            else: out[t["i"]] = {"do": "missing", "by": "no screen for this tab"}
        elif BACK.match(x) or (k == "icon" and t["y"] < 120 and t["x"] < 60 and not first): out[t["i"]] = {"do": "back", "by": "back"} if not first else {"do": "missing", "by": "first screen"}
        elif LIKE.search(x) and (k in ("icon", "button", "chip", "action") and len(x) < 12): out[t["i"]] = {"do": "toggle", "by": "like or save"}
        elif OUT.search(x):
            n = [s["id"] for s in others if re.search(r"log ?in|sign ?in|welcome|onboard", s["name"], re.I)]; out[t["i"]] = {"do": "go", "to": n[0], "tr": "fade", "by": "log out"} if n else {"do": "missing", "name": "Log in", "by": "log out"}
        elif not words(x) and not re.search(r"\d", x): out[t["i"]] = {"do": "missing", "by": "no label"}
        elif sum(bool(SLOT.match(u["text"])) for u in taps) >= 2 and SLOT.match(x): out[t["i"]] = {"do": "pick", "by": "times", "on": bool(t.get("fill")) and t["fill"].lower() not in ("#ffffff", "#fff")}
        elif primary is t and nxt:
            n = names(x); out[t["i"]] = {"do": "go", "to": n[0][1] if n and n[0][0] >= .85 else nxt, "by": "main button"}
        else:
            n = names(x)
            if n and n[0][0] >= .85 and k != "row": out[t["i"]] = {"do": "go", "to": n[0][1], "by": "same name"}
            elif n and n[0][0] >= .85 and (len(n) < 2 or n[1][0] < .5) and len(words(x)) <= 6: out[t["i"]] = {"do": "go", "to": n[0][1], "by": "same name"}
            else: left.append(t)
    return out, left

LINK_SYS = "You are Dizzy, an interaction designer. You decide what happens when something is tapped in a phone app prototype. You answer in JSON only."
def ask_model(llm, app, taps, screens, cur, nxt):
    """One call per screen. The model sees numbered choices and can only return one of them or 0."""
    if not taps: return {}
    others = [s for s in screens if s["id"] != cur]; me = next(s for s in screens if s["id"] == cur)
    q = (f"App: {app}\nCurrent screen: {me['name']}" + (f" ({me['about']})" if me.get("about") else "") + "\n\nScreens that exist:\n" + "\n".join(f"{n+1}. {s['name']}" + (f": {s['about']}" if s.get("about") else "") for n, s in enumerate(others)) +
         "\n\nThings the user can tap on this screen:\n" + "\n".join(f"{chr(65+n) if n < 26 else 'A'+chr(65+n-26)}. [{t['kind']}] \"{t['text'] or 'no label'}\" at {'the top' if t['y'] < 130 else 'the bottom' if t['y'] > 700 else 'the middle'}" + (", right side" if t["x"] > 270 else "") for n, t in enumerate(taps)) +
         "\n\nFor each letter choose the number of the screen that should open, but only when that screen is clearly what the tap is about. Items in the same list open the same screen, usually a details screen. A wrong screen is worse than no screen: when no existing screen really fits, use 0 and give a short name for the screen that is missing. If the tap would act on the spot (add one more, copy, call, attach a photo, change an address in place), use -1. "
         'Return ONLY JSON: {"A": 2, "B": 0, "missing": {"B": "Refund status"}}')
    d = llm.json(LINK_SYS, q, None, 60 + 22 * len(taps)) or {}; miss = d.get("missing") if isinstance(d.get("missing"), dict) else {}; out = {}
    for n, t in enumerate(taps):
        L = chr(65 + n) if n < 26 else "A" + chr(65 + n - 26); v = d.get(L)
        try: v = int(v)
        except Exception: v = 0
        if 1 <= v <= len(others): out[t["i"]] = {"do": "go", "to": others[v - 1]["id"], "by": "model"}
        elif v == -1: out[t["i"]] = {"do": "toggle" if t["kind"] == "icon" else "none", "by": "model"}
        else: out[t["i"]] = {"do": "missing", "name": str(miss.get(L, ""))[:40], "by": "model"}
    return out

def apply(html, links):
    """Write the result into the screen as the same attributes the manual panel uses."""
    for i, l in links.items():
        a = {"go": f' data-go="{l.get("to")}"' + (f' data-tr="{l["tr"]}"' if l.get("tr") else ""), "back": ' data-go="back"', "toggle": " data-toggle", "pick": " data-pick" + (' data-on="1"' if l.get("on") else ""), "none": ' data-ok="1"', "here": ' data-ok="1"', "field": ' data-ok="1"', "missing": f' data-miss="{re.sub(chr(34)+"|[<>&]", "", l.get("name") or "")}"'}[l["do"]]
        m = re.search(r'<([a-zA-Z][\w-]*) data-i="%d"' % int(i), html) or re.search(r'<([a-zA-Z][\w-]*)[^>]*\bdata-i="%d"' % int(i), html)
        if not m: continue
        e = html.index(">", m.end()); head = re.sub(r'\s(data-go|data-tr|data-toggle|data-pick|data-on|data-ok|data-miss|role|tabindex)(="[^"]*")?(?=[\s>/])', "", html[m.start():e] + ">")[:-1]
        role = "" if m.group(1).lower() in ("button", "a", "input") or l["do"] in ("here", "field", "none") else ' role="button" tabindex="0"'
        html = html[:m.start()] + head + a + role + html[e:]
    return html

def entry(llm, body, flow, ask):
    """Which thing on the start screen opens a new subflow? Returns its data-i, or None when nothing fits."""
    c = []
    for m in re.finditer(r'<[a-zA-Z][\w-]*[^>]*\bdata-k="[^"]*"[^>]*>', body):
        i = re.search(r'data-i="(\d+)"', m.group(0))
        if not i or re.search(r"\bdata-(go|toggle|pick)\b", m.group(0)): continue
        import dz_html as H
        s, e = H.element_at(body, m.start()); t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body[s:e])).strip()[:70]
        if t: c.append((int(i.group(1)), t))
    if not c: return None
    d = llm.json(LINK_SYS, f"A new flow \"{flow['name']}\" was added ({ask}). Its first screen is \"{flow['screens'][0]['name']}\".\nThings on the current screen that do nothing yet:\n" + "\n".join(f"{n+1}. \"{t}\"" for n, (_, t) in enumerate(c[:30])) + '\n\nWhich one should open the new flow? Return ONLY JSON: {"tap": number}, or {"tap": 0} if none fits.', None, 20) or {}
    try: n = int(d.get("tap", 0))
    except Exception: return None
    return c[n - 1][0] if 1 <= n <= len(c[:30]) else None
