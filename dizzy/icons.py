"""Icons by name -> real drawings. A page writes <i data-lucide="bell" class="w-6 h-6"></i>; expand() puts the library's svg there.
python3 -I expand.py page.html > out.html   |   python3 -I expand.py --dir DIR  (keeps DIR/raw/<page>.html, rewrites DIR/<page>.html, prints the icon report)"""
import difflib, json, os, re, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"); LIB = json.load(open(H + "/lib.json", encoding="utf-8")); AL = json.load(open(H + "/aliases.json", encoding="utf-8"))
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
