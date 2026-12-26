"""Empty, loading, error and offline versions of every real screen, with stand-in words: nothing cut, covered or unreadable that was fine before. t_states.py <part> <parts> [picture folder]"""
import glob, json, os, re, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); import browser as B, orchestrator as O, agents as A
C = B.Compiler(); bad = 0; t0 = time.time(); D = sys.argv[3] if len(sys.argv) > 3 else None
L = [(p, s) for f in sorted(glob.glob(H + "/../../projects/*/project.json")) for p in [json.load(open(f))] for s in p["screens"] if 'class="m ' in s["html"] and 'class="m kit' not in s["html"] and not s.get("of")][int(sys.argv[1])::int(sys.argv[2])]
IC = {"empty": O.LUC["sparkles"], "error": O.LUC["warning"], "offline": O.LUC["wifi"], "loading": ""}
for p, s in L:
    b = p["brand"]; base = {(i["kind"], i.get("element")) for i in C.audit(s["html"], b)["issues"]}
    for k in ("empty", "loading", "error", "offline"):
        t, x, y = A.STATE_WORDS[k]; h = C.state(O.dedupe(s["html"]), b, k, {"id": s["id"], "name": s["name"], "back": True, "icon": IC[k], "title": t, "text": x, "button": y}); n = f'{p["name"]}_{s["name"].replace(" ", "")}_{k}'
        new = [(i["kind"], i.get("element")) for i in C.audit(h, b)["issues"] if i["severity"] == "major" and (i["kind"], i.get("element")) not in base and i["kind"] != "blank" and not (k == "loading" and i["kind"] == "low_contrast")]; txt = O.plain_text(O.inner(h))
        ok = not new and h.count("dz-st") == 1 + s["html"].count("dz-st") - 1 and (k == "loading" or t in txt) and (k != "offline" or len(txt) > len(O.plain_text(O.inner(s["html"])))) and f'data-go="{s["id"]}"' in h or (k == "empty" and not new and t in txt)
        bad += not ok; print("ok  " if ok else "FAIL", n, new[:3], flush=True)
        if D: os.makedirs(D, exist_ok=True); C.picture(h, b, f"{D}/{n}.png", scale=1)
C.b.close(); print("PASS" if not bad else f"FAILED {bad}", round(time.time() - t0), "s")
