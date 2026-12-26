"""The first step takes files, long text, pictures and links; they reach the questions, the design and the plan, and stay on this Mac unless the person allows more."""
import base64, io, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page
from PIL import Image
O = H + "/out/src"; os.makedirs(O, exist_ok=True); bad = []; U = f"http://127.0.0.1:{os.environ.get('DIZZY_PORT', 8790)}"


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


T = tempfile.mkdtemp(prefix="dizzy-src-test-")
with open(T + "/brief.txt", "w") as f: f.write("Walks brief\n\nRiders pay with cash.\n" + "The first page shows the next walk and who does it. " * 60)
subprocess.run(["/usr/bin/textutil", "-convert", "docx", T + "/brief.txt", "-output", T + "/brief.docx"], check=True)
word = base64.b64encode(open(T + "/brief.docx", "rb").read()).decode(); b = io.BytesIO(); Image.new("RGB", (900, 1800), "#2f7d4f").save(b, "PNG"); pic = base64.b64encode(b.getvalue()).decode()
PUT = "const f=(b,n,t)=>new File([Uint8Array.from(atob(b),c=>c.charCodeAt(0))],n,{type:t}),give=F=>{const d=new DataTransfer();F.forEach(x=>d.items.add(x));const i=$('#nSf');i.files=d.files;i.dispatchEvent(new Event('change'))};"
LIST = "return $('#nSr').innerText"
p = Page(U + "/#edit", 1300, 900); p.js("DizzyStart.open();await w(300);if(!$('#nH').checked)$('#nH').click()")
p.js("$('#nN').value='Leash';$('#nN').dispatchEvent(new Event('input'))")
ok("there is a place for files, images and links", p.js("return !!$('#nSf')&&!!$('#nSl')&&/pdf/.test($('#nSf').accept)&&/docx/.test($('#nSf').accept)&&/image/.test($('#nSf').accept)"))
p.js(PUT + f"give([f('{word}','brief.docx','application/octet-stream'),f('{pic}','sketch.png','image/png'),f('AAAA','table.xlsx','application/octet-stream')])")
ok("a Word file and an image are read", p.wait("document.querySelectorAll('.srq li').length===3&&!document.querySelector('.srq .spin')", 25), p.js(LIST)); t = p.js(LIST)
ok("with how much is in them", "words" in t and "Image" in t, t); ok("a file it cannot read says why", "I can read Word, PDF" in t, t)
p.js("$('.srq .bad [data-x]').click()"); ok("and can be taken out", p.js("return $$('.srq li').length") == 2)
p.js("const d=new DataTransfer();d.setData('text/plain','Prices in rupees. '.repeat(200));$('#nA').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))")
ok("long pasted text becomes one of them", "Pasted text 1" in p.js(LIST) and p.js("return $('#nA').value") == "")
p.js("$('#nSl').click();$('#nSu').value='http://127.0.0.1:1/x';$('#nSg').requestSubmit()")
ok("a link to this computer is not read", p.wait("document.querySelectorAll('.srq .bad').length===1", 20), p.js(LIST)); p.js("$('.srq .bad [data-x]').click()"); p.shot(O + "/first.png")
ok("they stay here unless allowed", p.js("return !$('#nSs').checked") and "stay on this Mac" in p.js(LIST))
p.js("window.sent=[];const was=window.fetch;window.fetch=(u,o)=>{if(String(u).includes('/api/job'))sent.push(JSON.parse(o.body));return was(u,o)};$('#nOk').click()")
ok("the idea may be left empty when a file says it", p.wait("document.querySelector('.ops')", 40), p.js("return $('#nB').innerText")[:300])
DATA = "return sent.filter(x=>x.kind==='%s').map(x=>x.data)[0]"
s = p.js(DATA % "questions"); ok("the questions get what was handed over", s and len(s.get("sources", [])) == 3 and s.get("private") is True, str(s)[:300])
for _ in range(9):
    p.wait("document.querySelector('.ops,#nU1')", 20)
    if p.js("return !!$('#nU1')"): break
    p.js("$('#nOk').click();await w(400)")
p.js("$('#nOk').click()"); p.wait("document.querySelector('.dsg #nPa')||document.querySelector('#nGo')", 40); d = p.js(DATA % "design")
ok("the design gets the agent's notes, not the files", d and len(d.get("notes", [])) == 3 and "sources" not in d and d.get("private") is True, str(d)[:300])
ok("an empty idea is filled from the file", "dog walker" in (d or {}).get("about", ""), (d or {}).get("about"))
p.js("if($('#nGo'))$('#nGo').click();await w(300);$('#nSk')?.click()"); p.wait("document.querySelector('.rs1')", 90); p.js("$('#nOk').click();await w(500)"); p.shot(O + "/plan_live.png")
ok("the plan arrives", p.wait("document.querySelector('#plan [data-p=phase]')", 60), p.js("return $('#plan').innerText")[:400]); x = p.js(DATA % "plan")
ok("made with the notes and on this Mac", x and len(x.get("notes", [])) == 3 and x.get("private") is True and not p.js("return DizzyAgent.list.some(x=>x.kind==='plan'&&x.trace.some(t=>t.k==='muse'))"), str(x)[:300])
t = p.js("return $('#plan').innerText"); ok("it says where everything is that was asked for", "What you asked for, and where it is" in t and "Find a walker who is free today" in t, t[-900:]); p.shot(O + "/plan.png")
print("FAILED " + ", ".join(bad) if bad else "all fine"); sys.exit(bool(bad))
