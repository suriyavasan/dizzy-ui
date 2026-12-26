"""Drawing needs no internet: compile one page with a normal Chrome and with one that can reach only this computer. Both must give the same screen."""
import os, subprocess, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
import browser as B
s = open(H + "/data/0_home.direct.html").read(); b = {"primary": "#1e6b52", "font": "Figtree", "corner": 16, "size": 1, "dark": False, "over": {}}
real = subprocess.Popen
def cut(a, *k, **kw): return real(a[:1] + ["--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1", "--disk-cache-size=1"] + a[1:] if a[0] == B.CHROME else a, *k, **kw)
def run(offline):
    B.subprocess.Popen = cut if offline else real; C = B.Compiler()
    try:
        t = time.time(); r = C.compile(s, b, "t"); t = time.time() - t
        out = C.b.eval("fetch('https://cdn.tailwindcss.com/3.4.17',{mode:'no-cors'}).then(()=>true,()=>false)"); print("no internet" if offline else "internet", "|", len(r["html"]), "characters |", len(r["taps"]), "taps |", round(t, 1), "s | reaches the internet:", out, flush=True); return r["html"], out
    finally: C.b.close(); B.subprocess.Popen = real
a, up = run(False); c, down = run(True)
if len(sys.argv) > 1: open(sys.argv[1], "w").write(a)
print("PASS" if a == c and not down and len(a) > 3000 else f"FAILED (same screen: {a == c}, cut off: {not down})")
