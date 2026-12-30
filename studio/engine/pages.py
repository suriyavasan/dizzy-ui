"""Pages people know have a structure that works: a cart is a list of things, their sum and one button. The model does not invent it again each time.
Every kind of page has a few layouts. A layout is a list of parts from top to bottom; the model fills them one after the other, so none is left out or added.
What must be the same on all pages (things, prices, people, dates) is decided once, in the world of the app (world.py), and written in by the app itself.

One part:  component(look) | what it says | key=value | 3 | ?word | @bind
  3      shown from this step of the slider on (1 clean ... 5 crowded). Without a number: always
  ?word  only when the plan of the page, or the app, speaks of it
  @bind  filled by the app from the world, not by the model
  !      the part that the app's own main component may take the place of"""
import hashlib, json, re
import compose as C, world as WD

def part(line):
    B = [b.strip() for b in line.split(" | ")]; m = re.match(r"([a-z-]+)(?:\(([a-z]+)\))?(!)?$", B[0]); d = {"c": m[1], "v": m[2] or "", "lead": bool(m[3]), "say": "", "fix": {}, "lvl": 1, "when": "", "bind": ""}
    for b in B[1:]:
        if re.fullmatch(r"[1-5]", b): d["lvl"] = int(b)
        elif b[:1] == "?": d["when"] = b[1:]
        elif b[:1] == "@": d["bind"] = b[1:]
        elif re.match(r"[a-z]+=", b): k, v = b.split("=", 1); d["fix"][k] = v
        else: d["say"] = b
    return d

