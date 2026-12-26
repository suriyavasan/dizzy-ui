"""The agent box: modes, chips, attachments, links, history and sending (stand-in model)."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *
part = sys.argv[1] if len(sys.argv) > 1 else "1"; p = Hand("box" + part); ok = p.ok; p.js("$('#home').hidden=true"); p.kit("look")
names = lambda: p.js("return $$('#left .sc').map(e=>[...e.children].pop().firstChild.textContent.trim())")
chips = lambda: p.js("return $$('#bxc .cp').map(e=>e.innerText.trim())"); ops = lambda: p.js("return $$('#bxo .op').map(e=>e.innerText.trim())")
op = lambda t: p.js(f"const b=[...$$('#bxo .op')].find(b=>b.innerText.includes({json.dumps(t)}));if(!b)throw Error('no chip '+[...$$('#bxo .op')].map(b=>b.innerText));b.click();await w(250)")
say = lambda t: p.js(f"const e=$('#ask');e.focus();e.value={json.dumps(t)};e.dispatchEvent(new Event('input',{{bubbles:true}}));await w(60)")
idle = lambda: p.wait("document.querySelector('#run').hidden&&!DizzyAgent.running", 60)
mode = lambda: p.js("return DizzyBox.mode"); val = lambda: p.js("return $('#ask').value")
if part == "1":
    # writing
    h = p.js("return $('#ask').offsetHeight"); say("one\ntwo\nthree\nfour"); h4 = p.js("return $('#ask').offsetHeight"); ok("the box grows with the text", h4 >= h * 3, [h, h4])
    say("\n".join("x" * 9 for _ in range(40))); ok("up to a limit", p.js("return $('#ask').offsetHeight") == 200); say(""); ok("and shrinks again", p.js("return $('#ask').offsetHeight") == h)
    ok("nothing to send, nothing to press", p.js("return $('#send').disabled")); say("x"); ok("with text it can be sent", not p.js("return $('#send').disabled")); say("")
    # a new screen
    n = len(names()); g = p.js("$('#tools [data-add=screen]').click();await w(60);return $$('.ghost').length"); ok("something travels to the box", g == 1, g); time.sleep(.9); p.shot(p.O + "/1_screen.png")
    ok("the chip is in the box", chips() == ["New screen"], chips()); ok("it is ready to write", p.js("return document.activeElement.id") == "ask"); ok("it says what to write", "new screen" in p.js("return $('#ask').placeholder"))
    ok("suggestions stand below", {"What is missing?", "Template", "Empty screen"} <= set(ops()), ops()); ok("no window opened", not p.js("return !!$('dialog[open]')"))
    p.key("Escape"); ok("Escape leaves it", mode() is None and chips() == []); p.js("$('#left [data-add=screen]').click();await w(800)"); ok("the plus of a flow names its flow", "in " in chips()[0], chips())
    op("What is missing?"); ok("the agent thinks about it", p.wait("document.querySelectorAll('#bxo [data-o]').length>=2", 30), ops()); s = [x for x in ops() if x][0]; op(s); ok("a suggestion becomes text", val().startswith(s + ":"), val()); p.shot(p.O + "/2_ideas.png")
    p.key("Enter"); time.sleep(.6); ok("Enter makes it", any(x.startswith(s) for x in names()), names()); ok("the box is empty again", val() == "" and mode() is None); ok("and it is drawn", idle())
    p.js("DizzyBox.start('screen');await w(200)"); say("Checkout: pay for the cart\nOrder placed: thank you"); ok("several lines can lead to each other", any("One leads" in o for o in ops()), ops()); n = len(names()); p.key("Enter"); time.sleep(.5)
    ok("two screens", len(names()) == n + 2 and {"Checkout", "Order placed"} <= set(names()), names()); idle()
    p.js("DizzyBox.start('screen');await w(200)"); op("Template"); p.shot(p.O + "/3_templates.png"); p.js("$$('#bxo [data-tp]')[1].click();await w(150);$$('#bxo [data-tp]')[2].click();await w(150)"); ok("chosen templates are chips", len(chips()) == 3, chips())
    n = len(names()); p.js("$('#dock').requestSubmit();await w(600)"); ok("they become screens without a word", len(names()) == n + 2, names()); idle()
    p.js("DizzyBox.start('screen');await w(200)"); n = len(names()); op("Copy of"); ok("a copy at once", len(names()) == n + 1 and mode() is None, names())
    p.js("DizzyBox.start('screen');await w(100)"); op("Empty screen"); ok("an empty one at once", len(names()) == n + 2); p.undo(); p.undo()
if part == "2":
    # a picture
    PIC = "const c=document.createElement('canvas');c.width=390;c.height=844;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,390,844);g.fillStyle='#c2410c';g.fillRect(20,300,350,200);const b=await new Promise(r=>c.toBlob(r));await DizzyBox.image(new File([b],'sketch.png',{type:'image/png'}));await w(200)"
    p.js("$$('#left .sc')[0].click();await w(300)"); p.js(PIC); ok("a picture is a chip", chips() == ["sketch.png"], chips()); ok("it asks what to do with it", ops() == ["Build a screen like it", "Put the picture on the screen", "Take its colours"], ops()); p.shot(p.O + "/4_picture.png")
    n = len(names()); p.js("$('#dock').requestSubmit();await w(500)"); ok("built as a screen", len(names()) == n + 1, names()); idle()
    p.js(PIC); op("Take its colours"); p.js("$('#dock').requestSubmit();await w(700)"); col = p.js("return DizzyAgent&&getComputedStyle(document.documentElement).getPropertyValue('--primary')").strip().lower(); ok("its colours are taken", col.startswith("#c"), col); p.undo()
    p.js("$$('#left .sc')[0].click();await w(300)"); k = p.js("return R().querySelectorAll('[data-c=image]').length"); p.js(PIC); op("Put the picture"); p.js("$('#dock').requestSubmit();await w(900)"); ok("or put on the screen", p.js("return R().querySelectorAll('[data-c=image]').length") == k + 1); p.undo()
    # links, the plus
    p.js("const f0=window.fetch;window.sent=[];window.fetch=(u,o)=>{if(String(u).endsWith('/api/link'))return new Promise(r=>setTimeout(()=>r(new Response(JSON.stringify({url:'https://shop.example/x',host:'shop.example',title:'Leaf and Pot',text:'Potted ferns for 12.50, sent in two days.',colours:['#2f6b4f']}))),300));if(String(u).endsWith('/api/job'))window.sent.push(o.body);return f0(u,o)}")
    say("Use the offer from https://shop.example/x here"); p.key("Enter"); p.wait("window.sent.length", 10); b = p.js("return window.sent[0]||''"); ok("a link in the text is read first", "Potted ferns" in b and "shop.example" in b, b[:300]); idle()
    p.js("DizzyBox.link('https://shop.example/x');await w(500)"); ok("a link is a chip with its name", "Leaf and Pot" in chips()[0], chips()); ok("with its colours", "Use its colours too" in ops(), ops()); p.shot(p.O + "/5_link.png"); p.js("$('#bxc [data-rm]').click();await w(100)"); ok("the cross takes it out", chips() == [])
    p.js("$('#bxp').click();await w(200)"); m = p.js("return $$('#bxm button').map(b=>b.querySelector('span').innerText)"); ok("the plus offers all of it", {"Picture or screenshot", "Link", "Icon"} <= set(m), m); p.key("Escape"); ok("Escape closes the menu", not p.js("return !!$('#bxm')"))
    # a flow, a component
    p.js("$('#tools [data-add=flow]').click();await w(700)"); t = ops(); ok("flows are suggested", len(t) >= 5 and "Starts from" in t[0], t); op(t[1]); ok("one becomes text", val().startswith(t[1])); n = len(names()); p.key("Enter"); time.sleep(.3); idle(); time.sleep(.5); ok("the flow is made", len(names()) >= n + 2, names()); idle()
    p.js("$$('#left .sc')[0].click();await w(300);$('#tools [data-add=comp]').click();await w(700)"); ok("the library opens on the left", p.js("return !!$('#left #asq')&&$$('#left .as').length>100")); p.shot(p.O + "/6_library.png")
    k = p.js("return R().querySelectorAll('.dz-b>[data-c]').length"); p.js("$('#left .as[data-as=banner]').click();await w(900)"); ok("a click puts it on the screen", p.js("return R().querySelectorAll('.dz-b>[data-c]').length") == k + 1); ok("and it stays open for more", mode() == "comp")
    say("a row with three numbers"); p.key("Enter"); time.sleep(.3); idle(); time.sleep(.4); ok("or in words", p.js("return R().querySelectorAll('.dz-b>[data-c]').length") >= k + 2)
    p.js("$('#asq').value='zzz';$('#asq').dispatchEvent(new Event('input'));await w(100)"); ok("nothing found: the agent can draw it", "agent" in p.js("return $('#asl').innerText")); p.js("$('#asx').click();await w(200)"); ok("the cross closes the library", mode() is None and p.js("return !!$('#left .sc')"))
    # history, stopping
    p.js("$('#ask').focus()"); p.key("ArrowUp"); ok("the arrow brings back what you wrote", "three numbers" in val(), val()); say("Make the title shorter"); p.key("Enter"); r = p.js("for(let i=0;i<40;i++){if(DizzyAgent.running){await w(30);return $('#send').getAttribute('aria-label')}await w(25)}return 'never ran'"); ok("while it works the button stops it", r == "Stop the agent", r)
    p.js("if(DizzyAgent.running)$('#dock').requestSubmit()"); ok("it stops", idle())
p.end()
