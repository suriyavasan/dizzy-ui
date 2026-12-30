"""The roles. Each function is one small job for the model: short context in, one strict format out."""
import json, os, re
import dz_html as H
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BUILD_SYS = json.load(open(os.path.join(ROOT, "qwen-ui-test", "bench", "benchmark_v1.json")))["system"]   # the exact system text the adapter was trained and benchmarked with
PLAN_SYS = "You are Dizzy, a senior product designer. In this step you do NOT write code or HTML: you only plan and answer in JSON."
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:32] or "part"

def plan_screen(llm, brief, on=None):
    q = ("Before building anything, plan this phone screen the way a senior product designer would.\n\nBrief:\n" + brief + "\n\n"
         'Return ONLY JSON: {"user_goal": one sentence, "primary_action": the one most important action, '
         '"platform": the navigation and controls to use (a tab bar only on top-level screens; task screens like checkout, edit or forms get a sticky bottom button instead), '
         '"visual": {"background": hex, "text": hex, "accent": hex, "style": a few words}, '
         '"sections": 3 to 6 blocks from top to bottom, each {"name": short internal name, "items": [every piece of content in this block with its exact wording and numbers]}}. The first block is the header: the screen title as the user reads it (such as "Checkout") and the back button or top actions. '
         "Together the sections must contain everything the brief asks for, once. Use one currency and one set of names, and make the numbers add up. Everything important must fit in 844px height. The status bar is added separately, do not list it.")
    p = llm.json(PLAN_SYS, q, None, 1100, on=on)
    if not isinstance(p, dict) or not isinstance(p.get("sections"), list): return None
    p["sections"] = [{"name": str(s.get("name", "Section")), "items": [str(i) if not isinstance(i, dict) else ", ".join(f"{v}" for v in i.values()) for i in (s.get("items") or [])]} for s in p["sections"] if isinstance(s, dict)][:7]
    return p if p["sections"] else None

def plan_text(p):
    v = p.get("visual") or {}
    return (f"Goal: {p.get('user_goal','')}\nMain action: {p.get('primary_action','')}\nPlatform: {p.get('platform','')}\nVisual: " + (", ".join(f"{k} {x}" for k, x in v.items()) if isinstance(v, dict) else str(v)) +
            "\nSections from top to bottom (the names before the colon are for you, do not print them on the screen):\n" + "\n".join(f"{i+1}. {s['name']}: " + "; ".join(s["items"]) for i, s in enumerate(p["sections"])))

def build_prompt(brief, plan, system_text=""):
    return (brief + ("\n\nFollow this design plan:\n" + plan_text(plan) if plan else "") + ("\n\n" + system_text if system_text else "") +
            "\n\nBuild the complete screen as one HTML document (Tailwind CDN utilities only, 390px wide, no horizontal overflow). Include every planned item. Output ONLY the HTML document, starting with the doctype.")

HEAD = '<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=390"><script src="https://cdn.tailwindcss.com"></script><style>html,body{margin:0;width:390px;overflow-x:hidden}body{min-height:844px;font-family:'

STATUS = '<div data-part="status-bar" class="flex items-center justify-between px-6 h-[47px] text-[15px] font-semibold"><span>9:41</span><span class="flex items-center gap-1.5"><svg width="17" height="11" viewBox="0 0 17 11" fill="currentColor"><rect x="0" y="7" width="3" height="4" rx="1"/><rect x="4.5" y="5" width="3" height="6" rx="1"/><rect x="9" y="2.5" width="3" height="8.5" rx="1"/><rect x="13.5" y="0" width="3" height="11" rx="1"/></svg><svg width="25" height="12" viewBox="0 0 25 12" fill="none"><rect x=".5" y=".5" width="21" height="11" rx="3.5" stroke="currentColor"/><rect x="2" y="2" width="18" height="8" rx="2" fill="currentColor"/></svg></span></div>'

def build_whole(llm, brief, plan=None, system_text="", temp=0.6, on=None, max_tokens=5000):
    t = llm.text(BUILD_SYS, build_prompt(brief, plan, system_text), "design", "<!DOCTYPE html>", max_tokens, temp, until=lambda s: "</html>" in s[-40:], on=on)
    return H.extract(t)

def build_guided(llm, brief, plan, system_text="", temp=0.6, on=None, part_tokens=1500):
    """One pass, but our code opens every planned section, so nothing is skipped and every section has a name."""
    with llm.lock:
        s = llm.session(BUILD_SYS, build_prompt(brief, plan, system_text), "design", HEAD)
        s.run(400, temp, until=lambda t: re.search(r"<body[^>]*>", t) is not None, on=on)
        s.text = s.text if re.search(r"<body[^>]*>", s.text) else H.close_all(s.text)
        cut = []
        s.push("\n" + STATUS)
        for name in [x["name"] for x in plan["sections"]]:
            s.push(f'\n<div data-part="{slug(name)}"'); at = len(s.text)
            _, ok = s.run(part_tokens, temp, H.closes(1), on)
            if not ok or s.done:   # hit the limit or tried to end the page early: close what is open and go on
                fixed = H.close_all(s.text[at - 30 - len(slug(name)):]) ; cut.append(name)
                tail = s.text[at - 30 - len(slug(name)):]; s.push(fixed[len(tail):] if fixed.startswith(tail) else "</div>"); s.done = False
        return s.text + "\n</body></html>", cut

# ---------------------------------------------------------------- critic
CRIT_SYS = "You are Dizzy, a senior mobile UX critic and front-end reviewer. You report only problems you can actually see or that the measurements prove."
def critique(llm, brief, images, facts="", role="critic", platform="iOS"):
    q = ("Design brief:\n" + brief + "\n\nYou are reviewing the screen that was built. Image 1 is the full screen, image 2 zooms into the top half, image 3 into the bottom half.\n\n" + ("Already measured, do not repeat:\n" + facts + "\n\n" if facts else "") +
         "Review what only the eye can judge: 1) is the main action the most prominent thing? 2) clear hierarchy and consistent type? 3) consistent spacing, aligned edges, nothing overlapping or misplaced? 4) " + platform + " conventions? 5) nothing broken, duplicated or placeholder-like? "
         'Name each element by its visible text. List up to 4 problems you can actually see, worst first; if the screen is good, return an empty list. Return ONLY JSON: {"issues": [{"severity": "major|minor", "element": "...", "problem": "...", "fix": "..."}]}')
    t = llm.look(CRIT_SYS, q, images, role, 700); from llm import parse_json; d = parse_json(t)
    return [i for i in d["issues"] if isinstance(i, dict)] if isinstance(d, dict) and isinstance(d.get("issues"), list) else None

