"""Photos for the picture places of a screen. First the starter photos that are part of the app, then, only if the project allows it, the internet.
Only the words of the picture ("ramen bowl") are sent, never the project. Found photos are kept in the project with their maker and licence."""
import hashlib, io, json, os, re, threading, time, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.join(HERE, "..", "prototype", "library", "photos"); CONF = __import__("home").inside("pictures.json", os.path.join(HERE, "pictures.json"))
UA = {"User-Agent": "DizzyStudio/0.1 (local design tool)"}; gate = threading.Lock(); last = [0.0]; rest = {}; found = {}
WEAK = set("a an the of with in on at and view photo picture image close up fresh small big old new modern beautiful local morning evening day room table park bowl plate cup set scene background top front man woman person people green red blue black white yellow brown grey gray navy tan beige silver purple pink leather canvas metal wooden cotton glass glasses double single extra shot small large size iced hot".split())
SAME = {**dict.fromkeys("cortado macchiato mocha americano ristretto lungo flatwhite".split(), "coffee"), "sneaker": "shoe", "trainer": "shoe", "boot": "shoe", "summit": "mountain", "peak": "mountain", "hill": "mountain", "ridge": "mountain", "woodland": "forest", "wood": "forest", "path": "trail", "sea": "ocean", "coast": "beach", "shore": "beach", "cappuccino": "coffee", "espresso": "coffee", "latte": "coffee", "couch": "sofa", "lounge": "living", "bike": "bicycle", "hiker": "hiking", "hike": "hiking", "puppy": "dog", "kitten": "cat", "spaghetti": "pasta", "noodle": "pasta", "meditation": "yoga", "meditating": "yoga", "stretching": "yoga", "workout": "fitness", "exercise": "fitness", "gym": "fitness", "sunrise": "sunset", "bouquet": "flower", "dinner": "restaurant", "steak": "beef", "town": "city", "downtown": "city", "skyline": "city", "clothing": "clothes", "outfit": "clothes", "notebook": "laptop", "computer": "laptop", "baby": "child", "kid": "child"}
def stem(w): w = w[:-3] + "y" if w.endswith("ies") and len(w) > 4 else w[:-2] if re.search(r"(sh|ch|x|ss)es$", w) else w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w) > 3 else w; return SAME.get(w, w)
words = lambda s: [stem(w) for w in re.findall(r"[a-z]+", re.sub(r"\bflat whites?\b", "flatwhite", str(s).lower()))]
def pack():
    f = os.path.join(PACK, "index.json")
    if not hasattr(pack, "at") or pack.at != (os.path.getmtime(f) if os.path.exists(f) else 0): pack.at = os.path.getmtime(f) if os.path.exists(f) else 0; pack.list = [{**p, "w": words(p["tags"])} for p in json.load(open(f))] if pack.at else []
    return pack.list
def sex(q):
    """The word a photo must not have when the wish names a man or a woman."""
    W = set(re.findall(r"[a-z]+", str(q).lower())); return "man" if W & {"woman", "girl", "women", "her", "mother"} else "woman" if W & {"man", "boy", "men", "his", "father"} else None


def local(q, n=1, used=(), least=.5):
    """Starter photos that really show it. A match on weak words alone (table, morning) does not count."""
    who = sex(q); W = words(q); wt = {w: .25 if w in WEAK else 1 for w in W}; tot = sum(wt.values()) or 1; out = []; alone = bool(W) and set(W) <= {"man", "woman", "person", "people", "a", "an", "the"}   # "a woman" and nothing else is a wish of its own
    for p in pack():
        if who and who in p["w"]: continue
        hit = [w for w in wt if w in p["w"]]; s = sum(wt[w] for w in hit) / tot + sum(.16 if w == p["w"][0] else .06 for w in hit if w in p["w"][:2])
        if W and (any(wt[w] == 1 for w in hit) or alone and hit) and s >= least: out.append((s - (.6 if p["id"] in used else 0), p))
    out.sort(key=lambda x: -x[0]); return [shape(p) for s, p in out[:n] if s >= .5 or n > 1]
