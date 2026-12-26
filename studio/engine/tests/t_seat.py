"""Two engines on one Mac take turns with the model: the second waits, says so, and gets it when the first gives it back. No model is loaded here."""
import os, subprocess, sys, tempfile, threading, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..")); import llm as M
M.SEAT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.mkdtemp(prefix="dizzy-seat-"), "model"); bad = []


class Thin(M.LLM):
    def load(self): self.model = self.model or "model"; self.mx = type("X", (), {"clear_cache": lambda s: None})()


def ok(n, v, x=""): print("ok  " if v else "FAIL", n, x, flush=True); v or bad.append(n)


M.busy_elsewhere = lambda: []   # a model test that runs on this Mac at the moment does not count here, also not for the other engine
if len(sys.argv) > 1:   # the other engine: takes the model, gives it back when asked, or dies with it
    a = Thin(); a.ready(); print("has it", flush=True)
    if sys.argv[2] == "die": time.sleep(2); os._exit(1)
    while not M.wanted(): time.sleep(.2)
    a.unload(); sys.exit()
for how in ("give", "die"):
    p = subprocess.Popen([sys.executable, __file__, M.SEAT, how], stdout=subprocess.PIPE, text=True); assert "has it" in p.stdout.readline()
    b = Thin(); said = []; b.wait = lambda: said.append(1); t = time.time(); b.ready(); ok(f"it waits, says so once, and gets the model ({how})", b.model and said == [1], round(time.time() - t, 1)); p.wait(5); b.unload()
a, b = Thin(), Thin(); a.ready(); a.ready(); threading.Timer(1, b.stop.set).start()
try: b.ready(); ok("Stop ends the waiting", False)
except M.Stopped: ok("Stop ends the waiting", b.model is None)
a.unload(); ok("free again after unloading", b.sit()); print("FAILED: " + ", ".join(bad) if bad else "all good"); sys.exit(bool(bad))