# ---------------------------------------------------------------- fixer
FIX_SYS = "You are Dizzy, a senior mobile product designer who writes front-end code. You edit ONE part of an existing phone screen. You change only what is asked and keep everything else exactly as it is."
def fix_part(llm, part, change, context="", role="design", temp=0.0, on=None):
    """`part` is one element. The answer is forced to start with the same opening tag name and stops when that element closes."""
    m = re.match(r"\s*<([a-zA-Z][\w-]*)", part); tag = m.group(1) if m else "div"; cap = min(3500, int(len(part) / 2.2) + 700)
    q = ((context + "\n\n") if context else "") + f"The part to edit:\n{part}\n\nChange: {change}\n\nReturn the complete edited part as HTML with Tailwind utility classes. Keep all text, icons and classes that the change does not concern. Output only the <{tag}> element."
    t = llm.text(FIX_SYS, q, role, f"<{tag}", cap, temp, until=H.closes(1), on=on); s, e = H.element_at(t, 0); return t[s:e] if t[s:e].endswith(f"</{tag}>") else None

def fix_page(llm, brief, html, change, role="design", temp=0.0):
    q = (f"Brief:\n{brief}\n\nCurrent HTML of the screen:\n{html}\n\nChange: {change}\n\nReturn the corrected complete HTML document (Tailwind CDN utilities only, 390px wide). Do only this change and keep everything else. Output ONLY the HTML document, starting with the doctype and ending with </html>.")
    return H.extract(llm.text(BUILD_SYS, q, role, "<!DOCTYPE html>", 5500, temp, until=lambda s: "</html>" in s[-40:]))

# ---------------------------------------------------------------- whole apps
PLAN_EX = ('Example, for "Pantry box: pick weeknight recipes and get the ingredients delivered":\n'
 '{"for": "Home cooks with little time on weeknights", "facts": ["Maya is the signed-in user", "Lemon chicken traybake, 35 min, $9 per serving", "Tomato dal, 25 min, $4 per serving", "Miso salmon bowl, 20 min, $12 per serving", "Delivery Thu 14 May, 6 to 7 pm", "Box total $38.50"], '
 '"flows": [{"name": "Order a box", "screens": ['
 '{"name": "Home", "purpose": "See this week\'s recipes and start a box", "shows": ["greeting to Maya", "large card for Lemon chicken traybake with time and price", "row of two more recipes", "next delivery card, Thu 14 May"], "main_action": "Choose recipes"}, '
 '{"name": "Recipe", "purpose": "Decide on one recipe", "shows": ["large dish picture", "time, price and servings", "ingredient list with amounts", "servings stepper set to 2"], "main_action": "Add to box"}, '
 '{"name": "Delivery", "purpose": "Pick a day and time", "shows": ["week strip with Thu 14 chosen", "three time slots", "saved address"], "main_action": "Continue"}, '
 '{"name": "Checkout", "purpose": "Check the box and pay", "shows": ["two recipes with prices", "saved card ending 4417", "price breakdown to $38.50"], "main_action": "Place order"}, '
 '{"name": "Order placed", "purpose": "Know the box is coming", "shows": ["success mark", "delivery Thu 14 May, 6 to 7 pm", "what happens next"], "main_action": "Back to home"}]}, '
 '{"name": "My account", "screens": [{"name": "Orders", "purpose": "See past and coming boxes", "shows": ["coming box", "three past boxes with dates and totals"], "main_action": "Order again"}]}], "tabs": ["Home", "Orders"]}\n\n')
def plan_app(llm, name, about, size=6, on=None):
    """Two or three lines in, a list of flows and screens out. The person approves this before anything is built."""
    q = (PLAN_EX + f"Now plan this app.\nApp name: {name}\nWhat people should be able to do: {about}\n\nPlan a phone app prototype with about {size} screens in total, the smallest set that lets someone play the main job from start to finish.\n"
         'Return ONLY JSON: {"for": "who uses it, in a few words", "facts": [6 to 10 short concrete facts used on every screen: the person\'s name, item names, places, dates, amounts; prices only if the app sells something, then in one currency], '
         '"flows": [{"name": "short name", "screens": [{"name": "1-3 words", "purpose": "one sentence", "shows": [3 to 6 pieces of content], "main_action": "button label"}]}], '
         '"tabs": [names of 3 or 4 of your screens that belong in the bottom tab bar, or empty]}\n'
         "The first screen is the home screen people see every day; it already shows the choices (people, places, items) the main job is about. Order screens the way a person moves through them. The first flow is the main job and ends with a success screen or the live result. A second flow may hold screens like profile or saved. Every tab must be the exact name of a screen in your plan. Do not plan a splash screen. "
         "Check before you answer: each thing in 'What people should be able to do' has its own screen in the plan (for example, seeing progress needs a Progress screen), and an app with 5 or more screens has 2 to 4 tabs.")
    p = llm.json(PLAN_SYS, q, None, 2200, on=on)
    return tidy_plan(p, size) if isinstance(p, dict) else None

IDEA_FIELDS = "neighbours sharing things, cooking, plants, small farms, music, a local sport, sleep, repairs, markets, learning by doing, festivals, elderly care, commuting, second-hand clothes, wild swimming, board games, pets, street food, night work, family memories, photography, cycling, crafts, volunteering".split(", ")
def idea(llm, name, about, on=None):
    """Two or three plain sentences: what people do with the app."""
    import random
    q = ((f'App name: {name}.\n' if name else "") + (f'The person wrote this idea: "{about}"\nWrite it again, clearer and richer: keep what they want, add who does what, the steps from start to finish, and one thing that makes it special.' if about.strip() else
         f'Invent a phone app' + (f' that fits the name "{name}"' if name else "") + f'. If the name does not say what it is about, choose something around {", ".join(random.sample(IDEA_FIELDS, 2))}. Something ordinary people would use this week, not a general "platform".') +
         "\nAnswer with 2 or 3 plain sentences, 60 words at most, about what people do in the app. No title, no list, no quotation marks, no slogans. Start with a verb or with who it is for.")
    return re.sub(r"\s+", " ", llm.text("You are a product designer with simple, concrete ideas. You answer with the text only.", q, None, "", 130, .9, on=on)).strip(' "“”')

def tidy_plan(p, size=6):
    flows, seen = [], set()
    for f in p.get("flows") or []:
        S = []
        for s in (f.get("screens") or []) if isinstance(f, dict) else []:
            n = str(s.get("name", "")).strip()[:28] if isinstance(s, dict) else ""
            if not n or n.lower() in seen: continue
            seen.add(n.lower()); S.append({"name": n, "purpose": str(s.get("purpose", ""))[:200], "shows": [str(x)[:120] for x in (s.get("shows") or [])][:7], "main_action": str(s.get("main_action") or "")[:40]})
        if S: flows.append({"name": str(f.get("name", "Flow"))[:28], "screens": S})
    if not flows: return None
    names = {s["name"].lower(): s["name"] for f in flows for s in f["screens"]}; tabs = [names[t.lower()] for t in (str(t) for t in p.get("tabs") or []) if t.lower() in names][:5]
    return {"for": str(p.get("for", ""))[:120], "facts": [str(x)[:140] for x in p.get("facts") or []][:10], "flows": flows, "tabs": list(dict.fromkeys(tabs)) if len(set(tabs)) >= 2 else []}

