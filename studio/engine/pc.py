"""What differs between a Mac and a Windows PC, in one place. On a Mac everything here does what the engine always did.
pc.py read <kind> <file> <limit>  -> the text of a document as JSON (Windows, in a process of its own; a Mac uses its own readers)"""
import json, os, re, subprocess, sys, tempfile, time
WIN = os.name == "nt"
HIDE = {"creationflags": 0x08000000} if WIN else {}   # no black window for the small programs we start
if WIN:
    import ctypes, msvcrt
    from ctypes import wintypes as W
    K = ctypes.WinDLL("kernel32", use_last_error=True)
    def _f(lib, name, res, *args): f = getattr(lib, name); f.restype = res; f.argtypes = args; return f
else: import fcntl

def temp(name): return os.path.join(tempfile.gettempdir() if WIN else "/tmp", name)
def lock(f):
    """Holds this open file alone until it is closed. OSError when somebody else has it."""
    if WIN: f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    else: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
def replace(a, b):
    """os.replace. Windows refuses for a moment while something else, a virus scanner for example, looks at the file."""
    for n in range(40 if WIN else 1):
        try: return os.replace(a, b)
        except PermissionError:
            if not WIN or n == 39: raise
            time.sleep(.05)
def memory():
    if not WIN: return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    class S(ctypes.Structure): _fields_ = [("size", W.DWORD), ("load", W.DWORD)] + [(n, ctypes.c_uint64) for n in ("total", "free", "t2", "f2", "t3", "f3", "x")]
    s = S(); s.size = ctypes.sizeof(s); K.GlobalMemoryStatusEx(ctypes.byref(s)); return s.total

# ---- ending together
def tie():
    """Everything this engine starts ends with it, however it ends: Windows closes the group when its owner is gone."""
    if not WIN: return
    class Basic(ctypes.Structure): _fields_ = [("a", ctypes.c_int64), ("b", ctypes.c_int64), ("flags", W.DWORD), ("c", ctypes.c_size_t), ("d", ctypes.c_size_t), ("e", W.DWORD), ("f", ctypes.c_size_t), ("g", W.DWORD), ("h", W.DWORD)]
    class More(ctypes.Structure): _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]
    global GROUP; GROUP = _f(K, "CreateJobObjectW", W.HANDLE, ctypes.c_void_p, W.LPCWSTR)(None, None); m = More(); m.basic.flags = 0x2000   # KILL_ON_JOB_CLOSE
    ok = _f(K, "SetInformationJobObject", W.BOOL, W.HANDLE, ctypes.c_int, ctypes.c_void_p, W.DWORD)(GROUP, 9, ctypes.byref(m), ctypes.sizeof(m)) and _f(K, "AssignProcessToJobObject", W.BOOL, W.HANDLE, W.HANDLE)(GROUP, _f(K, "GetCurrentProcess", W.HANDLE)())
    if not ok: print("[pc] no group:", ctypes.get_last_error(), flush=True)
def wait_for_end(boss):
    """Returns when the program with this number has ended."""
    if not WIN:
        while os.getppid() == boss: time.sleep(1)
        return
    h = _f(K, "OpenProcess", W.HANDLE, W.DWORD, W.BOOL, W.DWORD)(0x100000, False, boss)
    if h: _f(K, "WaitForSingleObject", W.DWORD, W.HANDLE, W.DWORD)(h, 0xFFFFFFFF)

# ---- the key of the online helper: the Keychain on a Mac, the Credential Manager on Windows, never a file
def _cred():
    class C(ctypes.Structure): _fields_ = [("Flags", W.DWORD), ("Type", W.DWORD), ("TargetName", W.LPWSTR), ("Comment", W.LPWSTR), ("Written", W.FILETIME), ("Size", W.DWORD), ("Blob", ctypes.c_void_p), ("Persist", W.DWORD), ("N", W.DWORD), ("Attr", ctypes.c_void_p), ("Alias", W.LPWSTR), ("User", W.LPWSTR)]
    return ctypes.WinDLL("advapi32", use_last_error=True), C
