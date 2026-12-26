"""The board, all ways to make screens, and the agent on the hand tools (stand-in model). Part 1 board, 2 new screens, 3 agent."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
part = sys.argv[1] if len(sys.argv) > 1 else "1"; p = Hand("board"); ok, P = p.ok, p.parts
p.js("$('#home').hidden=true"); p.kit(); near = lambda a, b, d=1.5: abs(a - b) <= d
names = lambda: p.js("return $$('#left .sc').map(e=>[...e.children].pop().firstChild.textContent.trim())")
tile = lambda i: p.js(f"const r=$$('.bt1')[{i}].getBoundingClientRect();return [r.left+r.width/2,r.top+r.height*.75,r.width,r.height]")
def tap(q, n=1, mod=0):
    p.ev("mouseMoved", *q[:2], held=False)
    for k in range(1, n + 1): p.ev("mousePressed", *q[:2], k, mod); p.ev("mouseReleased", *q[:2], k, mod)
    time.sleep(.3)
chosen = lambda: p.js("return $$('.bt1.on').length"); menu = lambda t: p.js(f"const b=[...$$('#pop button')].find(b=>b.textContent.includes({json.dumps(t)}));if(!b)throw new Error('not in the menu: '+[...$$('#pop button')].map(b=>b.textContent));b.click();await w(350)")
if part == "1":
    p.js("$('#side [data-v=board]').click();await w(900)"); p.shot(p.O + "/1_board.png"); n = p.js("return $$('.bt1').length"); ok("every screen has a tile", n == len(names()) and n >= 4, n); ok("links are drawn", p.js("return $$('#bl path.hit').length") >= 2)
    z = lambda: int(p.js("return $('#bz').textContent.replace('%','')")); a = z(); p.key("=", CMD); ok("zoom in", z() > a, z()); p.key("0", CMD); ok("100%", z() == 100, z()); p.key("1", SHIFT); ok("fit all", z() == a, [a, z()])
    x = tile(1); p.cdp("Input.dispatchMouseEvent", type="mouseWheel", x=x[0], y=x[1], deltaX=60, deltaY=40); time.sleep(.2); y = tile(1); ok("wheel pans", near(y[0], x[0] - 60, 3) and near(y[1], x[1] - 40, 3), [x, y]); p.key("1", SHIFT)
    tap(tile(1)); ok("a click selects", chosen() == 1 and p.js("return $('.bt1.on').dataset.id===$$('.bt1')[1].dataset.id")); tap(tile(2), mod=SHIFT); ok("Shift adds", chosen() == 2); p.shot(p.O + "/2_two.png"); ok("panel for both", "2 screens selected" in p.js("return $('#right').innerText"))
    b = p.js("const r=$('#board').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]"); p.key("Escape"); p.pull((b[0] + 6, b[1] + 60), (b[2] - 6, b[3] - 90), page=True, shot="3_box"); ok("a box selects all it touches", chosen() == n, chosen()); p.key("Escape")
    t = tile(1); p.pull(t[:2], (t[0] + 40, t[1] + 60), page=True, shot="4_move"); u = tile(1); ok("drag moves a screen", near(u[0], t[0] + 40, 9) and near(u[1], t[1] + 60, 9), [t, u]); p.undo(); ok("undo puts it back", near(tile(1)[0], t[0], 2), tile(1))
    tap(tile(0)); p.key("d", CMD); ok("duplicate", len(names()) == n + 1, names()); p.key("Backspace"); ok("delete", len(names()) == n, names()); p.key("c", CMD); p.key("v", CMD); ok("copy and paste", len(names()) == n + 1); p.undo(); ok("undo", len(names()) == n)
    p.key("Escape"); tap(tile(0)); r = p.js("const t=$$('.bt1')[0].querySelector('.bs').shadowRoot,e=t.querySelector('[data-c=list] [data-h],[data-c=stats]'),r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]"); p.ev("mouseMoved", *r, held=False); time.sleep(.2); h = p.js("const b=$('#bh button');if(!b)return null;const r=b.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]"); ok("a part offers a dot", h)
    if h:
        q = tile(3); p.pull(h, q[:2], page=True, shot="5_link"); ok("pulled to another screen it links", "Opens" in p.toast() and p.js("return $$('#bl .my').length") >= 1, p.toast()); p.shot(p.O + "/6_linked.png")
    p.key("ArrowRight"); ok("arrows walk", p.js("return $('.bt1.on').dataset.id===$$('.bt1')[1].dataset.id")); p.key("Enter"); time.sleep(.6); ok("Enter opens the phone", p.js("return $('#side [aria-pressed=true]').dataset.v") == "screens" and p.js("return $('#board').hidden"))
    p.js("$('#side [data-v=board]').click();await w(700)"); tap(tile(0)); tap(tile(1), mod=SHIFT); p.js("$('[data-n1=row]').click();await w(300)"); ok("link in order", "link" in p.toast(), p.toast()); tap(tile(0)); tap(tile(1), mod=SHIFT)
    p.js("$('#ask').value='warmer photos';$('#dock').requestSubmit();await w(500)"); ok("one wish goes to both screens", p.js("$('#right [data-se=all]').click();await w(100);return $$('#right .lg li').filter(e=>/warmer photos/.test(e.innerText)).length") == 2, p.js("return $('#right').innerText")[:200]); p.wait("document.querySelector('#run').hidden", 40); p.shot(p.O + "/7_asked.png")
if part == "2":
    def box(t, shot=None): p.js(f"const a=$('#ask');a.value={json.dumps(t)};a.dispatchEvent(new Event('input',{{bubbles:true}}));await w(200)"); shot and p.shot(p.O + "/" + shot); p.js("$('#dock').requestSubmit();await w(500)"); p.wait("document.querySelector('#run').hidden", 60)
    p.js("DizzyBox.start('screen');await w(200)"); box("Checkout: pay for the cart\nOrder placed: thank you\nTrack order", "23_describe.png"); ok("three lines, three screens", {"Checkout", "Order placed", "Track order"} <= set(names()), names())
    ok("each leads to the next", p.js("const S=JSON.parse(localStorage.getItem(Object.keys(localStorage).filter(k=>/dizzy-studio/.test(k)).pop())||'{}');const L=S.screens||[];const c=L.find(s=>s.name==='Checkout'),o=L.find(s=>s.name==='Order placed');return !c||!o||c.html.includes(o.id)"))
    p.js("DizzyBox.start('screen');await w(200);const c=document.createElement('canvas');c.width=390;c.height=844;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,390,844);g.fillStyle='#000';g.font='30px sans-serif';g.fillText('Walker',40,80);const b=await new Promise(r=>c.toBlob(r));await DizzyBox.image(new File([b],'a.png',{type:'image/png'}));await w(500)"); n = len(names()); box("Copy of it", "25_picture.png"); ok("a screen from a picture", len(names()) == n + 1 and p.js("return !!R().querySelector('.dz-b [data-c]')"), names()); p.shot(p.O + "/26_made.png")
    k = len(names()); p.js("DizzyBox.start('screen');await w(200);[...$$('#bxo .op')].find(b=>/^Copy of/.test(b.textContent.trim())).click();await w(400)"); ok("a copy from the box", len(names()) == k + 1, names()); p.js("$('#side [data-v=board]').click();await w(900)"); p.shot(p.O + "/27_board.png")
if part == "3":
    p.empty(); p.draw("r", (40, 120), (300, 260)); p.key("Escape"); p.key("t"); p.tapat(60, 150, mod=CMD); p.type("Mia Torres"); p.js("$('#typ')?.blur();await w(200)"); p.key("Escape"); p.draw("r", (40, 300), (350, 352)); p.key("t"); p.tapat(150, 326, mod=CMD); p.type("Book now"); p.js("$('#typ')?.blur();await w(200)"); p.key("Escape"); p.tapat(200, 240)
    n = len(P()); p.js("$('#ask').value='give this a bolder premium feeling with a star';$('#dock').requestSubmit()"); time.sleep(.5); p.wait("document.querySelector('#run').hidden", 20); time.sleep(.4); L = P(); ok("the agent used the hand tools", len(L) == n + 1 and any(x["k"] == "star" for x in L), [x["k"] for x in L]); ok("on the selected part", any("var(--primary)" in x["s"] and "20px" in x["s"] for x in L), L); ok("words stay on top and readable", (lambda K: K.index("rect-main") < K.index("text-Mia"))([("rect-main" if "var(--primary)" in x["s"] else "text-Mia" if x["k"] == "text" and "139px" in x["s"] else x["k"]) for x in L]) and any(x["k"] == "text" and "139px" in x["s"] and "--onp" in x["s"] for x in L), L); p.shot(p.O + "/30_hand.png")
    p.js("$$('#cmp2 button').find(b=>/Keep/.test(b.textContent))?.click();await w(200)"); p.undo(); ok("one undo takes all of it back", len(P()) == n, len(P())); p.key("Escape")
    p.cmd("names-auto"); ok("layers get names", "Pill" in [x["name"] for x in P()] or any(x["name"] for x in P()), [x["name"] for x in P()])
    p.key("Escape"); p.cmd("real"); time.sleep(.5); p.wait("document.querySelector('#run').hidden", 30); time.sleep(.5); L = P(); ok("the drawing became real parts", not any(x["c"] == "draw" for x in L) and len(L) >= 1, [x["c"] for x in L]); p.shot(p.O + "/31_real.png")
    p.js("$$('#left .sc')[0].click();await w(500)"); p.js("$('#right [data-t=design]').click();await w(200)"); c = p.js("return Object.values(DizzyTools.CMD).filter(c=>!c.name).length"); ok("every tool has a name", c == 0)
if part == "4":
    # what the model answers is carried out sensibly: words follow and stay in the middle of a button, a stack keeps cards whole
    def words(x, y, t): p.key("t"); p.tapat(x, y, mod=CMD); p.type(t); p.js("$('#typ')?.blur();await w(200)"); p.key("Escape")
    def do(ops): p.key("Escape"); p.js(f"const L=DizzyEdit.list(),K=L.map(e=>{{const q=JSON.parse(e.dataset.p);q._k=q._k||'k'+Math.random().toString(36).slice(2,8);e.dataset.p=JSON.stringify(q);return q._k}});DizzyHands.apply({json.dumps(ops)},K);await w(300)")
    p.empty(); p.draw("r", (30, 110), (360, 250)); p.key("Escape"); words(50, 135, "Weekly plan"); words(50, 175, "3 dinners, 2 people"); p.draw("r", (30, 280), (190, 330)); words(60, 305, "Order")
    do([{"do": "set", "n": [4], "radius": 999, "fill": "primary", "x": 20, "w": 350}, {"do": "set", "n": [5], "size": 24, "weight": 700}]); L = P(); t = L[4]; ok("the word sits in the middle of the button", near(t["x"] + t["w"] / 2, 195, 2) and near(t["y"] + t["h"] / 2, 305, 2), t); ok("and is readable on it", "--onp" in t["s"], t["s"]); x = L[1]["x"]
    do([{"do": "set", "n": [1], "x": 20, "y": 90}]); L = P(); ok("words move with their card", near(L[1]["x"], x - 10) and near(L[2]["x"], x - 10), L)
    do([{"do": "stack", "n": [1, 2, 3, 4, 5], "way": "column", "gap": 20}]); L = P(); ok("a stack keeps card and button whole", len(L) == 1 and L[0]["kids"] == 2 and near(L[0]["h"], 210, 2), L); p.undo(); ok("one undo", len(P()) == 5, len(P()))
p.end()
