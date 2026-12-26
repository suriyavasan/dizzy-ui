"""The prototype without an engine (as in the shared online copy): opens, plays, and says that requests are only saved."""
import functools, http.server, os, sys, threading
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ui import Page


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


h = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=H + "/../../prototype")); threading.Thread(target=h.serve_forever, daemon=True).start()
p = Page(f"http://127.0.0.1:{h.server_port}/index.html")
print("screens", p.js("return $$('#left .sc').length"), "| phone", p.js("return R().textContent.trim().length>50"))
p.js("$('#ask').value='Make the title bigger';$('#dock').requestSubmit();await w(400)")
print("toast:", p.js("return $('#toast').textContent"))
print("requests:", p.js("$('#right [data-t=reqs]').click();await w(100);return $('#right').innerText.slice(0,160)"))
p.js("DizzyStart.open();await w(300)")
print("onboarding opens", p.js("return $('#neu').open"), "| errors", [e for e in p.errors if "404" not in e][:3]); p.close()
