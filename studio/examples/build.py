"""Draws the example projects (apps.js) with the component library and checks them. -> examples/projects/<id>/project.json
   python build.py [folder for pictures]"""
import base64, json, os, re, shutil, subprocess, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import browser as B
OUT = os.path.join(HERE, "projects"); PICS = sys.argv[1] if len(sys.argv) > 1 else None
apps = json.loads(subprocess.run(["node", os.path.join(HERE, "apps.js")], capture_output=True, text=True, check=True).stdout); C = B.Compiler(); bad = 0
shutil.rmtree(OUT, ignore_errors=True)
PROTO = os.path.join(HERE, "..", "prototype")
def seen(html): return re.sub(r"library/photos/[\w-]+\.jpg", lambda m: "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(PROTO, m[0]), "rb").read()).decode(), html)   # the checking page has no address, so its photos travel inside it
def points(parts):
    """What is on the page, in words, for the plan."""
    L = []
    for p in parts:
        if p["c"] in ("nav-bar", "tab-bar", "button-bar", "chips", "keypad"): continue
        T = [str(x["title"]) for x in p.get("items") or [] if x.get("title") and len(str(x["title"])) > 2][:3]; t = p.get("title") or ""
        w = f"{t}: {', '.join(T)}" if t and T else t or ", ".join(T)
        if w: L.append(w)
    return L[:4]
for a in apps:
    names = [{"id": s[0], "name": s[2]} for s in a["screens"]]; S = []
    for sid, flow, name, about, parts in a["screens"]:
        html = C.draw(parts, a["brand"], sid, names); full = seen(html); r = C.audit(full, a["brand"])
        lost = [p["c"] for p in parts if f'data-c="{p["c"]}"' not in html]; dead = [t for t in re.findall(r'data-go="([^"]+)"', html) if t.lstrip("@") not in {n["id"] for n in names} | {"back"}]
        for w in [i["kind"] + ": " + i["problem"] + " " + str(i.get("element") or "") for i in r["issues"]] + [f"not drawn: {x}" for x in lost] + [f"opens nothing: {x}" for x in dead]: bad += 1; print(f'{a["name"]} / {name}: {w}')
        if PICS: os.makedirs(PICS, exist_ok=True); C.picture(full, a["brand"], os.path.join(PICS, f'{a["id"]}-{len(S)}-{sid}.png'), scale=1)
        nb = next((p for p in parts if p["c"] == "button-bar"), {}).get("button") or {}; to = next((n["name"] for n in names if "@" + n["id"] == nb.get("to")), "")
        S.append({"id": sid, "flow": flow, "name": name, "about": about, "points": points(parts), "main": nb.get("title", ""), "next": to, "special": "", "html": html})
    d = {"v": 1, "id": a["id"], "name": a["name"], "about": a["about"], "brand": a["brand"], "device": "iphone", "cur": S[0]["id"], "seq": 1, "notes": [], "reqs": [], "flows": a["flows"], "screens": S, "plan": {"for": a["for"], "facts": a["facts"], "tabs": a["tabs"], "speed": "standard"}}
    p = os.path.join(OUT, a["id"]); os.makedirs(p); json.dump(d, open(os.path.join(p, "project.json"), "w"), ensure_ascii=False)
print(len(apps), "examples,", sum(len(a["screens"]) for a in apps), "screens,", bad, "remarks")
