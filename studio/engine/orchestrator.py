"""The director: turns one thing you do into a queue of small steps, and reports every step and result as an event.
Results are plain actions on the project (set screen, add screen, set plan), the same ones the interface uses."""
from html import escape as html_text, unescape as html_un
import base64, json, os, queue, re, tempfile, threading, time, traceback, uuid
import pc; from drawn import named
import agents as A, sources as SR, browser as BR, compose as C, dz_html as H, exact as X, hands as HD, links as K, llm as M, local as LO, mind as MI, made as MD, parts as PT, taste as TA, thinker as TH, walk as W, wishes as WI, craft as CR, pages as PG, world as WD, examples as EX, skillset as SK, review as RV, free as F, pics as PI, spot as SP
HERE = os.path.dirname(os.path.abspath(__file__)); LUC = json.loads(re.search(r"LUCIDE=(\{.*\});", open(os.path.join(HERE, "js", "lucide.js")).read(), re.S).group(1))
TABI = [("home", "home|today|feed|dashboard|overview"), ("search", "search|explore|discover|find|browse"), ("heart", "saved|favou?rite|wish|like"), ("calendar", "trip|booking|schedule|calendar|plan"), ("chart-bar", "activity|stat|progress|insight|report|history"), ("user", "profile|account|me$|you$|coach|trainer|client"), ("settings", "setting"),
        ("cart", "cart|basket"), ("package", "orders?$"), ("bag", "shop|bag|store"), ("chat", "chat|message|inbox|support"), ("bell", "alert|notif|remind|alarm"), ("wallet", "wallet|money|pay|budget|balance"), ("credit-card", "card"), ("map-pin", "map|near|place|walk|route|spots?$|beach|stops?$"), ("book", "read|library|book|learn|recipe"), ("music", "music|song|listen"), ("fitness", "work ?out|train|exercise"), ("wrench", "repair|fix"), ("plus", "add|new|create|log"),
        ("users", "mate|friend|famil|team|people|member|group|crew|club"), ("document", "cost|expense|bill|receipt|spend|invoice|notes?$"), ("check-circle", "settle|done|habit|check"), ("leaf", "plant|garden|starter|grow"), ("flame", "bake|cook|streak|kitchen"), ("timer", "timer|session|practi|focus"), ("list", "list|task|step|all |lines$"), ("tag", "deal|offer|price")]
LUC_OF = lambda k: LUC.get({"package": "bag", "wrench": "settings"}.get(k, k)) or LUC["grid"]
tab_icon = lambda n: next((i for i, r in TABI if re.search(rf"\b(?:{r})", n, re.I)), "grid")

