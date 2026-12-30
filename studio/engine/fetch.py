"""Gets what the app needs on the first start: the released Dizzy from ollama.com (Ollama itself is not needed) and, only when there is no
Chrome-like browser on this Mac, Google's small one that draws and measures the screens.
fetch.py check -> one line of JSON.   fetch.py get -> a line of JSON for every step; it goes on where it stopped last time."""
import hashlib, json, os, shutil, subprocess, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import httpx, home, pc

BASE = os.environ.get("DIZZY_REGISTRY", "https://registry.ollama.ai/v2/suriyanarayananrs/dizzy-ui"); TAG = "alpha"; DIR = os.path.join(home.HOME or ".", "models"); CARD = os.path.join(DIR, "dizzy.json")
KEEP = {"application/vnd.ollama.image.model": "dizzy.gguf", "application/vnd.ollama.image.projector": "eyes.gguf", "application/vnd.ollama.image.license": "LICENSE.txt"}
SIZE = 6_550_825_262   # what the first start fetches, for the page that asks; the real numbers come from the list on the server
VIEW = {"url": "https://storage.googleapis.com/chrome-for-testing-public/159.0.8154.112/mac-arm64/chrome-headless-shell-mac-arm64.zip", "size": 105866992, "sha": "8f64b835cbc04ab0a6f6cf014fcf5b1acd97bc386045e96d5e3d8fddc9714a54"}
if pc.WIN: VIEW = {"url": "https://storage.googleapis.com/chrome-for-testing-public/159.0.8154.112/win64/chrome-headless-shell-win64.zip", "size": 130120919, "sha": "7ad3b156ffc0c19e6cb6ecb2767c00b4d97496425d1792688e1a98bed58e8ccd"}
ROOM = 2 * 10**9   # left free after everything is in place
class Bad(Exception): pass
def say(**k): print(json.dumps(k), flush=True)
def size(p): return os.path.getsize(p) if os.path.exists(p) else 0
def card():
    """The list of the files that are complete on this Mac, or None."""
    try: c = json.load(open(CARD))
    except (OSError, ValueError): return None
    return c if all(size(os.path.join(DIR, f["name"])) == f["size"] for f in c) and {"dizzy.gguf", "eyes.gguf"} <= {f["name"] for f in c} else None
def viewer():
    """Is the program that draws and measures here? On a Mac it has to be the app's own: an installed Chrome starts its updater, and macOS then warns that Dizzy Studio wanted to change other apps."""
    p = home.chrome(); return os.path.exists(p) and (pc.WIN or p == os.environ.get("DIZZY_CHROME") or p.startswith(os.path.join(home.HOME or "?", "browser")))
def stores(): return [os.path.join(p, "blobs") for p in (os.environ.get("OLLAMA_MODELS"), os.path.expanduser("~/.ollama/models")) if p]
def check():
    m = card() is not None; v = viewer(); part = sum(size(os.path.join(DIR, n + e)) for n in KEEP.values() for e in ("", ".part"))
    return {"ready": m and v, "need": (0 if m else max(0, SIZE - part)) + (0 if v else VIEW["size"]), "began": bool(part) and not m, "browser": v, "part": m and not v, "other": os.path.exists(home.chrome()), "free": shutil.disk_usage(home.HOME).free, "memory": pc.memory()}

def hashed(p, tell):
    h = hashlib.sha256(); n = 0
    with open(p, "rb") as f:
        while b := f.read(1 << 22): h.update(b); n += len(b); tell(n)
    return h
def pull(c, url, path, want, sha, tell):
    """One file, with the part that is already here kept. It only gets its real name when every byte is right."""
    part = path + ".part"; tries = 0
    if size(part) > want: os.unlink(part)
    h = hashed(part, lambda n: None) if os.path.exists(part) else hashlib.sha256()
    while size(part) < want:
        at = size(part)
        try:
            with c.stream("GET", url, headers={"Range": f"bytes={at}-"} if at else {}) as r:
                if r.status_code == 404: raise Bad("The model is not at its place on ollama.com any more. Please get the newest version of this app.")
                if at and r.status_code == 200: os.unlink(part); h = hashlib.sha256(); at = 0   # this server starts from the beginning
                elif r.status_code not in (200, 206): raise httpx.HTTPError(f"answer {r.status_code}")
                with open(part, "ab") as f:
                    for b in r.iter_bytes(1 << 20): f.write(b); h.update(b); at += len(b); tries = 0; tell(at)
        except httpx.HTTPError as e:
            tries += 1; say(wait=True)
            if tries > 6: raise Bad("The connection was lost. What is here stays here: try again and it goes on from this point.") from e
            time.sleep(min(20, 2 ** tries))
    if h.hexdigest() != sha: os.unlink(part); raise Bad("The download was damaged on its way. Please try again.")
    pc.replace(part, path)
