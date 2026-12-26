"""How long matching a screen to the design system takes. t_speed.py [times]"""
import os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
import browser as B
C = B.Compiler(); b = {"primary": "#1e6b52", "font": "Figtree", "corner": 16, "size": 1, "dark": False, "over": {}}
s = open(H + "/data/0_home.direct.html").read()
for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 4):
    a = time.time(); r = C.compile(s, b, "t"); m = time.time(); C.audit(r["html"], b); print("compile", round(m - a, 1), "s, measure", round(time.time() - m, 1), "s", "(temporary profile)" if C.b.temp else "", flush=True)
C.b.close()
