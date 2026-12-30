"""Free online reasoning without an account, a key or any setup. A larger model thinks the app through (phases, pages, what is on them); the small model
on this Mac gets that as context and draws. Only the idea and the plan are sent: never pictures, screens or files. It can be switched off, and the work
never waits for it: when no service answers, the model on this Mac plans alone.
These services are open to anyone, so they are limited (requests per minute) and may keep what they get. The interface says so."""
import json, os, re, threading, time
import httpx, home
CFG = home.inside("thinker.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects-test" if os.environ.get("DIZZY_FAKE") else "projects", f"thinker-{os.environ.get('DIZZY_PORT', '')}.json" if os.environ.get("DIZZY_FAKE") else "thinker.json"))
# name, address, model, extra fields, seconds until the first sign of life. The order is measured (Dec 2026): a planning step of 5,000 characters, seconds until it was done:
# Beam 16 (the best answers of all, 3 of 3), Glyph 70 (as good, slower), Particle 20 when it answers (often 429), Nemotron 65 with plainer ideas. Earlier: Particle 20, Nemotron 30, OpenRouter's pool 27. Without a limit on the reasoning the same models think for 110 to 190 seconds before the first word. OVHcloud takes 1,000 characters without an account, too few for a plan.
KILO = "https://api.kilo.ai/api/gateway/chat/completions"; SHORT = {"reasoning": {"max_tokens": 1800}}
SERVICES = [
    ("Beam", KILO, "reflection/beam-contributor", {"reasoning": {"max_tokens": 2500}}, 25),
    ("Glyph", KILO, "stealth/glyph-cluster", SHORT, 45),
    ("Particle 1", KILO, "particle-ai/particle-1:free", SHORT, 25),
    ("Nemotron 3.5 Super", KILO, "nvidia/nemotron-3.5-super-vl:free", SHORT, 30),
    ("OpenRouter's free models", KILO, "openrouter/free", SHORT, 30),
    ("Kilo's free models", KILO, "kilo-auto/free", SHORT, 30),
    ("Pollinations", "https://text.pollinations.ai/openai", "openai-fast", {}, 30),
]
rest = {}   # service -> time until which it is left alone after a refusal
def config():
    try: on = bool(json.load(open(CFG)).get("on", True))
    except Exception: on = not home.HOME or os.path.exists(os.path.join(home.HOME, "terms.json"))   # in the app an idea leaves the computer only after the person has read and accepted the welcome page, which says so
    try: look = json.load(open(CFG)).get("look", True) is not False
    except Exception: look = True
    return {"on": on, "look": look, "services": ["Kilo", "OpenRouter", "Pollinations"]}
def switch(on=None, look=None):
    """The two switches: thinking online, and looking at similar apps."""
    c = config(); os.makedirs(os.path.dirname(CFG), exist_ok=True); json.dump({"on": c["on"] if on is None else bool(on), "look": c["look"] if look is None else bool(look)}, open(CFG, "w")); return config()

class Gone(Exception): """This service does not answer now: take the next one."""
def one(service, messages, max_tokens, on, stop, limit):
    """One service, read while it writes. -> the text"""
    name, url, model, more, first = service; more = dict(more); key = more.pop("key", None); t0 = time.time(); text, mind = [], []; said = [0.0]
    def tell(force=False):
        if on and (force or time.time() - said[0] > .5): said[0] = time.time(); on("".join(text), "".join(mind), name)
    box = {}
    def run():
        try:
            with httpx.stream("POST", url, json={"model": model, "messages": messages, "max_tokens": max_tokens, "stream": True, **more}, headers={"User-Agent": "design-tool/1.0", "Accept": "text/event-stream, application/json", **({"Authorization": "Bearer " + key} if key else {})}, timeout=httpx.Timeout(first, connect=8)) as r:
                box["r"] = r
                if r.status_code != 200: r.read(); raise Gone(f"{r.status_code}")
                if "json" in r.headers.get("content-type", ""):   # it does not stream: the whole answer at once
                    m = json.loads(r.read())["choices"][0]["message"]; text.append(m.get("content") or ""); mind.append(m.get("reasoning") or m.get("reasoning_content") or ""); return
                for l in r.iter_lines():
                    if box.get("stop"): return
                    if not l.startswith("data:"): continue
                    l = l[5:].strip()
                    if l == "[DONE]": return
                    try: d = json.loads(l)
                    except ValueError: continue
                    if d.get("error"): raise Gone(str(d["error"])[:120])
                    for c in d.get("choices") or []:
                        x = c.get("delta") or {}; mind.append(x.get("reasoning") or x.get("reasoning_content") or ""); text.append(x.get("content") or "")
        except Exception as e: box["e"] = e
    th = threading.Thread(target=run, daemon=True); th.start()
    while th.is_alive():
        th.join(.25)
        if stop is not None and stop.is_set(): box["stop"] = 1; return None
        if time.time() - t0 > (limit if any(text) or any(mind) else first + 8): box["stop"] = 1; break   # too slow: what is there may still be usable
        if any(text) or any(mind): tell()
    tell(True); t = re.sub(r"<think>.*?</think>", "", "".join(text), flags=re.S).strip()
    if "e" in box and len(t) < 200: raise Gone(str(box["e"])[:160] or type(box["e"]).__name__)
    if not t: raise Gone("empty")
    return t

def services():
    """The person's own service comes first when they have set one up, then the free ones."""
    try:
        import online; c = online.config(); k = c.get("on") and c.get("url") and c.get("model") and online.key()
        if k: return [("Your service", c["url"].rstrip("/") + ("" if c["url"].rstrip("/").endswith("/chat/completions") else "/chat/completions"), c["model"], {"key": k}, 40)] + SERVICES
    except Exception: pass
    return SERVICES
def ask(system, user, max_tokens=9000, on=None, stop=None, good=None, limit=100, tried=None):
    """The first service with a usable answer -> (what good() made of it, name of the service). (None, None) without one. on(text, reasoning, service) while it writes."""
    if not config()["on"]: return None, None
    end = time.time() + limit * 1.2   # for all services together: on a day when they are busy, this Mac goes on instead of asking one after the other
    for s in services():
        left = min(limit, end - time.time())
        if time.time() < rest.get(s[0], 0) or left < min(12, limit * .5): continue
        try:
            t = one(s, [{"role": "system", "content": system}, {"role": "user", "content": user}], max_tokens, on, stop, left)
            if t is None: return None, None
            v = good(t) if good else t
            if v: return v, s[0]
            why = "not usable"
        except Gone as e: why = str(e)
        print(f"  thinker: {s[0]} {why}", flush=True); rest[s[0]] = time.time() + 90
        if tried: tried(s[0])
    return None, None