def twin(f, tmp):
    """A copy that needs no extra room: a clone on a Mac, a second name for the same file on Windows."""
    if not pc.WIN: return subprocess.run(["/bin/cp", "-c", f, tmp], capture_output=True).returncode == 0
    try: os.path.exists(tmp) and os.unlink(tmp); os.link(f, tmp); return True
    except OSError: return False
def borrow(path, want, sha, tell):
    """Already pulled with Ollama on this Mac: take a copy of it. On a Mac disk such a copy uses no extra room, and it stays when Ollama's is removed."""
    if os.path.exists(path + ".part"): return False
    for s in stores():
        f = os.path.join(s, "sha256-" + sha); tmp = path + ".copy"
        if size(f) != want: continue
        if twin(f, tmp) and hashed(tmp, tell).hexdigest() == sha: pc.WIN or os.chmod(tmp, 0o644); pc.replace(tmp, path); return True
        if os.path.exists(tmp): os.unlink(tmp)
    return False
def get():
    os.makedirs(DIR, exist_ok=True); last = [0]
    with httpx.Client(follow_redirects=True, timeout=30, headers={"User-Agent": "DizzyStudio"}) as c:
        L = []
        if not card():
            try: r = c.get(f"{BASE}/manifests/{TAG}", headers={"Accept": "application/vnd.docker.distribution.manifest.v2+json"}); r.raise_for_status(); L = [{"name": KEEP[x["mediaType"]], "size": x["size"], "sha": x["digest"].removeprefix("sha256:")} for x in r.json()["layers"] if x["mediaType"] in KEEP]
            except (httpx.HTTPError, ValueError, KeyError) as e: raise Bad("ollama.com did not answer. Check your internet connection, then try again.") from e
            if not {"dizzy.gguf", "eyes.gguf"} <= {f["name"] for f in L}: raise Bad("The model on ollama.com has a form this app does not know. Please get the newest version of this app.")
        jobs = [{**f, "path": os.path.join(DIR, f["name"]), "url": f"{BASE}/blobs/sha256:{f['sha']}"} for f in L]; view = None if viewer() else {**VIEW, "path": os.path.join(home.HOME, "browser.zip"), "name": "browser"}
        if view: jobs.append(view)
        total = sum(j["size"] for j in jobs); done = 0
        def tell(n):
            if time.time() - last[0] > .25 or done + n >= total: last[0] = time.time(); say(done=done + n, total=total)
        near = lambda j: any(size(os.path.join(s, "sha256-" + j["sha"])) == j["size"] for s in stores())
        miss = sum(j["size"] - size(j["path"] + ".part") for j in jobs if size(j["path"]) != j["size"] and not near(j)) + (320 * 10**6 if view else 0); free = shutil.disk_usage(home.HOME).free
        if miss and free < miss + ROOM: raise Bad(f"This needs {(miss + ROOM) / 1e9:.1f} GB of free space and there is {free / 1e9:.1f} GB. Make some room, then try again.")
        for j in jobs:
            if size(j["path"]) == j["size"] and hashed(j["path"], tell).hexdigest() == j["sha"]: done += j["size"]; continue
            if not borrow(j["path"], j["size"], j["sha"], tell): pull(c, j["url"], j["path"], j["size"], j["sha"], tell)
            done += j["size"]; tell(0)
        if L: json.dump(L, open(CARD + ".new", "w")); pc.replace(CARD + ".new", CARD)
        if view:
            to = os.path.join(home.HOME, "browser"); shutil.rmtree(to, ignore_errors=True)
            with zipfile.ZipFile(view["path"]) as z:
                z.extractall(to)
                for i in z.infolist():
                    if i.external_attr >> 16 & 0o111 and not i.is_dir(): os.chmod(os.path.join(to, i.filename), 0o755)
            os.unlink(view["path"])
    if not check()["ready"]: raise Bad("Something is still missing. Please try again.")
    say(ok=True)

if __name__ == "__main__":
    home.with_app(); os.makedirs(home.HOME, exist_ok=True)
    try: say(**check()) if sys.argv[1] == "check" else get()
    except Bad as e: say(error=str(e)); sys.exit(1)
    except OSError as e: say(error="The disk is full. Make some room, then try again." if e.errno == 28 else f"This could not be saved on your Mac: {e.strerror}."); sys.exit(1)