class Studio:
    def __init__(self):
        self.llm = M.make(); self.c = BR.Compiler(); self.q = queue.Queue(); self.events = []; self.frame = {}; self.cv = threading.Condition(); self.job = None; self.waiting = []; self.cancelled = set()
        self.llm.tap = self.tap; self.llm.wait = lambda: self.emit("step", label="Waiting for another model job on this Mac to finish", phase=self.at_step); self.quiet = False; self.t_tap = 0; self.k_tap = 0; self.at_step = ""
        self.used = time.time(); threading.Thread(target=self._work, daemon=True).start(); threading.Thread(target=self._rest, daemon=True).start()
    # ---- events
    made_here = []   # components made during this job: a page that is improved afterwards still needs them
    def emit(self, type, **k):
        if type == "own": self.made_here = [*self.made_here, k["part"]]
        with self.cv:
            if type in FRAMES:   # a half-written answer replaces the one before it, so they do not pile up in memory
                i = self.frame.pop(type, None)
                if i is not None: self.events[i] = {"n": i + 1, "type": "gone"}
                if not k.get("done"): self.frame[type] = len(self.events)
            self.events.append({"n": len(self.events) + 1, "type": type, "job": self.job["id"] if self.job else None, "project": self.job["project"] if self.job else None, **k}); self.cv.notify_all()
    def tap(self, text, done, seconds, role):
        """Everything the model writes, while it writes it. Thoughts are told apart: they have an event of their own."""
        if self.quiet or not self.job or threading.current_thread() is self.back: return
        if not done and time.time() - self.t_tap < .6: return
        self.t_tap = time.time(); self.emit("write", k=self.k_tap, text=text[-9000:], done=done, seconds=round(seconds, 1), role=role or "writer", at=self.at_step)
        if done: self.k_tap += 1
    def step(self, label, **k):
        now = time.time(); last, self.t_step = getattr(self, "t_step", now), now; st = getattr(self.llm, "stats", None) or []; print(f"  +{now - last:.0f}s", label, st[-1] if st else "", flush=True); self.at_step = k.get("phase") or ""; self.emit("step", label=label, **k)   # the log shows how long the step before this one took
    def submit(self, kind, data, project=None):
        j = {"id": uuid.uuid4().hex[:8], "kind": kind, "data": data, "project": project}; self.waiting.append(j["id"]); self.q.put(j); return j["id"]
    def cancel(self, jid=None):
        if jid and jid in self.waiting and not (self.job and self.job["id"] == jid): self.cancelled.add(jid); return
        if self.job: self.llm.stop.set()
    def _rest(self):
        """Give the 6 GB back when nothing happens for ten minutes, or when another model job on this Mac needs it."""
        while True:
            time.sleep(4)
            if getattr(self.llm, "model", None) is None or not hasattr(self.llm, "unload") or self.job or self.waiting: continue
            if time.time() - self.used > 600 or time.time() - self.used > 5 and M.wanted() or time.time() % 16 < 4 and M.busy_elsewhere():
                with self.llm.lock:
                    if not self.job: self.llm.unload()
    def _work(self):
        while True:
            j = self.q.get()
            if j["id"] in self.waiting: self.waiting.remove(j["id"])
            self.job = j
            if j["id"] in self.cancelled: self.emit("done", ok=False, stopped=True); self.job = None; continue
            self.llm.stop.clear(); self.quiet = False; self.k_tap = 0; self.made_here = []; t = time.time(); self.emit("start", kind=j["kind"])
            try:
                data = dict(j["data"]); self.private = bool(data.pop("private", False)); self.world = data.pop("world", None); self.examples = data.pop("examples", None) or []; like = self.world and self.world.get("things")
                if like and "facts" in data and j["kind"] in ("edit", "part", "read", "picture", "real"): data["facts"] = [*(data["facts"] or []), WD.brief(self.world)]   # a wish gets the same names and prices
                r = getattr(self, "do_" + j["kind"])(**data) or {}; self.emit("done", ok=True, seconds=round(time.time() - t), **r)
            except M.Stopped: self.emit("done", ok=False, stopped=True)
            except (Say, BR.Offline) as e: self.emit("done", ok=False, error=str(e), **({"wider": True} if isinstance(e, Outside) else {}))
            except Exception as e: traceback.print_exc(); self.emit("done", ok=False, error="Something went wrong in this step. " + str(e)[:160])
            self.job = None; self.used = time.time()
    # ---- the agent thinks first
    def think(self, app, about, sid, me, ask, ctx, screens, parts=(), sel=(), new=False, facts=(), fence=False):
        """-> (the thought, lines for the step that makes the change). ctx comes from the interface: {past, seen: [{name, html}], by, calls}; without it nothing is thought."""
        if ctx is None: return {}, ""
        self.step("Thinking about the screen" if new else "Thinking about the request", screen=sid, phase="think"); seen = []; full = {}
        for n, s in enumerate((ctx.get("seen") or [])[:2]):
            P = []; html = s.get("html") or ""
            if 'class="m kit' in html:
                for i, d in enumerate(self.c.read(html)["list"]): k = "abc"[n] + str(i + 1); P.append((k, LO.line1(d))); full[k] = (s["name"], LO.dump(d)[:1500])
            elif 'class="m' in html:
                b = dedupe(html)
                for i, (pid, w) in enumerate(globals()["parts"](b)): k = "abc"[n] + str(i + 1); P.append((k, w)); a = H.find_part(inner(b), pid); full[k] = (s["name"], X.look(clean(inner(b)[a[0]:a[1]])) if a else w)
            if P: seen.append({"name": s["name"], "parts": P}); self.emit("asked", screen=sid, name=s["name"], count=len(P))
        t = [0.0]
        def on(x):
            if time.time() - t[0] > .35: t[0] = time.time(); self.emit("think", screen=sid, **MI.spoken(x))
        self.quiet = True
        try: m = MI.think(self.llm, app, about, me, ask, parts, sel, ctx.get("past") or [], seen, [x["name"] for x in screens if x["id"] != sid], ctx.get("by") or "", new, ctx.get("calls", True), facts, on, ctx.get("log") or [], ctx.get("memory") or "")
        finally: self.quiet = False
        self.emit("think", screen=sid, done=True, **{k: m[k] for k in MI.KEYS}); ids = {x["name"]: x["id"] for x in screens}
        for c in m["call"]: self.emit("call", screen=sid, to=ids[c["screen"]], ask=c["ask"], named=c["named"])
        L = [k for k in m["look"] if k in full] or ([k for k in full if any(w in ask.lower() and w in dict(p for s in seen for p in s["parts"])[k].lower() for w in ("header", "bar", "card", "list", "button", "chart"))][:1])
        ref = "".join(f'\nFrom the screen "{full[k][0]}", as an example of the look only. Keep your own words, numbers and structure:\n{full[k][1]}' for k in (L[:1] if fence else L))
        return m, MI.plan(m, ref)
    def checked(self, sid, issues, kept=(), taps=None, missing=(), sure=False):
        """What the measurements said, in the words of the measurements."""
        self.emit("check", screen=sid, bad=list(dict.fromkeys(told(i) for i in issues if i["severity"] == "major" and (sure or not unsure(i))))[:4], small=sum(i["severity"] != "major" for i in issues), kept=list(dict.fromkeys(kept)), taps=taps, missing=[m["name"] or m["text"] for m in missing][:6])
    # ---- shared pieces
    def tokens(self, brand): return self.c.b.eval(BR._js(BR.DESIGN) + f"\nsystem({json.dumps(brand)}).t", "<p></p>")
    def live(self, sid):
        last = [0.0]
        def on(text):
            if time.time() - last[0] > .7: last[0] = time.time(); self.emit("live", screen=sid, html=text)
        return on
    def tabbar(self, tabs, me, t, screens):
        ids = {s["name"]: s["id"] for s in screens}
        it = "".join(f'<div data-to="{ids.get(n, "")}" class="flex-1 min-w-0 flex flex-col items-center gap-1 text-[12px] font-semibold text-[{t["link"] if n == me else t["muted"]}]"><svg viewBox="0 0 24 24" class="w-6 h-6" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" data-icon="{tab_icon(n)}">{LUC_OF(tab_icon(n))}</svg><span class="max-w-full px-1 truncate">{html_text(n)}</span></div>' for n in tabs)
        return f'\n<nav data-part="tab-bar" class="absolute bottom-0 left-0 w-full flex items-start pt-2 h-[78px] bg-[{t["surface"]}] border-t border-[{t["line"]}]">{it}</nav>'
    def finish(self, page, brand, sid, app, screens, nxt, first=False, meta=None, top=False):
        """compile -> link -> measure. `screens`: [{id,name,about}]"""
        r = self.c.compile(page, brand, sid, prev=meta, top=top); r["html"] = self.icons(r["html"]); ln, left = K.rules(r["taps"], screens, sid, nxt, first); known = {}
        # our own tab bar says where each tab goes
        own = {int(re.search(r'data-i="(\d+)"', m).group(1)): re.search(r'data-to="([^"]*)"', m).group(1) for m in re.findall(r'<div[^>]*\bdata-to="[^>]*>', r["html"]) if 'data-i=' in m}
        ln.update({i: {"do": "here"} if to == sid else {"do": "go", "to": to, "tr": "none"} for i, to in own.items() if to}); left = [t for t in left if t["i"] not in own]
        if meta is not None:   # keep every tap that was already decided
            known = {int(i) for i in re.findall(r'<[^>]*\bdata-i="(\d+)"[^>]*\bdata-(?:go|toggle|pick|ok)\b', r["html"])}
            ln = {i: l for i, l in ln.items() if i not in known}; left = [t for t in left if t["i"] not in known]
        if left and len(screens) > 1: ln.update(K.ask_model(self.llm, app, left, screens, sid, nxt))
        if top:   # a screen from the tab bar, or the first one, has nothing to go back to
            for t in r["taps"]:
                if t["kind"] == "icon" and t["y"] < 120 and t["x"] < 60 and re.search(r'data-icon="(chevron|arrow)-left"', (lambda a: r["html"][a[0]:a[1]] if a else "")(H.find_part(r["html"], t["i"]))): a = H.find_part(r["html"], t["i"]); r["html"] = r["html"][:a[0]] + r["html"][a[1]:]; ln.pop(t["i"], None)
        html = K.apply(r["html"], ln); au = self.c.audit(html, brand); miss = [{"text": next((t["text"] for t in r["taps"] if t["i"] == i), ""), "name": l.get("name", "")} for i, l in ln.items() if l["do"] == "missing"]
        if meta is None: self.checked(sid, au["issues"], (), len(r["taps"]), miss)
        return {"html": html, "meta": r["meta"], "issues": au["issues"], "taps": len(r["taps"]), "missing": miss}
    def icons(self, html):
        """Small drawings whose label is not in our word list: the model picks a library icon by name. Redrawing them by hand is what it does badly."""
        asks = list(dict.fromkeys(re.findall(r'data-ask="([^"]*)"', html)))[:12]; pick = A.icons(self.llm, asks, [n for n in LUC if not re.match(r"chevron|arrow|close|menu|more|check|minus", n)]) if asks else {}
        def f(m):
            n = pick.get(m.group(3)); head = m.group(1) + m.group(4)
            if not n: return m.group(0).replace(f' data-ask="{m.group(3)}"', "")
            keep = " ".join(re.findall(r'(?:class|style|data-i|width|height)="[^"]*"', head)); return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" data-icon="{n}" {keep}>{LUC[n]}</svg>'
        return re.sub(r'<svg([^>]*?)( data-ask="([^"]*)")([^>]*)>.*?</svg>', f, html, flags=re.S)
    def build(self, app, about, s, facts, tabs, screens, nxt, brand, speed, sid, first=False, extra=""):
        """Phase 0 result: the designer draws best from ONE dense brief in the form it was trained on, in one pass.
        Plans in the prompt and section-by-section writing both lost to that, so planning ends in a brief and the checks come after."""
        after = next((x["name"] for x in screens if x["id"] == nxt), ""); top = s["name"] in tabs or first; t = self.tokens(brand); dark = bool(brand.get("dark"))
        if speed == "sketch": brief = A.plain_brief(app, about, s, top, dark)
        else: self.step(f"Writing the brief for {s['name']}", screen=sid, phase="plan"); brief = A.write_brief(self.llm, app, about, s, facts, top, dark, nxt=after, extra=extra)
        def draft(n, of):
            self.step(f"Drawing {s['name']}" + (f", version {n} of {of}" if of > 1 else ""), screen=sid, phase="draw"); ask = brief + A.look_line(t, dark) + LO.system_note(brand); page = ""
            for temp in ((None, .8) if n == 1 else (.8, .8)):
                page = A.build_direct(self.llm, ask, on=self.live(sid), **({"temp": temp} if temp else {}))
                if re.search(r"<body", page) and len(re.sub(r"<[^>]+>|\s", "", page.split("<body")[-1])) >= 40: break
            if s["name"] in tabs: page = self.with_tabs(page, tabs, s["name"], t, screens)
            self.step(f"Checking {s['name']} and linking its taps", screen=sid, phase="check"); return self.finish(page, brand, sid, app, screens, nxt, first, top=top)
        # Phase 0 result: the model cannot tell a broken screen from a good one by looking, so "deep" draws twice and measurements decide
        of = 2 if speed == "deep" else 1; r = min((draft(n + 1, of) for n in range(of)), key=lambda x: (self.score(x["issues"]), sum(i["kind"] == "empty_gap" for i in x["issues"])))
        if speed != "sketch":
            r = self.repair(r, brand, sid, app, screens, nxt, 1 if speed == "standard" else 3)
            # still visibly broken: one fresh drawing, and the one that measures better stays
            if any(i["severity"] == "major" for i in r["issues"]): r = min(r, self.repair(draft(2, 2), brand, sid, app, screens, nxt, 1), key=lambda x: self.score(x["issues"]))
        r["brief"] = brief; return r
    def with_tabs(self, page, tabs, me, t, screens):
        i = page.rfind("</body>"); bar = self.tabbar(tabs, me, t, screens); return page[:i] + bar + page[i:] if i > 0 else page + bar
    def score(self, issues): return sum(3 if i["severity"] == "major" else 1 for i in issues if i["kind"] not in ("empty_gap", "small_target"))
    def repair(self, r, brand, sid, app, screens, nxt, rounds, brief=None):
        """Fix the worst measured problem in its own part only; keep the change only if the measurements improve."""
        for n in range(rounds):
            bad = [i for i in r["issues"] if i["severity"] == "major" and i.get("element") and i["kind"] in ("clipped_right", "text_cut", "overlap", "overflow_x", "low_contrast")]; asks = [(re.search(r'"(.*?)"?$', i["element"]).group(1)[:24], i["problem"]) for i in bad[:1]]
            if not asks and brief:
                self.step("Looking at the result", screen=sid, phase="look"); png = pc.temp(f"dizzy-{os.getpid()}.png"); self.c.picture(r["html"], brand, png); v = A.critique(self.llm, brief, crops(png)) or []; os.unlink(png)
                asks = [(str(i.get("element", ""))[:24], f"{i.get('problem','')} Fix: {i.get('fix','')}") for i in v if i.get("severity") == "major"][:1]
            if not asks: break
            i = locate(r["html"], asks[0][0])
            if not i: break
            self.step("Fixing one part", screen=sid, phase="fix"); new = self.change(r["html"], r["meta"], i, "Fix this problem without changing anything else: " + asks[0][1], brand, sid, app, screens, nxt)
            if not new or self.score(new["issues"]) > self.score(r["issues"]) or (not brief and self.score(new["issues"]) == self.score(r["issues"])): break
            r = new
        return r
    def change(self, html, meta, i, ask, brand, sid, app, screens, nxt, on=None, how=None, more=""):
        """Rewrite one element. Everything outside it stays byte for byte the same: only this element is taken from the new page.
        how "after" or "before": the element stays too, and only what was added next to it is taken."""
        body = inner(html); at = H.find_part(body, i)
        if not at: return None
        s, e = at; old = body[s:e]; t = self.tokens(brand); own = ask; ask = f"Keep this block exactly as it is, wrap it in one <div>, and add a new block directly {how} it: {ask}" if how else ask; ask += more; new = A.fix_part(self.llm, clean(old), ask, A.system_text(t, brand.get("dark")) + ("\n" + brand["spec"] if brand.get("spec") else "") + LO.system_note(brand), on=on)
        if new and not how and X.line(old) and not X.line(new) and not X.MORE.search(own): new = A.fix_part(self.llm, clean(old), own + ". This is one line of text: give back this one element, with nothing inside it but its words.", A.system_text(t, brand.get("dark")), on=on); new = new if new and X.line(new) else None
        if new and not how: new = X.on_ground(X.keep_words(new, old, own), old, own)
        if new: new = re.sub(r'(class="[^"]*)(?<![\w-])(?:fixed|sticky)(?![\w-])', r"\1relative", named(new)) if not re.search(r'(?<![\w-])(fixed|sticky)(?![\w-])', old[:old.index(">")]) else named(new)   # icons, photos and maps by name become drawings, and nothing hangs over the edge of the phone
        if not new or len(re.sub(r"<[^>]+>|\s", "", new)) == 0 and len(re.sub(r"<[^>]+>|\s", "", old)) > 0: return None
        new = re.sub(r"\sdata-(i|go|tr|toggle|pick|on|ok|miss|k|m)(=\"[^\"]*\")?", "", new); new = carry(old, new); new = re.sub(r'^\s*<([\w-]+)', rf'<\1 data-i="{i}"', re.sub(r'\sdata-i="[^"]*"', '', new, count=1) if re.match(r'\s*<[^>]*\sdata-i=', new) else new, count=1); page = wrap(body[:s] + new + body[e:], meta, brand); r = self.finish(page, brand, sid, app, screens, nxt, meta=meta); r["html"] = LO.graft(html, r["html"], i, how)
        if not r["html"]: return None
        r["issues"] = self.c.audit(r["html"], brand)["issues"]; r["before"] = old; self.checked(sid, r["issues"], sure=not re.search(r"<img|url\(|data-ph", new)); return r
    # ---- screens made of library components
    def kit_screen(self, L, brand, sid, screens, old=(), facts=(), ask=""):
        """Components -> held to the design system, drawn and measured. What was already on the screen (old) is not touched."""
        L, kept = self.c.hold(L, brand, screens, old, facts, ask)
        if not L: raise Say("Nothing in the answer fits the design system. Try other words.")
        html = self.c.draw(L, brand, sid, screens); au = self.c.audit(html, brand)
        # words on a picture stand on a dark shade that the measurement does not see
        over = [plain_text(html[slice(*H.element_at(html, m.start()))]) for m in re.finditer(r'<div class="[^"]*\bonim\b[^>]*>', html)]
        au["issues"] = [i for i in au["issues"] if not (i["kind"] == "low_contrast" and any((re.search(r'"(.*?)"?$', i.get("element") or "") or [0, "\0"])[1][:20] in o for o in over))]
        miss = list(dict.fromkeys(html_un(m) for m in re.findall(r'data-miss="([^"]+)"', html)))
        self.checked(sid, au["issues"], kept, None, [{"name": m, "text": m} for m in miss]); return {"kept": kept, "html": html, "meta": {"kit": True, "status": "light" if brand.get("dark") else "dark"}, "issues": au["issues"], "missing": [{"text": m, "name": m} for m in miss]}
    def shaped(self, app, about, need, brand):
        """A living shape that can carry this part, filled for it. It needs no drawing by a model, so it is always clean. -> the part, or None"""
        try: L = MD.tidy(self.llm.json(MD.SYS, MD.one_ask(app, about, need), None, 700), app)
        except M.Stopped: raise
        except Exception: return None
        if not L: return None
        o = L[0]; have = {x["c"]: x for x in brand.get("own") or []}; o["title"] = need["name"][:1].upper() + need["name"][1:]; base = o["c"] = "own-" + (re.sub(r"[^a-z0-9]+", "-", need["name"].lower()).strip("-")[:34] or "part"); k = 2
        o.update(next(({"ground": x["ground"], "ink": x["ink"]} for x in have.values() if x.get("shape") and x.get("ground") and x.get("ink")), {}))   # drawn like the others in this app
        while o["c"] in have: o["c"] = f"{base}-{k}"; k += 1
        return None if self.c.try_part(o, brand) else o
    def crafted(self, app, about, more="", brand=None, own=(), sid=None, kinds=None):
        """The few components that carry this app, written new by the model on this Mac: the main thing, the rows, the next step (craft.py). -> the parts that came out well"""
        brand = {**(brand or {}), "kit": True}; own = list(own); need = set(kinds or CR.KINDS) - {o.get("kind") for o in own}; out = []
        if not need or brand.get("draw") == "free": return out   # pages drawn freely bring their own parts
        idea = str(brand.get("say") or more or ""); q = CR.want_ask(app, about, more or idea); good = lambda t: (lambda L: L if len(L) == 3 else None)(CR.tidy(A.mend(t)))
        W, who = self.online("Deciding which components this app needs", q, CR.WANT_SYS, 5000, None, good, 60)
        if not W: self.step("Deciding which components this app needs", phase="plan"); W = CR.tidy(self.llm.json(CR.WANT_SYS, q, None, 900, temp=.3))
        if "main" in need and (bad := next((w for w in W if w["kind"] == "main" and not WD.leads(w, self.world)), None)):   # an order summary is no opening for a home page
            W = [w for w in W if w is not bad]; X = CR.tidy(self.llm.json(CR.WANT_SYS, q + f"\n\nNot “{bad['name']}”. “main” opens the home page: one of the things people come for, with a name and a price from the list above. No order, no cart, no total, no delivery.", None, 900, temp=.4)); W += [w for w in X if w["kind"] == "main" and WD.leads(w, self.world)][:1]
        try: tok = self.c.tokens(brand)
        except Exception as e: print("  craft:", str(e)[:200], flush=True); return out
        for w in W:
            if w["kind"] not in need: continue
            for n in range(2):   # the second try gets another structure
                self.step(f"Making “{w['name']}” for this app" if not n else f"Making “{w['name']}” another way", screen=sid, phase="draw")
                h = CR.section(self.llm.text(CR.SYS, CR.ask(app, idea, w, tok, n), "design", '<section class="w-full', 1100, .2 + .2 * n, until=lambda t: "</section>" in t[-60:])); o = None
                if self.llm.stop.is_set(): raise M.Stopped()
                try: got = self.c.craft(h, w["data"], brand) if h else None; o = got and CR.part(w, got, [x["c"] for x in own + out]); bad = CR.wrong(got, self.c.try_part(o, {**brand, "own": []}) if got else "")
                except Exception as e: bad = str(e)[:200]
                if not bad: out.append(o); self.emit("own", part=o, screen=sid, by=who or ""); break
                print("  craft:", w["kind"], bad, flush=True)
        return out
    def do_made(self, app, about, answers=None, direction=None, brand=None, skip=(), n=2, notes=None):
        """What only this app has, made without asking: its main components written new (craft.py), then one or two drawings from its subject (made.py). Sent on one by one."""
        said = MD.said(answers, direction); told = about + SR.told(notes, 2500); have = [str(x) for x in skip]; q = lambda k: MD.ask(app, told, said, k, skip); b = {**(brand or {}), "own": []}
        try: out = self.crafted(app, told, said, brand)
        except M.Stopped: raise
        except Exception as e: print("  craft:", repr(e)[:300], flush=True); out = []
        self.emit("made", parts=out)
        good = lambda t: MD.tidy(A.mend(t), app, have, n) or None; L, who = self.online("Finding a drawing in your subject", q(n), MD.SYS, 5000, None, good, 60)
        if not L: self.step("Finding a drawing in your subject", phase="plan"); L = MD.tidy(self.llm.json(MD.SYS, q(n), None, 1100, temp=.4), app, have, n)
        for o in L:
            self.step(f"Measuring {o['title']}", phase="check"); w = self.c.try_part(o, b)
            if w: print("  made:", o["c"], w, flush=True)
            elif o["c"] not in [x["c"] for x in out]: out.append(o)
        if not out: raise Say("The agent found no part of its own for this app this time.")
        self.emit("made", parts=out, ready=True, by=who or "")
    def part(self, app, about, need, brand, sid=None, asked=True):
        """Make a component that is missing: written, drawn, measured, and once more when something is wrong. -> the part, or None"""
        self.step(f"Making a new component: {need['name']}", screen=sid, phase="draw"); wrong = ""; look = brand.get("say", "")
        o = self.shaped(app, about, need, brand)
        if o: self.emit("own", part=o, screen=sid, by=""); return o
        for n in range(2):
            q = PT.ask(app, about, need, look, wrong); read = lambda t: PT.tidy(A.mend(t), need); o, who = self.online("Designing it with the online thinker", q, PT.MAKE_SYS, 6000, None, read, 75) if n == 0 or who else (None, None)
            if not o and not asked: wrong = wrong or "no shape fits it"; break   # freehand drawing on this Mac takes minutes and rarely works: only when the person asks for the part
            if not o: self.step("Drawing it on this Mac", screen=sid, phase="draw"); o = PT.tidy(self.llm.json(PT.MAKE_SYS, q, None, 2200, temp=.2), need)
            if not o: wrong = "it was not one valid JSON object with html"; continue
            have = {x["c"] for x in brand.get("own") or []}; base = o["c"]; k = 2
            while o["c"] in have: o["c"] = f"{base[:34]}-{k}"; k += 1
            self.step(f"Measuring {need['name']}", screen=sid, phase="check"); wrong = self.c.try_part(o, brand)
            if not wrong: self.emit("own", part=o, screen=sid, by=who or ""); return o
            print("  part:", wrong, flush=True)
        self.emit("noown", name=need["name"], why=wrong, screen=sid); return None
    def lacking(self, app, about, page, want, special=""):
        """Is something needed that the library does not have?"""
        if special:
            d = PT.split(special); return d if PT.known(d["name"]) is None else None
        try: return PT.need(self.llm, app, about, page, want)
        except M.Stopped: raise
        except Exception: return None
    def shared(self, app, about, facts=(), pages=(), brand=None):
        """What all pages of the app share: things, prices, people, one day. Made once and kept in the project."""
        W = self.world; cur = (((brand or {}).get("ds") or {}).get("voice") or {}).get("cur") or ""
        if not WD.ready(W):
            W = WD.make(self.llm, app, about, facts, pages, cur, lambda t: self.step(t, phase="plan"), (lambda q, good: self.online("Collecting real examples for the pages", q, WD.SYS, 5000, None, good, 40)[0]) if (brand or {}).get("draw") == "free" else None)
            if self.llm.stop.is_set(): raise M.Stopped()
            self.world = W
            if WD.ready(W): self.emit("world", world=W)
        return {**W, "cur": cur or W.get("cur") or "$"} if WD.ready(W) else {**W, "things": W.get("things") or []}
    world = None; examples = (); back = None   # back: the thread that looks at similar apps while the online services think
    free = False   # True: the model puts every page together by itself, without the structures of pages.py
    def page_build(self, app, about, s, facts, tabs, screens, nxt, brand, sid, first=False, near="", extra="", seed=0):
        """A page on the structure that such pages have (pages.py): the app writes what it knows, the model fills in the rest part by part, and the result is measured before anyone sees it."""
        W = self.shared(app, about, facts, [{**x, "shows": s["shows"] if x["id"] == sid else []} for x in screens], brand); own = [o for o in brand.get("own") or []]; C.OWN = [o["c"] for o in own]; name = {x["id"]: x["name"] for x in screens}; top = s["name"] in tabs or first
        k = PG.by_name(s["name"]); k = "home" if first and k in ("", "listing", "search", "details", "profile", "product", "event") else k or PG.kind(self.llm, s, app, about, screens)
        k = PG.alone(k, screens)
        if seed and seed % max(1, PG.many(k, W)) == 0: return None   # another version is asked for and all layouts were seen: the model puts one together
        star = MD.of(s, own) if k not in PG.PLAIN else None; main = star or (next((o for o in own if o.get("wrote") and o.get("kind") == "main"), None) if k == "home" else None)
        ctx = {"kind": k, "types": PG.kinds(screens), "me": s["name"], "tabs": tabs, "app": app, "nxt": name.get(nxt, ""), "top": top, "facts": list(facts or ()), "rows": C.level(brand)}
        self.step(f"Choosing components for {s['name']}", screen=sid, phase="draw"); q = C.ask_screen(app, about, s, facts, tabs, screens, top, ctx["nxt"], near, extra + PT.lines([main] if main else []) + (WD.told(W, k) if W["things"] else ""), brand.get("say", ""), False, rules=brand.get("rules", "")).replace("\nWrite the components now, one JSON object per line.", "")
        seen = ""
        if k:
            P, more = PG.layout(k, s, app, brand, W, seed, tabs)
            if not seed or k == "home" and seed <= len(EX.of(self.examples, k)): P, seen = EX.layout(self.examples, k, app, W, P, seed); lvl = max(C.level(brand), 1); more = [p for p in P if p["lvl"] > max(lvl, 3 if seen else lvl)] + more; P = [p for p in P if p["lvl"] <= max(lvl, 3 if seen and lvl > 1 else lvl)]
            q += EX.thoughts(self.examples, k)
            if seen: self.step(f"Arranging {s['name']} the way {seen} does it", screen=sid, phase="draw")
        know = SK.pick("draw", k, brand, 2, WD.shop(W)); q += SK.lines(know)
        if know: self.step("Keeping to the skills " + " and ".join(f"“{x['name']}”" for x in know), screen=sid, phase="draw")
        if not k: P, more = PG.choose(self.llm, q, brand, [o for o in own if o.get("wrote")]), []
        if main: P = PG.led(P, main)
        P = PG.looks(P, brand); on = lambda L: self.emit("live", screen=sid, kit=L); self.step(f"Filling {s['name']}, part by part", screen=sid, phase="draw")
        def done(F):
            if self.llm.stop.is_set(): raise M.Stopped()
            L = C.press(C.tidy([json.loads(json.dumps(d)) for _, d in F], s if any(p["c"] == "button-bar" for p, _ in F) or not k else {**s, "main_action": ""}, tabs, top, ctx["nxt"], tab_icon))
            if not L: raise Say(f"The model did not return a usable screen for {s['name']}. Try again, or describe it in other words.")
            return L
        F = PG.fill(self.llm, q, P, W, s, ctx, on, own); act = WD.action(s, k)
        if k == "home" and W["kind"] != "shop" and s.get("main_action") and act and ctx["nxt"] and not any(p["c"] in ("button-bar", "button") for p, _ in F) and act.lower() not in json.dumps([d for _, d in F], ensure_ascii=False).lower():   # the thing people came to do has its button on the first page
            at = next((n for n, (p, _) in enumerate(F) if p["c"] not in ("nav-bar", "search-bar", "chips")), 0) + 1; F.insert(at, (PG.part("button | the main thing to do here"), {"c": "button", "title": act, "to": ctx["nxt"]}))
        L = done(F); self.emit("live", screen=sid, kit=L); self.step(f"Checking {s['name']}", screen=sid, phase="check"); r = self.kit_screen(L, brand, sid, screens, (), facts)
        for _ in range(2):   # measured: what overlaps or is cut off goes, a page that is half empty gets the next parts of its structure
            bad = PG.broken(r["issues"], F); full = self.c.filled(r["html"], brand); add = more[:1 if full > .45 else 2] if full < .62 and not bad and C.level(brand) > 1 else []
            if not bad and not add: break
            if bad:
                self.step(f"Putting right {s['name']}: something does not fit", screen=sid, phase="fix"); G = PG.mended(F, bad)
                if G == F: break
            else:
                self.step(f"{s['name']} looks empty, adding to it", screen=sid, phase="fix"); more = more[len(add):]; at = next((n for n, (p, _) in enumerate(F) if p["c"] == "button-bar"), len(F)); G = F[:at] + PG.fill(self.llm, q, PG.looks(add, brand), W, s, ctx, None, own, have=[d for _, d in F]) + F[at:]
            r2 = self.kit_screen(done(G), brand, sid, screens, (), facts); worse = len([i for i in r2["issues"] if i["severity"] == "major"]) > len([i for i in r["issues"] if i["severity"] == "major"])
            if worse: break
            F, r = G, r2
        return r
    def kit_build(self, app, about, s, facts, tabs, screens, nxt, brand, sid, first=False, near="", extra="", temp=.5, like=None, saw="", ctx=None, seed=0):
        extra += self.think(app, about, sid, s["name"], s.get("purpose") or s["name"], ctx, screens, new=True, facts=facts)[1]
        r = None if like or self.free else self.page_build(app, about, s, facts, tabs, screens, nxt, brand, sid, first, near, extra, seed)
        if r: return r
        own = list(brand.get("own") or []); star = None if like else MD.of(s, own); miss = None if star or not s.get("special") and any(o.get("shape") or o.get("wrote") for o in own) else self.lacking(app, about, s["name"], (s.get("purpose") or "") + " " + "; ".join(map(str, s.get("shows") or [])), s.get("special") or "") if ctx is not None and not like and (s.get("special") or not s.get("deep")) else None
        mine = next((o for o in own if miss and PT.near(miss["name"], o)), None)
        if star or mine and mine.get("shape"): star = star or mine; extra += MD.brief(star)
        elif mine: extra += f'\nThis screen shows the part "{mine["c"]}" as its main content.'
        elif miss:
            o = self.part(app, about, miss, brand, sid, asked=False)
            if o: own.append(o); brand = {**brand, "own": own}; star = o if o.get("shape") else None; extra += MD.brief(o) if star else f'\nThis screen shows the part "{o["c"]}" as its main content.'
        extra += C.much(brand); give = [star] + [o for o in own if o.get("wrote")] if star else [o for o in own if not o.get("shape")] if MD.STANDARD.search(s["name"]) and not like else own   # settings, forms and the like stay ordinary
        C.OWN = [o["c"] for o in own]; extra += PT.lines(give); top = s["name"] in tabs or first; after = next((x["name"] for x in screens if x["id"] == nxt), ""); self.step(f"Choosing components for {s['name']}", screen=sid, phase="draw")
        q = C.ask_screen(app, about, s, facts, tabs, screens, top, after, near, extra, brand.get("say", ""), bool(like), rules=brand.get("rules", "")); on = lambda L: self.emit("live", screen=sid, kit=L)
        best = None; job = C.job_words(s, app, about, facts, extra)
        for t in (temp, .7, .4):
            L = C.write(self.llm, q, on, t); L = C.tidy_like(HD.buttons(saw, L), s, tab_icon, like == "header") if like else C.tidy(L, s, tabs, top, after, tab_icon)
            if star: L = MD.lead(L, star, own)
            elif L and not like and any(o.get("shape") for o in own): L = MD.single(L, own)
            if L and not like and not star: L = CR.apart(L, own, s)
            if L and not like: L = CR.wear(L, own, s, top and s["name"] in (tabs or [s["name"]])[:1], C.level(brand))
            if L and not like and (n := C.lacks(L, brand)):
                self.step(f"Adding more to {s['name']}, as you set the slider", screen=sid, phase="draw"); L = C.fuller(self.llm, q, L, n)
                if self.llm.stop.is_set(): raise M.Stopped()
            if L and not like: L = C.press(C.amount(L, brand))
            for d in L or []:
                pic = d.get("img"); pic = pic.get("q") if isinstance(pic, dict) else pic
                if pic and C.name(d) == "card" and any(PT.near(str(pic), o) for o in own): d.pop("img"); d.pop("v", None)
            if not L: continue
            # the attempt that says most about this page wins; one about something else never does while there is a better one
            fit = 1 if like else C.fits(L, s, job); thin = C.level(brand) > 1 and C.thin(L) or bool(star and MD.bare(L)); mark = fit - .25 * thin; best = max(best or (mark, L, fit), (mark, L, fit), key=lambda x: x[0])
            if like or fit >= .3 and not thin: break
            if t != temp and best[2] >= .3: break   # two attempts are enough when one of them is about this page
        L = best and best[1]; self.emit("live", screen=sid, kit=L) if L and not like else None
        if not L: raise Say(f"The model did not return a usable screen for {s['name']}. Try again, or describe it in other words.")
        self.step(f"Checking {s['name']}", screen=sid, phase="check"); return self.kit_screen(L, brand, sid, screens, (), facts)
    def spaced(self, ask, nodes, brand, screens):
        """Only the space between the items of these components: measured and set, without the model. -> (the components, what was done), or None when the request is about something else"""
        want = WI.space(ask); have = [self.c.gap(n, brand, screens) for n in nodes] if want is not None else []
        if not have or any(h is None for h in have): return None
        to = [WI.spaced(want, h) for h in have]
        if to == have: raise Say(f"The space between these is already {have[0]} pixels." if have[0] else "There is no space left to take away here.")
        new = [{**n, "_s": {**(n.get("_s") or {}), "": C.looks({"gap": t}, (n.get("_s") or {}).get("", ""))}} for n, t in zip(nodes, to)]
        return (new, f"The space between the items is now {to[0]} pixels.") if self.c.gap(new[0], brand, screens) == to[0] else None
    def same_to_the_eye(self, a, b, brand, sid, screens):
        """Two versions of the same components that look and lead the same."""
        see = lambda L: re.sub(r'\sdata-(?:p|i)="[^"]*"', "", self.c.draw(L, brand, sid, screens)); return see(a) == see(b)
    NOTHING = "The model's change made no difference that can be seen, so everything stays as it was. Say it in other words, or set it by hand under Design."
    def kit_edit(self, app, about, tabs, screens, sid, name, html, ask, brand, target, nxt, note, facts, ctx=None):
        r = self.c.read(html, target, brand); L = r["list"]; scope = [L[r["at"] - 1]] if r["at"] else L; P = X.pairs(ask, X.words(scope))
        if P:
            self.step("Putting in your exact words", screen=sid, phase="fix", target=target); new = [X.in_node(d, P) if any(d is x for x in scope) else d for d in L]
            self.emit("screen", screen=sid, edit=True, note=note, target=target, said=worded(P), **self.kit_screen(new, brand, sid, screens, L, facts, ask)); return
        Z = WI.size(ask); T = WI.holders(ask, scope) if Z and Z[1] and not r["part"] else []
        if T:   # only the size of buttons: done exactly, without the model
            ops = [{**o, "n": r["at"] or o["n"]} for o in WI.aim(ask, [], scope)]; new = C.apply(L, ops, r["at"])
            if new == L: raise Say(WI.SMALLEST if Z[0] == "small" else "These buttons already have this size.")
            self.step("Setting the size of the buttons", screen=sid, phase="fix", target=target); self.emit("screen", screen=sid, edit=True, note=note, target=target, look=True, said=did(L, ops, r["at"]), **self.kit_screen(new, brand, sid, screens, L, facts, ask)); return
        G = self.spaced(ask, scope, brand, screens) if r["at"] else None
        if G:
            self.step("Setting the space between the items", screen=sid, phase="fix", target=target); new = [G[0][0] if i == r["at"] - 1 else d for i, d in enumerate(L)]
            self.emit("screen", screen=sid, edit=True, note=note, target=target, look=True, said=G[1], **self.kit_screen(new, brand, sid, screens, L, facts, ask)); return
        gone = WI.exact(ask, scope) if not r["part"] else []
        if gone:   # rows or buttons that are named: they go exactly, without the model
            ops = [{**o, "n": r["at"] or o["n"]} for o in gone]; new = C.apply(L, ops, r["at"])
            self.step("Taking it out", screen=sid, phase="fix", target=target); self.emit("screen", screen=sid, edit=True, note=note, target=target, said=did(L, ops, r["at"]), **self.kit_screen(new, brand, sid, screens, L, facts, ask)); return
        more = self.think(app, about, sid, name, ask, ctx, screens, [LO.line1(d) for d in L], [LO.whole(L[r["at"] - 1])] if r["at"] else (), facts=facts)[1]; self.step("Changing the component" if r["at"] else "Reading the screen", screen=sid, phase="fix", target=target)
        own = list(brand.get("own") or [])
        if ctx is not None and not r["part"] and PT.WANTS.search(ask):
            miss = self.lacking(app, about, name, ask)
            mine = next((o for o in own if miss and PT.near(miss["name"], o)), None)
            if mine: more += f'\nUse the part "{mine["c"]}" for this.'
            elif miss:
                o = self.part(app, about, miss, brand, sid)
                if o: own.append(o); brand = {**brand, "own": own}; more += f'\nUse the new part "{o["c"]}" for this.'
                self.step("Changing the screen", screen=sid, phase="fix", target=target)
        C.OWN = [o["c"] for o in own]; more += PT.lines(own)
        ops = C.change(self.llm, ask + more, L, app, about, name, r["at"] or None, r["part"], [x["name"] for x in screens if x["id"] != sid], rules=LO.system_note(brand))
        if PT.WORDY.search(ask) and not PT.WANTS.search(ask): ops = [o for o in ops or [] if o["do"] == "replace"] or ops
        ops = WI.right(ask, ops, L, r["at"])
        new = C.apply(L, ops, r["at"])
        if new == L and any(isinstance(o.get("style"), dict) and C.SIZES.get(str(o["style"].get("buttons")).lower()) == "small" for o in ops): raise Say(WI.SMALLEST)
        if new is None or new == L: raise Say("The model left this as it was. Try other words, or select another part.")
        k = self.kit_screen(new, brand, sid, screens, L, facts, ask)
        if self.same_to_the_eye(new, L, brand, sid, screens): raise Say(self.NOTHING)
        self.emit("screen", screen=sid, edit=True, note=note, target=target, look=only_looks(ops), said=did(L, ops, r["at"]), **k)
    def do_style(self, words, app="", about="", looks=()):
        """A few words about a look -> four directions to choose from."""
        self.step("Finding looks that fit your words", phase="plan"); D = C.styles(self.llm, words, app, about, list(looks))
        if not D: raise Say("The model did not return a look. Try other words, or pick a ready style.")
        self.emit("styles", directions=D, words=words)
    private = False   # the person handed over files and wants their contents to stay on this Mac: nothing of this app goes online
    def do_questions(self, name, about, sources=None, notes=None):
        """Multiple-choice questions made for this app. They are sent on one by one while they are written."""
        if sources: notes = self.read_sources(name, about, sources)
        about = about or next((n["app"] for n in notes or [] if n.get("app")), "") or "see what the person handed over"; q = TA.ask_text(name, about + SR.told(notes)); near = TA.ask_text(name, about + SR.told(notes, 3500)); sent = [0]
        def send(L, last=False):
            L = L if last else L[:-1]   # the last one may still be growing
            if len(L) > sent[0]: sent[0] = len(L); self.emit("questions", questions=L)
        def good(t): L = TA.tidy_questions(A.mend(t)); return L if len(L) >= 5 else None
        L, who = self.online("Writing questions for this app", q, TA.ASK_SYS, 5000, lambda t: send(TA.tidy_questions(A.mend(t))), good, 60)
        if not L: self.step("Writing questions for this app", phase="plan"); L = TA.tidy_questions(self.llm.json(TA.ASK_SYS, near, None, 1700, on=lambda t: send(TA.tidy_questions(A.mend(t))), temp=.3))
        if len(L) < 3: raise Say("The model did not write usable questions this time.")
        sent[0] = 0; send(L, True)
    def do_design(self, name, about, answers, options, fonts, skip=(), notes=None):
        """The design system, decided by the agent: first a direction, then one choice after the other with its reason."""
        about += SR.told(notes, 3500)
        dealt = F.deal(); chance = F.deal_note(dealt); F.keep_deal({k: v for k, v in dealt.items() if not k.startswith("lead")}); good = lambda t: TA.tidy_direction(A.mend(t)); d, who = self.online("Looking for an idea in the subject", TA.direction_text(name, about, answers, skip=skip) + chance, TA.DESIGN_SYS, 5000, None, good, 60)
        if not d: self.step("Looking for an idea in the subject", phase="plan"); d = TA.tidy_direction(self.llm.json(TA.DESIGN_SYS, TA.direction_text(name, about, answers, 36, skip), None, 420, temp=.3))
        if not d: raise Say("The model did not find a direction this time.")
        self.emit("direction", direction=d, by=who or ""); got = []; rules = []
        def grow(t, last=False):
            L = TA.tidy_choices(A.mend(t), options, fonts); L = L if last else L[:-1]
            if len(L) > len(got): got[:] = L; self.emit("choices", choices=L)
        def fine(t): v = A.mend(t); L = TA.tidy_choices(v, options, fonts); return (L, TA.tidy_rules(v)) if len(L) >= len(options) * .6 else None
        v, who = self.online("Deciding the design system", TA.choices_text(name, about, answers, d, options, fonts) + chance, TA.DESIGN_SYS, 7000, grow, fine, 90)
        if v: got[:] = v[0]; rules = v[1]; self.emit("choices", choices=got)
        names = {o["k"]: o["n"] for o in options}; sysm = None   # what is missing is decided here, one step at a time
        for o in options:
            if any(c["k"] == o["k"] for c in got): continue
            sysm = sysm or TA.step_sys(name, about, answers, d) + chance; self.step(f"Deciding: {o['n']}", phase="plan"); c = None; wrong = ""
            for _ in (0, 1):   # an answer that is not an option gets one more try
                x = self.llm.json(sysm, TA.step_text(o, [{**g, "n": names[g["k"]]} for g in got], fonts, wrong), None, 110, keep="design") or {}; c = TA.tidy_choice({**x, "k": o["k"]}, options, fonts); wrong = str(x.get("pick") or "")[:40]
                if c or not wrong: break
            if c: got.append(c); self.emit("choices", choices=got)
        if not rules: self.step("Writing the rules", phase="plan"); rules = TA.tidy_rules(self.llm.json(sysm or TA.step_sys(name, about, answers, d), TA.RULES + '\nReturn ONLY JSON: {"rules": [""]}', None, 330, keep="design"))
        self.emit("choices", choices=got, rules=rules)
    def do_newpart(self, app, about, words, brand, page=None):
        """A component by words. No page changes: it goes into the library. Apps that are drawn freely get a drawing of exactly this, the others a part built from what the library knows."""
        import newpart as DP
        need = PT.split(words) if re.match(r"\s*[^:.,(]{3,30}:\s*\S", str(words)) else {"name": DP.called(words), "shows": str(words).strip()[:400]}
        need["name"] = DP.called(need["name"]); self.step(f"Making a new component: {need['name']}", phase="draw")
        if brand.get("draw") == "free":
            o, why = DP.make(self, app, about, need, brand, page)
            if o: return self.emit("own", part=o, screen=None, by="")
        if not self.part(app, about, need, brand): raise Say("This component did not come out right twice. Describe what it looks like in a few more words.")
    def do_idea(self, name="", about=""):
        """The magic button: an idea for an app, or a richer version of the one that is there, written into the field while it is thought of."""
        self.step("Writing an idea", phase="plan"); t = A.idea(self.llm, name, about, lambda x: None)
        if not t: raise Say("The model did not write an idea this time. Press the button once more.")
        self.emit("idea", text=t)
    # ---- the hand tools, pictures and sketches
    def do_hand(self, app, sid, name, ask, parts, height=844):
        """A wish about layers -> commands. The interface carries them out."""
        self.step("Choosing the tools", screen=sid, phase="fix"); ops = HD.commands(self.llm, ask, parts, name, app, height) or HD.commands(self.llm, ask, parts, name, app, height, temp=.6)
        if not ops: raise Say("The model did not find a way to do this with the hand tools. Try other words, or one step at a time.")
        self.emit("hand", screen=sid, ops=ops)
    def do_next(self, app, about, start, screens):
        self.step("Looking for screens that are missing", phase="plan"); self.emit("next", screens=HD.missing(self.llm, app, about, start, screens))
    def do_picture(self, app, about, s, facts, tabs, screens, sid, brand, img, note="", nxt=None, frm=None):
        """A screenshot or a photo of a sketch -> the same structure, made of library components in this app's look."""
        m = re.match(r"^data:image/(?:jpeg|png|webp);base64,([A-Za-z0-9+/=]+)$", img or "")
        if not m: raise Say("Choose the picture again, it was not kept.")
        path = os.path.join(tempfile.gettempdir(), f"dizzy-see-{os.getpid()}.jpg"); open(path, "wb").write(base64.b64decode(m.group(1)))
        try: self.step("Looking at your picture", screen=sid, phase="look"); saw = HD.see(self.llm, path, note)
        finally: os.path.exists(path) and os.unlink(path)
        if len(saw) < 20: raise Say("The model could not make out a screen in this picture. Try a sharper one, cut to the screen.")
        self.from_words(app, about, s, facts, tabs, screens, sid, brand, HD.told(saw, note), nxt, like="header" if re.search(r"\b(header|title bar|nav)", saw, re.I) else "plain", saw=saw)
    def from_words(self, app, about, s, facts, tabs, screens, sid, brand, extra, nxt=None, like=None, saw=""):
        s = {"name": s["name"], "purpose": s.get("purpose") or s["name"], "shows": [], "main_action": ""}
        self.emit("screen", screen=sid, **self.kit_build(app, about, s, facts, tabs, screens, nxt, {**brand, "kit": True}, sid, extra=extra, temp=.3, like=like, saw=saw))
    def do_real(self, app, about, facts, tabs, screens, sid, name, html, brand, parts, keys):
        """Boxes and words drawn by hand -> real components in their place."""
        L = self.c.read(dedupe(html), None, brand)["list"]; keys = set(keys); at = [i for i, d in enumerate(L) if d.get("_k") in keys]
        if not at: raise Say("The drawing changed while the agent was working. Try again.")
        keep = [d for i, d in enumerate(L) if i not in at]; whole = not [d for d in keep if C.name(d) not in ("nav-bar", "tab-bar", "button-bar")]; W = HD.sketch(parts)
        extra = "The person drew this " + ("screen" if whole else "part of the screen") + " with plain boxes. From top to bottom:\n- " + "\n- ".join(W) + f"\n\nTurn it into real components: exactly {len(W)}, one for each line and no others, in the same order, with the same words where there are words, and fitting content where a box is empty. A drawn card becomes a card, not a heading." + ("" if whole else " Give only these components, no header and no bar at the bottom.")
        s = {"name": name, "purpose": next((x.get("about") for x in screens if x["id"] == sid and x.get("about")), "") or name, "shows": [], "main_action": ""}; self.step("Turning the drawing into real parts", screen=sid, phase="draw")
        q = C.ask_screen(app, about, s, facts if any("box" in x and "says" not in x for x in W) else [], tabs, screens, name in tabs, "", "", extra, brand.get("say", ""), True, rules=brand.get("rules", "")); new = C.write(self.llm, q, None, .3); z = C.catalogue()[1]
        gone = HD.lost(parts, new)
        if gone or not new:
            again = C.write(self.llm, C.ask_screen(app, about, s, [], tabs, screens, name in tabs, "", "", extra + ("\nThese words must be in it: " + "; ".join(gone) if gone else ""), brand.get("say", ""), True), None, .5)
            if again and len(HD.lost(parts, again)) < len(gone or "x"): new = again; gone = HD.lost(parts, new)
        new = [d for d in new if not (C.name(d) == "box" and not d.get("items"))]
        if gone and len(gone) * 2 >= sum(1 for p in parts if p.get("text")): raise Say("The agent lost words from your drawing, so the drawing is unchanged. Try again, or turn one part at a time into real parts.")
        if whole: old = {C.name(d): d for d in keep}; new = C.tidy_like(new, s, tab_icon, any(p.get("kind") == "text" and p.get("y", 999) < 104 for p in parts)); drawn = any(p.get("y", 0) > 730 for p in parts); new = [d for d in new if drawn or C.name(d) != "tab-bar"]; new = [old.pop(C.name(d), d) for d in new]; new = [d for d in old.values() if C.name(d) == "nav-bar"] + new + [d for d in old.values() if C.name(d) != "nav-bar"]
        else: i = sum(1 for k in range(at[0]) if k not in at); add = [d for d in new if z.get(C.name(d), "body") == "body"]; new = keep[:i] + add + keep[i:]
        if not new: raise Say("The model did not return usable parts for this drawing. Give the boxes names or add words to them.")
        self.emit("screen", screen=sid, edit=True, note=None, target=None, **self.kit_screen(new, brand, sid, screens, keep, facts))
    # ---- jobs
    def online(self, label, user, system=A.DEEP_SYS, max_tokens=9000, grow=None, good=None, limit=100):
        """A free online model thinks. Its reasoning is shown while it comes. None when it is switched off or nobody answers."""
        if self.private or not TH.config()["on"]: return None, None
        self.step(label, phase="think"); last = [0.0]
        def on(text, mind, who):
            if time.time() - last[0] < .7: return
            last[0] = time.time()
            if mind and not text: self.emit("muse", text=re.sub(r"\s+", " ", mind)[-700:], by=who, size=len(mind))
            elif text: self.emit("muse", text="", by=who, size=len(mind) + len(text)); grow and grow(text)
        v, who = TH.ask(system, user, max_tokens, on, self.llm.stop, good, limit, lambda n: self.emit("muse", text="", by=n, gone=True, size=0))
        if self.llm.stop.is_set(): raise M.Stopped()
        self.emit("muse", done=True, by=who or "", text="", size=0); return v, who
    def do_plan(self, name, about, size=0, brief=None, rules="", sources=None, notes=None, own=None, brand=None):
        """The app in phases, thought through in passes: what is wanted, phases and pages, what is on every page phase by phase, then two checks that change what is not good yet.
        Every pass is shown while it runs. One that gets no answer online is done on this Mac, so a slow service costs one pass and never the plan."""
        if sources: notes = self.read_sources(name, about, sources)
        about = about or next((n["app"] or n["say"] for n in notes or [] if n.get("app") or n.get("say")), "") or "see what the person handed over"
        t0 = time.time(); by = []; far = A.asked(name, about + SR.told(notes, 14000), rules) + SK.lines(SK.pick("plan", "", brand, 8), 6, 3000) + "\n"; mine = [x for x in SK.pick("plan", "", brand, 3) if x["own"]]; near = A.asked(name, about + SR.told(notes, 6000), rules) + (SK.lines(mine, 4, 700) + "\n" if mine else ""); room = max(A.room(about), 10 if notes else 0)
        E = {"say": "", "list": None, "open": False}; peek = brand is not None and brand.get("kit") and not self.private and EX.on()
        def look():
            def say(t): E["say"] = t; E["open"] and self.step(t, phase="look")
            try: E["list"] = EX.gather(self.llm, name, about, say)
            except Exception as e: E["list"] = []; print("  examples:", repr(e)[:300], flush=True)
        def looked():
            """Waits for the look at similar apps, when one is under way."""
            t = self.back
            if t is None: return
            if t.is_alive(): E["open"] = True; self.step(E["say"] or "Looking at similar apps", phase="look")
            while t.is_alive(): t.join(.2)
            self.back = None
            if self.llm.stop.is_set(): raise M.Stopped()
        def show(p, stage, **k): self.emit("plan", plan={**p, "stage": stage}, partial=True, **k)
        def go(label, q, read, here, tokens=5000, limit=80, grow=None):
            """One pass: online, or on this Mac."""
            v, who = self.online(label, q, A.DEEP_SYS, tokens, grow, lambda t: read(A.mend(t)), limit if time.time() - t0 < 120 else min(limit, 50))
            if v:
                if who not in by: by.append(who)
                if peek and E["list"] is None and self.back is None: self.back = threading.Thread(target=look, daemon=True); self.back.start()   # while the next pass is thought through online, this Mac has nothing to do
                return v
            looked()   # the model on this Mac does one thing at a time
            self.step(label + (", on this Mac" if TH.config()["on"] and not self.private else ""), phase="plan"); return here()
        bare = {"for": "", "understood": "", "facts": [], "risks": [], "tabs": [], "flows": []}; show(bare, 1)
        m = go("Understanding what you want", A.mind_ask(far), A.tidy_mind, lambda: A.mind(self.llm, near)) or {"for": "", "understood": A.ONE(about, 420), "needs": [x for x in (A.ONE(x, 200) for x in re.split(r"[.;\n]+", about)) if len(x) > 8][:9] or [A.ONE(about, 200)], "facts": [], "avoid": [], "risks": []}
        top = {k: m[k] for k in ("for", "understood", "facts", "risks")}; show({**bare, **top, "needs": m["needs"]}, 2)
        def laid(d): p = A.tidy_phases(d or {}, room); return p if p and sum(len(f["screens"]) for f in p["flows"]) >= 3 else None
        p = go("Dividing it into phases and pages", A.lay_ask(far, m, n=room), laid, lambda: A.outline(self.llm, near, m, room), grow=lambda t: (lambda p: p and show({**p, **top, "needs": m["needs"]}, 2))(A.tidy_phases(A.mend(t) or {}, room)))
        if not p: raise Say("The planner did not return a usable plan. Describe the app in one or two more sentences.")
        A.only_named(A.keep_named(p, about), about)
        p.update(top); p["needs"] = [{"need": x, "pages": []} for x in m["needs"]]; done = []
        for f in p["flows"]:
            show(p, 3); full = lambda d: d if d and A.put_pages(json.loads(json.dumps(p)), json.loads(json.dumps(f)), d) >= max(1, len(f["screens"]) - 1) else None
            A.put_pages(p, f, go(f"Working out “{f['name']}”", A.work_ask(far, m, p, f, done), full, lambda: A.detail(self.llm, near, m, p, f, done[-4:]), 7000, 100))
            for s in f["screens"]: s["purpose"] = s["purpose"] or f"The {s['name']} page"; done.append(s["name"])
        seen = None
        for kind in ("cover", "walk"):
            show(p, 4); q = A.check_ask(far, m, p, kind); read = lambda d: d if isinstance(d, dict) and ("ops" in d or "where" in d) else None
            if kind == "walk" and by and (time.time() - t0 > 170 or sum(len(f["screens"]) for f in p["flows"]) < 7): break   # a small app needs no second check, and nobody wants to wait longer
            if kind == "walk" and not by: break   # the small model is good at one list, and poor at walking through a whole app in its head
            d = go(A.CHECKS[kind][1], q, read, (lambda: A.check(self.llm, near, m, p)) if kind == "cover" else dict, 6000, 90)
            if not isinstance(d, dict): continue
            ops = A.read_ops(d); ops = ops if by else [o for o in ops if o["do"] in ("add_page", "change_page")][:4]; did = A.run_ops(p, ops, room); seen = d if d.get("where") else seen
            self.emit("said", text=A.ONE(d.get("say"), 300) if did or d.get("say") else "Everything you asked for has its place.", did=did[:8])
        looked(); A.onward(A.only_named(p, about))
        p["needs"] = A.where(m, seen, p)
        own = list(own or []); W = {}
        if brand is not None and brand.get("kit"): W = self.shared(name, about, p["facts"], [s for f in p["flows"] for s in f["screens"]], brand)   # decided before the first page is drawn, so that all pages say the same
        if brand is not None and brand.get("kit"):   # the components were not ready when the person confirmed: now is the time, before the first page is drawn
            self.emit("plan", plan=p, partial=True, by=", ".join(by))
            try: own += [] if WD.shop(W) else self.crafted(name, about, WD.told(W) if W.get("things") else "", brand, own, kinds=("main",))   # one part of its own, for the home page: everything else stands on what people know. In a shop a real thing leads the home page, as in every shop
            except M.Stopped: raise
            except Exception as e: print("  craft:", repr(e)[:300], flush=True)
        if peek:
            if E["list"] is None: self.emit("plan", plan=p, partial=True, by=", ".join(by)); E["open"] = True; look()
            if self.llm.stop.is_set(): raise M.Stopped()
            self.examples = E["list"]
            if self.examples: self.emit("said", text="I looked at " + ", ".join(x["name"] for x in self.examples) + " to see how good apps of this kind arrange their pages.", did=[]); self.emit("examples", list=self.examples)
        if any(o.get("shape") for o in own): self.step("Giving your drawings their pages", phase="plan"); MD.place(self.llm, name, p, own)
        self.emit("plan", plan=p, by=", ".join(by))
    def read_sources(self, name, about, sources):
        """Files, long text, pictures and links -> notes for the questions, the design and the plan. Pictures are looked at on this Mac only."""
        out = []
        for x in sources[:8]:
            n = A.ONE(x.get("name"), 80) or "Text"; t = str(x.get("text") or "")[:SR.LONG]; got = None
            if x.get("kind") == "pic":
                m = re.match(r"^data:image/jpeg;base64,([A-Za-z0-9+/=]+)$", x.get("pic") or "")
                if not m: continue
                path = os.path.join(tempfile.gettempdir(), f"dizzy-src-{os.getpid()}.jpg"); open(path, "wb").write(base64.b64decode(m.group(1)))
                try: self.step(f"Looking at {n}", phase="look"); got = SR.tidy(A.mend(self.llm.look("You describe pictures exactly, for a designer. You answer with one JSON object.", SR.SEE, [path], None, 500)), n, 8)
                finally: os.path.exists(path) and os.unlink(path)
            elif len(t) <= SR.SHORT: got = {"name": n, "say": "", "app": "", "points": [], "text": t}
            else:
                got, _ = self.online(f"Reading {n}", SR.ask(name, about, x | {"name": n}, t, (1, 1)), SR.NOTE_SYS, 5000, None, lambda a: (lambda d: d if d and len(d["points"]) >= 3 else None)(SR.tidy(A.mend(a), n, text=t)), 90)
                if not got:
                    P = SR.pieces(t, 9000); L = []
                    for i, c in enumerate(P[:8]): self.step(f"Reading {n}" + (f", part {i + 1} of {min(8, len(P))}" if len(P) > 1 else ""), phase="look"); L.append(SR.tidy(self.llm.json(SR.NOTE_SYS, SR.ask(name, about, x | {"name": n}, c, (i + 1, len(P)), 22), None, 1700), n, 22, c))
                    got = SR.join(L, n)
                    if got and len(P) > 8: self.emit("said", text=f"{n} is very long. I read the first {8 * 9000 // 1000},000 characters of it.")
            if got: out.append(got); self.emit("notes", notes=out)
            else: self.emit("said", text=f"I could not make out anything useful in {n}.")
        return out
    def do_examples(self, app, about, words=""):
        """The person wants other apps to be looked at: a kind of app or the name of one."""
        if not EX.on(): raise Say("Looking at similar apps is switched off.")
        self.examples = L = EX.gather(self.llm, app, about, lambda t: self.step(t, phase="look"), [words] if words.strip() else None)
        if not L: raise Say("I found no app with pictures for that. Try other words, for example “recipe planner”, or check the internet connection.")
        self.emit("examples", list=L); return {"text": "Looked at " + ", ".join(x["name"] for x in L) + "."}
    def do_replan(self, name, about, plan, ask, notes=None):
        """The plan changed by words."""
        q = A.replan_ask(name, about + SR.told(notes, 3000), plan, ask); good = lambda t: (lambda d: d if d and A.read_ops(d) else None)(A.mend(t)); d, who = self.online("Thinking about the plan", q, max_tokens=5000, good=good, limit=60)
        if not d: self.step("Changing the plan", phase="plan"); d = self.llm.json(A.PLAN_SYS, q, None, 1500)
        ops = A.read_ops(d)
        if not ops: raise Say("I did not find what to change in the plan. Name the phase or the page.")
        self.emit("ops", ops=ops, said=A.ONE(d.get("say"), 240), by=who or "")
    def do_compact(self, app, about, memory, turns):
        """The session is full: sum it up. The next one starts with this."""
        self.step("Summing up this session", phase="think"); t = ""
        try: t = A.compact(self.llm, app, about, memory, turns)
        except M.Stopped: raise
        except Exception: traceback.print_exc()
        self.emit("memory", text=t or "\n".join([*(memory or "").split("\n"), *("- " + x[:150] for x in turns[-9:])])[-1500:].strip())
    def do_screen(self, app, about, s, facts, tabs, screens, sid, brand, nxt=None, first=False, frm=None, speed="standard", ctx=None, looks=0):
        """Build one screen. The interface sends one of these per screen, so a small edit can go ahead of screens that still wait."""
        s = {"name": s["name"], "purpose": s.get("purpose") or s["name"], "shows": s.get("shows") or [], "main_action": s.get("main_action") or "", "special": s.get("special") or "", "deep": bool(s.get("deep"))}; near = next((x["name"] for x in screens if x["id"] == frm), "")
        if brand.get("draw") == "free" and (r := F.run(self, app, about, s, facts, tabs, screens, nxt, brand, sid, first, looks, near, f'It is opened from “{near}”.\n' if near and not first else "")): self.show(r, sid); return
        if not s["shows"] and brand.get("kit"):   # a page nobody planned yet: the larger model works it out first
            d, who = self.online(f"Thinking about what belongs on {s['name']}", A.page_ask(app, about, s, facts, [x["name"] for x in screens if x["id"] != sid]), max_tokens=2500, good=lambda t: (lambda p: p if p and p["shows"] else None)(A.tidy_page(A.mend(t) or {})), limit=45)
            if d: s.update(shows=d["shows"], main_action=s["main_action"] or d["main_action"]); self.emit("page", screen=sid, shows=d["shows"], about=d["purpose"], main=d["main_action"])
        if brand.get("kit"):
            r = self.kit_build(app, about, s, facts, tabs, screens, nxt, brand, sid, first, near, ctx=ctx); brand = {**brand, "own": [*(brand.get("own") or []), *self.made_here]}
            self.show(self.looked(r, None, s, app, about, screens, tabs, brand, sid, facts, looks, first, nxt, lambda n, f="": self.another(n, f, app, about, s, facts, tabs, screens, nxt, brand, sid, first)), sid); return
        if not s["shows"] and speed == "sketch": speed = "standard"   # nothing to draw from yet, so it needs a plan
        r = self.build(app, about, s, facts, tabs, screens, nxt, brand, speed, sid, first, extra=f'It is opened from "{near}".' if near else "")
        self.emit("screen", screen=sid, html=r["html"], meta=r["meta"], issues=r["issues"], missing=r["missing"])
    def do_subflow(self, app, about, facts, screens, start, ask, html=None):
        self.step("Planning the subflow", phase="plan"); f = A.plan_subflow(self.llm, app, about, facts, [s["name"] for s in screens], start, ask)
        if not f: raise Say("The planner did not find new screens for this subflow. Try describing what happens step by step.")
        self.emit("subplan", flow=f, entry=K.entry(self.llm, inner(html), f, ask) if html and 'class="m' in html else None)
    def do_edit(self, app, about, facts, tabs, screens, sid, name, html, meta, ask, brand, target=None, nxt=None, speed="standard", note=None, targets=None, how=None, ctx=None):
        """With something selected only that changes, never the block around it. Without a selection the words decide which part they are about."""
        if 'class="m' not in html: raise Say("This is a hand-made sample screen. The agent can change screens it has built: start a new project to try it.")
        body = dedupe(html); T = [str(t) for t in (targets or ([target] if target else []))]
        if 'class="m kit' in html: return self.kit_edit(app, about, tabs, screens, sid, name, body, ask, brand, target, nxt, note, facts, ctx)
        if not how and self.words_only(sid, name, body, meta, ask, brand, T, note, target): return
        r = SP.edit(self, app, about, facts, tabs, screens, sid, name, body, meta, ask, brand, T, how if len(T) == 1 and how in ("after", "before") else None, ctx) if not self.sees(ask, ctx, screens, sid) else None   # small steps on the exact spot; another screen as an example needs the longer way
        if r and r.get("nav"): self.emit("nav", screen=sid, steps=r["nav"])
        if r and r.get("html"): self.emit("screen", screen=sid, html=self.photos_in(r["html"], brand), meta=meta, issues=r["issues"], missing=r["missing"], edit=True, spot=True, note=note, target=target, touched=r["touched"], said=r["said"]); return
        if r and r.get("nav"): return
        if r and r.get("redraw"): return self.whole(app, about, facts, tabs, screens, sid, name, body, ask, brand, nxt, note)
        P = parts(body); at = {p[0]: p[1] for p in P}; sel = [at.get(t) or plain_text(inner(body)[slice(*(H.find_part(inner(body), t) or (0, 0)))])[:110] or "a picture or icon" for t in T]; more = self.think(app, about, sid, name, ask, ctx, screens, [p[1] for p in P], sel, facts=facts, fence=True)[1]
        given = how; how = None; mine = bool(T)
        if not T:
            self.step("Finding the part this is about", screen=sid, phase="plan"); n, after = A.route(self.llm, ask, [p[1] for p in P], name) if P else (0, 0)
            if n > len(P): n = 0
            if n == -1 and P: T = [P[max(0, min(after, len(P)) - 1)][0]]; how = "after"
            elif n > 0: T = [P[n - 1][0]]
        elif len(T) == 1 and given in ("after", "before"): how = given   # an empty place was marked
        elif len(T) == 1 and LO.ADD.search(ask) and (w := LO.NEAR.search(ask)): how = "before" if w.group(1).lower() in ("above", "before", "on top of") else "after"   # something new next to it: the selected part itself stays
        if T:
            r = None; now = body; m = meta; said = []
            for k, t in enumerate(T):
                self.step("Changing only what you selected" if mine and len(T) == 1 else f"Changing part {k + 1} of {len(T)}" if len(T) > 1 else "Changing the part", screen=sid, phase="fix", target=t, targets=T if mine else None)
                x = self.change(now, m, t, ask, brand, sid, app, screens, nxt, how=how, more=more)
                if x and not same(x["html"], now): r = x; now = x["html"]; m = x["meta"]
                elif not x: said.append(t)
            if not r: raise Say("The agent did not return a usable version of this part, so nothing was changed. Try a smaller part or simpler words." if said else "The agent left this as it was. Try other words. If the change is about more than this part, select the larger part first.")
        elif SP.WHOLE.search(ask): return self.whole(app, about, facts, tabs, screens, sid, name, body, ask, brand, nxt, note, more)
        else: raise Say("I could not tell which part of the page you mean, so nothing was changed. Click the part and say it again. To draw the page anew, write “redraw the whole page” and what should be different.")
        self.emit("screen", screen=sid, html=r["html"], meta=r["meta"], issues=r["issues"], missing=r["missing"], edit=True, note=note, target=target, said=("Added a new block." if how else "Changed the selected part." if len(T) == 1 else f"Changed {len(T)} parts." if T else "Drew the whole screen again."))
    def sees(self, ask, ctx, screens, sid):
        """The request leans on another page: made like it, or meant for it too."""
        return ctx is not None and (bool(ctx.get("seen")) or bool(MI.EVERY.search(ask)))
    def whole(self, app, about, facts, tabs, screens, sid, name, body, ask, brand, nxt, note=None, more=""):
        """The person wants another page. It is drawn the way all pages of this app are drawn, with what stands on it now."""
        txt = plain_text(inner(body))[:1200]; me = next((x for x in screens if x["id"] == sid), {}); s = {"name": name, "purpose": me.get("about") or f"The {name} page", "shows": [], "main_action": "", "special": "", "deep": False}; r = None
        if brand.get("draw") == "free": r = F.run(self, app, about, s, facts, tabs, screens, nxt, brand, sid, False, 0, "", f"The page stands already with these words. Keep its facts, names and numbers: {txt[:900]}\nThe person wants it different now, and this decides: {ask}{more}\n")
        r = r or self.build(app, about, {**s, "purpose": ask}, facts, tabs, screens, nxt, brand, "standard", sid, extra=f"The screen exists already with this content; keep what still fits: {txt}{more}")
        self.emit("screen", screen=sid, html=r["html"], meta=r["meta"], issues=r["issues"], missing=r["missing"], edit=True, note=note, target=None, said="Drew the whole screen again.")
    def words_only(self, sid, name, body, meta, ask, brand, T, note, target):
        """Given words for words that are there: no model, nothing else moves."""
        full = inner(body); at = [H.find_part(full, t) for t in T]; at = [a for a in at if a] if T else [(0, len(full))]
        P = X.pairs(ask, [w for s, e in at for w in X.texts(full[s:e])])
        if not P: return False
        self.step("Putting in your exact words", screen=sid, phase="fix", target=target); new = full
        for s, e in sorted(at, reverse=True): new = new[:s] + X.in_html(new[s:e], P) + new[e:]
        if new == full: return False
        html = body.replace(full, new, 1); au = self.c.audit(html, brand); self.checked(sid, au["issues"])
        self.emit("screen", screen=sid, html=html, meta=meta, issues=au["issues"], missing=[], edit=True, note=note, target=target, said=worded(P)); return True
    def redo(self, app, about, sid, ask, s, brand, note=None):
        """One component of a page, written new only for this app: the same words in a form of its own."""
        node = s["node"]; own = list(brand.get("own") or []); label = s.get("label") or "part"; w = CR.again(node, label, ask)
        if not w: raise Say("This part holds a picture or too few words to be written new. Describe the change instead, for example “larger numbers”.")
        tok = self.c.tokens(brand); n0 = sum(1 for o in own if o.get("wrote")); bad = ""
        for n in range(3):
            self.step(f"Drawing “{w['name']}” only for this app" if not n else "Trying another form", screen=sid, phase="draw", targets=[s["id"]])
            form = CR.shape_of(app, w["kind"], n0 + n) + (f". The person wants: {CR.ONE(ask, 260)}. This counts more than the structure" if ask else "")
            h = CR.section(self.llm.text(CR.SYS, CR.ask(app, brand.get("say", ""), w, tok, n, form), "design", '<section class="w-full', 1400, .25 + .15 * n, until=lambda t: "</section>" in t[-60:]))
            if self.llm.stop.is_set(): raise M.Stopped()
            try: got = self.c.craft(h, w["data"], brand) if h else None; o = got and CR.part(w, got, [x["c"] for x in own]); bad = CR.wrong(got, self.c.try_part(o, {**brand, "own": []}) if got else "")
            except Exception as e: bad = str(e)[:200]
            if not bad: break
            print("  redo:", bad, flush=True)
        else: raise Say("None of the drawings was good enough, so the part stays as it was. Try it again, or say what should be different.")
        o["kind"] = "one"; new = {"c": o["c"], **{k: node[k] for k in ("title", "value", "text", "badge", "to", "tr") if node.get(k)}}; b = node.get("button") or node.get("action")
        if b: new["button"] = b if isinstance(b, dict) else {"title": b}
        if w["data"].get("items"): new["items"] = node["items"]
        st = (node.get("_s") or {}).get("")
        st = ";".join(x.strip() for x in str(st or "").split(";") if x.split(":")[0].strip() in ("position", "left", "top", "right", "bottom", "width", "margin", "align-self", "flex"))   # where it stands stays, what it looked like goes
        if st: new["_s"] = {"": st}
        self.emit("own", part=o, screen=sid); self.emit("part", screen=sid, changes=[{"id": s["id"], "at": 0, "node": new}], note=note, kept=[], look=True, said=f"“{w['name']}” now has a form that only this app has. You find it in the design system too.")
    def do_part(self, app, about, sid, name, ask, sel, around, screens, brand, facts=(), gap=None, note=None, ctx=None, alone=False):
        """The locked way to change library screens. The answer is a list of changes to the selected things; the interface puts them in place and touches nothing else."""
        if alone and sel: return self.redo(app, about, sid, ask, sel[0], brand, note)
        names = [x["name"] for x in screens if x["id"] != sid]; k = dict(app=app, about=about, me=name, names=names, brand=brand, facts=facts); ids = [s["id"] for s in sel]; own = ask
        P = None if gap else X.pairs(ask, [w for s in sel for w in (X.words(s["node"]) if not s["key"] else [s["value"]] if isinstance(s.get("value"), str) else [])])
        if P and all(not s["key"] or isinstance(s.get("value"), str) for s in sel):
            self.step("Putting in your exact words", screen=sid, phase="fix", targets=ids); out = []
            for i, s in enumerate(sel):
                if s["key"] and X.swap(s["value"], P) != s["value"]: out.append({"id": s["id"], "at": i, "value": X.swap(s["value"], P)})
                elif not s["key"] and X.in_node(s["node"], P) != s["node"]: out.append({"id": s["id"], "at": i, "node": X.in_node(s["node"], P)})
            if out: self.emit("part", screen=sid, changes=out, note=note, kept=[], said=worded(P)); return
        Z = None if gap else WI.size(ask); N = [s["node"] for s in sel if not s["key"]]
        if Z and Z[1] and N and len(N) == len(sel) and WI.holders(ask, N):   # only the size of buttons: done exactly, without the model
            self.step("Setting the size of the buttons", screen=sid, phase="fix", targets=ids); out = [{**x, "id": sel[x["at"]]["id"]} for x in LO.spread(N, WI.aim(ask, [], N), ask)]
            if not out: raise Say(WI.SMALLEST if Z[0] == "small" else "These buttons already have this size.")
            self.emit("part", screen=sid, changes=out, note=note, kept=[], look=True, said=LO.said(out, sel)); return
        H = [] if gap else [s for s in sel if not s["key"] or s["key"].startswith("n:")]; one = {s["id"]: i for i, s in reversed(list(enumerate(sel)))}   # a card that is selected speaks for the part it is in
        if not gap and len(sel) == 1 and not sel[0]["key"] and CR.about_form(ask, sel[0]["node"], brand.get("own")): return self.redo(app, about, sid, ask, sel[0], brand, note)
        G = self.spaced(ask, [sel[i]["node"] for i in one.values()], brand, screens) if H and len(H) == len(sel) else None
        if G:
            self.step("Setting the space between the items", screen=sid, phase="fix", targets=ids)
            self.emit("part", screen=sid, changes=[{"id": k, "at": i, "node": n} for (k, i), n in zip(one.items(), G[0])], note=note, kept=[], look=True, said=G[1]); return
        gone = WI.exact(ask, N) if N and len(N) == len(sel) and not gap else []
        if gone:   # rows or buttons that are named: they go exactly, without the model
            self.step("Taking it out", screen=sid, phase="fix", targets=ids); out = [{**x, "id": sel[x["at"]]["id"]} for x in LO.spread(N, gone, ask)]
            if out: self.emit("part", screen=sid, changes=out, note=note, kept=[], said=LO.said(out, sel)); return
        ask += self.think(app, about, sid, name, ask, ctx, screens, around, [f"{s.get('label') or 'part'}: " + (json.dumps(s["value"], ensure_ascii=False)[:120] if s.get("key") else LO.whole(s["node"])) for s in sel] if not gap else ["an empty place" + (f" after {gap['before']}" if gap.get("before") else " at the top")], facts=facts)[1]
        self.step("Filling the place you marked" if gap else "Changing only what you selected", screen=sid, phase="fix", targets=ids)
        if gap:
            new = LO.here(self.llm, ask, gap.get("before"), gap.get("after"), around, **k)
            if not new: raise Say("The agent did not return a part for this place. Try other words.")
            new, kept = self.c.hold(new, brand, screens, (), facts, own)
            if not new: raise Say("Nothing in the answer fits the design system. Try other words.")
            self.emit("part", screen=sid, changes=[{"gap": gap.get("id"), "add": new}], note=note, kept=kept, said=LO.said([{"at": 0, "add": new}], [])); return
        whole = [s for s in sel if not s["key"]]; small = [s for s in sel if s["key"]]; out = []; wide = []
        if whole: ops, w = LO.comps(self.llm, ask, whole, around, **k); wide.append(w); out += [{**x, "id": whole[x["at"]]["id"], "at": sel.index(whole[x["at"]])} for x in LO.spread([s["node"] for s in whole], WI.right(own, ops, [s["node"] for s in whole], -1), own)]
        if small: got, w = LO.bits(self.llm, ask, small, around, **k); wide.append(w); out += [{**x, "id": small[x["at"]]["id"], "at": sel.index(small[x["at"]])} for x in got]
        if not out and any(wide): raise Outside("This request is about more than what you selected, so nothing was changed.")
        if not out: raise Say("The agent left this as it was. Try other words. If the change is about more than this part, select the larger part first.")
        kept = []; new = []
        for x in out:   # whole components go through the check as well
            if x.get("node"):
                x["node"] = CR.same(x["node"], sel[x["at"]]["node"], own)
                got, k1 = self.c.hold([x["node"]], brand, screens, [sel[x["at"]]["node"]], facts, own); kept += k1
                if got and got[0] != sel[x["at"]]["node"]: x["node"] = {**{k: v for k, v in x["node"].items() if k[0] == "_"}, **got[0]}
                else: x.pop("node")
            if x.get("add"): x["add"], k1 = self.c.hold(x["add"], brand, screens, (), facts, own); kept += k1
            if any(x.get(k) for k in ("node", "add", "remove", "value", "set", "style")): new.append(x)
        if not new: raise Say("What came back does not fit the design system, so nothing was changed. " + "; ".join(kept)[:200] + ".")
        if all(set(x) <= {"id", "at", "node"} and x.get("node") for x in new) and self.same_to_the_eye([x["node"] for x in new], [sel[x["at"]]["node"] for x in new], brand, sid, screens): raise Say(self.NOTHING)
        out = new; self.checked(sid, [], kept); self.emit("part", screen=sid, changes=out, note=note, kept=list(dict.fromkeys(kept)), look=all(set(x) <= {"id", "at", "node", "add"} and not x.get("add") and x.get("node") and {k: v for k, v in x["node"].items() if k != "_s"} == {k: v for k, v in sel[x["at"]]["node"].items() if k != "_s"} for x in out), said=LO.said(out, sel))
    def do_read(self, app, about, screen, on, thread, around, screens, facts=()):
        self.step("Reading the comment", phase="look"); self.emit("read", **LO.read(self.llm, app, about, screen, on, thread, around, screens, facts))

    def another(self, n, fault, *a):
        """The page put together in another way: the next structure for this kind of page, or, when there is none left, freely, with what was wrong in mind."""
        if n == 1 or not self.loose:
            r = self.page_build(*a, "", "", n)
            if r: return r
        if self.loose: return None   # once is enough
        self.loose = True; app, about, s, facts, tabs, screens, nxt, brand, sid, first = a[:10]
        was, self.free = self.free, True
        try: return self.kit_build(app, about, s, facts, tabs, screens, nxt, brand, sid, first, "", f"\nAn earlier version had this fault, make it better: {fault}" if fault else "")
        finally: self.free = was
    def looked(self, r, L, s, app, about, screens, tabs, brand, sid, facts, looks, first=False, nxt=None, other=None):
        """The agent looks at its own page and improves it, round by round (review.py). Whatever goes wrong here, the page that was drawn stays."""
        if not looks: return r
        self.loose = False
        self.emit("live", screen=sid, kit=(L := L or self.c.read(r["html"], None, brand)["list"])); name = {x["id"]: x["name"] for x in screens}
        try: best, _, story = RV.run(self, r, L, s, app, about, screens, tabs, brand, sid, facts, int(looks), s["name"] in tabs or first, name.get(nxt, ""), None if self.free else other, icon=tab_icon, skills=SK.lines(SK.pick("review", PG.by_name(s["name"]), brand, 2), 3, 600), rules=LO.system_note(brand), page=C.ask_screen(app, about, s, facts, tabs, screens, s["name"] in tabs or first, name.get(nxt, ""), "", WD.told(self.world, PG.by_name(s["name"])) if WD.ready(self.world) else "", brand.get("say", ""), False, rules=brand.get("rules", "")))
        except M.Stopped: return {**r, "halted": True}
        except Exception as e: traceback.print_exc(); print("  review:", str(e)[:200], flush=True); return r
        return {**best, "story": story, "looks": RV.summary(story), **({"draft": r["html"]} if best["html"] != r["html"] else {})}
    def show(self, r, sid, **k):
        """A page goes to the interface. When the person stopped while the agent was only improving it, the page is kept all the same."""
        halt = r.pop("halted", False); self.emit("screen", screen=sid, **r, **k)
        if halt: raise M.Stopped()
    def tab_drawing(self, n): return LUC_OF(tab_icon(n)), tab_icon(n)
    def photos_in(self, html, brand):
        """The photo places of a freely drawn page get their photos: those on this Mac first, the internet only when the project allows it."""
        asks = list(dict.fromkeys(html_un(x) for x in re.findall(r'\sdata-ph="([^"]+)"', html)))[:12]; mode = brand.get("pics") or "none"; pid = (self.job or {}).get("project") or ""
        if not asks or mode == "none": return html
        got = {}
        try:
            for q, p, _ in PI.fill([q[:60] for q in asks], self.folder(pid) if pid and self.folder else tempfile.gettempdir(), pid or "none", mode if mode in ("web", "auto") and pid and self.folder and not self.private else "pack"):
                if p: got[q] = p
        except Exception as e: print("  photos:", str(e)[:160], flush=True)
        def f(m, name, p):
            return m + f'<img src="{html_text(p["src"])}" alt="{name}" loading="lazy" draggable="false" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;max-width:none"></div>'
        used = {p["id"] for p in got.values() if p.get("id")}; small = lambda t: (h := re.search(r"\b(?:h|size)-(?:\[(\d+)px\]|(\d+)\b)", t)) and int(h[1] or int(h[2]) * 4) <= 96
        def more(q):
            p = next((p for p in PI.local(q, 6, used) if p["id"] not in used), None) or PI.topic(q, used)
            if p: used.add(p["id"])
            return p
        plan = []; at = {}
        for m in re.finditer(r'<div[^>]*\sdata-ph="([^"]+)"[^>]*>', html):   # the same words on two large places: another photo, never the same one twice
            q = html_un(m.group(1))[:60]; p = got.get(q)
            if p and not small(m.group(0)): p = more(q) if q in at else p; at[q] = 1
            plan.append((m, p))
        for m, p in reversed(plan):   # the photo takes the place of the sign and the words that stood for it
            if p: a, b = __import__("dz_html").element_at(html, m.start()); html = html[:a] + f(m.group(0), m.group(1), p) + html[b:]
        return self.c.over(html, brand) if any(p for _, p in plan) else html
    folder = None   # project -> where its pictures are kept, set by the server
    private = False
    def do_better(self, app, about, s, facts, tabs, screens, sid, html, brand, nxt=None, first=False, looks=3):
        """The same for a page that is there already."""
        if 'class="m kit' not in html and brand.get("draw") == "free" and 'class="m' in html:
            r = F.improve(self, app, about, {"name": s["name"], "purpose": s.get("purpose") or s["name"], "shows": s.get("shows") or [], "main_action": s.get("main_action") or ""}, facts, tabs, screens, nxt, brand, sid, html, first, looks or 2)
            if r.get("same"): self.emit("fine", screen=sid, text=r["looks"] or "I looked at it and left it as it is.", story=r["story"]); return
            self.show(r, sid, edit=True, said=r.get("looks") or ""); return
        if 'class="m kit' not in html: raise Say("Only pages made of components can be improved this way.")
        s = {"name": s["name"], "purpose": s.get("purpose") or s["name"], "shows": s.get("shows") or [], "main_action": s.get("main_action") or "", "special": "", "deep": False}
        L = self.c.read(html, None, brand)["list"]; r = {"html": html, "meta": {"kit": True, "status": "light" if brand.get("dark") else "dark"}, "issues": self.c.audit(html, brand)["issues"], "missing": []}
        r = self.looked(r, L, s, app, about, screens, tabs, brand, sid, facts, looks or 3, first, nxt, lambda n, f="": self.another(n, f, app, about, s, facts, tabs, screens, nxt, brand, sid, first))
        if "draft" not in r and not r.get("halted"): self.emit("fine", screen=sid, text=r.get("looks") or "I looked at it and left it as it is.", story=r.get("story") or []); return
        self.show(r, sid, edit=True, said=r.get("looks") or "")

    def do_review(self, app, about, sid, name, purpose, html, brand):
        """The critic looks at the finished screen. Its remarks become notes the person can send or drop."""
        if 'class="m' not in html: raise Say("Only screens built by the agent can be reviewed.")
        self.step(f"Looking at {name}", screen=sid, phase="look"); png = pc.temp(f"dizzy-{os.getpid()}.png"); self.c.picture(html, brand, png); au = self.c.audit(html, brand)["issues"]; items = []
        for i in au:
            if i["severity"] == "major" and i.get("element"): w = re.search(r'"(.*?)"?$', i["element"]); items.append({"i": locate(html, w.group(1)[:24]) if w else None, "text": i["problem"]})
        for i in A.critique(self.llm, f"{name} screen of {app}. {purpose}" + SK.lines(SK.pick("review", PG.by_name(name), brand, 3), 3, 900), crops(png)) or []:
            t = f"{i.get('problem', '')} {i.get('fix', '')}".strip()
            if t: items.append({"i": locate(html, str(i.get("element", ""))[:24]), "text": t[:240]})
        os.unlink(png); seen = set(); self.emit("review", screen=sid, items=[x for x in items if x["i"] and not (x["text"] in seen or seen.add(x["text"]))][:5])

    def do_versions(self, app, about, facts, tabs, screens, sid, name, purpose, html, brand, nxt=None, first=False, count=2, seed=0):
        """Other drawings of the same screen, each told to lay it out differently. The screen itself is not touched: the person picks."""
        if 'class="m' not in html: raise Say("Draw this screen first, then ask for versions of it.")
        now = plain_text(inner(html))[:900]; kit = 'class="m kit' in html
        if kit: now = "\n".join(json.dumps(C.slim(d), ensure_ascii=False, separators=(",", ":")) for d in self.c.read(html, None, brand)["list"])[:3500]
        for n in range(count):
            if kit:
                title, how = KIT_LAYOUTS[(seed + n) % len(KIT_LAYOUTS)]; title = f"Layout {seed + n + 2}"; r = self.kit_build(app, about, {"name": name, "purpose": purpose or name, "shows": [], "main_action": ""}, facts, tabs, screens, nxt, brand, sid, first, extra=f"The screen exists already:\n{now}\nWrite another version with the same facts and the same main button, but with other components: {how}", temp=.7, seed=seed + n + 1)
                self.emit("version", screen=sid, title=title, html=r["html"], meta=r["meta"], issues=r["issues"]); continue
            if brand.get("draw") == "free" and brand.get("art"):   # another arrangement: something else leads the page
                k = list(F.LEAD)[(seed + n + sum(map(ord, name))) % len(F.LEAD)]; r = F.run(self, app, about, {"name": name, "purpose": purpose or name, "shows": [], "main_action": ""}, facts, tabs, screens, nxt, brand, sid, first, 0, more=f"The page exists already with these words: {now}\nKeep its facts, numbers and main button, but arrange it in a clearly different way. This time it is led by {F.LEAD[k]}.\n", temp=.75)
                self.emit("version", screen=sid, title=f"Layout {seed + n + 2}", html=r["html"], meta=r["meta"], issues=r["issues"]); continue
            title, how = LAYOUTS[(seed + n) % len(LAYOUTS)]; self.step(f"Drawing another version of {name}, {n + 1} of {count}", screen=sid, phase="draw")
            r = self.build(app, about, {"name": name, "purpose": purpose or name, "shows": [], "main_action": ""}, facts, tabs, screens, nxt, brand, "standard", sid, first, extra=f"The screen already exists with this content. Keep the same facts, numbers and main button: {now}\nThis version must be laid out differently: {how}")
            self.emit("version", screen=sid, title=title, html=r["html"], meta=r["meta"], issues=r["issues"])
    def do_walk(self, app, screens, start, goal, who="new", target=None):
        """A new user plays the prototype. Every step is shown on the phone as it happens."""
        S = [{**s, "html": dedupe(s["html"])} for s in screens if 'class="m' in s["html"]]; names = {s["id"]: s["name"] for s in S}
        if start not in names: raise Say("The first screen is not drawn yet. Draw it, then try again.")
        def on(screen, i, why, n): self.step(why or f"Reading {names[screen]}", screen=screen, phase="walk", target=i); i and self.nap(1.1)
        r = W.play(self.llm, app, [{**s, "html": inner(s["html"])} for s in S], start, goal, who, target if target in names else None, on, self.llm.stop.is_set)
        if self.llm.stop.is_set(): raise M.Stopped()
        self.emit("walk", screen=r.pop("last"), report=r)
    def nap(self, s): self.llm.stop.wait(s)   # long enough to see the tap on the phone
    def do_states(self, app, about, tabs, sid, name, html, meta, brand, kinds):
        """Empty, loading, error and offline versions. Layout by code from the finished screen, words by the model."""
        if 'class="m' not in html: raise Say("Only screens built by the agent can have these versions.")
        kinds = [k for k in ("empty", "loading", "error", "offline") if k in kinds]; body = inner(html); text = plain_text(body); act = max((plain_text(body[slice(*H.element_at(body, m.start()))]) for m in re.finditer(r'<[a-zA-Z][\w-]*[^>]*data-k="button"[^>]*>', body)), key=len, default="")
        self.step(f"Writing the words for {name}", screen=sid, phase="plan"); words = A.state_words(self.llm, app, about, name, text, act[:40], kinds)
        icon = {"empty": LUC_OF(tab_icon(name)) if tab_icon(name) not in ("home", "grid", "plus") else LUC["sparkles"], "error": LUC["warning"], "offline": LUC["wifi"] + '<path d="M3 3l18 18"/>', "loading": ""}
        parts = self.c.read(html)["list"] if 'class="m kit' in html else None
        for k in kinds:
            if self.llm.stop.is_set(): raise M.Stopped()
            if parts: self.step(f"Making the {k} version of {name}", screen=sid, phase="draw"); r = self.kit_screen(C.state(parts, k, *words[k], tab_icon(name)), brand, sid, [{"id": sid, "name": name}], parts); self.emit("state", screen=sid, state=k, html=r["html"], meta=r["meta"]); continue
            self.step(f"Making the {k} version of {name}", screen=sid, phase="draw"); t, x, b = words[k]
            self.emit("state", screen=sid, state=k, html=self.c.state(dedupe(html), brand, k, {"id": sid, "name": name, "back": name not in tabs, "icon": icon[k], "title": t, "text": x, "button": b}), meta=meta)

