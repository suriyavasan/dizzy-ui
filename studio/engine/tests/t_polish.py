"""Every run 19 page (and any app screens so far) through the compiler: audit issues with and without the polish step."""
import glob, json, os, sys, time
E = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, E); import browser as B
C = B.Compiler(); b = {"primary": "#1e6b52", "font": "Figtree", "corner": 16, "size": 1, "dark": False, "over": {}}
F = sorted(glob.glob(E + "/../../dataset/eval_local/results/design_run1[69]/*.html") + glob.glob(E + "/tests/out/app*/*/*.direct.html"))[int(sys.argv[1])::int(sys.argv[2])]
real = C.contrast; t0 = time.time(); worse = 0
for f in F:
    if time.time() - t0 > 50: print("stopped at 50 s, left:", len(F) - F.index(f)); break
    src = open(f).read(); n = {}
    for on in (False, True):
        C.contrast = lambda h, br, fix=False, polish=False: real(h, br, fix, polish and on)
        r = C.compile(src, b, "t"); C.contrast = real; n[on] = sorted(i["kind"] for i in C.audit(r["html"], b)["issues"]); po = r["polish"]
    bad = len(n[True]) > len(n[False]); worse += bad
    print("WORSE" if bad else "ok   ", "/".join(f.split("/")[-2:]), n[False], "->", n[True], sorted({p[0] for p in po}), flush=True)
C.b.close(); print("worse:", worse)
