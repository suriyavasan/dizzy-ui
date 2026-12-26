"""Small HTML helpers: balanced-tag stop rule, part extraction and replacement, page normalising."""
import re
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
TAG = re.compile(r"<!--.*?-->|<(/?)([a-zA-Z][\w:-]*)((?:\"[^\"]*\"|'[^']*'|[^>\"'])*?)(/?)>", re.S)

def closes(depth0=1):
    """Stop rule: true once the element that was opened by forced text is closed again."""
    st = {"pos": 0, "d": depth0}
    def f(s):
        for m in TAG.finditer(s, st["pos"]):
            st["pos"] = m.end()
            if m.group(2) is None: continue
            if m.group(1): st["d"] -= 1
            elif not m.group(4) and m.group(2).lower() not in VOID: st["d"] += 1
            if st["d"] <= 0: return True
        return False
    return f

def open_tags(s):
    st = []
    for m in TAG.finditer(s):
        if m.group(2) is None: continue
        n = m.group(2).lower()
        if m.group(1):
            if n in st: st = st[:len(st) - 1 - st[::-1].index(n)]
        elif not m.group(4) and n not in VOID: st.append(n)
    return st

def close_all(s):
    """Finish text that hit a length limit: drop a half-written tag, then close what is open."""
    i = s.rfind("<")
    if i > s.rfind(">"): s = s[:i]
    return s + "".join(f"</{t}>" for t in reversed(open_tags(s)))

def element_at(html, start):
    """(start, end) of the element whose opening tag begins at `start`."""
    d = 0
    for m in TAG.finditer(html, start):
        if m.group(2) is None: continue
        if m.group(1): d -= 1
        elif not m.group(4) and m.group(2).lower() not in VOID: d += 1
        if d <= 0: return start, m.end()
    return start, len(html)

def find_part(html, pid):
    m = re.search(r'<[a-zA-Z][\w-]*[^>]*\bdata-i="%s"' % re.escape(str(pid)), html)
    return element_at(html, m.start()) if m else None

def number(html):
    """Give every element inside <body> a stable id (data-i), so UI, agents and links can point at it."""
    b = re.search(r"<body[^>]*>", html, re.I); base = b.end() if b else 0; used = [int(x) for x in re.findall(r'data-i="(\d+)"', html)]; n = [max(used, default=0)]
    def f(m):
        if m.group(2) is None or m.group(1) or "data-i=" in m.group(3) or m.group(2).lower() in ("script", "style"): return m.group(0)
        n[0] += 1; return f'<{m.group(2)} data-i="{n[0]}"{m.group(3)}{m.group(4)}>'
    head, body = html[:base], html[base:]
    # graphics stay one object: number only the outer <svg>
    out, pos = [], 0
    for s in re.finditer(r"<svg\b.*?</svg>", body, re.S | re.I):
        out.append(TAG.sub(f, body[pos:s.start()])); inner = s.group(0); m = TAG.match(inner); out.append(f(m) + inner[m.end():] if m else inner); pos = s.end()
    out.append(TAG.sub(f, body[pos:])); return head + "".join(out)

def plain(html): return re.sub(r'\s*data-i="\d+"', "", html)
def extract(t):
    t = re.sub(r"<think>.*?</think>", "", t, flags=re.S); m = re.search(r"```(?:html)?\s*(.*?)```", t, re.S)
    if m: t = m.group(1)
    i = t.lower().find("<!doctype"); return (t[i:] if i >= 0 else t).strip()
def clean_head(html):
    """The model now and then forgets the Tailwind line, leaves a style open or links to something outside. The head is always rebuilt: Tailwind plus the page's own styles."""
    m = re.search(r"<body\b", html, re.I)
    if not m: return html
    top, rest = html[:m.start()], html[m.start():]; css = []
    for x in re.finditer(r"<style[^>]*>(.*?)(?=</style>|</head>|<script|<link|<meta|$)", top, re.S | re.I):
        c = x.group(1); css.append(c[:c.rfind("}") + 1])
    rest = re.sub(r"<script\b[^>]*\bsrc=[^>]*>\s*</script>|<link\b[^>]*>", "", rest, flags=re.I)
    return '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=390"><script src="https://cdn.tailwindcss.com"></script><style>' + "\n".join(css) + "</style></head>" + rest

def scrollable(html):
    """The model pins the page to 844px and hides the rest. Let long pages scroll instead."""
    def f(m):
        return re.sub(r"(?<![\w-])(?:h-\[844px\]|h-screen)(?![\w-])", "min-h-[844px]", re.sub(r"(?<![\w-])overflow-hidden(?![\w-])", "overflow-x-hidden", m.group(0)))
    return re.sub(r"<body[^>]*>", f, html, count=1, flags=re.I)
