"""Real apps of the same kind, looked at before a page is drawn.
Two or three plain words ("shoe shop"), never the name or the idea of the project, go to the open App Store search of Apple. The pictures of up to three well rated
apps are looked at: online by a free model with eyes, or, when none answers, by the model on this Mac. What stays is how their pages are arranged (names of our own
components, top to bottom) and one thought per page. The pictures themselves are never kept, shown or copied, and neither are words, brands or colours of these apps."""
import base64, concurrent.futures as cf, hashlib, io, json, math, os, re, tempfile, time
import httpx
import agents as A, compose as C, pages as PG, thinker as TH, world as WD

STORE = "https://itunes.apple.com/search"; UA = {"User-Agent": "design-tool/1.0"}; HOST = re.compile(r"^https://[a-z0-9.-]+\.mzstatic\.com/")
KINDS = ["home", "listing", "product", "cart", "checkout", "orders", "search", "profile", "details", "booking", "progress", "timer", "player", "map", "feed", "recipe", "workout", "lesson", "event", "other"]
FREE = {"home", "listing", "product", "search", "profile", "details", "progress", "feed", "recipe", "workout", "lesson", "event", "timer", "player", "saved", "map"}   # cart, checkout, sign-in and forms stay as everybody knows them
SAY = {"choice-list": "what one can choose for this thing, 3 choices, title, one on", "review": "2 people with stars and one sentence", "accordion": "3 questions people ask about this, short", "comments": "2 people and what they say", "rating-summary": "the stars and how many voted", "card": "the one thing that matters most now: title, a short text, a button", "banner": "what is new or worth it today, in few words, a button", "hero": "what this app is best at, or the thing to begin with: img, title, one line, a button", "list": "4 entries of what this app keeps: icon or img, name, detail", "stat-card": "the number that matters most now", "donut": "what it is made up of, 4 parts, the total as value", "split-bar": "what it is made up of", "bar-chart": "the 7 days of this week", "line-chart": "how it changed over 6 weeks", "tabs": "3 ways to look at this, one word each", "checklist": "3 things for today, one on", "details": "4 facts as name and value", "flash-sale": "an offer that ends today: title, time left", "coupon": "one offer with its code", "stories": "5 people or topics with short names", "streak": "how many days in a row, with 7 weekdays", "rings": "3 goals of today, done / goal", "leaderboard": "5 people with their points", "timeline": "4 things that happened, newest first", "achievements": "4 badges earned, one word each", "mood-picker": "how one feels", "week-grid": "the 7 days of this week and what is done", "weather": "the weather that matters for this", "mini-player": "what plays now", "feature-list": "3 good reasons, short", "gallery": "4 imgs of what this is about", "continue-row": "what to go on with", "gauge": "one number between low and high", "heatmap": "when it is busy", "level": "the level reached and what is missing", "quote": "one sentence of a happy person", "habit-grid": "3 habits and their days", "stat-card": "the number that matters most now", "people-row": "5 people", "suggest": "3 things one could look for", "donut": "what it is made up of, 4 parts", "timer": "what runs and the time left", "video": "img, title, length"}
BIND = {"search-bar": "@find", "grid": "@grid4", "carousel": "@more", "category-grid": "@kinds", "chips": "@cats", "list": "@rows4"}; TWICE = {"grid", "carousel", "list", "banner"}
SYS = "You look at pictures of phone apps and say exactly what stands on them. You answer with one JSON object."

def on():
    try: c = json.load(open(TH.CFG))
    except Exception: c = {}
    return TH.config()["on"] and c.get("look", True) is not False
def words_ask(app, about): return f"App: {app}, {str(about)[:500]}\n\nSomeone looks for apps of the same kind in an app store. Which two searches would find them? Each 2 or 3 plain English words for the kind of app, as in \"shoe shop\" or \"recipe planner\". Never the name \"{app}\". Where another app is named as a model, one search is the name of that app.\nReturn ONLY JSON: {{\"searches\": [\"\", \"\"]}}"
def clean(L, app, about=""):
    """Searches that give nothing away: short, plain, without the name of the project, without numbers or addresses."""
    out = []; no = set(re.findall(r"[a-z]{3,}", str(app).lower())) - {"shop", "store", "food", "fit", "book", "music", "bank", "bike", "home", "health"}
    for x in L or []:
        w = [t for t in re.findall(r"[a-z][a-z'&-]*", str(x).lower()) if t not in no and t not in ("app", "apps", "mobile", "ios", "simple", "very")][:3]
        if w and " ".join(w) not in out: out.append(" ".join(w))
    return out[:2]
