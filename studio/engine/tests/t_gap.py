"""The space between the items of a part: a component that the model drew with touching cards and fixed words, the handle on the phone, the field, and the request in words."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
p = Hand("gap"); ok = p.ok; p.js("$('#home').hidden=true"); p.kit()
card = lambda a, b: f"<div style='height:100px;background:var(--surface);margin:0 16px;border-radius:var(--r);padding:16px;display:flex;align-items:center;justify-content:space-between'><div><div style='font-size:13px;color:#555'>{a}</div><div style='font-size:24px;font-weight:700'>{b}</div></div><div style='width:44px;height:44px;border-radius:var(--r);background:var(--primary);color:var(--onp)'>↻</div></div>"
ROWS = [("Current stop", "Harbour"), ("Next stop", "Museum"), ("Minutes left", "14")]
FIXED = {"c": "own-stop-path", "title": "Stop path", "use": "x", "say": "stop", "demo": {"title": "Stop path", "text": "The bus is at Harbour. Next is the Museum.", "items": [{"title": a, "value": b} for a, b in ROWS]},
         "html": "<div style='width:350px;overflow-x:auto;overflow-y:hidden'><div style='width:350px'><div style='height:36px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;font-weight:700'><span>Stop path</span><span style='font-size:13px'>Line 7</span></div>" + "".join(card(*r) for r in ROWS) + "</div></div>"}
mend = lambda o: p.js(f"return KIT.mendOwn({json.dumps(o)})")
# the template
m = mend(FIXED); ok("three equal cards become one that repeats", m["html"].count("{{#items}}") == 1 and m["html"].count("border-radius:var(--r);padding:16px") == 1 and "Harbour" not in m["html"], m["html"]); ok("their words are kept", [(i["title"], i["value"]) for i in m["demo"]["items"]] == ROWS, m["demo"])
ok("fixed words become fields", "{{title}}" in m["html"] and m.get("base") == {"value": "Line 7"}, [m.get("base"), m["html"][:400]]); again = mend({**FIXED, **m}); ok("doing it twice changes nothing", again["html"] == m["html"], again["html"])
two = {"demo": {"title": "A"}, "html": "<div><div style='background:#fff;border-radius:8px;padding:9px'><b>{{title}}</b></div><div style='background:#eee;border-radius:8px'><p>{{text}}</p></div></div>"}; ok("two different boxes that touch get a gap", mend(two)["html"].count("margin-top:12px") == 1, mend(two))
row = {"demo": {}, "html": "<div style='display:flex'>{{#items}}<div style='flex:1;background:#eee;border-radius:8px'>{{title}}</div>{{/items}}</div>"}; ok("boxes in a row too", "gap:8px" in mend(row)["html"], mend(row))
for n, h in {"a gap that is there": "<div style='display:flex;gap:4px'>{{#items}}<div style='background:#eee;border-radius:8px'>{{title}}</div>{{/items}}</div>", "rows without a box": "<div style='display:flex;flex-direction:column'>{{#items}}<div style='border-bottom:1px solid #eee'>{{title}}</div>{{/items}}</div>", "a drawing": "<div><svg viewBox='0 0 350 90'>{{#items}}<circle r='4' cx='{{value}}' cy='9'/>{{/items}}</svg></div>"}.items():
    a = mend({"demo": {}, "html": h})["html"]; ok(f"{n} stays as it was", "gap:8px" not in a and "gap:12px" not in a and "margin-top:12" not in a, a)
# on the phone: saved as an older version drew it, with the fixed words
PART = {"c": "own-stop-path", **FIXED["demo"], "items": [{"title": "Never shown", "value": "Hidden"}]}; OTHER = [{"c": "nav-bar", "title": "Stops"}, {"c": "list", "title": "Lines", "items": [{"title": t} for t in ("Seven", "Nine", "Twelve")]}]
p.js(f"""const u='/api/projects/'+location.hash.replace('#file=',''),d=await (await fetch(u)).json();d.brand.own=[{json.dumps(FIXED)}];
const tp=document.createElement('template');tp.innerHTML=KIT.screen({json.dumps(OTHER)},'sgap');const s=document.createElement('div');s.className='k k-own-stop-path v-plain own';s.dataset.c='own-stop-path';s.dataset.part='Stop path';s.dataset.p={json.dumps(json.dumps(PART))};s.innerHTML={json.dumps(FIXED["html"])};
tp.content.querySelector('[data-c=list]').before(s);tp.content.querySelectorAll('[data-i]').forEach(e=>e.removeAttribute('data-i'));d.screens[0].html=tp.innerHTML;d.cur=d.screens[0].id;
await fetch(u,{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(d)}});window.fetch=()=>new Promise(()=>0);for(const k of Object.keys(localStorage))try{{if(JSON.parse(localStorage[k]).screens)localStorage[k]=JSON.stringify(d)}}catch{{}}setTimeout(()=>location.reload(),50)"""); time.sleep(1.5)
assert p.wait("typeof KIT!=='undefined'&&document.querySelectorAll('#left .sc').length>0", 20); p.js("$('#home').hidden=true;$$('#left .sc')[0].click();await w(500);$('#right [data-t=design]').click();await w(200)")
MINE = "[data-c=own-stop-path]"; ROW = MINE + " [data-n]"; LIST = "[data-c=list]"; LAST = ".scr:last-child "
def gap(q=ROW): return p.js(f"const z=R().querySelector('.scr:last-child .dz-b').getBoundingClientRect().width/390,K=[...R().querySelectorAll({json.dumps(LAST + q)})].map(e=>e.getBoundingClientRect());return K.slice(1).map((r,i)=>Math.round((r.top-K[i].bottom)/z))")
def pick(q): p.js(f"DizzyEdit.pick(R().querySelector({json.dumps(LAST + q)}));DizzyEdit.show();await w(250)")
def text(): return p.js(f"return R().querySelector({json.dumps(LAST + MINE)}).innerText").split()
def right(): return p.js("return $('#right').innerText")
def say(t, q=MINE):
    pick(q); p.js(f"$('#ask').value={json.dumps(t)};$('#dock').requestSubmit();await w(700)"); assert p.wait("document.querySelector('#run').hidden&&!DizzyAgent.running", 60); time.sleep(.4); p.js("$('#right [data-t=design]').click();await w(200)")
pick(MINE); p.shot(p.O + "/1_before.png")
ok("a part that was drawn before the fix has the field at once", "Between items" in right(), right()[:300]); p.set('[data-px="--lg"]', 20); ok("and it works", gap() == [20, 20], gap()); p.undo(); ok("undo takes it back", gap() == [], gap())
ok("a round button stays round", "flex:none" in m["html"]); b = mend({"demo": {}, "html": "<div style='display:flex'><button data-tap style='flex:1;height:44px'>{{title}}</button><button data-tap style='text-align:right'>{{text}}</button></div>"})["html"]; ok("words of a plain button stand in the middle", b.count("text-align:center") == 1, b)
# in words first: that is what a person tries
say("there is aspacing problem"); g = gap(); ok("a spacing problem: the cards get a gap", len(g) == 2 and g[0] == g[1] >= 12, g); pick(MINE); p.shot(p.O + "/2_words.png")
ok("the words on the cards are the same", text() == "Stop path Line 7 Current stop Harbour ↻ Next stop Museum ↻ Minutes left 14 ↻".split(), text())
a = gap()[0]; say("leave spacing inbetween containers"); ok("asked again it gets bigger", gap() == [a + 8] * 2, gap()); say("make the gap 16px"); ok("a number is taken exactly", gap() == [16, 16], gap()); say("less space between them"); ok("and less", gap() == [8, 8], gap())
# the field
pick(MINE); ok("the panel has the field", "Between items" in right(), right()[:300]); p.set('[data-px="--lg"]', 28); ok("the field sets it", gap() == [28, 28], gap()); p.shot(p.O + "/3_field.png")
# the handle
pick(MINE); H = p.js("return $$('.gph').map(e=>{const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})"); ok("a handle between the cards", len(H) == 2, H)
if H:
    z = p.js("return R().querySelector('.scr:last-child .dz-b').getBoundingClientRect().width/390"); p.pull(H[0], [H[0][0], H[0][1] - 12 * z], page=True, shot="4_pull"); ok("pulling it changes the gap", 14 <= gap()[0] <= 18, gap()); p.undo(); ok("undo brings it back", gap() == [28, 28], gap())
# cards are items now
pick(ROW); p.shot(p.O + "/5_item.png"); ok("one card can be selected", "Item 1" in right(), right()[:200]); p.js("$('#right [data-k1=del]').click();await w(250)"); ok("and taken out", len(gap()) == 1, gap()); p.undo()
# a part of the library
a = gap(LIST + " [data-n]"); say("more space between the rows", LIST); b = gap(LIST + " [data-n]"); ok("a list of the library follows the same words", b[0] == b[1] >= a[0] + 8, [a, b]); pick(LIST); ok("and has the handles", p.js("return $$('.gph').length") == 2); p.shot(p.O + "/6_list.png")
p.end()
