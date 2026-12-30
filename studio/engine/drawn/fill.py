"""Orchestration step (run 30+): the model names a picture, chart or map, this file draws it. Used together with expand.py (icons).
<div data-photo="running shoe" class="w-full h-[300px] rounded-2xl"></div>                      standard placeholder picture
<div data-chart="bar" data-values="12,30,18" data-labels="Mon,Tue,Wed" data-active="1" data-show="£30" class="w-full h-[140px] text-[#0B6B5C]"></div>
     kinds: bar, line, area, donut, ring (one value 0-100). Optional: data-target="25" data-target-label="Goal", data-center="64%|charged", data-colors="#..,#.."
<div data-map="route" data-from="Home" data-to="Office" class="absolute inset-0 text-[#0B6B5C]"></div>  kinds: route, pins, plain. data-tone="dark"
python3 -I fill.py page.html > out.html"""
import html, json, os, re, sys
TAG = re.compile(r'<(div|i|span|img)\b([^>]*?\sdata-(photo|chart|map)="([^"]*)"[^>]*?)(?:/>|>\s*</\1>|(?<=")>(?=\s*<))', re.S)
e = lambda s: html.escape(html.unescape(s), quote=False)
def at(a, k, d=""):
    m = re.search(rf'\s{k}="([^"]*)"', a); return html.unescape(m.group(1)) if m else d
def split(c):   # colour of the chart apart from the layout classes
    col = [k for k in c.split() if re.fullmatch(r"text-(\[#[0-9A-Fa-f]{3,8}\]|white|black|[a-z]+-\d{2,3})(/\d+)?", k)]
    return " ".join(k for k in c.split() if k not in col), " ".join(col)
def height(c):
    m = re.search(r"(?:^|\s)(?:min-)?(?:h|size)-(?:\[([\d.]+)px\]|([\d.]+)(?=\s|$))", c); return float(m.group(1) or float(m.group(2)) * 4) if m else (300 if "h-full" in c or "inset-0" in c or "aspect-" in c else 0)
def nums(s):
    o = []
    for x in re.split(r"\s*[,;|]\s*", s.strip()):
        m = re.search(r"-?\d+(?:\.\d+)?", x.replace(" ", ""))
        if m: o.append(float(m.group(0)))
    return o[:60]
def words(s): return [x.strip() for x in re.split(r"\s*[,;|]\s*", s)] if s.strip() else []
PIC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px;max-width:60%;max-height:60%;flex:none;opacity:.6"><rect width="18" height="18" x="3" y="3" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/></svg>'
USER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="width:{s}px;height:{s}px;max-width:60%;max-height:60%;flex:none;opacity:.6"><circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 0 0-16 0"/></svg>'
PERSON = re.compile(r'\b(portrait|person|woman|man|avatar|girl|boy|face|people|headshot)\b')
WHITE = re.compile(r'class="(?![^"]*\bbg-)[^"]*\btext-white')
def photo(name, a, after=""):
    c = at(a, "class", "w-full h-40"); h = height(c); dark = bool(re.search(r"(^|\s)absolute(\s|$)", c)) and h >= 120 and bool(WHITE.search(after))
    if not re.search(r"(^|\s)(h|size|aspect|inset|min-h)-", c): c += " h-40"; h = 160
    cap = f'<span style="font:500 13px/1.3 system-ui,sans-serif;max-width:80%;text-align:center;opacity:.72">{e(name[:1].upper() + name[1:])}</span>' if h >= 130 and not dark else ""
    pos = "" if re.search(r"(^|\s)(absolute|relative|fixed)(\s|$)", c) else "position:relative;"
    st = "background:#667085;color:rgba(255,255,255,.55)" if dark else "background-color:rgba(127,140,160,.2)"
    return f'<div class="{c}" role="img" data-ph="{html.escape(name)}" aria-label="{html.escape(name)}" style="{pos}{st};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;overflow:hidden">{(USER if 0 < h <= 96 and PERSON.search(name) else PIC).format(s=40 if h >= 130 else 22)}{cap}</div>'
