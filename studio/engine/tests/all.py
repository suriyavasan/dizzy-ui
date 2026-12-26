"""Checks that need no real model, three at a time (JOBS=n). Each interface test gets its own stand-in server and port.
all.py                              everything
all.py "t_more.py 1" "t_ui.py"      only these"""
import os, subprocess, sys, tempfile, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import pc
from concurrent.futures import ThreadPoolExecutor
ONE = open(os.path.join(tempfile.gettempdir(), "dizzy-tests.lock"), "w")   # two runs at once would share ports and fail for no reason
try: pc.lock(ONE)
except OSError: sys.exit("The tests are already running.")
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, "out", "all"); os.makedirs(L, exist_ok=True)
SERVER = {"t_src.py", "t_quick.py", "t_kit.py", "t_files.py", "t_ui.py", "t_bugs.py", "t_save.py", "t_more.py", "t_draw.py", "t_board.py", "t_local.py", "t_notes.py", "t_system.py", "t_mic.py", "t_agent.py", "t_plan.py", "t_guide.py", "t_box.py", "t_zip.py", "t_pics.py", "t_look.py", "t_join.py"}   # these talk to a server
ALL = ["t_browser.py", "t_src.py", "t_box.py 1", "t_box.py 2", "t_look.py 1", "t_look.py 2", "t_look.py 3", "t_look.py 4", "t_join.py 1", "t_join.py 2", "t_zip.py", "t_pics.py", "t_quick.py", "t_wish.py", "t_seat.py", "t_plan.py 1", "t_plan.py 2", "t_plan.py 3", "t_guide.py 1", "t_guide.py 2", "t_guide.py 3", "t_disk.py", "t_narrow.py", "t_agent.py 1", "t_agent.py 2", "t_mic.py", "t_system.py", "t_local.py 1", "t_local.py 2", "t_notes.py", "t_draw.py 1", "t_draw.py 2", "t_draw.py 3", "t_draw.py 4", "t_draw.py 5", "t_board.py 1", "t_board.py 2", "t_board.py 3", "t_board.py 4", "t_ui.py", "t_kit.py 1", "t_kit.py 2", "t_kit.py 3", "t_files.py", "t_more.py 1", "t_more.py 2", "t_bugs.py 2", "t_bugs.py 1", "t_bugs.py 3", "t_save.py", "t_bugs.py 4", "t_polish.py 0 3", "t_polish.py 1 3", "t_polish.py 2 3", "t_states.py 0 2", "t_states.py 1 2", "t_head.py", "t_offline.py", "t_unit.py"]


def one(job):
    n, name = job; a = name.split(); port = 8800 + n; env = {**os.environ, "DIZZY_PORT": str(port)}; t = time.time(); log = os.path.join(L, name.replace(" ", "_") + ".log"); srv = None
    if a[0] in SERVER:
        srv = subprocess.Popen([sys.executable, os.path.join(H, "..", "server.py")], env={**env, "DIZZY_FAKE": "1"}, stdout=open(log + ".server", "w"), stderr=subprocess.STDOUT)
        for _ in range(100):
            try: urllib.request.urlopen(f"http://127.0.0.1:{port}/api/hello", timeout=1); break
            except OSError: time.sleep(.1)
    try: code = subprocess.run([sys.executable, os.path.join(H, a[0]), *a[1:]], env=env, stdout=open(log, "w"), stderr=subprocess.STDOUT, timeout=240).returncode
    except subprocess.TimeoutExpired: code = "timeout"
    if srv: srv.terminate(); srv.wait(15)
    text = open(log).read(); good = code == 0 and not any(w in text for w in ("FAIL", "WORSE", "Traceback"))
    print("PASS" if good else "FAIL", "|", name, "|", round(time.time() - t), "s", flush=True)
    if not good: print("\n".join("      " + x[:260] for x in text.splitlines() if not x.startswith("ok"))[-1800:], flush=True)
    return good


t0 = time.time(); pick = sys.argv[1:] or ALL
with ThreadPoolExecutor(int(os.environ.get("JOBS", 3))) as ex: R = list(ex.map(one, enumerate(pick, 1)))
print("ALL PASS" if all(R) else f"{R.count(False)} FAILED", round(time.time() - t0), "s"); sys.exit(not all(R))