TOPIC = [   # words in the wish -> words of starter photos that suit it. The first row that fits is used
    ("sweet dessert cake pastry cookie chocolate donut pie cupcake icecream sugar candy", "dessert cake ice yogurt strawberry"),
    ("coffee latte tea espresso cappuccino barista mug cafe", "coffee latte cappuccino tea espresso"),
    ("cocktail drink juice smoothie wine beer bar lemonade soda", "cocktail drink"),
    ("burger sandwich bun hotdog wrap", "burger"),
    ("pizza flatbread cheese", "pizza cheese"),
    ("fish seafood salmon tuna shrimp sushi prawn", "salmon fish"),
    ("chicken beef pork steak meat grill bbq lamb turkey", "chicken beef"),
    ("bread bakery toast breakfast brunch egg croissant pancake cereal oat granola", "breakfast latte yogurt"),
    ("vegetable herb ingredient tofu salad vegan avocado tomato mushroom produce grocery spice green healthy bean veggie bowl", "salad pasta"),
    ("pasta spaghetti noodle ramen risotto rice curry soup stir taco lasagna", "pasta spaghetti salad"),
    ("recipe meal dinner lunch food dish kitchen cook chef restaurant snack menu cuisine pan fruit", "food party restaurant dinner salad pasta"),
    ("yoga stretch pilates meditation wellness breathing calm relax spa mindful", "yoga meditation stretch handstand plank"),
    ("gym workout exercise fitness training run runner jog sport cardio strength athlete marathon squat", "athlete fitness running plank workout"),
    ("hotel villa resort cabin rental stay bedroom bed sleep hostel suite", "hotel bedroom loft living"),
    ("apartment house home interior sofa couch furniture lamp chair decor living bathroom studio flat", "living sofa armchair loft dining reading"),
    ("dress shirt jacket shoe sneaker bag outfit clothe fashion jean hat coat wear watch style wardrobe", "shirt sneaker shoes jeans"),
    ("sea beach ocean island boat surf coast sail harbor", "beach ocean boat sunset"),
    ("trail hike hiking walk landscape nature mountain park forest camp outdoor waterfall river lake canyon valley cliff wild tour summit ridge", "forest mountain valley lake hills misty hiker"),
    ("city street downtown building skyline museum travel trip europe paris tokyo london landmark tourist architecture", "city street new york venice bridge tower"),
    ("office meeting team business startup project work colleague", "team office desk business"),
    ("laptop code computer study course lesson learn notebook school class exam desk", "desk laptop books library"),
    ("plant flower garden leaf succulent bouquet", "plant houseplant flowers fern cactus"),
    ("music song album concert playlist vinyl guitar headphone podcast band", "vinyl records"),
    ("book novel read library story", "books library reading"),
    ("doctor clinic health medical nurse therapy dentist hospital", "doctor stethoscope"),
    ("flight plane airport airline", "airplane"), ("train rail station metro", "train"), ("bike bicycle cycling cyclist", "bicycle"), ("car drive taxi vehicle", "pink car road night taxi"),
    ("portrait man woman person driver guide host trainer teacher barber face avatar customer user friend walker instructor coach", "portrait")]
# a photo of the same topic can stand in for a scene or a person. For a thing it would show the wrong thing: that place stays a quiet placeholder
SCENE = {"coffee", "recipe", "yoga", "gym", "hotel", "sea", "trail", "city", "office", "laptop", "plant", "music", "book", "doctor", "flight", "train", "bike", "car", "portrait"}
TOPIC = [({stem(w) for w in a.split()}, [stem(w) for w in b.split()], a.split()[0] in SCENE) for a, b in TOPIC]


def topic(q, used=()):
    """A starter photo from the same topic, or None. It is marked, so the editor can say that it only stands in."""
    W = set(words(q)); row = max(TOPIC, key=lambda r: len(W & r[0])); hit = len(W & row[0])
    if not hit or not row[2]: return None
    L = [p for p in pack() if p["id"] not in used and any(w in row[1] for w in p["w"][:3])]
    if sex(q): L = [p for p in L if sex(q) not in p["w"]]
    if not L: return None
    k = int(hashlib.sha1(str(q).encode()).hexdigest(), 16); best = max(len(W & set(p["w"])) for p in L); L = [p for p in L if len(W & set(p["w"])) == best]
    return {**shape(L[k % len(L)]), "near": True}


def shape(p): return {"src": f"library/photos/{p['id']}.jpg", "by": p["by"], "lic": p["lic"], "page": p["page"], "id": p["id"]}
def config():
    try: d = json.load(open(CONF))
    except Exception: d = {}
    return d
def public(): return {"pexels": bool(config().get("pexels")), "pack": len(pack())}
def save(key): json.dump({"pexels": key} if key else {}, open(CONF, "w")); os.chmod(CONF, 0o600); found.clear(); return public()
def get(url, head=None, wait=1.1):
    """One request at a time with a pause between."""
    with gate:
        time.sleep(max(0, last[0] + wait - time.time())); last[0] = time.time()
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(head or {})}), timeout=15, context=ssl_ctx()).read()
        except urllib.error.HTTPError as e:
            raise OSError("The photo search is busy right now. Try again in a few minutes." if e.code in (429, 503) else f"The photo search answered with an error ({e.code}).")
        except (urllib.error.URLError, TimeoutError): raise OSError("No connection to the photo search.")
def ssl_ctx():
    import certifi, ssl
    return ssl.create_default_context(cafile=certifi.where())