# name of the kind, words in the name of the page, layouts. The first match counts, so the narrow ones come first
TABLE = [
("welcome", r"welcome|splash|start screen|get started", [
  "onboarding(picture) | img of what the app is about, a title that says what people get, one line of text | button-row(stacked) | button Get started, button2 Log in",
  "logo | icon, name of the app, one line | feature-list(icons) | 3 reasons to use it | 2 | button-row(stacked) | button Get started, button2 Log in"]),
("onboarding", r"onboard|intro\b|tour", ["onboarding | img, title, one line of text, value 1, max 3 | button-bar | button Next, button2 Skip"]),
("code", r"verif|\bcode\b|\botp\b", ["nav-bar | @nav | heading | what to type and where it was sent | code-input | max 4 or 6 | link | ask for a new code | button-bar | @go"]),
("login", r"log ?in|sign ?in", ["nav-bar | @nav | heading(large) | a short welcome back | form | email and password, with an example in value for the email | link | a forgotten password | social-login | 2 accounts | 2 | button-bar | @go"]),
("signup", r"sign ?up|register|create (an )?account|\bjoin\b", ["nav-bar | @nav | heading | what the account is good for | form | name, email and password | link | who has an account already logs in | button-bar | @go"]),
("success", r"success|placed|booked|confirmed|confirmation|\bdone\b|complete|\bsent\b|thank", [
  "success | says that it worked, and in one line what happens next | list | @ordered | ?=shop | details(card) | what was booked or done: the day and time, the place, for whom | ?=noshop | tracker | @steps | button-bar | @done",
  "success(brand) | says that it worked, and in one line what happens next | details(card) | @facts | tracker | @steps | 3 | button-bar | @done"]),
("payment", r"payment|\bpay\b|pay with", [
  "nav-bar | @nav | steps-bar | @flow | ?=shop | choice-list(radio) | @pay | list | @deliver | ?=shop | price-summary | @sums | button-bar | @total",
  "nav-bar | @nav | list(card) | @deliver | ?=shop | choice-list(cards) | @pay | price-summary(card) | @sums | button-bar | @total"]),
("checkout", r"checkout|check out", [
  "nav-bar | @nav | steps-bar | @flow | form | @address | price-summary | @sums | button-bar | @total",
  "nav-bar | @nav | form(card) | @address | promo-code | @coupon | 4 | price-summary | @sums | button-bar | @total"]),
("checkout1", r"$^", [   # the only page between the cart and the order: address and payment together
  "nav-bar | @nav | form | @address | choice-list(radio) | @pay | price-summary | @sums | button-bar | @total",
  "nav-bar | @nav | list(card) | @deliver | choice-list(cards) | @pay | cart-list | @cart | 3 | price-summary | @sums | button-bar | @total"]),
("tasks", r"(shopping|grocery|packing|to-?do|task|check|buy) ?-?list|\btasks?\b|\bto-?dos?\b|\bhabits?\b", [
  "nav-bar | @nav | progress | one bar: how many of these are done | 2 | checklist(card) | 5 of them to tick off, amount or time as value, the first 2 on | checklist(card) | 3 more of another group, with its name as title | 2 | button-bar | @go",
  "nav-bar | @nav | chips | 3 groups to filter by, the first on | 3 | checklist | 6 of them to tick off, amount or time as value, the first 2 on | button-bar | @go"]),
("cart", r"\bcart\b|basket|\bbag\b", [
  "nav-bar | @nav | cart-list(plain) | @cart | promo-code | @coupon | 2 | price-summary(plain) | @sums | button-bar | @total",
  "nav-bar | @nav | cart-list(cards) | @cart | price-summary(card) | @sums | carousel(small) | @more | 4 | button-bar | @total"]),
("return", r"\breturns?\b|refund|exchange", ["nav-bar | @nav | list(card) | @one | choice-list(radio) | the reason: 4 short ones, one chosen | title=Why do you return it? | choice-list(cards) | 2 ways to get the money back or something else | 2 | button-bar | @go"]),
("track", r"\btrack|\bstatus\b|follow (the|my|your)|on the way", [
  "nav-bar | @nav | status | what happens right now and when it is there | map(route) | where it is | 3 | ?deliver|driver|courier|on the way|route|\bmap|\bride | tracker | @steps | contact | the person who brings or does it, with the job as text | details(card) | @facts | 2 | ?=shop | details(card) | 2 or 3 facts: number, address, time | 2 | ?=noshop | button-bar | @go | 4"]),
("orders", r"^(my |your |past |all )?(orders?|bookings?|trips|purchases|history|order history|appointments)$", [
  "nav-bar | @nav | tabs(segment) | 2 views: what is running and what is finished | 2 | list(separate) | @orders",
  "nav-bar | @nav | chips | @states | 3 | list(large) | @orders"]),
("order", r"order (detail|summary|info)|\border\b|booking detail|receipt|invoice", [
  "nav-bar | @nav | status | the state of the order in 2 or 3 words, with the day | list | @ordered | price-summary | @sums | details(card) | order number, day, address | 2 | button-bar | @go",
  "nav-bar | @nav | tracker | @steps | list(card) | @ordered | price-summary(card) | @sums | button-bar | @go"]),
("sizes", r"size (guide|chart)", ["nav-bar | @nav | tabs(segment) | 2 units: cm and inch | table | sizes in 6 rows, the head with 3 columns | text(small) | how to measure, one sentence | button-bar | @go"]),
("product", r"\bproduct\b(?! list| catalog| overview| grid| search| results)|item (detail|page)|\bpdp\b|dish|menu item", [
  "nav-bar | @nav | product(full) | @thing | color-picker | 3 colours of this thing, each with its hex value, the first on | title=Colour | ?colou?r|swatch|shade | size-picker | 5 sizes of this thing, one on | title=Size | ?size | promo-code | @reach | ?pin ?code|post ?code|zip | accordion | 3 titles with one sentence each: what it is made of, how to use it, delivery and returns | review | 2 people with stars and one sentence | 3 | carousel(small) | @more | 4 | button-bar | @price",
  "nav-bar | @nav | product(card) | @thing | chips | 3 sizes or kinds to choose from, the first on | title=Choose | ?!size | size-picker | 5 sizes of this thing, one on | title=Size | ?size | color-picker | 3 colours of this thing, each with its hex value, the first on | title=Colour | ?colou?r|swatch|shade | promo-code | @reach | ?pin ?code|post ?code|zip | text | 2 sentences about this thing | title=About | info-tiles | 4 facts with icons | 2 | rating-summary | average and number of ratings | 4 | button-bar | @price"]),
("filters", r"\bfilters?\b|\bsort\b", ["nav-bar | @nav | chips(wrap) | 6 kinds, 2 of them on | title=Kind | range | from and to, with the unit | title=Price | choice-list(check) | 4 more choices, 2 on | 2 | switch-list | 2 switches | 3 | button-bar | @go"]),
("listing", r"listing|\blist of\b|products|catalog|categor|collection|results|\bshop\b|\bstore\b|\bmenu\b|browse|all items", [
  "nav-bar | @nav | search-bar | @find | chips | @cats | grid(cards) | @grid6",
  "nav-bar | @nav | chips | @cats | text(small) | only text: how many there are and how they are sorted | 2 | list(large) | @rows6",
  "nav-bar | @nav | search-bar | @find | 2 | chips | @cats | 2 | banner(tint) | one offer or tip in a few words | 4 | grid(plain) | @grid6"]),
("saved", r"\bsaved\b|favou?rite|wish ?list|bookmark", ["nav-bar | @nav | chips | @cats | 3 | grid(cards) | @grid4", "nav-bar | @nav | list(large) | @rows4"]),
("search", r"search|explore|discover", [
  "nav-bar | @nav | search-bar | @find | chips | @cats | 2 | grid(cards) | @grid6",
  "nav-bar | @nav | search-bar | @find | category-grid(tiles) | @kinds | carousel | @more | list | @rows4 | 4"]),
("map", r"\bmap\b|nearby|near me", ["nav-bar | @nav | map(card) | 3 of the things by name | chips | @cats | 3 | list(separate) | @rows4"]),
("seats", r"\bseats?\b", ["nav-bar | @nav | card(side) | what the seats are for: img, title, day and time | seat-map | 2 seats that are chosen | price-summary | @sums | 2 | button-bar | @go"]),
("booking", r"\bbook|reserve|appointment|(pick|choose|select) (a |the )?(time|date|slot|day)|schedule a", [
  "nav-bar | @nav | card(side) | what is booked: img, title, text with the place | date-strip | @days | time-slots | 6 times, one on | title=Time | choice-list(check) | 2 or 3 things to choose from | 3 | button-bar | @go",
  "nav-bar | @nav | contact(card) | who does it, with the job as text and the rating as badge | calendar(card) | @month | time-slots | 6 times, one on | title=Time | button-bar | @go"]),
("ticket", r"\btickets?\b|boarding|\bpass\b", ["nav-bar | @nav | ticket | from, dest, items with the day, the time and the seat | details(card) | 3 facts | 2 | button-bar | @go"]),
("reminder", r"remind|alarm", [
  "nav-bar | @nav | wheel-picker | the time as value, like 08:00 | title=Time | chips(wrap) | the 7 days of the week, short, 5 on | title=Repeat | switch-list(card) | 3 reminders with their time as text, two on | title=Your reminders | button-bar | @go"]),
("calendar", r"calendar|schedule|agenda|timetable", ["nav-bar | @nav | date-strip | @days | agenda | 4 things of this day with their times | button-bar | @go | ?=noTabs", "nav-bar | @nav | calendar(card) | @month | agenda | 3 things of this day with their times"]),
("notifications", r"notification|\balerts?\b", ["nav-bar | @nav | tabs | 2 views, one on | 3 | notifications | 5 pieces of news, the first two on"]),
("chat", r"\bchat\b|conversation", ["nav-bar | title is the other person | chat | 5 messages in turns, the last one from the other person | chat-input | hint"]),
("messages", r"messages|inbox|chats\b", ["nav-bar | @nav | search-bar | hint | 2 | list | 5 people: title is the name, text the last message, value the time"]),
("help", r"\bhelp\b|support|\bfaq\b", ["nav-bar | @nav | search-bar | hint | accordion(card) | 4 questions people really ask here, the first on | list(card) | 2 ways to reach someone, with icon | title=Still stuck?"]),
("editprofile", r"edit (my )?profile|personal (info|details|data)", ["nav-bar | @nav | profile-header(center) | @me | form | @me | button-bar | @go"]),
("settings", r"setting|preferences", ["nav-bar | @nav | profile-header(side) | @me | 2 | list(card) | 3 things of the account, each with an icon | title=Account | switch-list(card) | 3 switches that fit this app | title=Notifications | list(card) | help, terms, log out, each with an icon | title=More | 2"]),
("profile", r"profile|account\b|\bme\b", [
  "nav-bar | @nav | profile-header(side) | @me | list(card) | 4 things of this person that this app keeps, each with an icon | list(card) | addresses, payment, language, help: those that fit, each with an icon | title=Settings | 2 | switch-list(card) | 2 switches | 4",
  "nav-bar | @nav | profile-header(center) | @me | stats | 3 numbers about this person in this app | 2 | list(card) | 5 things of this person that this app keeps, each with an icon"]),
("review", r"write a review|\breview\b|\brate\b|feedback", ["nav-bar | @nav | list(card) | @one | star-input | a question, value 4 | chips(wrap) | 5 short reasons, 2 on | title=What was good? | 2 | field | a comment | kind=area | title=Your words | button-bar | @go"]),
("recipe", r"recipe", ["nav-bar | @nav | hero(cover) | @hero | badges | 3 facts as one short word group each, as in 35 min, 2 portions, easy | checklist | 5 ingredients with their amounts as value | title=Ingredients | steps | 3 steps: title says what to do in 2 to 4 words, text is one sentence | title=Steps | 2 | button-bar | @go"]),
("workout", r"workout|exercise|training", ["nav-bar | @nav | hero(card) | @hero | stats | 3 numbers: minutes, exercises, energy | exercise-list | 4 exercises with their time or repeats as value | button-bar | @go"]),
("quiz", r"quiz|\bquestion\b|practice", ["nav-bar | @nav | steps-bar | where we are, value 3, max 8 | quiz | a real question with 4 answers, one on | button-bar | @go"]),
("lesson", r"lesson|course", ["nav-bar | @nav | video | img, title, length | text | 2 sentences: what one learns | progress | how far this course is | 3 | exercise-list | 4 parts with their length, the first ones on | button-bar | @go"]),
("timer", r"timer|\bfocus\b|breath|meditat|^(\w+ )?session$", ["nav-bar | @nav | timer | what runs as text, the time left as value, like 04:30 | track-list | 3 others with their length | 3 | button(outline) | ends it early, 1 or 2 words"]),
("player", r"player|now playing|listen", ["nav-bar | @nav | player | img, title, artist, value, max | track-list | 3 that come next, with their length | title=Next | 2"]),
("send", r"transfer|send money|\bsend\b", ["nav-bar | @nav | contact | who gets it, with a word about the account as text | amount | the sum, with the balance as text | choice-list(cards) | 2 accounts to pay from, one on | title=From | 2 | keypad | nothing | button-bar | @go"]),
("wallet", r"wallet|balance|\bbank\b|\bcards?\b", ["nav-bar | @nav | balance(brand)! | the money there is, with 3 actions | list | 5 payments: icon, name, day as text, money as value with a minus or a plus | title=Latest", "nav-bar | @nav | bank-card | bank, last 4 digits, name, expiry | quick-actions(circles) | 4 actions, one word each | list(card) | 4 payments: icon, name, day as text, money as value with a minus or a plus | title=Latest"]),
("budget", r"budget|spending|expense", ["nav-bar | @nav | tabs(segment) | week, month, year | 2 | donut(card)! | what the money went to, 4 parts, the total as value | progress(card) | 3 budgets with how far they are | list | 3 payments | title=Latest | 4", "nav-bar | @nav | stat-card(brand)! | what is left this month | bar-chart(card) | money per day of this week | list(card) | 4 payments | title=Latest"]),
("progress", r"\bstats?\b|statistic|progress|insight|report|analytic|activity|trends?", ["nav-bar | @nav | tabs(segment) | week, month, year | bar-chart(card)! | one number per day, with the total as value | stats(cards) | 3 numbers | 2 | list(card) | 3 results with their day | title=Latest | 3", "nav-bar | @nav | tabs(segment) | week, month, year | 2 | progress-ring(card)! | how much of the goal is done | line-chart(card) | how it changed over 6 weeks | stats(cards) | 2 or 4 numbers | 3"]),
("plans", r"\bplans?\b|premium|subscri|upgrade|paywall|pricing", ["nav-bar | @nav | heading(center) | what one gets, in few words | feature-list(checks) | 4 reasons | plans | 2 plans with prices, one on | button-bar | @go"]),
("addresses", r"address", ["nav-bar | @nav | form | @address | switch-list | one switch: use it as the usual address | 2 | button-bar | @go"]),
("add", r"^(add|new|create|log|report)\b|\badd an?\b", [
  "nav-bar | @nav | form | 3 or 4 fields that this needs, with an example in value | chips(wrap) | 4 or 5 kinds to choose from, one on | title=Kind | photo-picker | says what to show | 3 | button-bar | @go",
  "nav-bar | @nav | choice-list(tiles) | 4 kinds with icons, one on | title=What is it? | form | 3 fields that this needs, with an example in value | button-bar | @go"]),
("event", r"\bevent\b", ["nav-bar | @nav | hero(cover) | @hero | details(icons) | day and time, place, price | avatars | who comes | 2 | text | 2 sentences about it | title=About | map(card) | the place | 3 | button-bar | @go"]),
("article", r"article|\bstory\b|\bnews\b", ["nav-bar | @nav | article(full) | topic, title, author with the day, 3 paragraphs"]),
("feed", r"\bfeed\b|community|social", ["nav-bar | @nav | stories | 5 people | 2 | post | a person with the time, a sentence, an img, likes and comments | post | another person with the time, two sentences, likes and comments"]),
("details", r"details?$|\babout\b|\b(doctor|coach|trainer|property|place|trail|hotel|restaurant|class|service|workshop|salon|walker|stay|room|course)\b", [
  "nav-bar | @nav | hero(cover) | @hero | badges | 3 short facts with their values | text | 2 sentences about it | title=About | info-tiles | 4 facts with icons | 2 | review | 2 people with stars and one sentence | 3 | button-bar | @price",
  "nav-bar | @nav | image(wide) | @photo | heading | @hero | details(card) | 4 facts as name and value | list | 3 things that belong to it | 3 | button-bar | @price"]),
("home", r"^(home|today|dashboard|overview|main|start)\b|home ?(page|screen)?$", {
  "shop": [
    "nav-bar | @nav | search-bar | @find | banner(brand)! | the best offer in few words, a button, an img of a product | chips | @cats | 2 | grid(cards) | @grid4 | grid(cards) | @grid4 | 3 | list | @rows4 | 5",
    "nav-bar | @nav | hero(card)! | the best offer: img of a product, title, one line, a button | category-grid(circles) | @kinds | carousel(cards) | @more | grid(cards) | @grid4 | banner(tint) | a second offer in few words | 4",
    "nav-bar | @nav | search-bar | @find | category-grid(circles) | @kinds | 2 | banner(tint)! | the best offer in few words, a button, an img of a product | grid(plain) | @grid4 | carousel(small) | @more | 3 | review | 2 people with stars and one sentence | 5"],
  "booking": [
    "nav-bar | @nav | search-bar | @find | 2 | card(cover)! | the next booking: img, title, day and time as text, a badge | category-grid(circles) | @kinds | list(large) | @rows4 | stats | 2 or 3 numbers | 5",
    "nav-bar | @nav | card(side)! | the next booking: img, title, day and time as text | quick-actions(circles) | 4 shortcuts, one word each | 2 | carousel(cards) | @more | list(separate) | @rows4 | 3 | banner(tint) | one tip or offer | 5"],
  "money": [
    "nav-bar | @nav | balance(brand)! | the money there is, with 3 actions | bar-chart(card) | money per day of this week | 3 | list(card) | 4 payments: icon, name, day as text, money as value with a minus or a plus | title=Latest | progress(card) | 2 goals | 4",
    "nav-bar | @nav | stat-card(brand)! | the number that matters most today | quick-actions(tiles) | 4 shortcuts | list | 5 payments: icon, name, day as text, money as value with a minus or a plus | title=Latest | split-bar(card) | what the money went to | 4"],
  "health": [
    "nav-bar | @nav | progress-ring(card)! | how much of today's goal is done | quick-actions(tiles) | 3 or 4 things to log, with icons | 2 | stats(cards) | 3 numbers of today | checklist(card) | 3 things for today, one on | bar-chart(card) | one number per day of this week | 4",
    "nav-bar | @nav | card(cover)! | what comes next today: img, title, text | stats(cards) | 3 numbers of today | bar-chart(card) | one number per day of this week | list(card) | 3 things for today with their times | 3"],
  "media": [
    "nav-bar | @nav | card(cover)! | what to go on with: img, title, text | carousel(posters) | @more | chips | @cats | 3 | list(large) | @rows4 | grid(plain) | @grid4 | 5",
    "nav-bar | @nav | chips | @cats | hero(card)! | the best of today: img, title, one line, a button | carousel(cards) | @more | list | @rows4 | 3"],
  "": [
    "nav-bar | @nav | card(cover)! | the one thing that matters now: img, title, text, a badge | quick-actions(circles) | 3 or 4 shortcuts, one or two words each | 2 | list(card) | @rows4 | stats(cards) | 3 numbers | 4",
    "nav-bar | @nav | stat-card(brand)! | the number that matters most now, with a line about it | list(separate) | 3 or 4 things for today, with icon, text and value | carousel(small) | @more | 3 | bar-chart(card) | one number per day of this week | 4",
    "nav-bar | @nav | card(side)! | the one thing that matters now: img, title, text | stats(cards) | 3 numbers | 2 | checklist(card) | 4 things for today, one on | list | @rows4 | 4"]}),
]
def cut(text):
    """"nav-bar | @nav | grid(cards) | @grid4" is one string, so that a layout can be read in one line: a new part starts where the name of a component stands."""
    names = known(); out = []
    for b in text.split(" | "):
        if re.sub(r"\(.*|!$", "", b) in names and re.fullmatch(r"[a-z-]+(\([a-z]+\))?!?", b): out.append(b)
        else: out[-1] += " | " + b
    return [part(x) for x in out]