def find(terms, n=3, stop=None):
    """The best apps for these words: near the top of the search, with many ratings."""
    got = {}
    for t in terms:
        try: R = httpx.get(STORE, params={"term": t, "entity": "software", "country": "us", "limit": 12}, headers=UA, timeout=12).json().get("results") or []
        except Exception as e: print("  examples:", t, str(e)[:120], flush=True); continue
        for i, x in enumerate(R):
            U = [u for u in x.get("screenshotUrls") or [] if HOST.match(u)]; c = x.get("userRatingCount") or 0
            if len(U) < 3 or c < 300 or x.get("primaryGenreName") == "Games" or x["trackId"] in got: continue
            got[x["trackId"]] = (math.log10(c) - i * .3, {"name": re.split(r"\s*[:–—|]\s|\s-\s", str(x["trackName"]))[0][:40], "url": str(x.get("trackViewUrl", "")).split("?")[0] if str(x.get("trackViewUrl", "")).startswith("https://apps.apple.com/") else "", "by": str(x.get("sellerName", ""))[:60], "shots": U[:6]})
        if stop is not None and stop.is_set(): return []
    return [x for _, x in sorted(got.values(), key=lambda v: -v[0])][:n]
def sheet(x):
    """Its pictures side by side as one small picture, only in memory. The first is often only advertising, so it goes last."""
    from PIL import Image
    I = []; U = x["shots"][1:5] + x["shots"][:1]
    for u in U:
        try: r = httpx.get(re.sub(r"/\d+x\d+bb\.\w+$", "/460x996bb.jpg", u), headers=UA, timeout=12); r.raise_for_status(); i = Image.open(io.BytesIO(r.content[:6_000_000])).convert("RGB"); i.thumbnail((400, 860))
        except Exception: continue
        if i.height > i.width: I.append(i)
    if len(I) < 2: return None
    S = Image.new("RGB", (sum(i.width + 12 for i in I), max(i.height for i in I)), "#888888"); a = 0
    for i in I: S.paste(i, (a, 0)); a += i.width + 12
    b = io.BytesIO(); S.save(b, "JPEG", quality=80); return b.getvalue()
def look_ask():
    names = sorted((set(PG.known()) - PG.BODY_NO - {"code", "document", "sketch-pad", "frame", "draw"}) | {"heading", "text"})
    return ("App Store pictures of one phone app, side by side. Most show a page of the app inside a phone, with an advertising line around it. Leave out the advertising, the phone, the status bar and the tab bar.\n"
            "For every picture that shows a real page say which kind of page it is and what stands on it from top to bottom. Use only these names for the parts: " + ", ".join(names) + ".\n"
            'Return ONLY JSON: {"pages": [{"kind": "' + "|".join(KINDS) + '", "parts": ["3 to 7 names from the list, top to bottom"], "idea": "what is clever about how this page is arranged, under 18 words, without names, brands and prices"}]}')