# ways to lay out the same content, in words the designer knows from its training briefs
LAYOUTS = [("Large lead", "one large lead card at the top holds the most important thing with a big figure or picture; everything else is small and quiet below it."), ("Compact list", "a short summary line at the top, then one compact, evenly spaced list where every row has an icon, a title, a small second line and a value at the right."),
           ("Tiles", "a two-column grid of equal tiles carries the main content, with a single slim summary strip above it."), ("Grouped cards", "three separate cards with a heading each, every card about one question the user has, in order of importance.")]
KIT_LAYOUTS = [("Large lead", "start with one large lead component with a picture or a big figure (hero, card cover, stat-card brand, progress-ring), then only two small ones."), ("Compact list", "a slim summary first, then one compact list that carries the content."), ("Tiles", "carry the content in tiles: grid, category-grid, info-tiles or stats."), ("Sideways rows", "use carousels and chips so the content is browsed sideways."), ("With a chart", "show the content through a chart or progress component where numbers allow it.")]
FRAMES = {"live", "think", "write"}   # shown while they grow; only the newest matters
class Say(Exception): """An error whose text is shown to the person as it is."""
class Outside(Say): """The request is about more than what is selected. The interface offers the next larger part."""

# ---- helpers on compiled screens
an = lambda t: ("an " if t[:1].lower() in "aeiou" else "a ") + t
def only_looks(ops): return bool(ops) and all(o["do"] == "replace" and set(o) <= {"do", "n", "c", "style"} for o in ops)
LOOKED = {"tint": "colour", "size": "text size", "pad": "space inside", "radius": "corners", "align": "alignment", "back": "background"}
def did(L, ops, at=0):
    """The changes to a list of components, in words."""
    n = lambda d: C.name(d).removeprefix("own-").replace("-", " ") + (f" “{C.TITLE(d.get('title'))[:40]}”" if C.TITLE(d.get("title")) else ""); out = []
    B = {}
    for o in ops or []:
        st = o.get("style"); z = isinstance(st, dict) and o["do"] == "replace" and C.SIZES.get(str(st.get("buttons")).lower())
        if z: B.setdefault(z, []).extend(C.buttons(L[(o.get("n") or at or 1) - 1]))
    for z, W in B.items():
        if W: out.append(f"The button{'s' if len(W) > 1 else ''} {LO.join([f'“{w[:30]}”' for w in W])} {'are' if len(W) > 1 else 'is'} now {C.SAID[z].replace('the words', 'their words' if len(W) > 1 else 'its words').replace('it is', 'they are' if len(W) > 1 else 'it is')}.")
    for o in ops or []:
        if only_looks([o]) and isinstance(o.get("style"), dict):
            w = [LOOKED[k] for k in o["style"] if k in LOOKED]
            if w: out.append(f"Changed the {LO.join(w)} of the {n(L[(o.get('n') or at or 1) - 1])}.")
            if w or o["style"].get("buttons"): continue
        k = (o.get("n") or at or 1) - 1; old = L[k] if 0 <= k < len(L) else {}
        if o["do"] == "replace" and set(o) <= {"do", "n", "c", "items"} and (w := C.fewer(old, o)): out.append(f"Removed {LO.join([f'“{x[:40]}”' for x in w])} from the {n(old)}."); continue
        X = [x for x in o if x not in ("do", "n", "c")]
        if o["do"] == "replace" and X and all(o[x] is None for x in X): out.append(f"Removed {LO.join([LO.SAYS.get(x, x) + (f' “{C.TITLE(old.get(x))[:30]}”' if x in ('button', 'button2') and C.TITLE(old.get(x)) else '') for x in X])} from the {n(old)}."); continue
        a, b = (C.TITLE(d.get("title") or d.get("text")) for d in (old, o))
        out.append(f"Removed the {n(old)}." if o["do"] == "remove" else f"Added {an(n(o))}." if o["do"] == "after" else (f"The {C.name(old).replace('-', ' ')} “{a[:40]}” is now “{b[:40]}”." if a and b and a != b else f"Changed the {n(old)}.") if C.name(o) == C.name(old) else f"The {n(old)} is now {an(n(o))}.")
    return " ".join(dict.fromkeys(out))[:300]
