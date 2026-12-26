"""Pages with a damaged head still compile: missing Tailwind line, a stylesheet that never answers, an unclosed style, an unclosed script."""
import os, socket, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
import browser as B
s = open(H + "/data/0_home.direct.html").read(); b = {"primary": "#1e6b52", "font": "Figtree", "corner": 16, "size": 1, "dark": False, "over": {}}
hang = socket.socket(); hang.bind(("127.0.0.1", 0)); hang.listen(5); dead = f"http://127.0.0.1:{hang.getsockname()[1]}/x"   # accepts a connection and never answers
TW = '<script src="https://cdn.tailwindcss.com"></script>'; assert TW in s and "</style>" in s
cases = {"as drawn": s, "no Tailwind line": s.replace(TW, ""), "stylesheet that hangs": s.replace(TW, f'<link rel="stylesheet" href="{dead}.css">' + TW), "script that hangs": s.replace(TW, f'<script src="{dead}.js"></script>' + TW),
         "style not closed": s.replace("</style>", "", 1), "Tailwind with plugins": s.replace("cdn.tailwindcss.com", "cdn.tailwindcss.com?plugins=forms")}
C = B.Compiler(); bad = 0; pick = sys.argv[1:] or list(cases)
for n in pick:
    t = time.time()
    try: r = C.compile(cases[n], b, "t"); ok = len(r["html"]) > 3000 and len(r["taps"]) > 2; x = f"{len(r['html'])} characters, {len(r['taps'])} taps"
    except Exception as e: ok = False; x = type(e).__name__ + ": " + str(e)[:80]
    bad += not ok; print("ok  " if ok else "FAIL", n, "|", x, "|", round(time.time() - t, 1), "s", flush=True)
h = C.draw([{"c": "box", "items": ["Weekly plan", "3 dinners"]}, {"c": "box", "v": "row", "items": [{"title": "Maya", "text": "3 recipes"}, {"title": "Leo"}, {"c": "text", "text": "Together"}]}, {"c": "box", "items": [{"title": "Menu", "button": {"title": "View menu"}}]}], b, "t", [])
gone = [w for w in ("Weekly plan", "3 dinners", "Maya", "3 recipes", "Leo", "Together", "View menu") if w not in __import__("re").sub(r"<[^>]*>", "|", h)]; bad += bool(gone); print("FAIL" if gone else "ok  ", "a group keeps plain items", gone)
C.b.close(); print("PASS" if not bad else f"FAILED {bad}")
