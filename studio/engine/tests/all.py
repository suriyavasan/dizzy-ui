"""Checks that need no real model, three at a time (JOBS=n). Each interface test gets its own stand-in server and port.
all.py                              everything
all.py "t_more.py 1" "t_ui.py"      only these"""
import os, signal, subprocess, sys, tempfile, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); import pc
from concurrent.futures import ThreadPoolExecutor
ONE = open(os.path.join(tempfile.gettempdir(), "dizzy-tests.lock"), "w")   # two runs at once would share ports and fail for no reason
try: pc.lock(ONE)
except OSError: sys.exit("The tests are already running.")
H = os.path.dirname(os.path.abspath(__file__)); L = os.path.join(H, "out", "all"); os.makedirs(L, exist_ok=True)
SERVER = {"t_spot.py", "t_free.py", "t_craft.py", "t_review.py", "t_pages.py", "t_skills.py", "t_src.py", "t_quick.py", "t_kit.py", "t_files.py", "t_ui.py", "t_bugs.py", "t_save.py", "t_more.py", "t_draw.py", "t_board.py", "t_local.py", "t_notes.py", "t_system.py", "t_mic.py", "t_agent.py", "t_plan.py", "t_guide.py", "t_box.py", "t_zip.py", "t_pics.py", "t_look.py", "t_join.py", "t_gap.py", "t_made.py"}   # these talk to a server
ALL = ["t_browser.py", "t_spot.py 1", "t_spot.py 2", "t_spot.py 3", "t_craft.py 1", "t_craft.py 2", "t_pages.py 1", "t_pages.py 2", "t_review.py 1", "t_free.py 1", "t_free.py 2", "t_review.py 2", "t_skills.py 1", "t_skills.py 2", "t_src.py", "t_box.py 1", "t_box.py 2", "t_look.py 1", "t_look.py 2", "t_look.py 3", "t_look.py 4", "t_join.py 1", "t_join.py 2", "t_zip.py", "t_gap.py", "t_pics.py", "t_quick.py", "t_wish.py", "t_seat.py", "t_plan.py 1", "t_plan.py 2", "t_plan.py 3", "t_guide.py 1", "t_guide.py 2", "t_guide.py 3", "t_made.py 1", "t_made.py 2", "t_made.py 3", "t_disk.py", "t_narrow.py", "t_agent.py 1", "t_agent.py 2", "t_mic.py", "t_system.py", "t_local.py 1", "t_local.py 2", "t_notes.py", "t_draw.py 1", "t_draw.py 2", "t_draw.py 3", "t_draw.py 4", "t_draw.py 5", "t_board.py 1", "t_board.py 2", "t_board.py 3", "t_board.py 4", "t_ui.py", "t_kit.py 1", "t_kit.py 2", "t_kit.py 3", "t_files.py", "t_more.py 1", "t_more.py 2", "t_bugs.py 2", "t_bugs.py 1", "t_bugs.py 3", "t_save.py", "t_bugs.py 4", "t_polish.py 0 3", "t_polish.py 1 3", "t_polish.py 2 3", "t_states.py 0 2", "t_states.py 1 2", "t_head.py", "t_offline.py", "t_unit.py"]


TIED = ["-c", f"import os, runpy, sys; sys.path.insert(0, {os.path.dirname(H)!r}); import pc; pc.tie(); sys.argv = sys.argv[1:]; sys.path.insert(0, os.path.dirname(sys.argv[0])); code = 0\ntry: runpy.run_path(sys.argv[0], run_name='__main__')\nexcept SystemExit as e: code = e.code if isinstance(e.code, int) else 1 if e.code else 0\nexcept BaseException: import traceback; traceback.print_exc(); code = 1\nsys.stdout.flush(); sys.stderr.flush(); os._exit(code)"] if pc.WIN else []   # on Windows the browsers end with the test through a group too
def go(cmd, **k): return subprocess.Popen([sys.executable, *TIED, *cmd], stderr=subprocess.STDOUT, start_new_session=not pc.WIN, **k)   # a group of its own on a Mac, so its browsers can be ended with it
def end(p):
    """Ends the program and every browser it left behind, also after a timeout or a crash."""
    if p.poll() is None:
        p.terminate()
        try: p.wait(15)
        except subprocess.TimeoutExpired: p.kill(); p.wait(5)
    for sig in () if pc.WIN else (signal.SIGTERM, signal.SIGKILL):
        try: os.killpg(p.pid, sig); time.sleep(.5)
        except (ProcessLookupError, PermissionError): break


def one(job):
    n, name = job; a = name.split(); port = 8800 + n; env = {**os.environ, "DIZZY_PORT": str(port)}; t = time.time(); log = os.path.join(L, name.replace(" ", "_") + ".log"); srv = None
    if a[0] in SERVER:
        srv = go([os.path.join(H, "..", "server.py")], env={**env, "DIZZY_FAKE": "1"}, stdout=open(log + ".server", "w"))
        for _ in range(100):
            try: urllib.request.urlopen(f"http://127.0.0.1:{port}/api/hello", timeout=1); break
            except OSError: time.sleep(.1)
    p = go([os.path.join(H, a[0]), *a[1:]], env=env, stdout=open(log, "w"))
    try: code = p.wait(240)
    except subprocess.TimeoutExpired: code = "timeout"
    end(p); srv and end(srv)
    text = open(log).read(); good = code == 0 and not any(w in text for w in ("FAIL", "WORSE", "Traceback"))
    print("PASS" if good else "FAIL", "|", name, "|", round(time.time() - t), "s", flush=True)
    if not good: print("\n".join("      " + x[:260] for x in text.splitlines() if not x.startswith("ok"))[-1800:], flush=True)
    return good


t0 = time.time(); pick = sys.argv[1:] or ALL
with ThreadPoolExecutor(int(os.environ.get("JOBS", 3))) as ex: R = list(ex.map(one, enumerate(pick, 1)))
print("ALL PASS" if all(R) else f"{R.count(False)} FAILED", round(time.time() - t0), "s"); sys.exit(not all(R))