def key(name):
    if not WIN:
        r = subprocess.run(["security", "find-generic-password", "-s", name, "-a", "dizzy", "-w"], capture_output=True, text=True); return r.stdout.strip() if r.returncode == 0 else ""
    A, C = _cred(); p = ctypes.POINTER(C)()
    if not _f(A, "CredReadW", W.BOOL, W.LPCWSTR, W.DWORD, W.DWORD, ctypes.c_void_p)(name, 1, 0, ctypes.byref(p)): return ""
    try: return ctypes.string_at(p.contents.Blob, p.contents.Size).decode("utf-8", "replace")
    finally: _f(A, "CredFree", None, ctypes.c_void_p)(p)
def keep_key(name, new):
    if not WIN: subprocess.run(["security", "-i"], input=f'add-generic-password -U -s "{name}" -a dizzy -w "{new}"\n', text=True, capture_output=True, check=True); return   # through stdin, so the key never shows in the process list
    A, C = _cred(); raw = new.encode(); b = ctypes.create_string_buffer(raw, len(raw)); c = C(Type=1, TargetName=name, Size=len(raw), Blob=ctypes.cast(b, ctypes.c_void_p), Persist=2, User="dizzy")
    if not _f(A, "CredWriteW", W.BOOL, ctypes.c_void_p, W.DWORD)(ctypes.byref(c), 0): raise OSError("Windows did not keep the key")

# ---- documents, where the system has no readers of its own
def _xml(f, part):
    import zipfile, xml.etree.ElementTree as E
    with zipfile.ZipFile(f) as z:
        if z.getinfo(part).file_size > 80_000_000: raise ValueError("too large")
        return E.fromstring(z.read(part))
def _flat(e, para, tab, line):
    """Text of a Word or OpenDocument page: one line for each paragraph, in the order it stands there."""
    out = []
    def go(n, bare):
        t = n.tag.rsplit("}", 1)[-1]
        if t in ("delText", "instrText", "Fallback", "annotation", "tracked-changes"): return   # what was deleted, codes, and the second copy of a drawing
        if t in tab: out.append("\t")
        elif t in line: out.append("\n")
        elif t == "s": out.append(" ")
        if n.text and (not bare or t == "t"): out.append(n.text)
        for c in n:
            go(c, bare)
            if c.tail and not bare: out.append(c.tail)
        if t in para: out.append("\n")
        elif t == "tc" or t == "table-cell": out[-1:] = ["\t"] if out and out[-1] == "\n" else out[-1:] + ["\t"]
        elif t == "tr" or t == "table-row": out.append("\n")
    go(e, "wordprocessingml" in e.tag); return "".join(out)
def document(kind, f, limit):
    if kind == "docx": return {"text": _flat(_xml(f, "word/document.xml"), {"p"}, {"tab"}, {"br", "cr"})}
    if kind == "odt":
        e = _xml(f, "content.xml"); return {"text": _flat(next(n for n in e.iter() if n.tag.endswith("}body")), {"p", "h"}, {"tab"}, {"line-break"})}
    if kind == "rtf": from striprtf.striprtf import rtf_to_text; return {"text": rtf_to_text(open(f, "rb").read().decode("cp1252", "replace"), errors="ignore")}
    if kind == "pdf":
        from pypdf import PdfReader
        r = PdfReader(f)
        if r.is_encrypted and not r.decrypt(""): return {"error": "locked"}
        out, k = [], 0
        for p in r.pages:
            if k >= limit: break
            t = p.extract_text() or ""; k += len(t); out.append(t)
        return {"pages": len(r.pages), "text": "\n\n".join(out)}
    return {"error": "bad"}
if __name__ == "__main__" and sys.argv[1:2] == ["read"]:
    try: r = document(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    except Exception as e: r = {"error": "locked" if "decrypt" in str(e).lower() or "password" in str(e).lower() else "bad"}
    sys.stdout.buffer.write(json.dumps(r).encode())