# ---------------------------------------------------------------- the plan in phases: what is built first, what comes next, and what is on every page
DEEP_SYS = "You are a senior product designer who plans phone apps. A small model will draw every page after your plan and knows only what you write, so you think everything through: who does what, in which order, and exactly what is on each page, with real names, numbers and words. You answer with one JSON object and nothing else."
PHASING = ("Plan the fewest pages that do the whole job: {n} at most, usually 5 to 7. First every page the person names, then only what the main job cannot work without. A wish for a detail (a filter, a size, a hint, a reminder, a setting) is a part of a page and never a page of its own. Address and payment are one page unless they are asked for one by one. "
           "One phase when there are 6 pages or fewer, otherwise 2. Phase 1 is the main job from its first page to its result, so it can be tried on its own; its first page is the home page people see every day. "
           "Give pages their usual short names, such as Home, Products, Product, Cart, Checkout, Order placed, Orders, Profile. Every tab is the exact name of a page. No splash page, no login page unless it is asked for. Everyday words, no marketing. A page that shows one item (one recipe, one order) stands for all items of that kind: never plan a second one.")
NUM = {w: n + 2 for n, w in enumerate("two three four five six seven eight nine ten eleven twelve".split())}
def room(about):
    """How many pages the plan may have. A number the person gives counts; otherwise the pages they name and a few more; never a pile nobody asked for."""
    import pages as PG
    t = str(about or ""); m = re.search(r"(?i)\b(\d{1,2}|" + "|".join(NUM) + r")[\s-]+(?:\w+[\s-]+)?(?:pages|screens)\b", t)
    if m: return max(3, min(16, NUM.get(m[1].lower()) or int(m[1])))
    if re.search(r"(?i)\b(all|every|each)( of)?( the)? (pages?|screens?)\b|\b(complete|full|whole|entire) app\b|\ball the features\b", t): return 14
    named = {k for x in re.split(r"[,.;:\n]|\band\b|\bwith\b", t) if len(x.split()) <= 6 and (k := PG.by_name(x.strip()))}; return max(8, min(12, len(named) + 2))
def idea_lines(name, about): return f"App: {name}\nWhat people should be able to do: {about}\n"
# The plan is thought through in passes, each short enough to come back whole: what is wanted -> phases and pages -> what is on the pages, phase by phase -> two checks.
# Online and on this Mac the passes are the same; every pass gets everything that is known so far.
def asked(name, about, rules=""): return idea_lines(name, about) + (f"\nRules they set for every page:\n{str(rules).strip()[:1500]}\n" if str(rules or "").strip() else "")
def mind_ask(head, n=9):
    return (head + "\nBefore anything is planned, understand what this person wants. Go through every sentence, answer and rule above, one after the other.\n"
            '"understood": 2 or 3 sentences: what this app is really about and what must work well. "for": who uses it, a few words. '
            f'"needs": up to {n} things people must be able to do or see, the most important first. Each is one exact sentence. Take in everything that was asked for, also the small wishes, and add nothing but what the main job cannot work without. '
            '"facts": 8 to 12 short concrete facts that stay the same on all pages: the signed-in person, other people, items, places, dates, amounts that add up, one currency. Use the names and numbers the person gave, and make up fitting ones only where there are none. '
            '"avoid": up to 5 things that must not happen in this app. "risks": 2 or 3 short sentences: what could go wrong in the design.\n'
            'Return ONLY JSON: {"for": "", "understood": "", "needs": [""], "facts": [""], "avoid": [""], "risks": [""]}')
def tidy_mind(d):
    if not isinstance(d, dict): return None
    N = LISTED(d.get("needs"), 200, 16)
    return {"for": ONE(d.get("for"), 120), "understood": ONE(d.get("understood"), 420), "needs": N, "facts": LISTED(d.get("facts"), 140, 12), "avoid": LISTED(d.get("avoid"), 160, 5), "risks": LISTED(d.get("risks"), 160, 3)} if len(N) >= 3 else None
def known(m): return (f"\nWhat it is about: {m['understood']}\nUsed by: {m['for']}\nWhat it must do:\n" + "\n".join(f"{i + 1}. {x}" for i, x in enumerate(m["needs"])) + f"\nFacts, the same on all pages: {'; '.join(m['facts'])}\n" + (f"Must not happen: {'; '.join(m['avoid'])}\n" if m["avoid"] else ""))
def lay_ask(head, m, ex="", more="", n=8):
    return (ex + head + known(m) + f"\nNow divide the app into phases and pages. {PHASING.replace("{n}", str(n))}{more} Think of the way people take: how they come to each page and where they go next. Every number of \"What it must do\" has a page.\n"
            'Return ONLY JSON: {"phases": [{"name": "2 to 4 words", "goal": "one sentence: what people can do when this phase is built", "pages": [{"name": "1 to 3 words", "about": "one sentence: what it is for", "does": [numbers from "What it must do"]}]}], "tabs": [3 or 4 page names for the bottom bar, or empty]}')
def pages_text(p, full=()):
    """The plan as text: all pages with one line, those in `full` with everything."""
    L = []
    for i, f in enumerate(p["flows"]):
        L.append(f"Phase {i + 1}, \"{f['name']}\": {f.get('goal', '')}")
        for s in f["screens"]:
            L.append(f"- {s['name']}: {s['purpose']}")
            if full is True or s["name"] in full: L += [f"    * {x}" for x in s["shows"]] + ([f"    main button: {s['main_action']}" + (f" -> {s['next']}" if s.get("next") else "")] if s["main_action"] else [])
    return "\n".join(L) + (f"\nTab bar: {', '.join(p['tabs'])}" if p.get("tabs") else "")
def work_ask(head, m, p, f, done=()):
    return (head + known(m) + f"\nThe pages of the app:\n{pages_text(p, done)}\n\nWork out the phase \"{f['name']}\" now, all its pages: {', '.join(s['name'] for s in f['screens'])}. A small model will draw them and knows only what you write.\n"
            'For each page: "about": 2 or 3 sentences: what the person sees and does here, and why it is made this way. "points": 4 to 7 pointers from top to bottom, each the exact content of one part of the page with real words, names and numbers from the facts, never a description like "a list of items". '
            '"main_action": the words on the main button. "next": the page it opens, exactly as named above. "special": only when the page needs a part that ordinary app libraries do not have, for example a guitar fretboard: its name and what it shows; otherwise empty. Do not write the tab bar as a pointer.\n'
            'Return ONLY JSON: {"pages": [{"name": "", "about": "", "points": [""], "main_action": "", "next": "", "special": ""}]}')
def put_pages(p, f, d):
    """The worked-out pages of one phase go into the plan. -> how many were filled"""
    L = [x for x in (tidy_page(s) for s in (loose(d)["phases"][:1] or [{"pages": []}])[0]["pages"]) if x] if isinstance(d, dict) else []
    got = {x["name"].lower(): x for x in L}; names = {s["name"].lower(): s["name"] for g in p["flows"] for s in g["screens"]}; n = 0
    for k, s in enumerate(f["screens"]):
        x = got.get(s["name"].lower()) or (L[k] if len(L) == len(f["screens"]) else None)
        if x and x["shows"]: n += 1; s.update({"purpose": x["purpose"] or s["purpose"], "shows": x["shows"], "main_action": x["main_action"], "next": names.get(x["next"].lower(), ""), "special": x["special"]})
    return n