def many(k, W):
    """How many layouts a kind of page has in this app."""
    L = KINDS[k][1] if k in KINDS else []; return len((L.get(W.get("kind") or "") or L[""]) if isinstance(L, dict) else L)
def known():
    if not known.names: known.names = set(C.catalogue()[1])
    return known.names
known.names = set()
KINDS = {k: (re.compile(r, re.I), L) for k, r, L in TABLE}
def says():
    """What a part shows on the pages of the table: for a part that is taken over from a real app."""
    out = {}
    for k in ("home", "progress", "wallet", "budget", "details", "profile", "feed", "timer", "player", "recipe", "workout"):
        L = KINDS[k][1]
        for l in (sum(L.values(), []) if isinstance(L, dict) else L):
            for p in cut(l):
                if p["say"] and not p["bind"]: out.setdefault(p["c"], p["say"])
    return out
class _Says(dict):
    def get(self, k, d=None): self or self.update(says()); return dict.get(self, k, d)
SAYS = _Says()
SHOPLIKE = {"cart", "checkout", "checkout1", "payment", "product", "listing", "orders", "order", "return"}
PLAIN = SHOPLIKE | {"success", "sizes", "filters", "login", "signup", "code", "settings", "editprofile", "addresses", "help", "chat", "messages", "notifications", "track", "search", "saved", "plans", "review", "add", "profile"}   # the app's own drawings do not belong here