BRAND = re.compile(r"[$€£₹¥]\s?\d|\d\s?[$€£₹¥]|(?<![.!?] )(?<!^)\b(?!(?:Buy|Now|Bid|Add|To|Order|Cart|Bag|App|Store|AI|QR|Pay|Sign|Log|In|Up|Start|Book|See|All|Shop|Search|View|New|Today|Checkout|Continue|Home|Play|Save|Follow|Get|Create|Confirm|Next|Done|A|I)\b)[A-Z]\w*")   # what a shop sells stands in pictures too: a thought with a name or a price in it is left out
def read(t, app=""):
    """The answer -> pages with a known kind, known parts and one harmless sentence."""
    d = A.mend(t) if not isinstance(t, dict) else t; out = []; ok = set(PG.known()) - PG.BODY_NO
    for p in (d or {}).get("pages") or []:
        if not isinstance(p, dict): continue
        k = str(p.get("kind", "")).lower().strip(); P = []
        for w in p.get("parts") or []:
            w = re.sub(r"[^a-z-]", "", str(w).lower().replace(" ", "-")); w = C.NAMES.get(w, w)
            if w in ok and (not P or P[-1] != w): P.append(w)
        i = A.ONE(p.get("idea"), 150); i = re.sub(r"\s*(?:https?://\S+|\S+@\S+)", "", i); i = re.sub(r"(?i)\b" + re.escape(app) + r"(?:'s)?\b\s*", "", i).strip() if app else i
        if P and P[-1] == "tabs": P.pop()   # that was the bar at the bottom
        if set(P) <= {"banner", "image", "hero", "text", "feature-list", "legal", "heading", "article"} and k not in KINDS[:-1]: continue   # advertising, not a page
        if BRAND.search(i): i = ""
        if P: out.append({"kind": k if k in KINDS else "other", "parts": P[:7], "idea": i if len(i) > 12 else ""})
    return out[:6]
EYES = ("nvidia/nemotron-3.5-super-vl:free", "particle-ai/particle-1:free")
def online(jpeg, app, stop=None, limit=25):
    """A free model with eyes. None when nobody answers in time: the services change from day to day."""
    for m in EYES:
        if time.time() < TH.rest.get("eyes " + m, 0) or stop is not None and stop.is_set(): continue
        try:
            r = httpx.post(TH.KILO, json={"model": m, "max_tokens": 3500, "reasoning": {"max_tokens": 900}, "messages": [{"role": "system", "content": SYS}, {"role": "user", "content": [{"type": "text", "text": look_ask()}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + base64.b64encode(jpeg).decode()}}]}]}, headers=UA, timeout=limit)
            P = read(r.json()["choices"][0]["message"]["content"], app) if r.status_code == 200 else None
            if P: return P
            why = r.status_code
        except Exception as e: why = type(e).__name__
        print("  examples:", m, why, flush=True); TH.rest["eyes " + m] = time.time() + 600
def gather(llm, app, about, say, terms=None, n=3, most=2):
    """-> [{name, url, by, pages: [{kind, parts, idea}], eyes}]. `most`: how many apps the model on this Mac looks at when nobody online does (25 seconds each)."""
    stop = llm.stop; T = clean(terms or (llm.json("You name kinds of apps in plain words. You answer with one JSON object.", words_ask(app, about), None, 60) or {}).get("searches"), "" if terms else app, about)
    if not T or stop.is_set(): return []
    say(f"Looking for similar apps: {', '.join(T)}"); L = find(T, n, stop)
    if not L or stop.is_set(): return []
    with cf.ThreadPoolExecutor(3) as p: S = list(p.map(sheet, L)); L = [(x, s) for x, s in zip(L, S) if s]; one = online(L[0][1], L[0][0]["name"], stop) if L else None; seen = [one, *(p.map(lambda v: online(v[1], v[0]["name"], stop), L[1:]) if one else [None] * (len(L) - 1))]; out = []   # one is asked first: on a day when nobody answers, only one wait is lost
    for (x, s), P in zip(L, seen):
        if stop.is_set(): break
        eyes = "online"
        if not P and sum(o["eyes"] == "mac" for o in out) < most + (not any(p["kind"] == "home" and len(p["parts"]) > 2 for o in out for p in o["pages"])):   # a third one only when no home page was seen yet
            say(f"Looking at how {x['name']} arranges its pages"); eyes = "mac"
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as f: f.write(s)
            try: P = read(llm.look(SYS, look_ask(), [f.name], max_tokens=700), x["name"])
            except Exception as e:
                if type(e).__name__ == "Stopped": raise
                print("  examples:", str(e)[:160], flush=True)
            finally: os.unlink(f.name)
        if P: out.append({"name": x["name"], "url": x["url"], "by": x["by"], "eyes": eyes, "pages": P})
    return out