CHECKS = {"cover": ("Check this plan against what the person wants. Take every number of \"What it must do\", every rule and every answer, one after the other, and find the page and the pointer that does it. Where nothing does it, or only half, change the plan: rather a better pointer on an existing page than a new page.", "Checking the plan against everything you asked for"),
          "walk": ("Now use this app in your head like someone who opens it for the first time, then like someone who comes back a week later. Do the main job from the first page to its result, tap by tap. Look for: a page nobody can get to, a button that leads to the wrong place, a step that is missing or twice, names, times or amounts that do not fit together from page to page, pointers that are too vague to draw. Put right what you find. Every item in a list may open the same page, so never add a page for a second item of the same kind.", "Walking through the app from start to finish")}
def check_ask(head, m, p, kind):
    return (head + known(m) + f"\nThe plan:\n{pages_text(p, True)}\n\n{CHECKS[kind][0]} Leave alone what is good.\n"
            '"say": one or two sentences for the person: what you found and changed. "where": for every number of "What it must do" the pages that do it. "ops": only the changes that are needed. A changed page gives only the fields that change, and "points" always as the whole new list.\n'
            f'Return ONLY JSON: {{"say": "", "where": {{"1": ["page name"]}}, "ops": [...]}}. The operations you can use:\n{OPS}')
def run_ops(p, ops, cap=16):
    """The changes of a check, made in the plan. -> what was done, in words"""
    did = []; S = lambda: [s for f in p["flows"] for s in f["screens"]]; page = lambda n: next((s for s in S() if s["name"].lower() == str(n or "").lower()), None)
    phase = lambda n: next((f for f in p["flows"] if f["name"].lower() == re.sub(r"(?i)^phase\s*\d+\s*[:.,-]*\s*", "", str(n or "")).strip(' "').lower()), None)
    for o in ops:
        k = o["do"]
        if k == "add_page" and len(S()) < cap and not page(o["page"]["name"]) and o["page"]["shows"] and not (re.search(r"\d", o["page"]["name"]) and any(o["page"]["name"].lower().startswith(s["name"].lower() + " ") for s in S())):
            f = phase(o["phase"]) or p["flows"][-1]; at = next((i + 1 for i, s in enumerate(f["screens"]) if s["name"].lower() == o["after"].lower()), len(f["screens"])); f["screens"].insert(at, dict(o["page"])); did.append("added " + o["page"]["name"])
        elif k == "change_page" and page(o["name"]):
            s = page(o["name"]); x = dict(o["page"]); new = x.pop("name", s["name"]); was = s["name"]
            if len(x.get("shows") or []) < min(3, len(s["shows"])): x.pop("shows", None)   # an answer that would empty a page is not taken
            if new != was and not page(new):
                s["name"] = new; p["tabs"] = [new if t == was else t for t in p["tabs"]]
                for y in S(): y["next"] = new if y["next"] == was else y["next"]
            s.update({a: b for a, b in x.items() if b}); did.append("changed " + s["name"])
        elif k == "remove_page" and page(o["name"]) and len(S()) > 3:
            s = page(o["name"]); p["tabs"] = [t for t in p["tabs"] if t != s["name"]]
            for f in p["flows"]: f["screens"] = [y for y in f["screens"] if y is not s]
            p["flows"] = [f for f in p["flows"] if f["screens"]]; did.append("took out " + s["name"])
        elif k == "move_page" and page(o["name"]) and phase(o["phase"]):
            s = page(o["name"]); g = phase(o["phase"])
            if s not in g["screens"]:
                for f in p["flows"]: f["screens"] = [y for y in f["screens"] if y is not s]
                g["screens"].append(s); p["flows"] = [f for f in p["flows"] if f["screens"]]; did.append("moved " + s["name"])
        elif k == "change_phase" and phase(o["name"]): phase(o["name"]).update({a: b for a, b in o["to"].items() if b}); did.append("changed a phase")
        elif k == "facts": gone = {str(x).lower() for x in o["remove"]}; p["facts"] = [x for x in p["facts"] if x.lower() not in gone][:12] + [x for x in o["add"] if x not in p["facts"]][:4]; did.append("changed the facts")
        elif k == "tabs":
            T = list(dict.fromkeys(page(t)["name"] for t in o["tabs"] if page(t)))[:5]
            if len(T) > 1: p["tabs"] = T; did.append("changed the tab bar")
    names = {s["name"].lower(): s["name"] for s in S()}
    for s in S():
        same = names.get(s["main_action"].lower(), "")   # a button called "Edit cloth" opens the page "Edit Cloth"
        s["next"] = same if same and same != s["name"] else names.get(str(s.get("next") or "").lower(), "")
    p["tabs"] = [t for t in p["tabs"] if t.lower() in names]; p["tabs"] = p["tabs"] if len(p["tabs"]) > 1 else []
    return did
def where(m, d, p):
    """Which page does which need: [{need, pages}]. For the person to read, and for the drawing of each page."""
    names = {s["name"].lower(): s["name"] for f in p["flows"] for s in f["screens"]}; W = d.get("where") if isinstance(d, dict) else None; W = W if isinstance(W, dict) else {}
    return [{"need": n, "pages": list(dict.fromkeys(names[str(x).lower()] for x in (W.get(str(i + 1)) if isinstance(W.get(str(i + 1)), list) else [W.get(str(i + 1))]) if str(x).lower() in names))[:4]} for i, n in enumerate(m["needs"])]
def mend(t):
    """A JSON object out of an answer that may be cut off, wrapped in a code block, or have a wrong bracket."""
    import compose as C
    t = str(t); i = t.find("{")
    if i < 0: return None
    s = re.sub(r"```\s*$", "", t[i:].rstrip()); e = s.rfind("}")
    for f in (s, s[:e + 1], re.sub(r",\s*([}\]])", r"\1", s[:e + 1]), C.close(s), re.sub(r",\s*([}\]])", r"\1", C.close(s))):
        try: d = json.loads(f)
        except Exception: continue
        if isinstance(d, dict): return d
    # cut in the middle of a word or a key: step back to the last complete value
    for m in list(re.finditer(r'[}\]"]\s*,', s))[::-1][:12]:
        try: d = json.loads(re.sub(r",\s*([}\]])", r"\1", C.close(s[:m.start() + 1])))
        except Exception: continue
        if isinstance(d, dict): return d
    return None
ONE = lambda v, n: re.sub(r"\s+", " ", str(v if v is not None and not isinstance(v, (dict, list)) else "")).strip()[:n]
LISTED = lambda v, n, k: [x for x in (ONE(x.get("text") or x.get("title") or " ".join(map(str, x.values())) if isinstance(x, dict) else x, n) for x in (v if isinstance(v, list) else [v] if isinstance(v, str) else [])) if x][:k]
def tidy_page(s):
    n = ONE(s.get("name"), 28) if isinstance(s, dict) else ""
    if not n: return None
    sp = ONE(s.get("special"), 160); sp = "" if re.match(r"(?i)^(none|no|empty|n/?a|not needed|-)?\W*$", sp) else sp
    return {"name": n, "purpose": ONE(s.get("about") or s.get("purpose"), 420), "shows": [x for x in LISTED(s.get("points") or s.get("shows"), 170, 8) if not re.match(r"(?i)\W*(bottom |lower )?(tab|navigation|nav|status) ?(s|bar)?\b.{0,12}[:(]", x)][:7], "main_action": re.split(r"\s*(?:→|->|=>)\s*", ONE(s.get("main_action"), 80))[0][:40].strip(), "next": ONE(s.get("next"), 28), "special": sp}
