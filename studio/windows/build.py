"""Makes the Windows app and its installer in studio/windows/build. Runs on Windows with Python 3.10 or newer and Inno Setup 6:  python build.py
The parts are the same as in the Mac app (../mac/build.sh). Every download is checked against its number below. Nothing is uploaded."""
import glob, hashlib, json, os, re, shutil, subprocess, sys, tarfile, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import words
VERSION = "1.1.0"
GET = {
    "python.tar.gz": ("https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.13.18%2B20261215-x86_64-pc-windows-msvc-install_only_stripped.tar.gz", "8eeb270d51cc9cd544cb6c314719f170b251859b61016ec7915494d016ef5932"),
    "llama.zip": ("https://github.com/ggml-org/llama.cpp/releases/download/b13722/llama-b13722-bin-win-vulkan-x64.zip", "03eadf1a6bc1f74342bed0d1d02b91332917dd6b9ce863d899d167d8ce8aa264"),
    "electron.zip": ("https://github.com/electron/electron/releases/download/v45.8.2/electron-v45.8.2-win32-x64.zip", "995589212d0daceb6e37e828dcc565765c343aba9bf2b7acbc4f912c8b1be3b3"),
    "rcedit.exe": ("https://github.com/electron/rcedit/releases/download/v2.0.0/rcedit-x64.exe", "3e7801db1a5edbec91b49a24a094aad776cb4515488ea5a4ca2289c400eade2a"),
}
HERE = os.path.dirname(os.path.abspath(__file__)); J = os.path.join; ROOT = J(HERE, "..", ".."); STUDIO = J(HERE, ".."); MAC = J(STUDIO, "mac")
OUT = J(HERE, "build"); CACHE = J(OUT, "cache"); APP = J(OUT, "Dizzy Studio"); R = J(APP, "resources")
def fetch(n):
    f = J(CACHE, n); url, sha = GET[n]
    if not os.path.exists(f): urllib.request.urlretrieve(url, f + ".part"); os.replace(f + ".part", f)
    got = hashlib.sha256(open(f, "rb").read()).hexdigest()
    if got != sha: sys.exit(f"{n} is not the file it should be: {got}")
    return f
def gone(*paths):
    for p in paths:
        for f in glob.glob(p): shutil.rmtree(f) if os.path.isdir(f) else os.unlink(f)
def run(*a, **k): subprocess.run(a, check=True, **k)

os.makedirs(CACHE, exist_ok=True); gone(APP)
print("1 The window", flush=True)
with zipfile.ZipFile(fetch("electron.zip")) as z: z.extractall(APP)
os.rename(J(APP, "electron.exe"), J(APP, "Dizzy Studio.exe")); gone(J(R, "default_app.asar"), J(APP, "version")); [os.unlink(f) for f in glob.glob(J(APP, "locales", "*.pak")) if not os.path.basename(f).startswith("en-")]
os.makedirs(J(R, "licences")); os.rename(J(APP, "LICENSE"), J(R, "licences", "Electron.txt")); os.rename(J(APP, "LICENSES.chromium.html"), J(R, "licences", "Chromium.html")); shutil.copytree(J(MAC, "shell"), J(R, "app"))
run(fetch("rcedit.exe"), J(APP, "Dizzy Studio.exe"), "--set-icon", J(HERE, "icon.ico"), "--set-file-version", VERSION, "--set-product-version", VERSION, *(x for k, v in {"ProductName": "Dizzy Studio", "FileDescription": "Dizzy Studio", "CompanyName": "Dizzy AI", "OriginalFilename": "Dizzy Studio.exe", "InternalName": "Dizzy Studio", "LegalCopyright": "Apache License 2.0. The window is Electron, see the licences folder."}.items() for x in ("--set-version-string", k, v)))

print("2 Python", flush=True)
with tarfile.open(fetch("python.tar.gz")) as t: t.extractall(R, filter="data")
PY = J(R, "python"); L = J(PY, "Lib")
gone(*(J(PY, n) for n in ("tcl", "include", "libs", "Scripts", "share")), *(J(L, n) for n in ("idlelib", "tkinter", "turtledemo", "turtle.py", "ensurepip", "test", "lib2to3", "EXTERNALLY-MANAGED", J("site-packages", "pip*"))), *(J(PY, "DLLs", n) for n in ("_tkinter.pyd", "tcl*.dll", "tk*.dll")))
run(sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "--target", J(L, "site-packages"), "--platform", "win_amd64", "--python-version", "3.13", "--only-binary=:all:", "-r", J(MAC, "requirements.txt"), "-r", J(HERE, "requirements.txt")); gone(J(L, "site-packages", "bin"))

