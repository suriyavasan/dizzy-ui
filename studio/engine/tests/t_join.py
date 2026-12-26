"""Drawing on a screen that is already there: a box joins the stack, wraps parts, stands next to one, takes things in, and is filled by the agent (stand-in model)."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
part = sys.argv[1] if len(sys.argv) > 1 else "1"; p = Hand("join" + part); ok = p.ok; p.js("$('#home').hidden=true"); p.kit("look"); p.js("await fetch('/api/hello')"); p.key("Escape")
PARTS = "[{c:'nav-bar',title:'Test'},{c:'text',title:'Today'},{c:'list',title:'Walks',items:[{title:'North',text:'5 km'},{title:'South',text:'7 km'}]},{c:'button',title:'Start'}]"
def fresh(): p.empty(); p.js(f"for(const c of {PARTS}){{DizzyEdit.add(c);await w(150)}}DizzyEdit.mark([]);document.activeElement.blur();await w(300)")
T = lambda: p.js("return [...R().querySelectorAll('.dz-b>[data-c]')].map(e=>{const q=KIT.read(e);return {c:q.c,k:q._d?.k,n:q._name,s:q._s?.['']||'',kids:(q.items||[]).filter(x=>x&&x.c).map(x=>x.c),abs:getComputedStyle(e).position==='absolute',w:e.offsetWidth,h:e.offsetHeight}})")
B = lambda i: p.js(f"const r=[...R().querySelectorAll('.dz-b>[data-c]')][{i}].getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]"); C = lambda: [x["c"] for x in T()]
def pull(a, b, mod=0, keep=False):
    p.ev("mouseMoved", *a, held=False); p.ev("mousePressed", *a, mod=mod)
    for i in range(1, 7): p.ev("mouseMoved", a[0] + (b[0] - a[0]) * i / 6, a[1] + (b[1] - a[1]) * i / 6, mod=mod)
    t = p.js("return {tip:$('#tip')?.innerText,line:$$('#ov .gst.jl').length,wrap:$$('#ov .gst.wrp').length}")
    if keep: p.shot(p.O + f"/{keep}.png")
    p.ev("mouseReleased", *b, mod=mod); time.sleep(.45); return t
def tap(x, y): p.ev("mouseMoved", x, y, held=False); p.ev("mousePressed", x, y, 1, 0); p.ev("mouseReleased", x, y, 1, 0); time.sleep(.3)   # on the page, not in the phone


if part == "1":
    fresh(); L0 = C(); ok("a stacked screen", L0 == ["nav-bar", "text", "list", "button"], L0); ok("one drawing group, no frame tool", p.js("return [...$$('#tools button')].map(b=>b.getAttribute('aria-label')||b.title).join()").count("Frame") == 0)
    l = B(2); b = B(3); y = (l[3] + b[1]) / 2; p.key("r"); t = pull((l[0] + 2, y - 5), (l[2] - 2, y + 70), keep="1_line"); L = T(); ok("the box joins the stack", C() == ["nav-bar", "text", "list", "draw", "button"] and not L[3]["abs"], L); ok("while drawing you see where", t["line"] == 1 and "After" in t["tip"], t); ok("it fills the row", "100%" in L[3]["s"] and L[3]["w"] > 330, L[3]); ok("the rest moved down", B(4)[1] > b[1] + 40)
    ok("the agent offers to fill it", p.js("return $('#bxc').innerText.trim()") == "Box" and p.js("return $$('#bxo .op').length") >= 3, p.js("return $('#cbox').innerText")); ok("the keys stay with the drawing", p.js("return document.activeElement.id") != "ask"); p.shot(p.O + "/2_joined.png")
    q = B(3); p.key("t"); p.tapat((q[0] + q[2]) / 2, (q[1] + q[3]) / 2) if False else pull(((q[0] + q[2]) / 2, (q[1] + q[3]) / 2), ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)); p.type("Book now"); p.key("Escape"); p.key("Escape"); L = T(); ok("words go inside the box", L[3]["c"] == "frame" and L[3]["kids"] == ["draw"], L); [p.undo() for _ in range(3)]; time.sleep(.3)
    fresh(); a, b = B(1), B(2); p.key("r"); t = pull((a[0] - 4, a[1] - 4), (b[2] + 4, b[3] + 4), keep="3_wrap"); L = T(); ok("drawn around two parts it holds them", C() == ["nav-bar", "frame", "button"] and L[1]["kids"] == ["text", "list"], L); ok("they light up meanwhile", t["wrap"] == 2 and "Around 2" in t["tip"], t); p.undo(); time.sleep(.3); ok("undo", C() == L0, C())
    p.key("f"); b = B(3); pull((b[0], b[3] + 12), (b[0] + 130, b[3] + 120)); L = T(); ok("a narrow one keeps its width", L[4]["k"] == "rect" and 120 <= L[4]["w"] <= 160, L); q = B(4); p.key("r"); t = pull((q[2] + 14, q[1] + 2), (b[2], q[3])); L = T(); ok("the next one stands beside it", L[4]["n"] == "Row" and L[4]["kids"] == ["draw", "draw"] and "Next to" in t["tip"], [t, L[4]]); p.shot(p.O + "/4_row.png")
    p.key("r"); b = B(2); pull((b[0] + 40, b[1] + 20), (b[0] + 100, b[1] + 60), mod=CMD); L = T(); ok("Command puts it exactly there", L[-1]["abs"] and L[-1]["k"] == "rect", L[-1])
if part == "2":
    fresh(); b = B(2); p.key("r"); pull((b[0], b[3] + 4), (b[2], b[3] + 130)); ok("a box", C()[3] == "draw", C()); p.js("$$('#bxo .op')[1].click();await w(200)"); p.key("Enter") if p.js("return $('#ask').value") else None; time.sleep(.8); L = C(); ok("an idea fills it", "draw" not in L and len(L) == 5, [L, p.js("return $('#cbox').innerText")])
    p.undo(); time.sleep(.4); ok("the box is back", C()[3] == "draw", C()); q = B(3); tap(q[0] + 30, q[1] + 30); p.js("DizzyBox.start('comp');await w(300)"); p.js("DizzyBox.part({c:'button',title:'Pay'},$('#cbox'));await w(500)"); ok("a component goes where the box was", C() == ["nav-bar", "text", "list", "button", "button"], C()); p.key("Escape"); p.undo(); time.sleep(.4)
    q = B(3); tap(q[0] + 30, q[1] + 30); p.js("const el=DizzyTools.picked()[0];await DizzyLocal.fill('A weather card for today',el);await w(300)"); p.wait("document.querySelector('#run').hidden&&!DizzyAgent.running", 40); time.sleep(.4); L = C(); ok("the agent fills it in place", "draw" not in L and L[2] == "list" and L[-1] == "button" and len(L) >= 5, L); p.shot(p.O + "/5_filled.png")
    fresh(); b = B(3); p.key("r"); pull((b[0], b[3] + 8), (b[2], b[3] + 130)); p.key("Escape"); p.key("Escape"); a = B(3); q = B(4); pull(((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)); time.sleep(.4); L = T(); ok("a part dropped on the box goes inside", L[-1]["c"] == "frame" and L[-1]["kids"] == ["button"], L)
    p.key("t"); a = B(1); pull((a[0] + 20, (a[1] + a[3]) / 2), (a[0] + 20, (a[1] + a[3]) / 2)); ok("the text tool on a text writes in it", p.js("return !!$('#typ')")); p.key("Escape"); p.key("Escape")
    p.empty(); p.key("r"); pull((p.js("return R().querySelector('.m').getBoundingClientRect().left") + 60, 300), (p.js("return R().querySelector('.m').getBoundingClientRect().left") + 200, 380)); ok("on an empty screen it stays where it was drawn", T()[-1]["abs"], T())
p.end()
