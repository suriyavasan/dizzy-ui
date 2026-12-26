"""Saving when the disk is full: the design that was there stays whole, and the answer says what is wrong. Also: names of components are put right before the rules of a screen."""
import asyncio, errno, json, os, sys, tempfile, time
os.environ["DIZZY_FAKE"] = "1"; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, ".."))
import server as S, compose as C, orchestrator as O
T = tempfile.TemporaryDirectory(prefix="dizzy-disk-", dir=os.environ.get("DIZZY_TMP")); D = S.PROJ = T.name; bad = []


def ok(n, v, x=""):
    print("ok  " if v else "FAIL", n, x if not v else "", flush=True)
    if not v: bad.append(n)


class Req:
    def __init__(self, d): self.d = d
    async def json(self): return self.d


def save(d): return asyncio.run(S.save("disk-test", Req(d)))
def now(): return json.load(open(f"{D}/disk-test/project.json"))
def versions(): return sorted(os.listdir(f"{D}/disk-test/versions"))


ok("first save", save({"name": "one", "screens": []}) == {"ok": True} and now()["name"] == "one" and versions() == [])
ok("second save keeps the one before", save({"name": "two", "screens": []}) == {"ok": True} and now()["name"] == "two" and len(versions()) == 1 and json.load(open(f"{D}/disk-test/versions/{versions()[0]}"))["name"] == "one", versions())
sync, link, move = os.fsync, os.link, os.replace


t0 = os.path.getmtime(f"{D}/disk-test/project.json"); n0 = versions(); time.sleep(.05); save(now()); ok("a save without a change changes nothing on the disk", os.path.getmtime(f"{D}/disk-test/project.json") == t0 and versions() == n0)
def full(*a, **k): raise OSError(errno.ENOSPC, "No space left on device")


for n, what in (("while writing", "fsync"), ("while putting it in place", "replace")):
    os.utime(f"{D}/disk-test/versions/{versions()[0]}", (1, 1)); setattr(os, what, full)
    try: save({"name": "three", "screens": []}); ok(f"full disk {n}: it says so", False)
    except OSError as e:
        r = asyncio.run(S.no_room(None, e)); ok(f"full disk {n}: it says so", r.status_code == 507 and "disk of this Mac is full" in json.loads(r.body)["error"], r.body)
    finally: os.fsync, os.link, os.replace = sync, link, move
    ok(f"full disk {n}: the design is still there", now()["name"] == "two")
ok("and it saves again afterwards", save({"name": "four", "screens": []}) == {"ok": True} and now()["name"] == "four")

for top, end in (("nav-bar", "button-bar"), ("header", "footer"), ("navbar", "buttonbar"), ("top-bar", "action-bar"), ("Title bar", "bottom button")):
    L = C.read("\n".join(json.dumps(x) for x in [{"c": top, "title": "Travo", "text": "Your next adventure"}, {"c": "heading", "title": "Where to next?"}, {"c": "stats", "items": [{"value": "12", "title": "Places"}]}, {"c": end, "button": {"title": "Start"}}]))
    N = [C.name(d) for d in C.tidy(L, {"name": "City Selector", "main_action": "Select"}, [], False, "City Overview", O.tab_icon)]; ok(f"one header and one bottom bar from “{top}” and “{end}”", N.count("nav-bar") == 1 and N.count("button-bar") == 1 and len(N) == 4, N)
print("PASS" if not bad else f"FAILED {bad}"); sys.stdout.flush(); T.cleanup(); os._exit(bool(bad))