WORDS = {"low_contrast": "is hard to read", "text_cut": "is cut off", "clipped_right": "is cut off at the right", "overlap": "overlaps something else", "overflow_x": "runs out at the side", "cta_below_fold": "is only seen after scrolling", "under_bar": "is hidden behind the bar at the bottom"}
def worded(P): return " ".join(f"“{a}” is now “{b}”." for a, b in P)[:300]
def told(i):
    """A measured problem in plain words."""
    w = re.search(r'"(.*?)"?$', i.get("element") or ""); w = f"“{w.group(1).strip()[:30]}”" if w and w.group(1).strip() else "Something"
    return f"{w} {WORDS[i['kind']]}" if i["kind"] in WORDS else i["problem"][:160].rstrip(".")
def unsure(i): return i["kind"] == "low_contrast" and ("contrast 1.0" in i["problem"] or bool(re.search(r'"[★☆ ]+"?$', i.get("element") or "")))   # words on a picture: what is behind them cannot be measured
def plain_text(h): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<(style|svg)\b.*?</\1>", " ", h, flags=re.S))).strip()
def inner(html):
    m = re.search(r'<div class="m[^>]*>', html); s, e = H.element_at(html, m.start()); return html[m.end():e - len("</div>")]
def wrap(body, meta, brand):
    st = f' style="{meta["mstyle"]}"' if meta.get("mstyle") else ""
    return ('<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=390"><script src="https://cdn.tailwindcss.com"></script><style>' + meta.get("base", "") + f'</style></head><body><div id="p" data-dz="1"><div class="scr"><div class="m {meta["mclass"]}"{st}>{body}</div></div></div></body></html>')