def by_name(name):
    n = re.sub(r"\s+", " ", str(name)).strip(); k = next((k for k, (r, _) in KINDS.items() if r.search(n)), "")
    return "listing" if k in ("recipe", "workout", "lesson", "event", "article", "details", "product", "quiz") and re.search(r"(?i)(?<!s)s$", n) and not re.search(r"(?i)(details|news|progress)$", n) else k   # "Recipes" is a list of them
def kinds(screens):
    """What every page of the app is, by its name alone: for the links between them."""
    out = {}
    for s in screens:
        k = by_name(s["name"])
        if k and k not in out: out[k] = s["name"]
    if "checkout" in out and "payment" not in out: out["checkout1"] = out.pop("checkout")
    return out
def kind(llm, s, app, about, screens):
    """The kind of a page. The name usually says it; for other names the model picks one from the list, or none."""
    k = by_name(s["name"]); n = str(s["name"]).lower()
    if re.match(r"(?i)(my|your|past|all) \w+s$", n) and k in ("", "tasks", "details", "booking"): return "orders"
    if k: return k
    L = [x for x in KINDS if x not in ("checkout1", "welcome", "onboarding")]; q = f"App: {app}, {about}\nPage: {s['name']}. {s.get('purpose') or ''}\nOn it: {'; '.join(map(str, s.get('shows') or []))[:500]}\n\nWhich kind of page is this? One of: {', '.join(L)}. Answer other when none is close.\nAnswer with the one word."
    t = llm.text("You sort the pages of phone apps. You answer with one word.", q, None, "", 8, 0).strip().lower(); w = re.sub(r"[^a-z]", "", t)
    return w if w in L and w != "home" else ""

