"""A new component for an app that is drawn freely: the design model draws exactly what was asked for, in the colours, letters and corners of this app.
The drawing is then turned into a part of the library, with its looks on the elements themselves. Nothing of it goes online."""
import json, os, re
import browser as BR, dz_html as H, llm as M, spot as SP
from drawn import named
LEAD = re.compile(r"^\s*(?:(?:please|now|then|also|ok|can you|could you|i (?:want|need)(?: you)? to|i (?:want|need)|let'?s)\s+)*(?:(?:create|make|design|build|invent|draw|generate|add)\s+)?(?:me\s+)?(?:(?:an?|the|my|one|another|new|own|custom)\s+)*", re.I)
TAIL = re.compile(r"\s*\b(?:that|which|with|showing|shows|where|when|so|to|for|of the|on the|in the|like|having|containing)\b.*$|[,.;:(!?\n].*$", re.I | re.S)
def called(words):
    """The short name of what is asked for: "Create a component that shows a bus ticket with a barcode" -> Bus ticket"""
    t = LEAD.sub("", str(words or "").strip(), count=1); m = re.match(r"(?:[\w-]+\s+){0,2}?(?:components?|widgets?|parts?)\b\s*(?:(?:that|which|to|and)\s+)?(?:(?:shows?|displays?|showing|lists?|like|for|with|of|called|named|has|is)\b\s*)?[:,-]?\s*(?:(?:an?|the|my|our|all|new)\s+)*", t, re.I); own = ""
    if m:
        own = re.sub(r"\s*\b(components?|widgets?|parts?)\b.*$", "", t[:m.end()], flags=re.I | re.S).strip(); rest = t[m.end():].strip(); t = own if own else rest or t
    else: t = re.sub(r"\s+(?:components?|widgets?)\b.*$", "", t, flags=re.I | re.S)
    n = TAIL.sub("", t).strip(" \"'“”") or t.strip(); n = " ".join(n.split()[:4]); n = re.sub(r"\s+(a|an|the|and|or|of|in|on)$", "", n)[:32].strip()
    g = re.search(r"\b(card|section|block|panel|row|list|box|tile|banner)\s+(?:for|of|about|with)\s+(?:the|a|an|my|our)?\s*([\w-]+(?:\s+(?!with|that|and|in|on|for)[\w-]+)?)", t, re.I)
    if g and n.lower() == g[1].lower(): n = f"{g[2]} {g[1].lower()}"[:32]
    return (n[:1].upper() + n[1:]) or "New part"
SYS = "You are Dizzy, a senior mobile product designer who writes front-end code. You draw ONE new component for an existing app. It is exactly the thing that was asked for, and it looks as if it had always been part of this app."
WHAT_SYS = "You plan what stands in one component of a phone app. You answer with one JSON object and nothing else."
WHAT = """App: {app}. {about}
Someone asks for this component: "{shows}"

List what stands in it, from top to bottom, 3 to 7 lines. Each line is one thing people see, with its real words and figures for this app. Everything that was asked for has its own line, with the word that was used for it. Nothing that does not belong to it.
Example for "a boarding pass with a QR code": {{"lines": ["Head: airline name 'Nordic Air', at the right 'Boarding pass'", "Large route: OSL to CPH with a small plane between them", "Row of three: Gate B12, Seat 14C, Boards 09:40", "Dashed tear line", "QR code", "Small text: booking K7PQ2"]}}
Answer: {{"lines": ["...", "..."]}}"""
def what(st, app, about, need):
    try: d = st.llm.json(WHAT_SYS, WHAT.format(app=app, about=str(about or "")[:300], shows=need["shows"]), None, 420, prefill='{"lines": ["', temp=.2)
    except M.Stopped: raise
    except Exception as e: print("  what:", str(e)[:200], flush=True); return []
    return [str(x).strip()[:140] for x in (d.get("lines") if isinstance(d, dict) and isinstance(d.get("lines"), list) else []) if str(x).strip()][:7]