def loose(p):
    """A bracket in the wrong place puts phases inside pages, or the tabs inside a phase. Everything is found wherever it stands."""
    F, out = [], {}
    def go(x):
        if isinstance(x, list):
            for y in x: go(y)
        elif isinstance(x, dict):
            L = x.get("pages") if isinstance(x.get("pages"), list) else x.get("screens") if isinstance(x.get("screens"), list) else None
            if L is not None: F.append({"name": x.get("name"), "goal": x.get("goal"), "pages": [y for y in L if isinstance(y, str) or isinstance(y, dict) and "pages" not in y and "screens" not in y]})
            for k, v in x.items():
                if k in ("tabs", "risks", "facts", "for", "understood", "watch_out") and v and not out.get(k): out[k] = v
                elif isinstance(v, (dict, list)): go(v)
    go(p); return {**out, "phases": F}
def tidy_phases(p, cap=16):
    """The answer of a planner -> {for, understood, facts, tabs, risks, flows: [{name, goal, screens}]}. Pages with the same name are kept once."""
    flows, seen = [], set(); p = loose(p or {})
    for f in p["phases"]:
        S = []
        for s in f["pages"]:
            x = tidy_page(s)
            if not x or x["name"].lower() in seen or len(seen) >= cap: continue
            seen.add(x["name"].lower()); S.append(x)
        if S: flows.append({"name": re.sub(r"(?i)^phase\s*\d+\s*[:.-]*\s*", "", ONE(f.get("name"), 60))[:34] or "Pages", "goal": ONE(f.get("goal"), 220), "screens": S})
    if not flows: return None
    names = {s["name"].lower(): s["name"] for f in flows for s in f["screens"]}
    for f in flows:
        for s in f["screens"]: s["next"] = names.get(s["next"].lower(), "")
    tabs = list(dict.fromkeys(names[t.lower()] for t in (str(t) for t in p.get("tabs") or []) if t.lower() in names))[:5]
    return {"for": ONE(p.get("for"), 120), "understood": ONE(p.get("understood"), 420), "facts": LISTED(p.get("facts"), 140, 10), "risks": LISTED(p.get("risks") or p.get("watch_out"), 160, 3), "flows": flows, "tabs": tabs if len(tabs) >= 2 else []}

PAGE_NAMES = {"home": "Home", "listing": "Products", "product": "Product", "cart": "Cart", "checkout": "Checkout", "payment": "Payment", "success": "Order placed", "orders": "Orders", "order": "Order details", "track": "Track order", "saved": "Wishlist", "search": "Search", "filters": "Filters", "login": "Sign in", "signup": "Sign up", "profile": "Profile", "settings": "Settings", "notifications": "Notifications", "onboarding": "Welcome", "welcome": "Welcome", "help": "Help", "addresses": "Addresses", "review": "Reviews", "map": "Map", "chat": "Chat", "messages": "Messages", "calendar": "Calendar", "booking": "Booking"}
ROW = ["welcome", "onboarding", "login", "signup", "home", "search", "listing", "filters", "product", "saved", "cart", "addresses", "checkout", "payment", "success", "track", "orders", "order"]
def named(about):
    """The pages a person lists by name: "a home page, product listing page, product cart checkout" -> [(kind, words)]. Only where they speak of pages or screens, so that a wish is never taken for a page."""
    import pages as PG
    out = {}
    for t in re.split(r"[.!?\n]+", str(about or "")):
        if not re.search(r"(?i)\b(page|screen)s?\b", t): continue
        m = re.search(r"(?i)\b(has|have|having|shows?|contains?|includes?)\b", t)
        if m and re.search(r"(?i)\b(page|screen)\b", t[:m.start()]) and not re.search(r"(?i)\b(page|screen)s?\b", t[m.end():]): t = t[:m.start()]   # what stands on a page is no page
        t = re.sub(r"(?i)\bproducts?[ -](listings?|list|catalog(ue)?|overview|grid)\b", "products", t)
        for x in re.split(r"[,;:]|\band\b|\bwith\b|\bwhere\b|\bthen\b|\bplus\b", t):
            x = re.sub(r"(?i)\b(a|an|the|of|my|its|simple|very|pages?|screens?)\b", " ", x); x = re.sub(r"\s+", " ", x).strip(" -"); W = x.split()
            if not W or len(W) > 5 or re.search(r"(?i)\b(shop|store|app)$", x): continue
            each = [PG.by_name(w) for w in W]
            if len(W) > 1 and all(k in PAGE_NAMES for k in each) and len(set(each)) == len(W):
                for k, w in zip(each, W): out.setdefault(k, w)
            elif len(W) <= 3 and (k := PG.by_name(x)) in PAGE_NAMES: out.setdefault(k, x)
    return list(out.items())
def keep_named(p, about):
    """Every page the person named is in the plan. One the planner left out is put where it belongs on the way."""
    import pages as PG
    have = lambda: {PG.by_name(s["name"]): (f, s) for f in reversed(p["flows"]) for s in reversed(f["screens"])}
    for k, w in named(about):
        H = have()
        if k in H or k == "checkout" and "payment" in H or {x for x in H if x} and k == "listing" and any(re.search(r"(?i)listing|catalog|categor", s["name"]) for _, s in H.values()): continue
        s = tidy_page({"name": w[:1].upper() + w[1:] if PG.by_name(w) == k else PAGE_NAMES[k], "about": f"The page the person asked for as “{w}”"}); at = ROW.index(k) if k in ROW else 99; f = p["flows"][0]; i = len(f["screens"])
        if any(x["name"].lower() == s["name"].lower() for g in p["flows"] for x in g["screens"]): continue
        for g in p["flows"]:   # before the first page that comes later on the way
            j = next((n for n, x in enumerate(g["screens"]) if (q := PG.by_name(x["name"])) in ROW and ROW.index(q) > at), None)
            if j is not None: f, i = g, j; break
        if i: s["next"] = f["screens"][i - 1]["next"]; f["screens"][i - 1]["next"] = s["name"]
        f["screens"].insert(i, s)
    return p
