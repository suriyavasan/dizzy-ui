"""File management: make, open, rename, star, folder, duplicate, versions, export, import, trash, restore, delete.
Only touches files it makes itself, in projects-test (stand-in server)."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import Page

B = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out/files"); os.makedirs(O, exist_ok=True)
bad = []; t0 = time.time(); N = f"Files test {int(t0)}"


def ok(name, v, extra=""):
    print("ok  " if v else "FAIL", name, extra if not v else "", flush=True)
    if not v: bad.append(name)


def api(path, data=None, head=True):
    r = urllib.request.Request(B + path, None if data is None else json.dumps(data).encode(), {"Content-Type": "application/json", **({"X-Dizzy": "1"} if head else {})})
    try: return 200, json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")


mine = lambda name=N: [f for f in api("/api/files")[1] if f["name"] == name]
CARD = "const C=n=>$$('#home article').find(a=>a.querySelector('.fi b').textContent===n);"
menu = lambda name, k: p.js(CARD + f"C({json.dumps(name)}).querySelector('[data-mn]').click();await w(120);$('#fmn [data-m={k}]').click();await w(500)")
view = lambda k: p.js(f"$('#home [data-vw=\"{k}\"]').click();await w(250)")

p = Page(B + "/")
ok("starts on the files page", p.js("return !$('#home').hidden"))
p.new(N, "Book a dog walker", "kit"); ok("plan arrives", p.wait(p.PLAN, 20))
p.build(); time.sleep(1); ok("files page makes way for the editor", p.js("return $('#home').hidden"))
ok("built", p.wait("document.querySelector('#run').hidden", 40)); time.sleep(1.5)
p.js("$('#bHome').click();await w(900)"); p.shot(O + "/1_home.png")
c = p.js("const c=$('#home .pnew'),r=c.getBoundingClientRect(),k=[...c.children].map(e=>e.getBoundingClientRect());return [k[0].top-r.top,r.bottom-k.at(-1).bottom,Math.max(...k.slice(1).map((x,i)=>x.top-k[i].bottom))]"); ok("what is on the New project card sits together in the middle", abs(c[0] - c[1]) < 3 and c[2] < 14, c)
ok("new file is listed", len(mine()) == 1 and p.js(CARD + f"return !!C({json.dumps(N)})")); F = mine()[0]; pid = F["id"]
ok("cover shows screens", p.js(CARD + f"C({json.dumps(N)}).scrollIntoView();await w(900);return C({json.dumps(N)}).querySelector('.cvs').shadowRoot?.querySelectorAll('.x').length>=1"))

menu(N, "rename"); p.shot(O + "/2_rename.png")
p.js(f"const i=$('dialog[open] input');i.value={json.dumps(N + ' B')};i.dispatchEvent(new Event('input'));$('dialog[open] .pri').click();await w(500)"); N2 = N + " B"
ok("rename", len(mine(N2)) == 1 and api("/api/projects/" + pid)[1]["name"] == N2, api("/api/projects/" + pid)[1].get("name"))
p.js(CARD + f"C({json.dumps(N2)}).querySelector('[data-star]').click();await w(400)"); view("star"); ok("star", p.js(CARD + f"return !!C({json.dumps(N2)})")); view("all")
menu(N2, "folder"); p.js("$('#smv').value='Client work';$('dialog[open] .pri').click();await w(500)"); view("f:Client work"); ok("folder", p.js(CARD + f"return !!C({json.dumps(N2)})")); p.shot(O + "/3_folder.png"); view("all")
p.js(f"const q=$('#hq');q.value={json.dumps(N2)};q.dispatchEvent(new Event('input'));await w(250)"); ok("search", p.js("return $$('#home article').length") == 1); p.js("const q=$('#hq');q.value='';q.dispatchEvent(new Event('input'));await w(250)")
menu(N2, "dup"); cp = [f for f in api("/api/files")[1] if f["name"].startswith(N2) and f["id"] != pid]; ok("duplicate", len(cp) == 1 and cp[0]["screens"] == F["screens"], cp); cid = cp[0]["id"]; cn = cp[0]["name"]

# versions: change the copy, then go back
S = api("/api/projects/" + cid)[1]; first = len(S["screens"])
V = api(f"/api/files/{cid}/versions")[1]
p.js(CARD + f"C({json.dumps(cn)}).querySelector('[data-op]').click();await w(1500)"); ok("opens in the editor", p.js("return $('#home').hidden&&$$('#left .sc').length") == first)
p.js("$('#pname').click();await w(300)"); ok("menu inside the editor", p.js("return !!$('#fmn [data-m=rename]')&&!$('#fmn [data-m=trash]')")); p.js("$('#fmn [data-m=hist]').click();await w(500)"); p.shot(O + "/4_versions.png"); p.js("$('dialog[open]')?.close()")
from pathlib import Path
hist = Path(__file__).resolve().parents[2] / "projects-test" / cid
print("     versions of the copy:", len(V), "| files:", sorted(x.name for x in hist.iterdir()))
p.js("$('#bHome').click();await w(900)")

# export and import: a clean copy, and nothing from outside may run
raw = urllib.request.urlopen(f"{B}/api/files/{cid}/export").read(); X = json.loads(raw); ok("export holds the project", len(X["project"]["screens"]) == first)
X["project"]["name"] = N + " in"; X["project"]["screens"][0]["html"] += "<img src=x onerror='window.HACK=1'><script>window.HACK=1</script><a href='javascript:window.HACK=1'>x</a>"
p.js("window.HACK=0;const D=new DataTransfer();D.items.add(new File([" + json.dumps(json.dumps(X)) + "],'a.dizzy'));$('#hi').files=D.files;$('#hi').onchange({target:$('#hi')});await w(1200)")
im = mine(N + " in"); ok("import", len(im) == 1, [f["name"] for f in api("/api/files")[1]][:4])
if im:
    h = api("/api/projects/" + im[0]["id"])[1]["screens"][0]["html"]; p.js(CARD + f"C({json.dumps(N + ' in')}).querySelector('[data-op]').click();await w(1200)")
    ok("nothing from outside runs", "onerror" not in h and "<script" not in h and "javascript:" not in h and not p.js("return window.HACK")); p.js("$('#bHome').click();await w(700)")
p.js("const D=new DataTransfer();D.items.add(new File(['{\"a\":1}'],'b.dizzy'));$('#hi').files=D.files;$('#hi').onchange({target:$('#hi')});await w(500)"); ok("wrong file is refused kindly", "not a Dizzy Studio project" in p.js("return document.body.innerText"))

# trash, restore, delete for good
menu(cn, "trash"); view("trash"); ok("trash", p.js(CARD + f"return !!C({json.dumps(cn)})")); menu(cn, "restore"); view("all"); ok("restore", p.js(CARD + f"return !!C({json.dumps(cn)})"))
ok("cannot delete what is not in the trash", api(f"/api/files/{cid}/delete", {"sure": cn})[0] >= 400); menu(cn, "trash")
ok("cannot delete without the name", api(f"/api/files/{cid}/delete", {"sure": "x"})[0] >= 400)
ok("other pages cannot delete", api(f"/api/files/{cid}/delete", {"sure": cn}, head=False)[0] >= 400 and hist.exists())
ok("no way out of the folder", api("/api/files/..%2f..%2fengine/export")[0] >= 400)
view("trash"); p.js(CARD + f"C({json.dumps(cn)}).querySelector('[data-mn]').click();await w(120);$('#fmn [data-m=kill]').click();await w(300)"); p.shot(O + "/5_delete.png"); p.js("$('dialog[open] .pri').click();await w(700)")
ok("delete for good", not hist.exists() and len(mine(N2)) == 1)
ok("no errors", not p.errors, p.errors[:4]); p.close()
print("FAILED: " + ", ".join(bad) if bad else "PASS", round(time.time() - t0), "s")
