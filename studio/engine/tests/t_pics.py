"""Pictures by telling the agent: which words count, which picture is meant, the change, other photos, undo, stop, and what stays with the model."""
from hand import *

p = Hand("pics"); ok = p.ok;
WANT = {"use a different photo of a lake": ("lake", False), "Change the picture to a red bicycle": ("red bicycle", False), "search online for a photo of sushi": ("sushi", True), "find a mountain picture on the internet": ("mountain", True), "another picture please": ("", False), "Suggest a better picture": ("", False), "replace the image with a sunny beach": ("sunny beach", False), "show me another one": ("", False), "Search the web for old bridges": ("old bridges", True), "use a photo of a dog instead": ("dog", False)}
for t, (q, web) in WANT.items(): r = p.js(f"return DizzyHunt.read({t!r})"); ok(t, r and r["q"].lower() == q and r["web"] == web, r)
r = p.js("return DizzyHunt.read('change the photo of Mia Torres to a woman with a dog')"); ok("a named picture", r and r["of"] == "Mia Torres" and "woman with a dog" in r["q"], r)
for t in ["make the picture bigger", "add a photo gallery", "remove the image", "Make the title shorter", "add a new screen with photos", "use a warmer tone", "make the photo corners round"]: ok("left to the agent: " + t, p.js(f"return DizzyHunt.read({t!r})") is None, t)
p.kit("look")
SAY = "window.__n=DizzyAgent.list.length;$('#ask').value=%r;$('#ask').dispatchEvent(new Event('input',{bubbles:true}));$('#dock').requestSubmit();await w(150)"
IDLE = "DizzyAgent.list.length>window.__n&&!DizzyAgent.running&&!DizzyAgent.list.some(x=>x.st==='wait')"
SRC = "const e=R().querySelector('[data-c=\"%s\"] .im img,[data-c=\"%s\"].im img');return e&&e.getAttribute('src')"
pic = lambda c: p.js(SRC % (c, c)); last = lambda: p.js("const x=DizzyAgent.list.at(-1);return {k:x.kind,st:x.st,did:x.did||'',err:x.err||'',n:(x.opts||[]).length,q:x.q}")
# the picture of the big card
a = pic("card"); lst = p.js("return [...R().querySelectorAll('[data-c=list] .im img')].map(e=>e.getAttribute('src')).join()"); p.js("const r=R().querySelector('[data-c=\"card\"] .im').getBoundingClientRect();window.__c=[r.left+r.width/2,r.top+40]"); p.click(*p.js('return window.__c')); time.sleep(.3)
p.js(SAY % "use a photo of a lake"); p.shot(p.O + "/1_on.png"); ok("done", p.wait(IDLE, 20), last()); time.sleep(.5); l = last(); ok("a turn of the agent", l["k"] == "pics" and l["st"] == "done" and "lake" in l["did"], l); b = pic("card"); ok("the picture changed", b and b != a, (a, b))
ok("only this one", p.js("return [...R().querySelectorAll('[data-c=list] .im img')].map(e=>e.getAttribute('src')).join()") == lst); ok("the Agent tab shows it", p.js("return $('#right').innerText").count("lake") >= 2 and l["n"] >= 2 and p.js("return $$('#right [data-hp]').length") == l["n"], (l, p.js("return $$('#right [data-hp]').length"))); p.shot(p.O + "/2_done.png")
p.js("window.__n=DizzyAgent.list.length;$('#right [data-hp]').click();await w(200)"); ok("another one from the row", p.wait(IDLE, 20)); time.sleep(.4); c = pic("card"); ok("it is on the screen", c and c != b and last()["st"] == "done", (b, c, last()))
p.key("z", CMD); time.sleep(.5); ok("undo brings the one before back", pic("card") == b, (b, pic("card")))
# by name, nothing selected
p.key("Escape"); p.key("Escape"); time.sleep(.2); m = p.js("return [...R().querySelectorAll('[data-c=list] .im img')].map(e=>e.getAttribute('src'))")
p.js(SAY % "change the photo of Mia Torres to a man"); p.wait(IDLE, 20); time.sleep(.5); n = p.js("return [...R().querySelectorAll('[data-c=list] .im img')].map(e=>e.getAttribute('src'))"); ok("the named one changes", last()["k"] == "pics" and n[0] != m[0] and n[1] == m[1], (last(), m, n))
# online, with an answer made up here: nothing leaves the test
p.js("""window.__f=fetch;window.__web=[];window.fetch=(u,o)=>{if(String(u).endsWith('/api/pics/find')){const d=JSON.parse(o.body);if(d.web){__web.push(d);return new Promise(r=>setTimeout(()=>r(new Response(JSON.stringify(window.__none?{list:[],error:'The photo search is busy right now. Try again in a few minutes.'}:{list:[{src:'library/photos/'+'%s',thumb:'library/photos/'+'%s',by:'Test',lic:'CC0',page:'p1'}]}))),700))}}return __f(u,o)}""" % ((b.split("/")[-1],) * 2))
p.js("const r=R().querySelector('[data-c=\"card\"] .im').getBoundingClientRect();window.__c=[r.left+r.width/2,r.top+40]"); p.click(*p.js('return window.__c')); time.sleep(.3); p.js(SAY % "search online for a quiet lake"); time.sleep(.25); ok("it says that it searches online", "Searching online for" in p.js("return $('#right').innerText")); p.shot(p.O + "/3_online.png"); p.wait(IDLE, 20); d = p.js("return __web"); ok("only the search words go out", d and set(d[0]) == {"q", "web"} and d[0]["q"] == "quiet lake", d)
p.js("window.__none=1"); p.js(SAY % "search online for a zebra"); p.wait(IDLE, 20); time.sleep(.3); ok("a busy search is said", last()["st"] == "fail" and "busy" in last()["err"], last()); p.js("window.__none=0")
p.js(SAY % "search online for a tent"); time.sleep(.2); p.js("DizzyAgent.halt()"); p.wait(IDLE, 20); ok("it can be stopped", last()["st"] == "stop", last())
p.js("window.fetch=__f")
# not about one picture: the agent
p.key("Escape"); p.key("Escape"); time.sleep(.2); p.js(SAY % "use better photos"); ok("several pictures: the agent takes it", p.js("return DizzyAgent.list.at(-1).kind") == "edit", last()); p.wait(IDLE, 40)
p.end()