def layout(k, s, app, brand, W, seed=0, tabs=()):
    """The parts of this page, for this app, this slider and this plan. -> (parts shown, parts in reserve for a page that comes out empty)"""
    L = KINDS[k][1]; shop = WD.shop(W)
    if isinstance(L, dict): L = L.get(W.get("kind") or "", None) or L[""]
    n = int(hashlib.sha1(f"{app}{brand.get('primary')}{brand.get('hfont')}".encode()).hexdigest(), 16) + seed; P = cut(L[n % len(L)]); lvl = C.level(brand); words = " ".join([s["name"], s.get("purpose") or "", *map(str, s.get("shows") or [])]).lower(); near = words + " " + str(W.get("about", "")).lower()
    def fits(p):
        w = p["when"]
        if w == "=shop": return shop
        if w == "=noshop": return not shop
        if w == "=noTabs": return s["name"] not in tabs
        if w[:1] == "!": return not re.search(w[1:], near, re.I)
        return not w or bool(re.search(w, near, re.I))
    P = [p for p in P if fits(p)]; return [p for p in P if p["lvl"] <= max(lvl, 1) and (p["lvl"] <= 3 or lvl > 3)], [p for p in P if p["lvl"] > lvl]

BODY_NO = {"heading", "text", "spacer", "divider", "nav-bar", "tab-bar", "button-bar", "button", "breadcrumbs", "page-dots", "keyboard", "skeleton", "loading", "box", "toast", "tooltip", "dialog", "sheet", "action-sheet", "side-menu", "menu", "fab-menu", "offline", "empty", "logo", "link", "chat-input"}
def choose(llm, q, brand, own=()):
    """A page of a kind nobody knows: first only which parts it has, then they are filled like any other page."""
    cat, zone = C.catalogue(); n = {1: 2, 2: 3, 4: 5, 5: 6}.get(C.level(brand), 4); seen = []
    ask = q + f"\n\nFirst only choose. Which {n} components show this page best, the most important first? Take different kinds, and those that are made for what this page is about. Only their names, one per line, no bars and no buttons."
    t = llm.text(C.HOW + cat + C.EXAMPLES, ask, C.WRITER, "", 60, .2, until=lambda t: t.count("\n") >= n + 1, keep="kit"); ok = known() | {o["c"] for o in own}
    for w in re.findall(r"[a-z][a-z-]+", t.lower()):
        w = C.NAMES.get(w, w)
        if w in ok and w not in BODY_NO and w not in seen and zone.get(w, "body") == "body": seen.append(w)
    if len(seen) < 2: seen = [*seen, *(x for x in ("card", "list", "stats") if x not in seen)][:3]
    return [part("nav-bar | @nav"), *(part(f"{c} | what fits here from \"Must show\"") for c in seen[:n]), part("button-bar | @go")]

