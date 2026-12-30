"""Dizzy Studio on this Mac:  ~/dizzy-ai-eval/.venv/bin/python studio/engine/server.py   then open http://127.0.0.1:8787
Answers this computer only. Nothing is sent anywhere unless the online helper is switched on."""
import signal, asyncio, base64, errno, json, os, random, re, shutil, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
import home, pc, online, pics, reader, sources, speech, thinker, skillset, orchestrator as O, nav as NV
from browser import TAILWIND
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = home.PROJECTS; PORT = int(os.environ.get("DIZZY_PORT", 8787)); os.makedirs(PROJ, exist_ok=True)
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None); S = __import__("fake").Studio() if os.environ.get("DIZZY_FAKE") else O.Studio(); BOOT = str(int(time.time())); EAR = speech.Speech()
KINDS = {"plan", "screen", "subflow", "edit", "review", "better", "versions", "states", "walk", "style", "hand", "next", "picture", "real", "part", "read", "idea", "replan", "compact", "newpart", "questions", "design", "made", "examples"}; PID = re.compile(r"^[a-z0-9-]{3,60}$")

@app.middleware("http")
async def only_here(req: Request, nxt):
    host = (req.headers.get("host") or "").split(":")[0]
    if host not in ("127.0.0.1", "localhost"): return JSONResponse({"error": "local only"}, 403)
    if req.method != "GET" and req.headers.get("x-dizzy") != "1": return JSONResponse({"error": "missing header"}, 403)   # other websites cannot send this header
    r = await nxt(req)
    if not req.url.path.startswith("/api/"): r.headers["Cache-Control"] = "no-store"
    return r

@app.get("/api/tailwind.js")
def tailwind():
    """For the live drawing view."""
    return Response(TAILWIND, media_type="text/javascript", headers={"Cache-Control": "max-age=86400"})

@app.get("/api/hello")
def hello(): return {"boot": BOOT, "last": len(S.events), "busy": S.job["kind"] if S.job else None, "loaded": S.llm.model is not None, "online": online.config(), "thinker": thinker.config(), "speech": speech.ready()}
@app.post("/api/job")
async def job(req: Request):
    d = await req.json()
    if d.get("kind") not in KINDS: return JSONResponse({"error": "unknown job"}, 400)
    if d.get("boot") != BOOT: return JSONResponse({"error": "restarted"}, 409)   # the page still listens to an engine that is gone
    return {"id": S.submit(d["kind"], d.get("data") or {}, d.get("project"))}
@app.post("/api/stop")
async def stop(req: Request): S.cancel((await req.json()).get("id")); return {"ok": True}
@app.get("/api/events")
async def events(since: int = 0):
    async def go():
        n = since; idle = 0
        while True:
            new = S.events[n:]
            if new:
                last = {e["type"]: i for i, e in enumerate(new) if e["type"] in ("live", "think", "write") and not e.get("done")}
                for i, e in enumerate(new):
                    if e["type"] != "gone" and (e["type"] not in last or e.get("done") or i == last[e["type"]]): yield f"data: {json.dumps(e, ensure_ascii=False)}\n\n"   # old drawing frames are skipped
                n += len(new); idle = 0
            else:
                await asyncio.sleep(.15); idle += 1
                if idle % 100 == 0: yield ": still here\n\n"
    return StreamingResponse(go(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})
@app.get("/api/projects")
def projects():
    out = []
    for d in os.listdir(PROJ):
        f = os.path.join(PROJ, d, "project.json")
        if os.path.exists(f):
            try: p = json.load(open(f)); out.append({"id": d, "name": p.get("name"), "screens": len(p.get("screens", [])), "at": os.path.getmtime(f)})
            except Exception: pass
    return sorted(out, key=lambda x: -x["at"])
@app.get("/api/projects/{pid}")
def project(pid: str):
    f = os.path.join(PROJ, pid, "project.json")
    if not PID.match(pid) or not os.path.exists(f): return JSONResponse({"error": "not found"}, 404)
    return json.load(open(f))
