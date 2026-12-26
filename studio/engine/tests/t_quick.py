"""Small wishes about looks are done at once, without the model, and only when every word is understood."""
from hand import *
p = Hand("quick"); ok = p.ok; p.kit("look")
YES = ["reduce the button size", "make the button smaller", "Make the title bigger", "make the buttons a bit smaller", "the title is too big", "make the title bigger and the button red", "button in green please", "center the title", "make the text bold", "make it rounder", "bigger icons", "make the picture taller", "make the button full width", "set the title to 30 px", "make the button 20% smaller", "change the button color to #2f7d4f", "make the button text bigger", "less round buttons", "make the image half the size"]
NO = ["make the title shorter", "add a button", "take the title away", "make the button say Save", "make the total bigger", "do not make the title bigger", "make the card calmer", "make the title bigger than the button", "use a photo of a lake", "change the title to Hello", "a button for each walk", "make the background darker", "swap the icon", "make the screen look like the profile"]
r = p.js(f"return {json.dumps(YES)}.map(t=>!!DizzyQuick.read(t))"); ok("understands plain wishes about looks", all(r), [t for t, x in zip(YES, r) if not x])
r = p.js(f"return {json.dumps(NO)}.map(t=>!!DizzyQuick.read(t))"); ok("leaves everything else to the model", not any(r), [t for t, x in zip(NO, r) if x])


def say(t):
    p.js(f"window.__n=DizzyAgent.list.length;$('#ask').value={json.dumps(t)};$('#ask').dispatchEvent(new Event('input',{{bubbles:true}}));$('#dock').requestSubmit();await w(350)")
    return p.js("const x=DizzyAgent.list[DizzyAgent.list.length-1];return DizzyAgent.list.length>window.__n?[x.kind,x.st,x.did]:null")


def css(q, *K): return p.js(f"const c=getComputedStyle(R().querySelector({json.dumps(q)}));return {json.dumps(K)}.map(k=>c.getPropertyValue(k))")
def go(n): p.js(f"[...$$('#left .sc')].find(e=>e.innerText.includes({json.dumps(n)})).click();await w(400)")


go("Walker"); n = p.js("return R().querySelectorAll('.bt').length"); h = css(".bt", "height"); x = say("reduce the button size"); h1 = css(".bt", "height")
ok("the button gets smaller, at once", x and x[0] == "tune" and x[1] == "done" and float(h1[0][:-2]) < float(h[0][:-2]), (n, h, h1, x)); p.shot(p.O + "/1.png")
ok("the answer says from what to what", "→" in (x or ["", "", ""])[2], x)
p.js("[...document.querySelectorAll('button')].find(b=>b.innerText==='Undo change').click();await w(400)"); ok("before and after are offered, and it can be taken back", css(".bt", "height") == h, css(".bt", "height"))
say("reduce the button size"); a = css(".bt", "height"); x = say("make the button smaller"); ok("a button that is already small gets smaller too, and the answer says so", x and css(".bt", "height") != a and "stays 44 px" in x[2], (a, css(".bt", "height"), x)); p.shot(p.O + "/1b.png"); p.undo(); p.undo()
x = say("make the title bigger and the button red"); ok("two wishes in one sentence", x and x[0] == "tune" and "Walker" in x[2] and css(".bt", "background-color") == ["rgb(217, 45, 32)"], (x, css(".bt", "background-color"))); p.shot(p.O + "/2.png")
p.undo(); ok("one undo for both", css(".bt", "background-color") != ["rgb(217, 45, 32)"], css(".bt", "background-color"))
SIZES = "return [...R().querySelectorAll('[data-t]')].map(e=>getComputedStyle(e).fontSize)"
go("Home"); xy = p.js("const e=[...R().querySelectorAll('.k-card')][0].getBoundingClientRect();return [e.left+e.width/2,e.top+40]"); p.click(*xy); time.sleep(.4); a = p.js(SIZES); x = say("make the title bigger"); b = p.js(SIZES)
ok("with a selection only that part changes", x and x[0] == "tune" and sum(i != j for i, j in zip(a, b)) == 1, (x, sum(i != j for i, j in zip(a, b)))); ok("the selection stays", p.js("return DizzyLocal.picked().length") == 1); p.shot(p.O + "/3.png")
p.js("$('#dev').value='pixel';$('#dev').dispatchEvent(new Event('change',{bubbles:true}));await w(600)"); p.key("Escape"); go("Walker"); a = css(".bt", "height"); x = say("make the button 40 px high"); ok("sizes are right on every phone", x and x[0] == "tune" and abs(float(css(".bt", "height")[0][:-2]) - 40) < .6 and "→ 40 px" in x[2], (a, css(".bt", "height"), x)); p.shot(p.O + "/4.png")
# the size of buttons in the words people really use, follow-ups, and the end of the road
p.js("$('#dev').value='iphone';$('#dev').dispatchEvent(new Event('change',{bubbles:true}));await w(500)"); go("Home"); go("Walker"); p.key("Escape"); BT = "return [...R().querySelectorAll('.bt')].map(e=>[e.offsetWidth,e.offsetHeight])"; full = p.js(BT)
for t in ["the buttons are very big in this screen do something", "I mean, the buttons are very big on this screen put smaller button", "make all the button small in this screen", "make the button small", "the button doesn't need to be this wide", "the buttons should be compact, not full width"]:
    x = say(t); b = p.js(BT); ok("small: " + t, x and x[0] == "tune" and all(h == 36 and w < 330 for w, h in b), (x, b)); p.undo()