# ---- what a page takes from them
def of(E, k): return [(e, p) for e in E or [] for p in e.get("pages") or [] if p["kind"] == k]
def line(c, n, W, lead=False):
    """One part that was seen, as a line of a layout: what the app knows is filled in by the app."""
    b = BIND.get(c); said = SAY.get(c) or PG.SAYS.get(c) or ""
    if b and not (WD.ready(W) and (c not in ("chips", "category-grid") or len(W.get("cats") or []) > 2)): b = None
    if not b and not said: return None
    return PG.part(f"{c}{'!' if lead else ''} | {b or said} | {max(1, min(5, n))}")
FIRST = ("chips", "category-grid", "quick-actions", "stats")
TOP = ("search-bar", "chips", "tabs", "stories")
LEAD = {"hero", "banner", "card", "stat-card", "balance", "progress-ring", "rings", "streak", "video", "flash-sale", "image", "weather", "level", "donut", "bar-chart", "line-chart", "map"}
def layout(E, k, app, W, P, seed=0):
    """P, the fixed parts of this kind of page, arranged as a real app does it. The home page takes the whole arrangement, other pages one or two parts more. -> (parts, name of the app) or (P, "")"""
    L = of(E, k) or (of(E, "feed") + of(E, "listing") + of(E, "other") + of(E, "profile") if k == "home" else [])   # many stores show everything but the first page: another main page does as well
    if k not in FREE or not L: return P, ""
    n = int(hashlib.sha1(app.encode()).hexdigest(), 16) + seed; have = {p["c"] for p in P}
    if k == "home":
        G = []
        for e, p in L:
            out, used = [], {}; lead = False
            for c in p["parts"]:
                if used.get(c, 0) >= (2 if c in TWICE else 1): continue
                x = line(c, max(1, len(out) - 1), W, c in LEAD and not lead)
                if x: out.append(x); used[c] = used.get(c, 0) + 1; lead = lead or x["lead"]
            if len(out) >= 2 and lead and (not WD.shop(W) or set(used) & {"grid", "carousel", "list"}): G.append((out, e["name"]))
        if not G: return P, ""
        out, who = G[n % len(G)]; big = next(x for x in out if x["lead"]); up = [x for x in out if x["c"] in ("search-bar", "stories")]; out = up + [big] + [x for x in out if x is not big and x not in up]   # what matters most stands first, also where a picture showed only the lower half of a page
        body = [p for p in P if p["bind"] != "nav" and p["c"] != "button-bar"]; add = [p for p in body if p["c"] not in {x["c"] for x in out} and not p["lead"] and p["c"] not in LEAD | {"search-bar"}][:max(0, min(5, len(body)) - len(out))]   # a short page is filled up with what such pages usually have
        at = out.index(big) + 1; out = out[:at] + [p for p in add if p["c"] in FIRST] + out[at:] + [p for p in add if p["c"] not in FIRST]
        return [p for p in P if p["bind"] == "nav"] + out + [p for p in P if p["c"] == "button-bar"], who
    e, p = L[n % len(L)]; add = [x for c in p["parts"] if c not in have and c not in LEAD - {"donut", "bar-chart", "line-chart", "map", "level"} and c not in ("product", "price-summary", "size-picker", "banner", "gallery", "article") and (c not in TWICE or not have & TWICE) and (x := line(c, 2 if not have & {c} else 3, W))][:2]
    if not add: return P, ""
    up = [x for x in add if x["c"] in TOP]; add = [x for x in add if x["c"] not in TOP]; P = P[:1] + up + P[1:] if P and P[0]["c"] == "nav-bar" else up + P   # what one searches and sorts with stands above
    at = next((i for i, x in enumerate(P) if x["c"] == "button-bar"), len(P)); return P[:at] + add + P[at:], e["name"]
def thoughts(E, k, most=3):
    """For the writer: what such pages do well."""
    T = list(dict.fromkeys(p["idea"] for _, p in of(E, k) if p.get("idea")))[:most]
    return "\nHow good apps of this kind arrange such a page. Take the thought, never words, names or prices: " + "; ".join(t.rstrip(".") for t in T) + "." if T else ""