@app.post("/api/projects/{pid}")
async def save(pid: str, req: Request):
    if not PID.match(pid): return JSONResponse({"error": "bad id"}, 400)
    d = await req.json(); p = os.path.join(PROJ, pid); v = os.path.join(p, "versions"); os.makedirs(v, exist_ok=True); f = os.path.join(p, "project.json")
    if os.path.exists(f):   # opening a project saves it once. Without a change the file, its date and the older copies stay as they are
        try:
            with open(f) as h:
                if json.load(h) == d: return {"ok": True}
        except ValueError: pass
    L = sorted(os.listdir(v))   # keep an older copy at most every two minutes, 40 in all
    if os.path.exists(f) and (not L or time.time() - os.path.getmtime(os.path.join(v, L[-1])) > 120):
        write(f, d, older(p))
        for x in sorted(os.listdir(v))[:-40]: os.unlink(os.path.join(v, x))
    else: write(f, d)
    return {"ok": True}
@app.get("/api/projects/{pid}/agents")
def sessions(pid: str):
    """What every screen's agent was asked, thought and did. Kept beside the design, so undo in the design does not touch it."""
    f = os.path.join(PROJ, pid, "agents.json")
    if not PID.match(pid) or not os.path.exists(f): return {"turns": []}
    try: return json.load(open(f))
    except ValueError: return {"turns": []}
@app.post("/api/projects/{pid}/agents")
async def keep_sessions(pid: str, req: Request):
    p = os.path.join(PROJ, pid)
    if not PID.match(pid) or not os.path.isdir(p): return JSONResponse({"error": "not found"}, 404)
    d = await req.json(); write(os.path.join(p, "agents.json"), {"turns": d.get("turns", [])[-300:], "sessions": d.get("sessions", [])[-60:]}); return {"ok": True}