def only_named(p, about):
    """Whoever lists four pages or more, and does not ask for a number or for everything, gets these pages and no others. Only the end of an order may stand beside them."""
    import pages as PG
    want = {k for k, _ in named(about)}
    if len(want) < 4 or room(about) == 14 or re.search(r"(?i)\b(and more|and so on|etc|among others|at least|for example|such as|other pages|other screens)\b", str(about)): return p
    if "checkout" in want: want |= {"payment", "success"}
    gone = {}
    for f in p["flows"]:
        for i, s in enumerate(f["screens"]):
            k = PG.by_name(s["name"])
            if k not in want and not (k == "home" or "listing" in want and k in ("search", "saved") and "listing" not in {PG.by_name(x["name"]) for g in p["flows"] for x in g["screens"]}): gone[s["name"]] = s["next"]
    left = [s for f in p["flows"] for s in f["screens"] if s["name"] not in gone]
    if not gone or len(left) < 4: return p
    for s in left:
        n, seen = s["next"], set()
        while n in gone and n not in seen: seen.add(n); n = gone[n]
        s["next"] = "" if n in gone or n == s["name"] else n
    for f in p["flows"]: f["screens"] = [s for s in f["screens"] if s["name"] not in gone]
    p["flows"] = [f for f in p["flows"] if f["screens"]]; p["tabs"] = [t for t in p.get("tabs") or [] if t not in gone]; p["tabs"] = p["tabs"] if len(p["tabs"]) > 1 else []
    return p
LOCAL_EX = ('Example, for "Pantry box: pick weeknight recipes and get the ingredients delivered":\n{"for": "Home cooks with little time on weeknights", "understood": "People decide what to cook and get exactly the ingredients. Choosing must take a minute, and the delivery time must be clear.", '
            '"facts": ["Maya is the signed-in user", "Lemon chicken traybake, 35 min, $9 per serving", "Tomato dal, 25 min, $4 per serving", "Delivery Thu 14 May, 6 to 7 pm", "Box total $38.50"], "phases": [{"name": "Order a box", "goal": "Pick recipes, choose a delivery time and pay.", "pages": ["Home", "Recipe", "Checkout", "Order placed"]}, '
            '{"name": "After the order", "goal": "Follow the delivery and order again.", "pages": ["Orders", "Profile"]}], "tabs": ["Home", "Orders", "Profile"], "risks": ["Prices on the recipe and at the checkout must match"]}\n\n')
def mind(llm, head):
    """On this Mac, first pass: what is wanted."""
    return tidy_mind(llm.json(PLAN_SYS, mind_ask(head, 9), None, 1100))
def outline(llm, head, m, n=8):
    """Second pass: the phases and the names of their pages."""
    d = llm.json(PLAN_SYS, lay_ask(head, m, LOCAL_EX + "Now plan this app.\n", "", n), None, 1100)
    if not isinstance(d, dict): return None
    for f in d.get("phases") or []:
        if isinstance(f, dict): f["pages"] = [x if isinstance(x, dict) else {"name": x} for x in f.get("pages") or []]
    return tidy_phases(d, n)
def detail(llm, head, m, p, f, done=()):
    """Third pass, once for every phase: what is on its pages. A page that came back empty is asked for by itself."""
    d = llm.json(PLAN_SYS, work_ask(head, m, p, f, done), None, 340 * len(f["screens"]) + 200, '{"pages": [{"name": ' + json.dumps(f["screens"][0]["name"], ensure_ascii=False) + ', "about": "', half=True) or {}; q = {**p, "flows": json.loads(json.dumps(p["flows"]))}; g = q["flows"][p["flows"].index(f)]; put_pages(q, g, d); left = [s for s in g["screens"] if not s["shows"]]
    if left:
        print("  plan: no pointers for", [s["name"] for s in left], str(d)[:300], flush=True)
        for s in left[:8]:
            if llm.stop.is_set(): break
            x = tidy_page(llm.json(PLAN_SYS, head + known(m) + page_ask(p.get("name") or "", "", s, p.get("facts") or [], [y["name"] for y in g["screens"] if y is not s]).split("\n", 2)[2], None, 420) or {})
            if x and x["shows"]: s.update({k: x[k] for k in ("shows", "main_action", "next", "special") if x[k]}); s["purpose"] = x["purpose"] or s["purpose"]
    return {"pages": [{"name": s["name"], "about": s["purpose"], "points": s["shows"], "main_action": s["main_action"], "next": s["next"], "special": s["special"]} for s in g["screens"]]}
def onward(p):
    """A page of the main way that leads nowhere opens the page after it."""
    import pages as PG
    k = PG.kinds([s for f in p["flows"] for s in f["screens"]])
    for f in p["flows"]:
        S = f["screens"]
        for s in S:   # a list opens what stands in it
            if s["name"] == k.get("listing") and k.get("product"): s["next"] = k["product"]
        for a, b in zip(S, S[1:]):
            x, y = PG.by_name(a["name"]), PG.by_name(b["name"])
            if not a["next"] and x in ROW and y in ROW and ROW.index(x) < ROW.index(y): a["next"] = b["name"]
def check(llm, head, m, p):
    """Last pass: the plan against the list of what is wanted."""
    return llm.json(PLAN_SYS, check_ask(head, m, p, "cover"), None, 1300) or {}

OPS = ('{"say": "one sentence: what you changed", "ops": [{"do": "add_page", "phase": "name of the phase", "after": "name of a page or empty", "page": {"name": "", "about": "", "points": ["", ""], "main_action": "", "next": ""}}, {"do": "change_page", "name": "", "page": {only what changes}}, {"do": "remove_page", "name": ""}, {"do": "move_page", "name": "", "phase": ""}, '
       '{"do": "add_phase", "phase": {"name": "", "goal": "", "pages": [full pages]}}, {"do": "change_phase", "name": "", "to": {"name": "", "goal": ""}}, {"do": "facts", "add": [""], "remove": [""]}, {"do": "tabs", "tabs": [""]}]}')
def replan_ask(name, about, p, ask):
    L = "\n".join(f"Phase \"{f['name']}\": {f.get('goal', '')}\n" + "\n".join(f"- {s['name']}{' (already drawn)' if s.get('drawn') else ''}: {ONE(s.get('purpose'), 130)}" for s in f["screens"]) for f in p["flows"])
    return idea_lines(name, about) + f"Facts: {'; '.join(p.get('facts') or [])}\nTabs: {', '.join(p.get('tabs') or [])}\n\nThe plan now:\n{L}\n\nThe person says: {ask}\n\nChange the plan. Only what this asks for. A new page has about (2 sentences), 4 to 6 points with real content, and a main action. Return ONLY JSON of this form, with only the operations you need:\n{OPS}"
def page_ask(name, about, s, facts, others):
    return idea_lines(name, about) + f"Facts: {'; '.join(map(str, facts))}\nOther pages: {', '.join(others)}\n\nWork out one page: \"{s['name']}\". {s.get('purpose') or ''}\n" + 'Return ONLY JSON: {"name": "", "about": "2 sentences: what the person sees and does here", "points": [4 to 7 pointers from top to bottom, each the exact content of one part of the page with real words and numbers], "main_action": "button label", "next": "page it opens"}'