print("3 llama.cpp", flush=True)
os.makedirs(J(R, "llama"))
with zipfile.ZipFile(fetch("llama.zip")) as z:
    for i in z.infolist():
        n = os.path.basename(i.filename)
        if n == "llama-server.exe" or n.endswith(".dll"): open(J(R, "llama", n), "wb").write(z.read(i))
        elif n.startswith("LICENSE"): open(J(R, "licences", "llama.cpp" + n[7:] + ".txt"), "wb").write(z.read(i))
# Microsoft's C++ files, which not every PC has. They may be shipped beside a program.
crt = sorted(glob.glob(r"C:\Program Files*\Microsoft Visual Studio\*\*\VC\Redist\MSVC\*\x64\Microsoft.VC14*.CRT"))
if not crt: sys.exit("Microsoft's C++ redistributable files were not found.")
for n in ("msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "msvcp140_atomic_wait.dll", "msvcp140_codecvt_ids.dll", "vcruntime140.dll", "vcruntime140_1.dll"): shutil.copy2(J(crt[-1], n), J(R, "llama", n))

print("4 The studio", flush=True)
E = J(R, "studio", "engine"); os.makedirs(E)
for f in glob.glob(J(STUDIO, "engine", "*.py")):
    if not re.match(r"fake|build_icons|speech_", os.path.basename(f)): shutil.copy2(f, E)
for n in ("refs.json", "refs-LICENSE.txt"): shutil.copy2(J(STUDIO, "engine", n), E)
for a, b in ((J(STUDIO, "engine", "js"), J(E, "js")), (J(STUDIO, "engine", "vendor"), J(E, "vendor")), (J(STUDIO, "engine", "skills"), J(E, "skills")), (J(STUDIO, "engine", "drawn"), J(E, "drawn")), (J(STUDIO, "prototype"), J(R, "studio", "prototype")), (J(STUDIO, "examples", "projects"), J(R, "studio", "examples", "projects")), (J(MAC, "setup"), J(R, "setup"))):
    shutil.copytree(a, b, ignore=shutil.ignore_patterns(".DS_Store", "__pycache__"))
os.makedirs(J(R, "dataset", "eval_local")); shutil.copy2(J(ROOT, "dataset", "eval_local", "ui_audit.py"), J(R, "dataset", "eval_local")); os.makedirs(J(R, "qwen-ui-test", "bench"))
json.dump({"system": json.load(open(J(ROOT, "qwen-ui-test", "bench", "benchmark_v1.json"), encoding="utf-8"))["system"]}, open(J(R, "qwen-ui-test", "bench", "benchmark_v1.json"), "w", encoding="utf-8"))
for f in glob.glob(J(MAC, "licences", "*")): shutil.copy2(f, J(R, "licences"))
shutil.copy2(J(HERE, "Open me first.txt"), APP)
left = words.run(R)
if left: sys.exit("Mac words are left:\n" + "\n".join(left))
os.utime(J(R, "studio", "prototype", "kit", "catalogue.txt"))   # newer than the parts, so nobody tries to write it again inside the app
bad = re.compile(rb"/Users/[a-z]|C:\\Users\\[a-z]|suriya[a-z]*@|gmail\.com|mobbin|sk-[a-z0-9]{16}|gsk_[a-z0-9]{8}", re.I)
hits = [p for top in ("studio", "dataset", "qwen-ui-test", "setup", "app") for d, _, F in os.walk(J(R, top)) for p in (J(d, f) for f in F) if bad.search(open(p, "rb").read())]
if hits or os.path.exists(J(E, "pictures.json")): sys.exit("Private data found: " + str(hits))
run(J(PY, "python.exe"), "-m", "compileall", "-q", "-s", R, "-p", "Dizzy", "--invalidation-mode", "unchecked-hash", L, E, J(R, "dataset"), stdout=subprocess.DEVNULL)

print("5 The installer", flush=True)
iscc = next((p for p in (shutil.which("iscc"), r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe", r"C:\Program Files\Inno Setup 6\ISCC.exe") if p and os.path.exists(p)), None) or sys.exit("Inno Setup 6 was not found.")
run(iscc, "/Qp", f"/DVersion={VERSION}", J(HERE, "installer.iss"))
f = J(OUT, f"Dizzy-Studio-{VERSION}-alpha-windows.exe"); sha = hashlib.sha256(open(f, "rb").read()).hexdigest(); open(f + ".sha256", "w", newline="\n").write(f"{sha}  {os.path.basename(f)}\n"); print(sha, round(os.path.getsize(f) / 1e6), "MB")