def ask(st, app, need, look, lines, note=""):
    return (f"App: {app}.\n{look}\n\nThe new component: {need['shows']}\nIts name: {need['name']}.\n" + ("What stands in it, from top to bottom:\n" + "\n".join("- " + x for x in lines) + "\n" if lines else "") + f"{note}\n"
            "Write only this component, as one <div> with Tailwind utility classes, 350 px wide at most and 80 to 420 px high. It is one closed thing: no page title above it and no bar at the bottom. Normal flow with flex or grid, nothing fixed. "
            "Icons by name with <i data-lucide=\"name\">. "
            + ("A barcode is <div data-code=\"bar\"></div>, a QR code is <div data-code=\"qr\"></div>, both are drawn for you. " if re.search(r"(?i)\b(bar|qr)[ -]?codes?\b|\bqr\b", " ".join([need["shows"], *lines])) else "") +
            "No photos. A dial, a curve or a shape is one clean inline <svg> with a viewBox and at most 12 shapes. Of a long row or grid of equal things show at most 16, and what is chosen, free or taken looks different.\n"
            f"Real content for this app, no empty frames. Everything that was asked for is in it and can be recognised at once: {need['shows']}")
def make(st, app, about, need, brand, page=None):
    """-> a part for brand.own, or (None, why)"""
    import free as F, local as LO
    from orchestrator import wrap
    t = st.tokens(brand); art = brand.get("art"); look = ("The look of this app:\n" + F.art_lines(art, True) if art else "") + LO.system_note(brand); meta = (page or {}).get("meta") or {"mclass": "", "mstyle": "", "status": "dark", "map": {}, "base": ""}
    st.step("Deciding what stands in it", phase="plan"); lines = what(st, app, about, need)
    names = {k: v for k, v in t.items() if k in ("primary", "onp", "soft", "onsoft", "surface", "text", "muted", "line", "s500", "ok", "warn", "bad") and re.fullmatch(r"#[0-9a-fA-F]{6}", str(v))}; note = why = ""
    for n in range(3):
        st.step("Drawing it" if not n else "Drawing it once more", phase="draw"); h = st.llm.text(SYS, ask(st, app, need, look, lines, note), "design", "<div", 1500, .3 + .2 * n, until=H.closes(1))
        if st.llm.stop.is_set(): raise M.Stopped()
        try: a, b = H.element_at(h, 0); h = h[a:b]
        except Exception: h = ""
        h = h if h.endswith("</div>") else H.close_all(h) if h.count("<") > 4 else ""
        if not h: why = note = "Your last answer was not finished. Keep it short."; continue
        if os.environ.get("DIZZY_SHOW"): print(lines, h, flush=True)
        h = re.sub(r"(?<![\w-])(?:fixed|sticky)(?![\w-])", "", h); h = re.sub(r"\sdata-(?:i|go|tr|toggle|pick|on|ok|miss|k|m)(?:=\"[^\"]*\")?", "", named(h))
        r = st.c.compile(wrap(f'<div class="dz-b"><div class="px-5 pt-[180px]">{h}</div></div>', meta, brand), brand, "part", prev=meta)["html"]; r = st.icons(r)
        m = re.search(r'<div[^>]*class="[^"]*\bpx-5 pt-\[180px\][^>]*>\s*<[^>]*?data-i="(\d+)"', r)
        if not m: why = note = "Your last answer was empty."; continue
        f = st.c.b.eval(BR._js(BR.PAGE) + f"\ndzFlat({json.dumps(m[1])},{json.dumps({'colors': names, 'head': (art or {}).get('fonts', {}).get('head', '')})})", st.c.page(r, brand))
        if not f or f["h"] < 30: why = note = "Your last answer was empty."; continue
        if f["out"]: why = note = "In your last answer something hung out below or beside the part. Keep everything inside."; continue
        if f["tight"] and n < 2: why = note = "In your last answer too much stood side by side: words were squeezed into a narrow column. Put those things under each other, each on its own line."; continue
        W = re.findall(r">\s*([^<>]{2,30}?)\s*<", f["html"])
        if n < 2 and any(W.count(x) > 4 for x in set(W)): why = note = "Your last answer repeated the same words again and again. Show fewer things, each with its own real content."; continue
        if f["h"] > (500 if n < 2 else 620): why = note = "Your last answer was much too high. Keep it under 420 px."; continue
        if len(f["html"]) > 13500: why = note = "Your last answer had too many shapes. Draw it with far fewer."; continue
        o = {"c": "own-" + (re.sub(r"[^a-z0-9]+", "-", need["name"].lower()).strip("-")[:34] or "part"), "title": need["name"], "use": need["shows"][:140], "say": need["name"], "demo": {}, "html": f["html"]}; have = {x["c"] for x in brand.get("own") or []}; base = o["c"]; k = 2
        while o["c"] in have: o["c"] = f"{base}-{k}"; k += 1
        why = st.c.try_part(o, brand)
        if not why: return o, ""
        print("  part:", why, flush=True); note = f"Your last version had problems: {why}. Make it again without them."
    return None, why