@app.post("/api/projects/{pid}/choice")
async def choice(pid: str, req: Request):
    """Keep or undo on an agent change, saved on this Mac as a before/after pair. Material for training the fixer later; nothing is sent anywhere."""
    p = os.path.join(PROJ, pid)
    if not PID.match(pid) or not os.path.isdir(p): return JSONResponse({"error": "not found"}, 404)
    d = await req.json(); row = {k: d.get(k) for k in ("screen", "ask", "target", "kept", "before", "after", "how")}; row["at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    with open(os.path.join(p, "choices.jsonl"), "a") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {"ok": True}
# ---- files, like folders in a design tool. The design is project.json; star, folder and trash are kept beside it in meta.json
def where(pid):
    p = os.path.join(PROJ, pid)
    return p if PID.match(pid) and os.path.exists(os.path.join(p, "project.json")) else None
def load(p, n="project.json"):
    try: return json.load(open(os.path.join(p, n)))
    except Exception: return {}
def write(f, d, old=None):
    """The file that is there stays until the new one is whole and on the disk: a full disk or a crash never costs the design. `old`: where the one before is kept."""
    t = f + ".tmp"
    with open(t, "w") as o: json.dump(d, o, ensure_ascii=False); o.flush(); os.fsync(o.fileno())
    if old and os.path.exists(f) and not os.path.exists(old):
        try: os.link(f, old)
        except OSError: shutil.copy2(f, old)
    pc.replace(t, f)
older = lambda p: os.path.join(p, "versions", time.strftime("%Y%m%d-%H%M%S.json"))
@app.exception_handler(OSError)
async def no_room(req: Request, e: OSError):
    full = e.errno in (errno.ENOSPC, errno.EDQUOT); print("[disk]", e, flush=True)
    return JSONResponse({"error": "Not saved: the disk of this Mac is full. Free some space, then change anything to save again." if full else "Not saved: the project folder could not be written."}, 507 if full else 500)
def fresh(name): return (re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-")[:30] or "app") + "-" + "".join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=5))
def put_new(d, frm=None):
    """A project under a new id. Its pictures are stored under the id, so the addresses inside change too."""
    pid = fresh(d.get("name")); old = d.get("id") or ""; t = json.dumps(d, ensure_ascii=False)
    if PID.match(old): t = t.replace(f"/api/pic/{old}/", f"/api/pic/{pid}/")
    d = json.loads(t); d["id"] = pid; p = os.path.join(PROJ, pid); os.makedirs(p); write(os.path.join(p, "project.json"), d)
    if frm and os.path.isdir(os.path.join(frm, "pic")): shutil.copytree(os.path.join(frm, "pic"), os.path.join(p, "pic"))
    return pid, p
NOFILE = lambda: JSONResponse({"error": "This file is not here any more."}, 404)
@app.get("/api/files")
def files():
    out = []
    for i in os.listdir(PROJ):
        p = where(i); d = p and load(p)
        if not d or not d.get("screens"): continue
        out.append({"id": i, "name": d.get("name") or i, "about": (d.get("about") or "")[:200], "screens": sum(not x.get("of") for x in d["screens"]), "at": os.path.getmtime(os.path.join(p, "project.json")), **{k: v for k, v in load(p, "meta.json").items() if k in ("star", "folder", "trash")}})
    return out
@app.post("/api/files/import")
async def file_import(req: Request):
    d = await req.json(); S1 = d.get("project") or {}
    if S1.get("v") != 1 or not S1.get("screens"): return JSONResponse({"error": "This is not a Dizzy Studio file."}, 400)
    S1["name"] = str(S1.get("name") or "Imported")[:60]; pid, p = put_new(S1)
    for n, b in (d.get("pics") or {}).items():
        if re.match(r"^[0-9a-f]+\.(jpg|png)$", n): os.makedirs(os.path.join(p, "pic"), exist_ok=True); open(os.path.join(p, "pic", n), "wb").write(base64.b64decode(b))
    return {"id": pid, "name": S1["name"]}
@app.post("/api/files/{pid}")
async def file_set(pid: str, req: Request):
    p = where(pid); d = await req.json()
    if not p: return NOFILE()
    if str(d.get("name") or "").strip(): S1 = load(p); S1["name"] = str(d["name"]).strip()[:60]; write(os.path.join(p, "project.json"), S1)
    m = load(p, "meta.json")
    for k in ("star", "trash"):
        if k in d: m[k] = bool(d[k])
    if "folder" in d: m["folder"] = str(d["folder"] or "").strip()[:40]
    write(os.path.join(p, "meta.json"), m); return {"ok": True}
@app.get("/api/files/{pid}/cover")
def file_cover(pid: str):
    p = where(pid)
    if not p: return NOFILE()
    d = load(p); L = [x for x in d["screens"] if not x.get("of") and not x.get("todo")] or d["screens"]
    return {"brand": d.get("brand"), "screens": [x["html"] for x in L[:3]]}
@app.post("/api/files/{pid}/copy")
def file_copy(pid: str):
    p = where(pid)
    if not p: return NOFILE()
    d = load(p); d["name"] = (d.get("name") or "App") + " copy"; new, q = put_new(d, p); m = load(p, "meta.json"); write(os.path.join(q, "meta.json"), {"folder": m.get("folder", "")}); return {"id": new}
@app.get("/api/files/{pid}/versions")
def file_versions(pid: str):
    p = where(pid); v = p and os.path.join(p, "versions")
    if not p: return NOFILE()
    return [{"id": n[:-5], "at": os.path.getmtime(os.path.join(v, n)), "screens": len(load(v, n).get("screens", []))} for n in sorted(os.listdir(v), reverse=True) if n.endswith(".json")] if os.path.isdir(v) else []
@app.post("/api/files/{pid}/restore")
async def file_restore(pid: str, req: Request):
    p = where(pid); n = str((await req.json()).get("version", ""))
    if not p or not re.match(r"^\d{8}-\d{6}$", n) or not os.path.exists(os.path.join(p, "versions", n + ".json")): return NOFILE()
    d = load(os.path.join(p, "versions"), n + ".json"); f = os.path.join(p, "project.json"); write(f, d, older(p)); return d
@app.get("/api/files/{pid}/export")
def file_export(pid: str):
    p = where(pid)
    if not p: return NOFILE()
    d = load(p); used = set(re.findall(r"/api/pic/[a-z0-9-]+/([0-9a-f]+\.(?:jpg|png))", json.dumps(d))); pic = os.path.join(p, "pic")
    return {"dizzy": 1, "project": d, "pics": {n: base64.b64encode(open(os.path.join(pic, n), "rb").read()).decode() for n in used if os.path.exists(os.path.join(pic, n))}}
@app.post("/api/files/{pid}/delete")
async def file_delete(pid: str, req: Request):
    """Only for a file that is in the trash already, and only with its name as confirmation."""
    p = where(pid)
    if not p: return NOFILE()
    if not load(p, "meta.json").get("trash") or (await req.json()).get("sure") != (load(p).get("name") or pid): return JSONResponse({"error": "Move the file to the trash first."}, 400)
    shutil.rmtree(p); return {"ok": True}
# ---- pictures
folder = lambda pid: os.path.join(PROJ, pid, "pic")
S.folder = folder
@app.get("/api/pic/{pid}/{name}")
def pic(pid: str, name: str):
    f = os.path.join(folder(pid), name)
    if not PID.match(pid) or not re.match(r"^[0-9a-f]+\.(jpg|png)$", name) or not os.path.exists(f): return Response(status_code=404)
    return FileResponse(f, headers={"Cache-Control": "max-age=31536000"})
@app.post("/api/pics/fill")
async def pics_fill(req: Request):
    """Picture words of a screen -> photos, one line per photo as they are found."""
    d = await req.json(); pid = str(d.get("project", ""))
    if not PID.match(pid): return JSONResponse({"error": "bad id"}, 400)
    def go():
        for q, p, note in pics.fill([str(q)[:60] for q in d.get("asks", [])][:24], folder(pid), pid, d.get("mode") if d.get("mode") in ("web", "auto") else "pack", d.get("used", [])): yield json.dumps({"q": q, "pic": p, "note": note}) + "\n"
    return StreamingResponse(go(), media_type="application/x-ndjson")
@app.post("/api/pics/find")
async def pics_find(req: Request):
    """The picture picker. `web` only when the person asks for the internet."""
    d = await req.json(); q = str(d.get("q", ""))[:60]
    if not d.get("web"): L = pics.local(q, 40) if q.strip() else [pics.shape(p) for p in pics.pack()]; return {"list": [{**p, "thumb": p["src"]} for p in L]}
    try: return {"list": await asyncio.to_thread(pics.web, q, 24)}
    except OSError as e: return {"list": [], "error": str(e)}
@app.post("/api/pics/keep")
async def pics_keep(req: Request):
    d = await req.json(); pid = str(d.get("project", ""))
    if not PID.match(pid): return JSONResponse({"error": "bad id"}, 400)
    try: return await asyncio.to_thread(pics.keep, folder(pid), str(d.get("full", "")), pid, d)
    except OSError as e: return JSONResponse({"error": str(e)}, 400)
@app.post("/api/pics/own/{pid}")
async def pics_own(pid: str, req: Request):
    raw = await req.body()
    if not PID.match(pid) or len(raw) > 40_000_000: return JSONResponse({"error": "This picture is too large (40 MB at most)."}, 400)
    try: return await asyncio.to_thread(pics.store, folder(pid), raw, pid, {"by": "Your picture"})
    except OSError as e: return JSONResponse({"error": str(e)}, 400)
@app.post("/api/link")
async def link(req: Request):
    """A link the person put into the message box: its words, or the picture it leads to."""
    d = await req.json(); pid = str(d.get("project", ""))
    try:
        r = await asyncio.to_thread(reader.read, str(d.get("url", "")).strip()); raw = r.pop("raw", None)
        if raw is not None:
            if not PID.match(pid): return JSONResponse({"error": "bad id"}, 400)
            r["pic"] = await asyncio.to_thread(pics.store, folder(pid), raw, pid, {"by": r["host"], "page": r["url"]})
        return r
    except (reader.Bad, OSError) as e: return JSONResponse({"error": str(e)}, 400)
@app.post("/api/source")
async def source(req: Request, name: str = ""):
    """A file for a new app: its words, or the picture made small. Nothing is stored here."""
    if int(req.headers.get("content-length") or 0) > sources.MAX: return JSONResponse({"error": "This file is too large (40 MB at most)."}, 400)
    raw = await req.body()
    try: return await asyncio.to_thread(sources.read, name[:200], raw)
    except sources.Bad as e: return JSONResponse({"error": str(e)}, 400)
@app.post("/api/source/link")
async def source_link(req: Request):
    """A link for a new app: the words of the page, or the picture it leads to."""
    try:
        r = await asyncio.to_thread(reader.read, str((await req.json()).get("url", "")).strip(), sources.LONG, True); raw = r.pop("raw", None); more = {"url": r["url"]}
        if r.get("file"): return {**await asyncio.to_thread(sources.read, r["file"][:200], raw), **more}
        if raw is not None: return {"name": r["host"], "kind": "pic", "pic": await asyncio.to_thread(sources.picture, raw), **more}
        if r.get("note"): raise sources.Bad("This page shows almost no text without a browser or a sign-in. Paste its text, or add a screenshot.")
        return sources.text(r["title"], r["title"] + "\n" + r["text"] + ("\nColours of the page: " + ", ".join(r["colours"]) if r.get("colours") else ""), **more)
    except (reader.Bad, sources.Bad, OSError) as e: return JSONResponse({"error": str(e)}, 400)
@app.post("/api/nav")
async def navigation(req: Request):
    """The bar at the bottom, new on all pages that were drawn freely: another page in it, another name, another look."""
    d = await req.json()
    try: return await asyncio.to_thread(NV.make, S, d["brand"], d["tabs"][:7], d.get("kind"), d["pages"][:80])
    except Exception as e: traceback.print_exc(); return JSONResponse({"error": str(e)[:200]}, 500)
@app.post("/api/heal")
async def heal(req: Request):
    """Icons, photos and maps that an older version left as names."""
    from drawn import named
    d = await req.json(); return {"pages": [{"id": p["id"], "html": S.photos_in(named(p["html"]), d["brand"])} for p in d["pages"][:80]]}
@app.post("/api/look")
async def look_up(req: Request):
    try: return {"list": await asyncio.to_thread(reader.look, str((await req.json()).get("q", "")))}
    except reader.Bad as e: return JSONResponse({"error": str(e)}, 400)
@app.get("/api/pics/setup")
def pics_setup(): return pics.public()
@app.post("/api/pics/setup")
async def pics_key(req: Request): return pics.save(str((await req.json()).get("key") or "").strip())
@app.post("/api/speech/warm")
async def speech_warm():
    try: await asyncio.to_thread(EAR.warm); return {"ok": True}
    except Exception as e: return JSONResponse({"error": str(e)[:200]}, 503)
@app.post("/api/speech")
async def speech_text(req: Request):
    """Sound in, words out. Nothing is stored."""
    if not speech.ready(): return JSONResponse({"error": "The speech model is not on this Mac."}, 503)
    raw = await req.body()
    if len(raw) > 2_000_000: return JSONResponse({"error": "This is too long for one go."}, 400)
    try: return {"text": await asyncio.to_thread(EAR.text, raw)}
    except Exception as e: return JSONResponse({"error": str(e)[:200]}, 503)
@app.post("/api/online")
async def set_online(req: Request):
    d = await req.json()
    try: return online.save(d.get("on"), str(d.get("url", "")), str(d.get("model", "")), d.get("key") or None)
    except Exception as e: return JSONResponse({"error": str(e)[:200]}, 400)
@app.post("/api/thinker")
async def set_thinker(req: Request): d = await req.json(); return thinker.switch(d.get("on"), d.get("look"))
@app.get("/api/skills")
def skills(): return {"list": skillset.all()}
@app.post("/api/skills")
async def set_skills(req: Request):
    d = await req.json()
    try: return {"list": skillset.add(d["text"], str(d.get("name", ""))) if d.get("text") else skillset.drop(d["drop"]) if d.get("drop") else skillset.switch(str(d["id"]), bool(d.get("on")))}
    except Exception as e: return JSONResponse({"error": str(e)[:200]}, 400)
@app.post("/api/brief")
async def brief(req: Request):
    d = await req.json()
    if d.get("show"): return {"text": "\n\n".join(m["content"] for m in online.message(d.get("name", ""), d.get("about", ""))), "to": online.config()["url"]}
    try: t = await asyncio.to_thread(online.expand, d.get("name", ""), d.get("about", "")); return {"brief": t}
    except Exception as e: return {"brief": None, "error": "The online helper did not answer, so the local model is used. " + type(e).__name__}
app.mount("/", StaticFiles(directory=os.path.join(HERE, "..", "prototype"), html=True))
if __name__ == "__main__":
    import faulthandler; pc.WIN or faulthandler.register(signal.SIGUSR1, all_threads=True)   # kill -USR1 <engine> prints where every part of it stands
    print(f"Dizzy Studio: http://127.0.0.1:{PORT}", flush=True)
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))   # so that a stopped engine still closes its own browser
    home.examples(); home.with_app()
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning", timeout_graceful_shutdown=1)
