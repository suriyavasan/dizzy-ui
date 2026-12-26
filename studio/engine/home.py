"""Where the studio keeps what it writes. In this folder everything stays beside the engine, as before. The Mac app sets DIZZY_HOME
(~/Library/Application Support/Dizzy Studio), because nothing may be written inside an app."""
import json, os, shutil, sys, threading, time
import pc
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.environ.get("DIZZY_HOME")
PROJECTS = os.path.join(HOME, "projects") if HOME else os.path.abspath(os.path.join(HERE, "..", "projects-test" if os.environ.get("DIZZY_FAKE") else "projects"))
CHROMES = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", os.path.expanduser("~/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"), "/Applications/Chromium.app/Contents/MacOS/Chromium",
           "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"]
if pc.WIN:   # Edge comes with Windows, so nothing has to be fetched
    CHROMES = [os.path.join(os.environ.get(v, ""), *p) for p in (("Google", "Chrome", "Application", "chrome.exe"), ("Microsoft", "Edge", "Application", "msedge.exe"), ("BraveSoftware", "Brave-Browser", "Application", "brave.exe"), ("Chromium", "Application", "chrome.exe")) for v in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(v)]
VIEWER = "chrome-headless-shell-win64" if pc.WIN else "chrome-headless-shell-mac-arm64"
def inside(name, default): return os.path.join(HOME, name) if HOME else default
def chrome():
    """The browser that measures and photographs screens: the small one the app fetched for itself, or one that is installed."""
    own = [os.path.join(HOME, "browser", VIEWER, "chrome-headless-shell" + (".exe" if pc.WIN else ""))] if HOME else []
    return next((p for p in ([os.environ["DIZZY_CHROME"]] if os.environ.get("DIZZY_CHROME") else []) + own + CHROMES if os.path.exists(p)), CHROMES[0])
def with_app():
    """Started by the Mac app: end when it ends, also after a crash, so the model never stays in memory alone."""
    boss = int(os.environ.get("DIZZY_APP") or 0)
    def look():
        pc.wait_for_end(boss); os.kill(os.getpid(), 15)
    pc.tie()
    if boss: threading.Thread(target=look, daemon=True).start()
def examples():
    """The first start of the app: the hand-made example projects (studio/examples) go into the folder "Examples". Once only, so an example that was deleted stays away."""
    src = os.path.join(HERE, "..", "examples", "projects"); note = HOME and os.path.join(HOME, "examples.json")
    if not HOME or not os.path.isdir(src) or os.path.exists(note): return
    os.makedirs(PROJECTS, exist_ok=True); at = time.time()
    for i, n in enumerate(sorted(os.listdir(src))):
        to = os.path.join(PROJECTS, n); f = os.path.join(src, n, "project.json")
        if os.path.exists(to) or not os.path.exists(f): continue
        t = to + ".tmp"; shutil.rmtree(t, ignore_errors=True); os.makedirs(t); shutil.copyfile(f, os.path.join(t, "project.json"))
        with open(os.path.join(t, "meta.json"), "w") as o: json.dump({"folder": "Examples"}, o)
        os.utime(os.path.join(t, "project.json"), (at - 60 * i,) * 2); os.rename(t, to)
    with open(note, "w") as o: json.dump({"added": time.strftime("%Y-%m-%d")}, o)