x = say("make the buttons small"); p.shot(p.O + "/5.png"); ok("it is the setting of the part", p.js("return [...R().querySelectorAll('.bt')].every(e=>DizzyQuick.btnOf(KIT.read(e.closest('[data-c]')))==='small')"))
p.undo()
for t, hi in [("make the button smaller", 36), ("reduce the button size", 36), ("make the button a bit smaller", 36 if full[0][1] < 44 else 44)]:
    x = say(t); b = p.js(BT); ok("a step people can see: " + t, x and x[0] == "tune" and all(h == hi and w < full[0][0] * .75 for w, h in b) and "px wide" in x[2], (full, b, x)); p.undo()
x = say("make the buttons small")
hit = p.js("const e=R().querySelector('.bt').getBoundingClientRect(),r=R().elementFromPoint(e.left+e.width/2,e.top-2);return !!r?.closest('.bt')"); ok("the finger gets more than what is seen", hit)
go("Home"); go("Walker"); p.key("Escape"); x = say("still too big"); b = p.js(BT); ok("still too big: one step smaller", x and x[0] == "tune" and b[0][1] < 36, (x, b)); x = say("again"); c = p.js(BT); ok("again: the same once more, or a plain no", x and x[0] == "tune" and (c[0][1] < b[0][1] or "Nothing was changed" in x[2]), (x, c))
for _ in range(3): x = say("smaller")
ok("at the end it says so and changes nothing", x and x[0] == "tune" and "as small as" in x[2] and "Nothing was changed" in x[2] and p.js(BT)[0][1] >= 30, (x, p.js(BT))); p.shot(p.O + "/6.png")
x = say("make the subscribe button red"); ok("a button that is not there goes to the agent", x and x[0] != "tune", x); p.wait("!DizzyAgent.running", 20)
go("Walker"); h = p.js("return DizzyAgent.list.length"); say("change it so that people cannot see it"); p.wait("!DizzyAgent.running&&!DizzyAgent.list.some(x=>x.st==='wait')", 25); x = p.js("const x=DizzyAgent.list.at(-1);return [x.st,x.err,KIT.read(R().querySelector('[data-c]'))._s||null]"); ok("a change nobody can see is not kept, and it says so", x and x[0] == "fail" and "no difference" in (x[1] or "") and not x[2], x); p.shot(p.O + "/8.png")
go("Walker"); w = p.js("const e=R().querySelector('.bt');return e.innerText.trim().split(' ')[0].toLowerCase()"); x = say(f"make the {w} button green"); ok("a button is found by its words", x and x[0] == "tune" and css(".bt", "background-color") == ["rgb(22, 128, 60)"], (w, x)); p.undo()
# the same setting by hand, in Look
go("Walker"); say("make the button small"); xy = p.js("const r=R().querySelector('.bt').closest('[data-c]').getBoundingClientRect();return [r.left+4,r.top+4]"); p.click(*xy); time.sleep(.4); p.js("[...$$('#right button')].find(b=>b.innerText.trim()==='Look').click();await w(300)")
n = p.js("const s=document.querySelector('#right [data-bz]');if(!s)return null;s.value='full';s.dispatchEvent(new Event('change',{bubbles:true}));await w(300);return [document.querySelector('#right [data-bz]')?.value,DizzyLocal.picked()[0]?.querySelector('.bt').offsetHeight]"); ok("Look has a row for it, and a size given by asking makes way", n and n[0] == "full" and n[1] >= 44, n); p.shot(p.O + "/7.png")
# the same wishes through the engine, as from a comment or a longer request
WAIT = "!DizzyAgent.running&&!DizzyAgent.list.some(x=>x.st==='wait')"; LAST = "const x=DizzyAgent.list.at(-1);return [x.kind,x.st,x.did||x.err]"
p.js("DizzyQuick.off=true"); p.key("Escape"); go("Home"); go("Walker"); say("the buttons are very big in this screen do something"); p.wait(WAIT, 25); x = p.js(LAST); b = p.js(BT); ok("engine: the whole screen", x[0] == "edit" and x[1] == "done" and "now small" in x[2] and all(h == 36 for w, h in b), (x, b))
say("make the button smaller"); p.wait(WAIT, 25); x = p.js(LAST); ok("engine: already small is said, not hidden", x[1] == "fail" and "already small" in x[2], x)
xy = p.js("const r=R().querySelector('.bt').closest('[data-c]').getBoundingClientRect();return [r.left+4,r.top+4]"); p.click(*xy); time.sleep(.4); say("make the button full width"); p.wait(WAIT, 25); x = p.js(LAST); b = p.js(BT); ok("engine: only the selected part", x[0] == "part" and x[1] == "done" and b[0][1] >= 44, (x, b)); p.js("DizzyQuick.off=false")
# a row that is named goes at once, and only that row
p.key("Escape"); go("Home"); IT = "return [...R().querySelectorAll('.k-list')].map(e=>KIT.read(e).items.map(i=>i.title))[0]||null"; a = p.js(IT); k = p.js("return R().querySelectorAll('[data-c]').length")
if ok("there is a list to try it on", a and len(a) > 1, a) is not False and a:
    say(f"remove the {a[1]} row"); p.wait(WAIT, 25); x = p.js(LAST); b = p.js(IT); ok("a named row goes, the list stays", x[1] == "done" and x[2].startswith(f"Removed “{a[1][:40]}”") and b == a[:1] + a[2:] and p.js("return R().querySelectorAll('[data-c]').length") == k, (a, b, x)); p.undo(); ok("and it comes back", p.js(IT) == a, p.js(IT))
p.key("Escape"); x = say("make the title calmer"); ok("other wishes still go to the agent", x and x[0] != "tune", x)
p.end()