def commons(q):
    out = []; W = [w for w in q.lower().split() if w not in ("a", "the", "of", "with", "in")]
    for t in dict.fromkeys((" ".join(W) + " hastemplate:Unsplash", " ".join(W) + ' incategory:"Quality images"', " ".join(W[-2:]) + " filetype:bitmap")):
        d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrnamespace=6, gsrlimit=24, gsrsearch=t, prop="imageinfo", iiprop="url|extmetadata|size|mime", iiurlwidth=640, iiextmetadatafilter="LicenseShortName|Artist"))))
        if "error" in d: raise OSError("busy")   # it answers 200 with an error inside when it is overloaded: that is not "nothing found"
        for p in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
            i = p["imageinfo"][0]; m = i.get("extmetadata", {})
            if i.get("mime") != "image/jpeg" or i["width"] < 600 or not .45 < i["width"] / max(1, i["height"]) < 2.4 or re.search(r"\b(map|diagram|logo|chart|scan|poster|book|page|stamp|coat of arms|plan|museum no|18\d\d|19[0-6]\d)\b", p["title"], re.I): continue
            x = {"thumb": i["thumburl"], "full": i["thumburl"], "by": re.sub(r"<[^>]+>|\s+", " ", m.get("Artist", {}).get("value", "")).strip()[:60], "lic": m.get("LicenseShortName", {}).get("value", ""), "page": i.get("descriptionurl", "")}
            if x["page"] not in [y["page"] for y in out]: out.append(x)
        if len(out) >= 6: break
    return out
def openverse(q):
    d = json.loads(get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(dict(q=q, page_size=20, license_type="commercial,modification", category="photograph", mature="false"))))
    return [{"thumb": x["thumbnail"], "full": x["thumbnail"], "by": (x.get("creator") or "")[:60], "lic": ("CC0" if x["license"] == "cc0" else "Public domain" if x["license"] == "pdm" else f"CC {x['license'].upper()} {x.get('license_version') or ''}").strip(), "page": x["foreign_landing_url"]} for x in d.get("results", []) if x.get("thumbnail") and (x.get("width") or 900) >= 600]
def pexels(q):
    d = json.loads(get("https://api.pexels.com/v1/search?" + urllib.parse.urlencode({"query": q, "per_page": 24}), {"Authorization": config()["pexels"]}, .2))
    return [{"thumb": p["src"]["medium"], "full": p["src"]["large"], "by": p["photographer"], "lic": "Pexels", "page": p["url"]} for p in d.get("photos", [])]
def web(q, n=12):
    """Photos from the internet: Pexels when the person added a key, otherwise Wikimedia Commons, then Openverse. A search that is busy is left alone for a while."""
    q = re.sub(r"[^\w\s'-]", " ", str(q))[:60].strip(); key = config().get("pexels")
    if not q: return []
    if (q, bool(key)) in found: return found[q, bool(key)][:n]
    err = None
    for f in ([pexels] if key else []) + [commons, openverse]:
        if time.time() < rest.get(f.__name__, 0): err = err or OSError("The photo search is busy right now. Try again in a few minutes."); continue
        try: out = f(q)
        except OSError as e:
            err = e
            if "connection" not in str(e): rest[f.__name__] = time.time() + 180; err = OSError("The photo search is busy right now. Try again in a few minutes.")
            continue
        except (KeyError, ValueError): continue
        if out: found[q, bool(key)] = out; return out[:n]
        err = err or None
    if err: raise err
    found[q, bool(key)] = []; return []
def keep(folder, url, pid, meta):
    """Download one found photo into the project."""
    host = urllib.parse.urlparse(url).hostname or ""
    if not url.startswith("https://") or not re.search(r"(^|\.)(wikimedia\.org|pexels\.com|openverse\.org)$", host): raise OSError("Only photos from the search can be added this way.")
    return store(folder, get(url, wait=.25), pid, meta)
def store(folder, raw, pid, meta=None):
    from PIL import Image, ImageOps
    os.makedirs(folder, exist_ok=True)
    try: im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
    except Exception: raise OSError("This file is not a picture the app can read.")
    clear = im.mode in ("RGBA", "LA", "P") and im.convert("RGBA").getextrema()[3][0] < 255; im = im.convert("RGBA" if clear else "RGB"); im.thumbnail((1100, 1400)); ext = "png" if clear else "jpg"
    n = hashlib.sha1(raw).hexdigest()[:14] + "." + ext; f = os.path.join(folder, n); im.save(f, **({} if clear else {"quality": 82, "optimize": True}))
    return {"src": f"/api/pic/{pid}/{n}", **{k: v for k, v in (meta or {}).items() if k in ("by", "lic", "page") and v}}
def fill(asks, folder, pid, mode, used=()):
    """Picture words -> photos. `mode`: pack (only what is on this Mac) or web."""
    used = set(used); out = {}; note = None; auto = mode == "auto"   # auto: a photo on this Mac when it really shows this, otherwise the internet, otherwise one of the same topic
    for q in asks:
        if out.get(q): continue
        L = local(q, 6, used, .8 if auto and not note else .5); L = [p for p in L if p["id"] not in used] or []
        if L: used.add(L[0]["id"]); out[q] = L[0]; yield q, L[0], None; continue
        if mode in ("web", "auto") and not note:
            try:
                for p in web(q, 6)[:4]:
                    if p["page"] in used: continue
                    try: out[q] = keep(folder, p["full"], pid, p); used.add(p["page"]); break
                    except OSError as e: note = "The photo search is busy right now. Try again in a few minutes." if "busy" in str(e) else None
            except OSError as e: note = str(e)
        if not out.get(q):
            out[q] = next((p for p in local(q, 6, used) if p["id"] not in used), None) if auto else None
            out[q] = out[q] or topic(q, used)
            if out[q]: used.add(out[q]["id"])
        yield q, out[q], note
