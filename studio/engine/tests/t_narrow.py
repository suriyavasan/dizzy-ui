"""Little room: the request box stays readable, the phone stays clear of the bar, nothing runs out of the Agent tab."""
import functools, http.server, os, sys, threading
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=H + "/../../prototype")); threading.Thread(target=h.serve_forever, daemon=True).start()
bad = 0; os.makedirs(H + "/out/ui", exist_ok=True)
for w in (1440, 1280, 1136, 1000, 820, 766, 390):
    p = Page(f"http://127.0.0.1:{h.server_port}/index.html", w=w)
    r = p.js("$('#ask').value='Make the title of this screen a little bigger';$('#dock').requestSubmit();await w(500);$('#right [data-t=reqs]')?.click();await w(200);const b=q=>$(q).getBoundingClientRect(),d=b('#dock'),f=$('#phones').firstElementChild?.getBoundingClientRect(),Z=$('#right');"
             "return {ask:b('#ask').width,over:Math.round((f?.bottom||0)-d.top),dock:d.left>=0&&d.right<=innerWidth+1,tab:Z.scrollWidth-Z.clientWidth,play:(innerWidth<700||b('#bShare').right<=b('#bPlay').left+1)&&b('#bPlay').right<=innerWidth&&b('#bPlay').left>=0&&(innerWidth>960||b('#bRight').right<=innerWidth+1)}")
    ok = r["ask"] >= 180 and r["over"] <= 0 and r["dock"] and r["play"] and r["tab"] <= 1 and not [e for e in p.errors if "404" not in e]
    bad += not ok; print("ok  " if ok else "BAD ", w, r); p.shot(f"{H}/out/ui/narrow_{w}.png"); p.close()
print("ALL PASS" if not bad else "FAILED"); sys.exit(bool(bad))