def read_ops(d):
    """Only operations the interface knows, each with what it needs."""
    out = []
    for o in (d or {}).get("ops") or []:
        k = o.get("do") if isinstance(o, dict) else None
        if k == "add_page" and tidy_page(o.get("page") or {}): out.append({"do": k, "phase": ONE(o.get("phase"), 60), "after": ONE(o.get("after"), 28), "page": tidy_page(o["page"])})
        elif k == "change_page" and o.get("name") and isinstance(o.get("page"), dict): x = tidy_page({**o["page"], "name": o["page"].get("name") or o["name"]}); out.append({"do": k, "name": ONE(o["name"], 28), "page": {a: b for a, b in x.items() if b}})
        elif k == "remove_page" and o.get("name"): out.append({"do": k, "name": ONE(o["name"], 28)})
        elif k == "move_page" and o.get("name") and o.get("phase"): out.append({"do": k, "name": ONE(o["name"], 28), "phase": ONE(o["phase"], 60)})
        elif k == "add_phase" and isinstance(o.get("phase"), dict):
            p = tidy_phases({"phases": [o["phase"]]}); p and out.append({"do": k, "phase": p["flows"][0]})
        elif k == "change_phase" and o.get("name") and isinstance(o.get("to"), dict): out.append({"do": k, "name": ONE(o["name"], 60), "to": {a: ONE(o["to"].get(a), 220) for a in ("name", "goal") if o["to"].get(a)}})
        elif k == "facts": out.append({"do": k, "add": LISTED(o.get("add"), 140, 8), "remove": LISTED(o.get("remove"), 140, 8)})
        elif k == "tabs" and isinstance(o.get("tabs"), list): out.append({"do": k, "tabs": LISTED(o["tabs"], 28, 5)})
    return out[:14]

COMPACT_SYS = "You keep the memory of a design agent. You write short, exact notes. Plain text, one note per line, each starting with a dash."
def compact(llm, app, about, memory, turns, on=None):
    """Everything asked and done so far -> a few lines that the next session starts with."""
    q = f"App: {app}, {app_kind(about)}.\n" + (f"\nMemory from before:\n{memory}\n" if memory else "") + "\nWhat happened since, oldest first:\n" + "\n".join(turns) + \
        "\n\nWrite the new memory, 12 lines at most, 170 words at most. Keep: what the person likes and dislikes, decisions that hold for the whole app, exact names, numbers and colours that were asked for, what was taken back, and what is still open. Name the page a note is about. Leave out what is finished and has no meaning for later work. Write only what stands above: never say that something was approved, liked or is missing unless the person said so."
    t = llm.text(COMPACT_SYS, q, None, "- ", 330, 0.0, on=on).strip(); L = [l.strip() for l in t.split("\n") if l.strip().startswith("-")]
    return "\n".join(dict.fromkeys(L))[:1500]

def plan_subflow(llm, app, about, facts, screens, start, ask, on=None):
    q = (f"App: {app}. {about}\nScreens that already exist: {', '.join(screens)}\nFacts used in the app: {'; '.join(facts)}\n\nNew subflow, starting from the screen \"{start}\": {ask}\n\nPlan 2 to 4 NEW screens for it, in order, ending with a clear result. Do not repeat existing screens. "
         'Return ONLY JSON: {"name": "short flow name", "screens": [{"name": "1-3 words", "purpose": "one sentence", "shows": [3 to 6 pieces of content], "main_action": "button label"}]}')
    p = llm.json(PLAN_SYS, q, None, 1200, on=on); have = {s.lower() for s in screens}
    t = tidy_plan({"flows": [p]}, 4) if isinstance(p, dict) else None
    if not t: return None
    f = t["flows"][0]; f["screens"] = [s for s in f["screens"] if s["name"].lower() not in have][:4]; return f if f["screens"] else None

def screen_brief(app, about, s, facts, tabs, others, after=""):
    top = s["name"] in tabs
    return (f'Design the "{s["name"]}" screen of {app}, a phone app. {about}\nPurpose: {s["purpose"]}\n' + (f"It shows: {'; '.join(s['shows'])}\n" if s.get("shows") else "") + (f'Main button: "{s["main_action"]}"' + (f", which opens {after}" if after else "") + "\n" if s.get("main_action") else "") +
            (f"Use these facts wherever they fit, word for word: {'; '.join(facts)}\n" if facts else "") + (f"Other screens in the app: {', '.join(others)}\n" if others else "") +
            ("This is a top-level screen. The bottom tab bar is added separately: do not plan or draw it, and no back button." if top else "This screen is opened from another one: it has a back button at the top left and no tab bar. Its main button sits in a bar at the bottom."))

def quick_plan(s, top):
    """Sketch speed: turn the app plan's own list into sections, without another model call."""
    sec = [{"name": "Header", "items": [f'title "{s["name"]}"'] + ([] if top else ["back button"])}] + [{"name": x[:28], "items": [x]} for x in s.get("shows", [])[:5]]
    if s.get("main_action"): sec.append({"name": "Bottom button bar" if not top else "Main button", "items": [f'button "{s["main_action"]}"']})
    return {"user_goal": s["purpose"], "primary_action": s.get("main_action", ""), "platform": "", "visual": {}, "sections": sec}

def system_text(t, dark=False):
    return ("Design system of this app. Use exactly these values and no other colours:\n"
            f"- page background {t['bg']}, cards {t['surface']}, lines {t['line']}\n- text {t['text']}, secondary text {t['muted']}\n- main colour {t['primary']} for the main button, selected states and key figures, with {t['onp']} text on it; links {t['link']}\n"
            f"- soft tint {t['soft']} with {t['onsoft']} text for badges, icon tiles and chosen items; accent {t['s300']} used rarely; errors {t['bad']}\n- corners: cards rounded-[{t['rl']}], buttons and fields rounded-[{t['r']}], small tiles rounded-[{t['rs']}]\n"
            f"- {'dark' if dark else 'light'} mode, generous spacing (px-5 at the sides, gap-3 or more between items), one icon style: 24px outline")

# ---------------------------------------------------------------- director
# words that point past the clicked element: more or fewer things, or where they sit
WIDER = re.compile(r"\b(add|insert|include|remove|delete|only|instead of|list|rows?|columns?|grid|next to|beside|below|above|under|between|around|full.?width|all|each|every|both|swap|move|reorder|(two|three|four|five|six|\d+) (more |upcoming |other |different )?(?!px|pt|percent)[a-z]+s|card|section|block)\b", re.I)
def scope(llm, ask, chain):
    """Something small is selected. Does the request fit inside it, or is it about the box around it? -> index in the chain"""
    if not WIDER.search(re.sub(r"(['\"“‘]).*?(['\"”’])(?=\W|$)|\b(in|on|inside|to) (the|this) (button|title|text|label|card)\b", " ", ask)): return 0
    q = ("Someone clicked an element on a phone screen and asks for a change. These boxes contain each other, from the clicked element outwards:\n" + "\n".join(f"{n+1}. {t}" for n, t in enumerate(chain)) + f"\n\nThe request: {ask}\n\n"
         "Pick the SMALLEST box that holds everything the change touches. New words, colour or size of the clicked element: 1. Adding, repeating or removing things next to it, or filling the row: the box that holds those things. Return ONLY JSON: {\"box\": number}")
    d = llm.json("You route design change requests. You answer in JSON only.", q, None, 20) or {}
    try: return max(0, min(len(chain) - 1, int(d.get("box", 1)) - 1))
    except Exception: return 0