def clean(part): return re.sub(r"\sdata-(i|go|tr|toggle|pick|on|ok|miss|k|icon|part)(=\"[^\"]*\")?(?=[\s>/])|\s(role=\"button\"|tabindex=\"0\")", "", part)
def attrs(tag): return re.findall(r'\s(data-(?:go|tr|toggle|pick|on|ok|part)(?:="[^"]*")?|role="button"|tabindex="0")', tag)
def carry(old, new):
    """Give the rewritten part the taps of the old one: the outer element, and inner elements with the same words."""
    a = attrs(old[:old.index(">") + 1]); a += re.findall(r'data-i="\d+"', old[:old.index(">")])[:1]; out = re.sub(r"^\s*<([\w-]+)", lambda m: m.group(0) + "".join(" " + x for x in a), new, count=1)
    for m in re.finditer(r'<([\w-]+)[^>]*\bdata-(?:go|toggle|pick|ok)\b[^>]*>', old[1:]):
        s, e = H.element_at(old[1:], m.start()); w = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", old[1:][s:e])).strip(); x = attrs(m.group(0))
        if not w: continue
        for n in H.TAG.finditer(out):
            if n.group(2) is None or n.group(1) or n.group(2).lower() != m.group(1).lower() or "data-go" in n.group(0) or "data-pick" in n.group(0) or "data-toggle" in n.group(0) or n.start() == 0: continue
            b, c = H.element_at(out, n.start())
            if re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", out[b:c])).strip() == w: i = b + 1 + len(n.group(2)); out = out[:i] + "".join(" " + y for y in x) + out[i:]; break
    return out
