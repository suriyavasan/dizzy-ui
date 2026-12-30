"""What the designer writes by name becomes a drawing: icons (data-lucide), photos, charts and maps (data-photo, data-chart, data-map).
The model was trained to write names, because it cannot draw such things itself. Same files as dataset/icon_names, where the training data comes from."""
import re
from .expand import expand
from .fill import fill
def code(kind, seed="dizzy"):
    """A barcode or a QR code, as a picture of one: always the same for the same words."""
    import hashlib
    B = hashlib.sha512(seed.encode()).digest() * 8; at = iter(B)
    if kind != "qr":
        x = 0; d = ""
        while x < 194:
            v = next(at); w = 1 + v % 4; w = min(w, 200 - x); d += f"M{x} 0h{w}v48h-{w}z"; x += w + 1 + (v >> 4) % 3
        return f'<svg viewBox="0 0 200 48" preserveAspectRatio="none" fill="currentColor" role="img" aria-label="Barcode" style="display:block;width:100%;height:56px"><path d="{d}"/></svg>'
    n = 25; eye = lambda x, y: next((max(abs(x - a), abs(y - b)) for a, b in ((3, 3), (n - 4, 3), (3, n - 4)) if max(abs(x - a), abs(y - b)) <= 4), None); d = ""
    for y in range(n):
        for x in range(n):
            e = eye(x, y); v = B[(y * n + x) % len(B)] ^ (y * 37 & 255)
            if (e in (0, 1, 3)) if e is not None else v % 2: d += f"M{x} {y}h1v1h-1z"
    return f'<svg viewBox="0 0 {n} {n}" fill="currentColor" shape-rendering="crispEdges" role="img" aria-label="QR code" style="display:block;width:132px;height:132px;margin:0 auto"><path d="{d}"/></svg>'
def codes(h):
    h = re.sub(r'<(div|span|i|svg)\b([^>]*?)\sdata-code="(\w+)"([^>]*)>.*?</\1>', lambda m: "<div" + re.sub(r"\b[hw]-(?!full)\S+?(?=[\s\"])|\bbg-\S+?(?=[\s\"])", "", m[2] + m[4]) + ' style="margin-left:auto;margin-right:auto;max-width:100%">' + code("qr" if "qr" in m[3].lower() else "bar", str(len(h))) + "</div>", h, flags=re.S)
    return h
def named(h):
    if "data-code=" in h: h = codes(h)
    h = re.sub(r"(<style[^>]*>)(.*?)(</style>)", lambda m: m[1] + re.sub(r"\b(html\s*,\s*body)\s*,\s*svg(?=\s*[,{])", r"\1", m[2]) + m[3], h, flags=re.S)
    return fill(expand(re.sub(r'(<script[^>]*\bsrc="https://)cdn\.tailwind\.com(?=["/?])', r"\1cdn.tailwindcss.com", h)))