def plain(d):
    """For the model a picture is only its words."""
    return {k: v["q"] if k == "img" and isinstance(v, dict) else [plain(i) if isinstance(i, dict) else i for i in v] if isinstance(v, list) else v for k, v in d.items()}
def pictured(d, W):
    """A picture of one of the things is the photo that this thing has everywhere."""
    T = W.get("things") or []
    def f(x):
        if not isinstance(x, dict): return x
        x = {k: [f(i) for i in v] if isinstance(v, list) else v for k, v in x.items()}; q = x.get("img")
        if isinstance(q, str) and q:
            n = str(x.get("title") or "").lower(); t = next((y for y in T if WD.short(y, W).lower() == n), None) or next((y for y in T if y["img"].lower() == q.lower()), None) or next((y for y in T if y["name"].lower() in q.lower()), None)
            if t: x["img"] = WD.IMG(t)
        return x
    return f(d)
PEOPLE = {"contact", "avatars", "stories", "post", "profile-header", "review", "chat", "notifications", "timeline"}
def settled(out):
    """No page is shown with empty picture frames: a photo that fits, or else the same part with icons. With a Pexels key the interface finds a real photo of everything, so the frames stay for it."""
    import pics
    if pics.config().get("pexels"): return out
    used = {x["img"].get("src") for _, d in out for x in [d, *(d.get("items") or [])] if isinstance(x, dict) and isinstance(x.get("img"), dict)}; bare = lambda x: isinstance(x, dict) and isinstance(x.get("img"), str) and x["img"].strip()
    def find(q, scene=False):
        g = next((g for g in pics.local(q, 9) if g["src"] not in used), None) or (pics.topic(q, {u.split("/")[-1][:-4] for u in used if u}) if scene else None)
        if g: used.add(g["src"]); return {"q": q, **{k: v for k, v in g.items() if k != "near"}}
    R = []
    for p, d in out:
        c = d["c"]; I = [i for i in d.get("items") or [] if isinstance(i, dict)] if isinstance(d.get("items"), list) else []
        if c in PEOPLE or p.get("own"): R.append((p, d)); continue
        d = {**d}
        if bare(d):
            g = find(d["img"], True)
            if g: d["img"] = g
            elif c == "image": continue
            elif c != "product":
                q = d.pop("img")
                if c == "card": d["v"] = "brand" if d.get("v") in ("cover", "brand") else "plain"; d.setdefault("icon", q.split()[-1])
                elif c == "hero": d["v"] = "color"
        for i in I:
            if bare(i) and (g := find(i["img"])): i["img"] = g
        gone = [i for i in I if bare(i)]
        if gone and (c in ("list", "category-grid") and len(gone) * 2 >= len(I) or c in ("grid", "carousel") and len(gone) * 2 > len(I)):
            for i in I: q = i.pop("img", ""); i["icon"] = i.get("icon") or (q.get("q", "") if isinstance(q, dict) else str(q))
            if c in ("grid", "carousel"): d["c"] = "list"; d["v"] = "separate"
            elif c == "list" and d.get("v") == "large": d["v"] = "separate"
            elif d.get("v") == "circles": d["v"] = "icons"
        elif gone and c in ("list", "category-grid"):
            for i in gone: q = i.pop("img"); i["icon"] = q
        R.append((p, d))
    return R
