"""Icons by name -> real drawings. A page writes <i data-lucide="bell" class="w-6 h-6"></i>; expand() puts the library's svg there.
python3 -I expand.py page.html > out.html   |   python3 -I expand.py --dir DIR  (keeps DIR/raw/<page>.html, rewrites DIR/<page>.html, prints the icon report)"""
import difflib, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); LIB = json.load(open(H + "/lib.json")); AL = json.load(open(H + "/aliases.json"))
TAG = re.compile(r'<(i|span|svg)\b([^>]*?)\sdata-lucide="([^"]*)"([^>]*?)(?:/>|>\s*</\1>)', re.S)
def find(n):
    n = re.sub(r"[_\s]+", "-", n.strip().lower()); n = re.sub(r"^(lucide|icon)-|-icon$", "", n)
    if n in LIB: return n, True
    if n in AL: return AL[n], True
    for k in (re.sub(r"-(outline|filled|solid|2|3|round)$", "", n), n.replace("trending", "trending")):
        if k in LIB: return k, False
        if k in AL: return AL[k], False
    p = n.split("-")
    if len(p) > 1 and "-".join(p[::-1]) in LIB: return "-".join(p[::-1]), False
    c = difflib.get_close_matches(n, list(LIB) + list(AL), 1, .82)
    if c: return AL.get(c[0], c[0]), False
    for w in p:
        if w in LIB or w in AL: return AL.get(w, w), False
    return "circle", None
def svg(name, attrs):
    m = re.search(r'class="([^"]*)"', attrs); cls = m.group(1) if m else "w-6 h-6"; rest = re.sub(r'\s*(class|width|height|stroke-width)="[^"]*"', "", attrs).strip()
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"{" " + rest if rest else ""}>{LIB[name][0]}</svg>'
def expand(h, rep=None):
    def f(m):
        n, ok = find(m.group(3))
        if rep is not None: rep.append((m.group(3), n, ok))
        return svg(n, m.group(2) + m.group(4))
    return TAG.sub(f, h)
if __name__ == "__main__":
    if sys.argv[1] != "--dir": sys.stdout.write(expand(open(sys.argv[1], encoding="utf-8").read()))
    else:
        d = sys.argv[2]; os.makedirs(d + "/raw", exist_ok=True); R = {}
        for p in sorted(x for x in os.listdir(d) if x.endswith(".html")):
            q = f"{d}/raw/{p}"; t = open(f"{d}/{p}", encoding="utf-8").read()
            if TAG.search(t) or not os.path.exists(q): open(q, "w", encoding="utf-8").write(t)
            r = []; o = expand(open(q, encoding="utf-8").read(), r); open(f"{d}/{p}", "w", encoding="utf-8").write(o); drawn = len(re.findall(r'<svg\b(?=[^>]*viewBox="0 0 24 24")', open(q, encoding="utf-8").read()))
            R[p[:-5]] = {"named": len(r), "exact_name": sum(x[2] is True for x in r), "guessed": [x[:2] for x in r if x[2] is False], "unknown": [x[0] for x in r if x[2] is None], "still_drawn": drawn}
        json.dump(R, open(d + "/icon_report.json.txt", "w"), indent=1); T = lambda k: sum(v[k] if isinstance(v[k], int) else len(v[k]) for v in R.values()); print(d, {k: T(k) for k in ("named", "exact_name", "guessed", "unknown", "still_drawn")})
