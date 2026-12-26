"""show.py out.png files...: each page through the compiler, side by side."""
import os, sys; E = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, E); import browser as B; from PIL import Image
C = B.Compiler(); b = {"primary": "#1e6b52", "font": "Figtree", "corner": 16, "size": 1, "dark": False, "over": {}}; T = []
for f in sys.argv[2:]:
    r = C.compile(open(f).read(), b, "t"); C.picture(r["html"], b, "/tmp/dz-show.png", scale=1); T.append(Image.open("/tmp/dz-show.png").convert("RGB").resize((390, 844))); print(os.path.basename(f), "icons", r["icons"], "polish", sorted({p[0] for p in r["polish"]}), "taps", len(r["taps"]), "issues", [i["kind"] for i in C.audit(r["html"], b)["issues"]])
C.b.close(); s = Image.new("RGB", (400 * len(T), 844), "#a33")
for i, t in enumerate(T): s.paste(t, (i * 400, 0))
s.save(sys.argv[1])
