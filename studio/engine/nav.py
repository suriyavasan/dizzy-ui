"""The navigation at the bottom is one thing, not a copy on every page. A page that leaves it, a new name, another look: all pages get the new bar at once.
No model is needed: the bar is drawn by free.bar, and on each page only the bar is exchanged."""
import json, re
import browser as BR, dz_html as H, free as F, local as LO, spot as SP
from drawn.expand import LIB, find

KINDS = {**F.BARS, "beside": "the name beside its icon"}
TAG = re.compile(r'<[a-zA-Z][\w-]*[^>]*\bdata-part="tab-bar"[^>]*>')
def old(html):
    """Where the bar stands on this page, or None."""
    m = TAG.search(html)
    if not m: m = next((x for x in re.finditer(r'<[a-zA-Z][\w-]*[^>]*class="[^"]*\bdz-bar\b[^>]*>', html) if html[slice(*H.element_at(html, x.start()))].count("data-to=") > 1), None)
    return H.element_at(html, m.start()) if m else None
def kind_of(html):
    """Which look a bar has that is there already."""
    a = old(html); b = html[a[0]:a[1]] if a else ""
    if not b: return None
    svg = "<svg" in b; words = bool(re.search(r">[^<>]*\w[^<>]*<", re.sub(r"<svg\b.*?</svg>", "", b, flags=re.S)))
    return "words" if words and not svg and "border-b-2" in b else "line" if words and not svg else "float" if "rounded-full" in b and not words and "p-[6px]" in b else "dots" if svg and not words else "beside" if "h-[48px]" in b and svg else "block" if "h-[58px]" in b else "plain"
def make(st, brand, tabs, kind, pages):
    """tabs [{id, name, icon?}], pages [{id, me, html, meta}] -> [{id, html}]. A page that is no tab loses its bar and gets a way back."""
    art = brand.get("art") or {}; kind = kind if kind in KINDS else art.get("bar") if art.get("bar") in KINDS else "plain"; t = st.tokens(brand); names = [x["name"] for x in tabs]; ids = {x["name"]: x["id"] for x in tabs}; own = {x["name"]: x.get("icon") for x in tabs}; out = []
    def icon(n): k = find(own[n])[0] if own.get(n) else None; return (LIB[k][0], k) if k in LIB else st.tab_drawing(n)
    on = [p for p in pages if any(x["id"] == p["me"] for x in tabs)] if len(tabs) > 1 else []; bars = {}
    if on:
        P = list(dict.fromkeys(p["me"] for p in on)); raw = "".join(f'<div data-bar="{i}">' + F.bar(kind, names, next(x["name"] for x in tabs if x["id"] == i), t, ids, art, icon).strip().replace("absolute bottom-0 left-0 ", "", 1) + "</div>" for i in P)
        from orchestrator import wrap
        base = next((p for p in on if (p.get("meta") or {}).get("mclass") is not None), None); meta = base["meta"] if base else {"mclass": "", "mstyle": "", "status": "dark", "map": {}, "base": ""}
        r = st.c.compile(wrap(f'<div class="dz-b">{raw}</div>', meta, brand), brand, "nav", prev=meta)["html"]; css = "".join(re.findall(r"<style[^>]*>(.*?)</style>", r, re.S))
        for i in P: m = re.search(rf'<div[^>]*data-bar="{re.escape(i)}"[^>]*>', r); a, b = H.element_at(r, r.index("<nav", m.end())); bars[i] = r[a:b]
    for p in pages:
        h = p["html"]; at = old(h); back = False
        if at: h = h[:at[0]] + h[at[1]:]
        if p["me"] in bars:
            w = re.search(r'<div\b[^>]*\bdata-nb="[^>]*>', h)   # the way back that was put here when the page left the navigation
            if w: x, y = H.element_at(h, w.start()); h = h[:x] + h[y:]
            n = SP.top_id(h); root = n + 1; k = [n]
            def num(m): k[0] += 1; return f' data-i="{k[0]}"'
            b = re.sub(r'\sdata-(?:i|go|tr|k|ok|miss|cz|toggle|pick|on)(?:="[^"]*")?|\s(?:role|tabindex)="[^"]*"', "", bars[p["me"]]); b = re.sub(r'<(nav|div|span|svg|i)\b(?=[\s>])', lambda m: f'<{m[1]} data-i="§"', b); b = re.sub(r' data-i="§"', num, b)
            b = re.sub(r'(<div data-i="\d+")([^>]*\bdata-to="([^"]*)")', lambda m: m[1] + m[2] + (' data-ok="1" aria-current="page"' if m[3] == p["me"] else f' data-go="{m[3]}" data-tr="none" role="button" tabindex="0"') + ' data-k="tab"', b)
            foot = re.search(r'<[a-zA-Z][\w-]*[^>]*class="[^"]*\bdz-bar\b[^>]*>', h); b = LO.tied(b, str(root))
            if not foot: b = re.sub(r'class="', 'class="dz-bar ', b, count=1)
            m = re.search(r'<div class="m[^>]*>', h); s, e = H.element_at(h, foot.start() if foot else m.start()); cut = h.rfind("</", s, e); h = h[:cut] + b + h[cut:]; rule = f"/*cz{root}*/{LO.only(css.replace('[data-m="nav"]', f'[data-m="{LO.home_of(h)}"]'), LO.classes(b), str(root))}/*cz*/"
            q = re.search(r"<style[^>]*>", h)
            if q: x = h.index("</style>", q.end()); h = h[:x] + rule + h[x:]
            else: h = f"<style>{rule}</style>" + h
        elif at and 'data-go="back"' not in h and not p.get("first"):
            o = SP.outline(st, h, brand); n = SP.top_id(h) + 1
            if o and o.get("top"):
                b = f'<div data-i="{n}" style="display:flex;width:100%"><button type="button" data-i="{n + 1}" data-go="back" data-k="icon" aria-label="Back" style="display:grid;place-items:center;width:44px;height:44px;margin-left:-10px;background:transparent;border:0;color:inherit;cursor:pointer">{SP.ico("chevron-left", "24px").replace("<svg ", f"""<svg data-i="{n + 2}" """, 1)}</button></div>'
                a = H.find_part(h, o["top"])[0]; h2 = SP.put(h, a, b); r = SP.seat(st, h2, brand, [str(n)], {**o, "gap": 8})[0]; row = r.get("part") or b
                if "dz-st" not in p["html"]: row = row.replace('style="', 'style="padding-top:var(--st,48px);', 1)   # the page began behind the clock: the arrow stands under it
                row = row.replace("<div ", '<div data-nb="1" ', 1)
                h = SP.swap(h2, n, row) if not r.get("gone") else h; back = True
        out.append({"id": p["id"], "html": h, "back": back})
    return {"pages": out, "kind": kind}