def dedupe(html):
    seen = set()
    def f(m):
        if m.group(1) in seen: return ""
        seen.add(m.group(1)); return m.group(0)
    return re.sub(r'\sdata-i="(\d+)"', f, html)
def parts(html):
    """Top-level blocks of a screen: (id, short description)."""
    b = inner(html); out = []; m = re.search(r'<div class="dz-b[^>]*>', b)
    def kids(s):
        p = 0
        while True:
            n = re.compile(r"<[a-zA-Z]").search(s, p)
            if not n: return
            a, e = H.element_at(s, n.start()); yield s[a:e]; p = max(e, n.end())
    L = list(kids(b[m.end():H.element_at(b, m.start())[1] - 6])) if m else []
    while len(L) == 1 and L[0].count('data-i=') > 3: x = L[0]; L = list(kids(x[x.index(">") + 1:x.rindex("<")]))
    L += [k for k in kids(b) if "dz-bar" in k[:k.index(">")]]
    for k in L:
        h = k[:k.index(">") + 1]; i = re.search(r'data-i="(\d+)"', h); w = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", k)).strip()
        if i and "dz-st" not in h: n = re.search(r'data-part="([^"]+)"', h); out.append((i.group(1), (n.group(1) + ": " if n else "") + (w[:110] or "a picture")))
    return out