# ---- filling
J = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))
OPTIONAL = {"product", "stat-card", "balance", "nav-bar", "search-bar", "card", "hero", "banner", "map", "calendar", "photo-picker", "profile-header", "coupon", "player", "timer", "streak", "tracker", "stories", "post", "ticket", "social-login", "calendar", "article"}
def lacks(d, c):
    """What a part needs before it can stand on a page: rows for a list, a title for a card. -> True when it would look unfinished"""
    cat = C.catalogue()[0]; m = re.search(r"^" + re.escape(c) + r"\((.*?)\)(?= v:| [a-z0-9A-Z])", cat, re.M); f = m[1] if m else ""
    I = [i for i in d.get("items") or [] if isinstance(i, dict) and any(i.get(k) not in (None, "") for k in ("title", "value", "text", "img", "icon"))] if isinstance(d.get("items"), list) else []
    if "items[" in f and c not in OPTIONAL: return len(I) < 2 and c not in ("switch-list", "progress", "notifications", "agenda", "files", "reactions") or not I
    if c in ("button-row", "link", "keypad", "map", "social-login", "divider", "calendar"): return False
    return not any(d.get(k) not in (None, "") for k in ("title", "value", "text", "img", "from", "lines", "user", "hint"))
def alone(k, screens):
    """Address and payment stand on one page when there is no other page for the payment."""
    return "checkout1" if k == "checkout" and "payment" not in {by_name(x["name"]) for x in screens} else k
def led(P, o):
    """The app's own main part takes the place that is kept for it, or the first one under the header."""
    at = next((n for n, p in enumerate(P) if p["lead"]), 1 if P and P[0]["c"] == "nav-bar" else 0); new = {**part("card"), "c": o["c"], "say": o.get("use") or o.get("shows") or o.get("title") or "", "own": o}; return P[:at] + [new] + P[at + (1 if at < len(P) and P[at]["lead"] else 0):]
PICKED = {"nav-bar", "list", "grid", "cart-list", "price-summary", "chips", "tabs", "choice-list", "carousel", "search-bar", "stats", "form", "accordion", "time-slots", "date-strip", "calendar"}
def looks(P, brand):
    """A look that the person chose for a component counts more than the one of the structure."""
    pick = brand.get("pick") or {}; return [{**p, "v": ""} if p["c"] in PICKED and pick.get(p["c"]) and p["bind"] not in ("deliver", "one") else {**p, "v": p["v"] or "plain"} if p["bind"] in ("deliver", "one") else p for p in P]
BAD = {"overlap", "clipped_right", "overflow_x", "text_cut"}
def broken(issues, F):
    """The parts that a measured fault stands in. -> {number of the part: kind of fault}"""
    out = {}
    for i in issues:
        if i.get("severity") != "major" or i.get("kind") not in BAD: continue
        w = re.search(r'"(.*?)"?$', i.get("element") or ""); w = w[1].strip().rstrip("….")[:18].lower() if w else ""
        n = next((n for n, (_, d) in enumerate(F) if len(w) > 3 and w in J(d).lower() and d["c"] not in ("nav-bar", "button-bar")), None)
        if n is not None: out[n] = i["kind"]
    return out
def mended(F, bad):
    """A part that does not fit: first without its special look, then without it when the page can do so."""
    out = []
    for n, (p, d) in enumerate(F):
        if n not in bad: out.append((p, d))
        elif d.get("v") and not p.get("own"): out.append((p, {k: v for k, v in d.items() if k != "v"}))
        elif p["lvl"] > 1 or p.get("own"): continue
        else: out.append((p, d))
    return out