def icons(llm, labels, names):
    q = "Icon names: " + ", ".join(names) + "\n\nPick the icon name that fits each label best, or \"none\" if nothing fits.\n" + "\n".join(f"{n+1}. {t}" for n, t in enumerate(labels)) + '\n\nReturn ONLY JSON: {"1": "name", ...}'
    d = llm.json("You choose icons for app screens. You answer in JSON only.", q, None, 30 + 12 * len(labels)) or {}
    return {t: d[str(n + 1)] for n, t in enumerate(labels) if d.get(str(n + 1)) in names}

def route(llm, ask, parts, screen):
    """Nothing is selected: decide which part of the screen the words are about, or whether the whole screen changes."""
    q = (f'Screen "{screen}" has these parts:\n' + "\n".join(f"{n+1}. {p}" for n, p in enumerate(parts)) + f"\n\nThe person asks: {ask}\n\n"
         'Which part does this change? Return ONLY JSON: {"part": number} for one part, {"part": 0} if the whole screen must be redesigned, or {"part": -1, "after": number} if a new block should be added after a part.')
    d = llm.json("You route design change requests. You answer in JSON only.", q, None, 40) or {}
    try: return int(d.get("part", 0)), int(d.get("after") or len(parts))
    except Exception: return 0, len(parts)

# ---------------------------------------------------------------- empty, error and offline words
STATE_WORDS = {"empty": ("Nothing here yet", "What you add will show up here.", "Get started"), "error": ("This did not load", "Something went wrong on our side. Your data is safe.", "Try again"), "offline": ("You are offline", "Showing what was saved last.", "Retry"), "loading": ("", "", "")}
def state_words(llm, app, about, screen, text, action, kinds):
    """The model writes only the words. The layout is made by code from the screen itself."""
    kinds = [k for k in kinds if k != "loading"]; out = dict(STATE_WORDS)
    if not kinds: return out
    what = {"empty": f'"empty": a new user has no content here yet. Say what will appear here and how to start. The button starts it' + (f' (the screen\'s own main button says "{action}")' if action else ""), "error": '"error": the content of this screen could not be loaded. Say what did not load and that trying again helps. The button tries again', "offline": '"offline": no internet. "title" at most 3 words, "text" at most 7 words saying older content is shown. The button is one word'}
    q = (f"App: {app}. {app_kind(about)}\nScreen: {screen}\nIts normal content: {text[:700]}\n\nWrite the words for these versions of the screen:\n" + "\n".join("- " + what[k] for k in kinds) +
         '\n\nPlain, calm words a user understands. Name the real thing of this screen, not "data" or "content". title: 2 to 5 words. text: one sentence, at most 16 words. button: 1 to 3 words. Sentence case. No exclamation marks, no apology. Return ONLY JSON: {' + ", ".join(f'"{k}": {{"title": "...", "text": "...", "button": "..."}}' for k in kinds) + "}")
    d = llm.json("You write interface text for phone apps. You answer in JSON only.", q, None, 90 * len(kinds) + 40) or {}
    for k in kinds:
        w = d.get(k) if isinstance(d.get(k), dict) else {}; t = [re.sub(r"\s+", " ", str(w.get(x) or "")).strip() for x in ("title", "text", "button")]; lim = (24, 52, 10) if k == "offline" else (40, 130, 24)
        out[k] = tuple(a if 1 < len(a) <= n else b for a, b, n in zip(t, STATE_WORDS[k], lim))
    return out

# ---------------------------------------------------------------- briefs in the form the designer was trained on
BRIEF_SYS = "You are Dizzy, a senior product designer. You write one short, dense brief for one phone screen. Plain text only."
EX = ("Examples of the form:\n"
      "iOS app 'Marlow', a dentist booking app. Design the pick a time screen in light theme: back arrow and title 'Pick a time', a clinic card (Dr. Ana Ruiz, Check-up, 30 min, $85), a week strip with Thu 14 selected, morning and afternoon time chips with 10:30 selected and two times unavailable, and a sticky 'Continue' button.\n"
      "iOS app 'Tidepool', an aquarium care app. Design the home screen in dark theme, calm and glanceable: greeting 'Good morning, Sam', a large tank card (Reef 40, 25.4°C, pH 8.1, all good), three due tasks (Feed clownfish 9:00, Test nitrate, Clean glass) with check circles, and a weekly temperature chart labelled Mon to Sun.\n\n")
def app_kind(about): return re.sub(r"\s+", " ", about).strip().rstrip(".")
def write_brief(llm, app, about, s, facts=(), top=False, dark=False, platform="iOS", nxt="", extra="", on=None):
    """One screen from the app plan -> one brief sentence with every element and its real words and numbers."""
    q = (EX + f"Write the brief for this screen in the same form.\nApp: '{app}'. What it does: {app_kind(about)}\nScreen: {s['name']}. {s['purpose']}\n" + (f"Must show: {'; '.join(s['shows'])}\n" if s.get("shows") else "") + (f"Main button: '{s['main_action']}'" + (f" (leads to {nxt})" if nxt else "") + "\n" if s.get("main_action") else "") +
         (f"Facts to reuse word for word where they fit: {'; '.join(facts)}\n" if facts else "") + (extra + "\n" if extra else "") +
         f"\nRules: start with \"{platform} app '{app}', a\" and then what kind of app it is in a few words. {'Dark' if dark else 'Light'} theme. Name 5 to 7 elements from top to bottom, enough to fill a phone screen, with exact labels and numbers that add up. Show prices only if this app sells something, in one currency. " +
         ("It is a main screen: no back arrow, and do not mention a tab bar. " if top else "Start with a back arrow and a title. The main button is sticky at the bottom. ") + "Describe each element the way it looks on the screen, with the words a user reads. Never write notes such as 'User: Alex' or placeholders in brackets, and leave out facts that belong to other screens. One paragraph, 60 to 110 words, nothing else.")
    t = llm.text(BRIEF_SYS, q, None, f"{platform} app '{app}', a", 260, 0.3, on=on); t = re.sub(r"\s+", " ", t).strip().strip('"'); return t
def look_line(t, dark=False): return f" Use {t['primary']} as the only strong colour, on a {'dark' if dark else 'light'} {t['bg']} background with {t['surface']} cards."
def build_direct(llm, brief, temp=0.6, on=None, max_tokens=4500):
    """The designer exactly as it was trained: one brief in, one page out."""
    t = llm.text(BUILD_SYS, brief, "design", "<!DOCTYPE html>", max_tokens, temp, until=lambda s: "</html>" in s[-40:], on=on); return H.close_all(H.extract(t)) if "</html>" not in t else H.extract(t)

def plain_brief(app, about, s, top=False, dark=False, platform="iOS"):
    """The same form without a model call, for sketch speed."""
    return (f"{platform} app '{app}', an app to {app_kind(about)[0].lower() + app_kind(about)[1:]}. Design the {s['name'].lower()} screen in {'dark' if dark else 'light'} theme: " + ("" if top else f"back arrow and title '{s['name']}', ") + ", ".join(s.get("shows") or [s["purpose"]]) + (f", and a {'filled' if top else 'sticky'} '{s['main_action']}' button" if s.get("main_action") else "") + ".")