def same(a, b):
    f = lambda h: re.sub(r"\s+", " ", re.sub(r'\sdata-[\w-]+(="[^"]*")?|\s(role|tabindex|style)="[^"]*"', "", inner(h))); return f(a) == f(b)
def chain(html, pid):
    """The clicked element and up to three boxes around it that add something: [(id, short description)], smallest first."""
    b = inner(html); at = H.find_part(b, pid); out = []
    if not at: return []
    for m in re.finditer(r'<([a-zA-Z][\w-]*)([^>]*)\bdata-i="(\d+)"[^>]*>', b[:at[0] + 400]):
        if m.start() > at[0] or re.search(r'class="[^"]*\bdz-(b|bar|st)\b', m.group(0)): continue
        s, e = H.element_at(b, m.start())
        if e < at[1] or (e - s > 5000 and m.start() != at[0]): continue
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b[s:e])).strip()[:110]; k = re.search(r'data-k="(\w+)"', m.group(0)); out.append((m.group(3), (k.group(1) + ": " if k else "") + (t or "picture")))
    out = out[::-1]; keep = out[:1]
    for x in out[1:]:
        if x[1].split(": ")[-1] != keep[-1][1].split(": ")[-1]: keep.append(x)
    return keep[:4]
def locate(html, words):
    """The smallest block that holds these words and is big enough to fix."""
    w = re.sub(r"\s+", " ", words).strip().lower()
    if len(w) < 2: return None
    b = inner(html); best = None
    for m in re.finditer(r'<[a-zA-Z][\w-]*[^>]*\bdata-i="(\d+)"[^>]*>', b):
        s, e = H.element_at(b, m.start())
        if e - s < 5000 and w in re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b[s:e])).lower() and (e - s > 250 or best is None): best = m.group(1)
    return best
def crops(png):
    from PIL import Image
    im = Image.open(png).convert("RGB"); w, h = im.size; r = []
    for n, box, mx in (("full", (0, 0, w, h), (448, 972)), ("top", (0, 0, w, h // 2), (560, 640)), ("bot", (0, h // 2, w, h), (560, 640))): x = im.crop(box); x.thumbnail(mx); p = png[:-4] + n + ".jpg"; x.save(p, quality=90); r.append(p)
    return r