def fill(llm, q, P, W, s, ctx, on=None, own=(), tries=(.35, .7), have=()):
    """The parts one after the other. What the app knows it writes itself; the rest is asked for one part at a time, so no part can be skipped. -> [(slot, component)]"""
    cat = C.HOW + C.catalogue()[0] + C.EXAMPLES; ask = q + f"\n\nWrite exactly these {len(P)} components, in this order, one JSON object per line, nothing else:\n" + "\n".join(f"{n + 1}. {p['c']}: {p['say'] or WD.WANT.get(p['bind'], 'what fits here')}" + ("".join(f", {k} \"{v}\"" for k, v in p["fix"].items()) if p["fix"] else "") for n, p in enumerate(P)); out = []; lines = [J(d) for d in have]; seen = {"at": 4} if have else {}
    for p in P:
        d = WD.bind(p, W, s, ctx, seen, llm=lambda pre, n=40: title(llm, cat, ask, lines, pre, n)) if p["bind"] else None
        if d == WD.SKIP: continue
        if d is None:
            head = J({"c": p["c"], **({"v": p["v"]} if p["v"] else {}), **p["fix"]})[:-1] + ',"'; rows = re.search(r"^" + re.escape(p["c"]) + r"\([^)]*?items\[(\w+)", C.catalogue()[0], re.M)
            for n, t in enumerate(tries):
                pre = head + (f'items":[{{"{rows[1]}":"' if n and rows else "")   # the second time it starts inside the first row
                done = "\n".join(lines) + ("\n" if lines else ""); a = llm.text(cat, ask, C.WRITER, done + pre, 460, t, until=lambda x: "\n" in x, keep="page"); d = C.line(a[len(done):].split("\n")[0]) or {}
                d = C.own_words([d], q)[0] if d else {"c": p["c"]}; d["c"] = p["c"]; d.pop("v", None); d.update(p["fix"])
                if p["v"]: d["v"] = p["v"]
                if p.get("own"): d = owned(d, p["own"])
                if p.get("own") or not lacks(d, p["c"]): break
            else:
                print("  left out:", ctx["me"], p["c"], a[len(done):][:160], flush=True)
                if p["c"] not in ("nav-bar", "button-bar", "chat-input"): continue   # better without it than unfinished
        if d.get("v") == "tiles" and p["c"] == "quick-actions" and len(d.get("items") or []) % 2 and len(d["items"]) > 2: d["items"] = d["items"][:-1]
        if p["c"] in ("category-grid", "info-tiles") and isinstance(d.get("items"), list) and len(d["items"]) > 2: d["items"] = d["items"][:4 if p["c"] == "category-grid" and len(d["items"]) < 8 else len(d["items"]) // 2 * 2]   # whole rows
        if p["c"] == "review": starred(d)
        if p["c"] == "timer" and not re.search(r"[1-9]", str(d.get("value") or "")): d["value"] = "04:30"; d.pop("max", None)   # it runs: a clock at zero shows nothing
        if p["c"] == "chips" and ctx["kind"] == "reminder" and isinstance(d.get("items"), list):   # every day or on weekdays, not both
            first = next((n for n, i in enumerate(d["items"]) if isinstance(i, dict) and i.get("on")), 0); d["items"] = [{**{a: v for a, v in i.items() if a != "on"}, **({"on": True} if n == first else {})} if isinstance(i, dict) else i for n, i in enumerate(d["items"])]
        lines.append(J(plain(d))); out.append((p, pictured(d, W)))
        if on: on([x for _, x in out])
    return settled(out)
def starred(d):
    """Somebody who says something gives stars too: words or a date in this place, or nothing, would show five empty ones."""
    for n, i in enumerate(d.get("items") if isinstance(d.get("items"), list) else []):
        if isinstance(i, dict) and not (0 < (WD.num(i.get("value")) or 0) <= 5 and re.fullmatch(r"\s*[1-5]([.,]\d+)?\s*(/\s*5|stars?|★)?\s*", str(i.get("value")))): i["value"] = "5" if n % 3 != 1 else "4"
    return d
def owned(d, o):
    """The app's own part shows all its places filled: what the model left out comes from the part itself."""
    demo = json.loads(json.dumps(o.get("demo") or {})); I = d.get("items") if isinstance(d.get("items"), list) else []; J = demo.get("items") or []; ok = len(I) >= min(2, len(J)) and all(isinstance(i, dict) and set(J[0]) - {"to", "on"} <= {k for k, v in i.items() if v not in (None, "")} for i in I) if J else True
    return {**demo, **{k: v for k, v in d.items() if v not in (None, "") and k != "items"}, **({"items": (I if ok else J)[:len(J)]} if J else {})}
def title(llm, cat, ask, lines, pre, n):
    """Only a few words from the model, up to the closing quotation mark."""
    done = "\n".join(lines) + ("\n" if lines else ""); a = llm.text(cat, ask, C.WRITER, done + pre, n, .3, until=lambda x: '"' in x, keep="page"); return a[len(done) + len(pre):].split('"')[0].strip()
