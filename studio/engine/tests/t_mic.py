"""Speaking to the agent: a made-up microphone plays a voice from this Mac (`say`) into the real speech model. The design model is the stand-in."""
import difflib, json, os, re, subprocess, sys, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "..")]
import speech
from ui import Page
O = H + "/out/mic"; W = tempfile.mkdtemp(prefix="dizzy-say-", dir=os.environ.get("DIZZY_TMP")); os.makedirs(O, exist_ok=True); bad = []; PORT = os.environ.get("DIZZY_PORT", 8790)
if not speech.ready(): print("skipped: the speech model is not on this Mac"); sys.exit(0)


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


def wav(name, *parts):
    """sentences with silence between them"""
    L = []
    for i, x in enumerate(parts):
        f = f"{W}/{name}{i}"
        if isinstance(x, str): subprocess.run(["say", "-v", "Samantha", "-o", f + ".aiff", x], check=True); L += ["-i", f + ".aiff"]
        else: L += ["-f", "lavfi", "-t", str(x), "-i", "anullsrc=r=22050:cl=mono"]
    n = len(parts); subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *L, "-filter_complex", "".join(f"[{i}:a]aresample=48000[a{i}];" for i in range(n)) + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1", "-ac", "1", f"{W}/{name}.wav"], check=True); return f"{W}/{name}.wav"


def page(sound): return Page(f"http://127.0.0.1:{PORT}/#edit", args=("--disable-features=AudioServiceSandbox", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", f"--use-file-for-fake-audio-capture={sound}%noloop"))


near = lambda a, b: difflib.SequenceMatcher(None, *(re.sub(r"[^a-z ]", "", x.lower()) for x in (a, b))).ratio() > .8   # the small model now and then mishears one word
ASK = "return $('#ask').value"
p = page(wav("two", 1.0, "Make the title bigger", 1.4, "Then add a card with the total for this month", 12)); p.new("Mic test", how="kit"); assert p.wait(p.PLAN, 45)
ok("the mic is in the message box", p.js("return !$('#mic').hidden&&$('#mic').nextElementSibling.id==='send'"), p.js("return $('#dock').innerHTML.slice(-300)")); p.js("$('#neu').open&&$('#neu').close()")
p.js("$('#mic').click()"); on = p.wait("document.querySelector('#mic.on')", 5); ok("it listens", on); seen = []; t = time.time(); shot = False
while time.time() - t < 25 and p.js("return !!$('#mic.on')"):
    v = p.js(ASK)
    if v and (not seen or seen[-1] != v): seen.append(v)
    if len(seen) == 2 and not shot: p.shot(O + "/1_listening.png"); shot = True
    time.sleep(.15)
v = p.js(ASK); print("   ", seen); ok("the words show while speaking", len(seen) >= 3, seen); ok("both sentences are there", near(v, "Make the title bigger. Then add a card with the total for this month."), v)
ok("it stops by itself when it is quiet", p.js("return !$('#mic.on')")); ok("nothing is sent", p.js("return DizzyAgent.list.length") == 1); p.shot(O + "/2_done.png")
ok("the button says what it does", p.js("return $('#mic').getAttribute('aria-label')") == "Speak"); ok("no errors", not p.errors, p.errors); p.close()

p = page(wav("one", .8, "Remove the second row", 12)); p.js("$('#neu').open&&$('#neu').close();DizzyFiles.close&&DizzyFiles.close();$('#ask').value='Please'"); p.js("$('#mic').click()"); p.wait("document.querySelector('#ask').value.length>12", 12); time.sleep(.6); p.js("dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}))"); time.sleep(.3)
ok("Escape drops it", p.js(ASK) == "Please" and p.js("return !$('#mic.on')"), p.js(ASK)); p.close()

p = page(wav("send", .8, "Move the total up", 12)); p.js("$('#neu').open&&$('#neu').close();window.__sent=[];const d=$('#dock'),f=d.onsubmit;d.onsubmit=e=>{e.preventDefault();window.__sent.push($('#ask').value)};$('#mic').click()"); p.wait("document.querySelector('#ask').value.length>8", 12); time.sleep(.8); p.js("$('#dock').requestSubmit()"); p.wait("window.__sent.length", 5); s = p.js("return window.__sent")
ok("Send while speaking sends the finished words", len(s) == 1 and near(s[0], "Move the total up") and not s[0].endswith("."), s); p.close()

p = page(wav("still", 14)); p.js("$('#neu').open&&$('#neu').close();$('#mic').click()"); time.sleep(1); end = p.wait("!document.querySelector('#mic.on')", 14); ok("silence gives no words", end and p.js(ASK) == "" and "did not hear" in p.js("return $('#toast').textContent"), [p.js(ASK), p.js("return $('#toast').textContent")]); p.close()
p = Page(f"http://127.0.0.1:{PORT}/#edit", args=("--deny-permission-prompts",)); p.js("$('#neu').open&&$('#neu').close();$('#mic').click()"); time.sleep(1.5); ok("a blocked microphone is explained", "microphone" in p.js("return $('#toast').textContent").lower() and p.js("return !$('#mic.on')"), p.js("return $('#toast').textContent")); p.close()
print("FAILED: " + ", ".join(bad) if bad else "ALL PASS"); sys.exit(1 if bad else 0)