GRID = "rgba(127,140,160,.22)"
def labrow(L, n, act, gap):
    if not L: return ""
    if len(L) == n and n <= 14:   # long names would run into each other: the first word says enough
        fit = max(4, int(330 / n / 5.8)); L = [x if len(x) <= fit else (lambda w: w if 2 < len(w) <= fit else x[:fit - 1].rstrip() + "…")(x.split()[0]) for x in L]
    if len(L) == n and n <= 14: return f'<div style="display:flex;gap:{gap}px;margin-top:6px">' + "".join(f'<span style="flex:1 1 0;min-width:0;text-align:center;font-size:11px;line-height:16px;white-space:nowrap;{"font-weight:600" if i == act else "opacity:.72"}">{e(x)}</span>' for i, x in enumerate(L)) + "</div>"
    if len(L) > 7: L = [L[round(i * (len(L) - 1) / 4)] for i in range(5)]
    return '<div style="display:flex;justify-content:space-between;margin-top:6px;font-size:11px;line-height:16px;opacity:.72">' + "".join(f"<span>{e(x)}</span>" for x in L) + "</div>"
def chart(kind, a):
    V = nums(at(a, "data-values")); L = words(re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", at(a, "data-labels")) if re.search(r"[£$€₹¥]", at(a, "data-labels") or "") else at(a, "data-labels")); c, col = split(at(a, "class", "w-full h-40")); show = at(a, "data-show"); kind = kind.strip().lower()
    M = [re.sub(r"[^\d.]", "", x) for x in L]
    if len(L) >= 3 and len(V) != len(L) and all(re.fullmatch(r"[£$€₹¥]\s?\d[\d.]*", x) for x in L): V = [float(x) for x in M]   # amounts as labels: they are the values
    if not V: return photo("chart", a)
    act = at(a, "data-active"); act = int(act) if act.isdigit() and int(act) < len(V) else None; C = words(at(a, "data-colors")); al = html.escape(f"{kind} chart: " + ", ".join(f"{(L[i] + ' ') if len(L) == len(V) else ''}{v:g}" for i, v in enumerate(V)))
    if not re.search(r"(^|\s)(h|size|aspect)-", c): c += " h-40"
    if kind in ("donut", "ring", "pie", "gauge"):
        one = kind in ("ring", "gauge") or len(V) == 1; tot = 100 if one else sum(V) or 1; V = [min(max(V[0], 0), 100)] if one else [max(v, 0) for v in V[:6]]; o = 0; seg = f'<circle cx="18" cy="18" r="15.9155" fill="none" stroke="{GRID}" stroke-width="3.6"/>'
        for i, v in enumerate(V):
            p = v / tot * 100; g = 0 if one or len(V) == 1 else 1; col1 = C[i] if i < len(C) and re.fullmatch(r"#[0-9A-Fa-f]{3,8}", C[i]) else "currentColor"
            seg += f'<circle cx="18" cy="18" r="15.9155" fill="none" stroke="{col1}" stroke-width="3.6" stroke-dasharray="{max(p - g, .3):.1f} {100 - max(p - g, .3):.1f}" stroke-dashoffset="{25 - o:.1f}"{"" if col1 != "currentColor" else f""" opacity="{(1, .62, .38, .24, .16, .1)[i]}" """}{" stroke-linecap=" + chr(34) + "round" + chr(34) if one else ""}/>'; o += p
        mid = (words(at(a, "data-center").replace(",", "\u201a")) + [""])[:2] if at(a, "data-center") else [show, ""]; small = height(c) and height(c) < 72; mid = [x.replace("\u201a", ",") for x in mid]
        t = f'<div style="position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;line-height:1.15"><b style="font-size:{12 if small else 22}px;font-weight:600">{e(mid[0])}</b>' + (f'<span style="font-size:12px;opacity:.75;margin-top:2px">{e(mid[1])}</span>' if mid[1] and not small else "") + "</div>" if mid[0] else ""
        return f'<div class="{c}" role="img" aria-label="{al}" style="{"" if "absolute" in c else "position:relative;"}flex:none"><svg class="{col}" viewBox="0 0 36 36" style="width:100%;height:100%;display:block">{seg}</svg>{t}</div>'
    T = nums(re.sub(r"(?<=\d),(?=\d{2,3}\b)", "", at(a, "data-target") or ""))[:1]; T = [x for x in T if min(0, *V) * 2 <= x <= max(V) * 2];   # "5,400" is one number; a goal on another scale than the values would flatten the chart
    lo = 0 if kind == "bar" else min(V + T); hi = max(V + T); pad = (hi - lo) * .12 or abs(hi) * .1 or 1
    if kind != "bar": lo = lo - pad
    y = lambda v: max(0, min(100, (v - lo) / ((hi + pad) - lo) * 100)) ; n = len(V); spark = not L and not show
    grid = "" if spark else "".join(f'<i style="position:absolute;left:0;right:0;bottom:{q}%;border-top:1px solid {GRID}"></i>' for q in (0, 50, 100))
    tl = f'<i style="position:absolute;left:0;right:0;bottom:{y(T[0]):.1f}%;border-top:1.5px dashed currentColor;opacity:.6"></i>' + (f'<span style="position:absolute;right:0;bottom:calc({y(T[0]):.1f}% + 2px);font-size:11px;line-height:14px">{e(at(a, "data-target-label"))}</span>' if at(a, "data-target-label") and kind != "bar" else "") if T else ""
    if kind == "bar":
        gap = 10 if n <= 7 else 6 if n <= 12 else 2; tag = lambda i: f'<span style="position:absolute;bottom:calc({y(V[i]):.1f}% + 3px);left:50%;transform:translateX({"-50%" if 0 < i < n - 1 else "-30%" if i == 0 else "-70%"});font-size:12px;line-height:14px;font-weight:600;white-space:nowrap">{e(show)}</span>' if show and i == (act if act is not None else V.index(max(V))) else ""
        plot = f'<div style="position:absolute;inset:0;display:flex;gap:{gap}px">' + "".join(f'<div style="flex:1 1 0;min-width:0;position:relative"><div class="{col}" style="position:absolute;left:0;right:0;bottom:0;margin:auto;max-width:36px;height:{max(y(v), 1.5 if v else 0):.1f}%;background:currentColor;border-radius:{5 if n <= 12 else 2}px {5 if n <= 12 else 2}px 0 0;opacity:{1 if act is None or i == act else .32}"></div>{tag(i)}</div>' for i, v in enumerate(V)) + "</div>"
    else:
        X = [i / (n - 1) * 100 if n > 1 else 50 for i in range(n)]; P = " ".join(f"{x:.1f},{100 - y(v):.1f}" for x, v in zip(X, V)); k = act if act is not None else n - 1; gap = 0
        fill = f'<polygon points="0,100 {P} 100,100" fill="currentColor" opacity=".14"/>' if kind == "area" else ""
        plot = f'<svg class="{col}" viewBox="0 0 100 100" preserveAspectRatio="none" style="position:absolute;inset:0;width:100%;height:100%;overflow:visible">{fill}<polyline points="{P}" fill="none" stroke="currentColor" stroke-width="{2 if spark else 2.5}" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>'
        if not spark:
            plot += f'<i class="{col}" style="position:absolute;left:{X[k]:.1f}%;bottom:{y(V[k]):.1f}%;width:10px;height:10px;margin:0 0 -5px -5px;border-radius:9px;background:currentColor"></i>'
            if show: plot += f'<span style="position:absolute;bottom:calc({y(V[k]):.1f}% + 9px);{f"right:{max(0, 100 - X[k] - 8):.0f}%" if X[k] > 50 else f"left:{max(0, X[k] - 8):.0f}%"};font-size:12px;line-height:14px;font-weight:600;white-space:nowrap">{e(show)}</span>'
        if len(L) == n and n > 2: L = L if n <= 7 else L; 
    leg = f'<div style="display:flex;align-items:center;gap:6px;margin-top:6px;font-size:11px;line-height:16px;opacity:.8"><i style="width:18px;border-top:1.5px dashed currentColor"></i>{e(at(a, "data-target-label"))}</div>' if T and kind == "bar" and at(a, "data-target-label") else ""
    lab = leg and labrow(L, n, act, gap) + leg or labrow(L, n if kind == "bar" else -1, act, gap)
    return f'<div class="{c}" role="img" aria-label="{al}" style="display:flex;flex-direction:column"><div style="position:relative;flex:1 1 0;min-height:0;margin-top:{0 if spark else 16 if show else 4}px">{grid}{plot}{tl}</div>{lab}</div>'
SHAPES = [[(62, 262), (246, 262), (246, 168), (330, 168)], [(330, 262), (150, 262), (150, 168), (62, 168)], [(62, 168), (150, 168), (150, 262), (330, 262)], [(330, 168), (246, 168), (246, 262), (62, 262)]]
LIBI = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/lib.json"))
MOVER = {"walk": "footprints", "bus": "bus", "bike": "bike", "car": "car", "package": "package", "truck": "truck", "train": "train-front", "ship": "ship", "scooter": "bike", "taxi": "car-taxi-front"}
def along(P, f):   # the point a share f of the way along a line, and the line up to it
    L = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(P, P[1:])]; r = max(0, min(1, f)) * sum(L); done = [P[0]]
    for (a, b), l in zip(zip(P, P[1:]), L):
        if r <= l: q = (a[0] + (b[0] - a[0]) * r / l, a[1] + (b[1] - a[1]) * r / l); return q, done + [q]
        r -= l; done.append(b)
    return P[-1], P
def mapp(kind, a):
    """kinds: route (data-from, data-to; optional data-time, data-alt = time of a second way, data-via, data-mode="walk", data-progress="0.6" data-mover="bike"),
    pins (data-pins="Cafe Rua,Bakery 9" or prices, data-active="0"), nav (turn by turn: data-turn="left|right|straight", data-street), plain. data-tone="dark"."""
    c, col = split(at(a, "class", "w-full h-60")); dark = at(a, "data-tone") == "dark"; bg, bl, pk, wa, rd = ("#1B2430", "#222D3A", "#1F3A31", "#1D3B52", "#344252") if dark else ("#E9EDF0", "#DFE4E8", "#CDE5CF", "#BFDDF0", "#FFFFFF")
    if not re.search(r"(^|\s)(h|size|aspect|inset)-", c): c += " h-60"
    f, t = at(a, "data-from"), at(a, "data-to"); ink, chip = ("#F5F7FA", "#2B3746") if dark else ("#1D2433", "#FFFFFF")
    roads = "M-80 70H480M-80 168H480M-80 262H480M-80 372H480M-80 480H480M-80 590H480M-80 700H480M-80 800H480M62 -10V860M150 -10V860M246 -10V860M330 -10V860"
    s = f'<path d="M76 84h60v70H76zM260 182h56v66h-56zM76 276h60v82H76zM164 494h68v82h-68z" fill="{bl}"/><path d="M164 84h68v70h-68zM260 386h130v80H260z" fill="{pk}"/><path d="M-80 420C70 400 120 470 200 520S330 640 480 620V690C320 700 250 640 180 590S60 480 -80 500z" fill="{wa}"/><path d="{roads}" stroke="{rd}" stroke-width="11" fill="none"/><path d="M-80 384L160 200 480 -40" stroke="{rd}" stroke-width="15" fill="none"/>'
    hx = re.search(r"#([0-9a-fA-F]{6})", col or ""); lin = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    lum = sum(k * lin(int(hx.group(1)[i:i + 2], 16) / 255) for k, i in ((.2126, 0), (.7152, 2), (.0722, 4))) if hx else 0; onc = "#1D2433" if lum > .3 else "#FFFFFF"   # dark words on a light accent
    cut = lambda n: n if len(n) <= 24 else n[:23].rstrip() + "\u2026"
    def tag(x, y, n, on=0):   # a label that always stays inside the map; y = its top
        n = cut(n); w = len(n) * 6.8 + 20; x0 = min(max(x - w / 2, 10), 380 - w); fc, tc = ("currentColor", onc) if on else (chip, ink)
        return f'<g transform="translate({x0:.0f} {y:.0f})"><rect width="{w:.0f}" height="24" rx="12" fill="{fc}" stroke="{chip}" stroke-width="{1.5 if on else 0}"/><text x="{w/2:.0f}" y="16" text-anchor="middle" font-size="12" font-weight="600" font-family="system-ui,sans-serif" fill="{tc}">{e(n)}</text></g>'
    dot = lambda x, y: f'<circle cx="{x}" cy="{y}" r="11" fill="{chip}"/><circle cx="{x}" cy="{y}" r="6.5" fill="currentColor"/>'
    drop = lambda x, y: f'<path d="M{x} {y+2}c-10-12-14-17-14-24a14 14 0 0 1 28 0c0 7-4 12-14 24z" fill="currentColor" stroke="{chip}" stroke-width="2"/><circle cx="{x}" cy="{y-22}" r="5" fill="{chip}"/>'
    pth = lambda P: "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in P); ln = lambda P, w, x="", c="currentColor": f'<path d="{pth(P)}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" fill="none"{x}/>'
    pl = words(at(a, "data-pins")); act = at(a, "data-active"); sh = ""
    if kind == "nav":
        k = at(a, "data-turn", "right"); left = "left" in k; ahead = "straight" in k or "ahead" in k; P = [(150, 560), (150, 168)] if ahead else [(150, 560), (150, 372), (62, 372), (62, 168)] if left else [(150, 560), (150, 372), (330, 372), (330, 262)]
        s += ln(P, 15, "", chip) + ln(P, 9) + f'<circle cx="150" cy="560" r="23" fill="{chip}"/><path d="M150 543l12 30-12-7-12 7z" fill="currentColor"/>'
        if at(a, "data-street"): n = at(a, "data-street"); sh = tag(195 + (len(cut(n)) * 3.4 + 26 if ahead else 0), 262 if ahead else 332, n)
        s = f'<g transform="translate(45 0)">{s}</g>' + sh
    elif kind == "route" or (kind == "pins" and not pl and f and t):
        P = SHAPES[sum(map(ord, f + t)) % 4] if f and t else SHAPES[0]; (x1, y1), (x2, y2) = P[0], P[-1]; walk = at(a, "data-mode") in ("walk", "walking", "foot"); pr = nums(at(a, "data-progress")); alt = at(a, "data-alt"); tm = at(a, "data-time")
        if kind == "route":
            if alt: A = [P[0], (x1, y2), P[-1]]; s += ln(A, 5, "", "#8A94A6"); sh += tag((x1 + P[1][0]) / 2, y2 - 12, alt)
            dash = ' stroke-dasharray="1 11"' if walk else ""
            if pr:
                q, done = along(P, pr[0] / 100 if pr[0] > 1 else pr[0]); s += ln(P, 6, dash) + ln(done, 6, "", "#8A94A6")
                ic = LIBI.get(MOVER.get(at(a, "data-mover"), at(a, "data-mover")), LIBI["navigation"])[0]; sh += f'<circle cx="{q[0]:.0f}" cy="{q[1]:.0f}" r="19" fill="currentColor" stroke="{chip}" stroke-width="3"/><g transform="translate({q[0]-10:.0f} {q[1]-10:.0f}) scale(.83)" fill="none" stroke="{onc}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ic}</g>'
            else: s += ln(P, 6, dash)
            if at(a, "data-via"): v = P[1]; s += f'<circle cx="{v[0]}" cy="{v[1]}" r="8" fill="{chip}" stroke="currentColor" stroke-width="4"/>'; sh += tag(v[0], v[1] + 14 if v[1] == 262 else v[1] - 38, at(a, "data-via"))
            if tm and not pr: sh = tag(P[1][0], 213, tm, 1) + sh
        s += dot(x1, y1) + drop(x2, y2); sh += (tag(x1, y1 + 15, f) if f else "") + (tag(x2, y2 + 8, t) if t else ""); s += sh
    elif kind == "pins":
        XY = [(196, 215), (62, 168), (330, 168), (90, 300), (310, 300), (196, 120)]; pl = pl or [f, t, ""]; on = int(act) if act.isdigit() else -1
        for i, (n, (x, y)) in reversed(list(enumerate(zip(pl[:6], XY)))): s += (tag(x, y - 12, n, i == on) if re.match(r"^[^A-Za-z]{0,4}\d", n) else drop(x, y) + (tag(x, y + 8, n, i == on) if n else ""))
    s = f'<rect width="390" height="844" fill="{bg}"/>' + s
    hh = height(c); y0 = (round(max(0, 215 - hh / 2)) if kind != "nav" else round(max(0, 420 - hh / 2))) if 0 < hh < 300 and "inset-0" not in c.split() else 0
    if y0 and hh >= 250 and "top-0" in c.split(): y0 = min(y0, round(307 - hh))   # a short map at the very top: keep pins below the back button
    said = "Map" + (f" from {f} to {t}" if f and t else f" with {', '.join(x for x in pl if x)}" if any(pl) else "")
    return f'<div class="{c}" role="img" aria-label="{html.escape(said)}" style="overflow:hidden"><svg class="{col}" viewBox="0 {y0} 390 {844 - y0}" preserveAspectRatio="xMidYMin slice" style="width:100%;height:100%;display:block">{s}</svg></div>'
def fill(h, rep=None):
    def f(m):
        k, v, a = m.group(3), html.unescape(m.group(4)), m.group(2)
        if rep is not None: rep.append((k, v))
        return photo(v or "photo", a, h[m.end():m.end() + 900]) if k == "photo" else chart(v, a) if k == "chart" else mapp(v, a)
    return TAG.sub(f, h)
if __name__ == "__main__": sys.stdout.write(fill(open(sys.argv[1], encoding="utf-8").read()))
