"""The released Dizzy (one GGUF file, as it is on Ollama) run by llama.cpp's own small server, for the Mac app. It answers the same calls as
llm.LLM: text, json, look and session. The server is ours alone: this computer only, a random port and a key.

A long beginning that never changes (`keep`) is read once, then its state is stored in a file, so it is not even read again after a restart."""
import base64, hashlib, http.client, json, os, re, secrets, socket, subprocess, time
import home, pc, llm as M

BIN = os.environ.get("DIZZY_LLAMA", ""); MODEL = os.environ.get("DIZZY_GGUF", ""); EYES = os.environ.get("DIZZY_MMPROJ", ""); CTX = 16384
SAMPLE = {"top_k": 0, "top_p": 1, "min_p": 0, "repeat_penalty": 1, "cache_prompt": True, "id_slot": 0}
# The model is tied to us by a pipe: when the engine ends, however it ends, the pipe closes and the model leaves the memory too.
TIED = 'exec 3<&0; "$@" 3<&- </dev/null & p=$!; (read _ <&3; kill $p 2>/dev/null) & exec 3<&-; wait $p'
def chat(system, user): return f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"

class LLM(M.LLM):
    def __init__(self): super().__init__(); self.proc = None; self.eyes = False; self.held = None
    # ---- the server
    def load(self, eyes=False):
        if self.proc and self.proc.poll() is not None: self._end()   # it ended by itself: start a new one
        if self.model and (self.eyes or not eyes): return
        self._end(); self.states = home.inside("states", os.path.join(home.HERE, ".states")); os.makedirs(self.states, exist_ok=True)
        with socket.socket() as s: s.bind(("127.0.0.1", 0)); self.port = s.getsockname()[1]
        self.key = secrets.token_hex(16); log = open(home.inside("model.log", os.path.join(self.states, "model.log")), "w")
        for how in ([], ["--device", "none"]) if pc.WIN else (["-ngl", "99"],):   # Windows: as much on the graphics card as fits. When its driver does not work, the processor does it alone
            if self._try(eyes, how, log): return
            if self.stop.is_set(): raise M.Stopped()
        raise RuntimeError("The model could not be started. Close other large apps and try again.")
    def _try(self, eyes, how, log):
        run = [BIN, "-m", MODEL, *(["--mmproj", EYES] if eyes else []), "-c", str(CTX), "-np", "1", *how, "-b", "512", "--cache-ram", "0", "--no-webui", "--host", "127.0.0.1", "--port", str(self.port), "--slot-save-path", self.states + os.sep]
        self.proc = subprocess.Popen(run if pc.WIN else ["/bin/sh", "-c", TIED, "dizzy-model", *run], stdin=subprocess.PIPE, stdout=log, stderr=log, env={**os.environ, "LLAMA_API_KEY": self.key}, **pc.HIDE)
        for _ in range(3000 if pc.WIN else 1200):
            if self.proc.poll() is not None: break
            if self.stop.is_set(): break
            try:
                if self._ask("GET", "/health")[0] == 200: self.model = True; self.eyes = eyes; print(f"[llm] loaded{' with eyes' if eyes else ''}", flush=True); return True
            except OSError: pass
            time.sleep(.1)
        self._end(); return False
    def _end(self):
        p, self.proc, self.model, self.held = self.proc, None, None, None
        if p and p.poll() is None:
            p.stdin.close(); pc.WIN and p.terminate()   # this ends the model
            try: p.wait(8)
            except subprocess.TimeoutExpired: p.kill(); p.wait(5)
    def unload(self):
        if self.proc: self._end(); print("[llm] unloaded", flush=True)
        self.stand()
    def _ask(self, how, path, body=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=600)
        try: c.request(how, path, json.dumps(body) if body is not None else None, {"Content-Type": "application/json", "Authorization": "Bearer " + self.key}); r = c.getresponse(); return r.status, json.loads(r.read() or b"null")
        finally: c.close()
    def ids(self, text): return self._ask("POST", "/tokenize", {"content": text, "add_special": False, "parse_special": True})[1]["tokens"] if text else []
    pages = {}   # what was read for the page that is being filled
    def session(self, system, user, role=None, prefill="", keep=None): self.ready(); return Session(self, system, user, role, prefill, keep)
    # ---- pictures
    def look(self, system, user, images, role="critic", max_tokens=900):
        with self.lock:
            self.ready(); self.load(eyes=True); self.held = None; t0 = time.time(); L = []
            for i in images:
                raw = open(i, "rb").read() if isinstance(i, str) else i; L.append({"type": "image_url", "image_url": {"url": f"data:image/{'jpeg' if raw[:2] == bytes([255, 216]) else 'png'};base64," + base64.b64encode(raw).decode()}})
            code, r = self._ask("POST", "/v1/chat/completions", {"messages": [{"role": "system", "content": system}, {"role": "user", "content": L + [{"type": "text", "text": user}]}], "max_tokens": max_tokens, "temperature": 0, "chat_template_kwargs": {"enable_thinking": False}})
            if code != 200: raise RuntimeError("The model could not look at this picture. " + str((r or {}).get("error"))[:120])
            t = re.sub(r"<think>.*?</think>", "", r["choices"][0]["message"].get("content") or "", flags=re.S).strip(); self.stats.append({"kind": "look", "role": role, "seconds": round(time.time() - t0, 1)}); self.tap and self.tap(t, True, time.time() - t0, role); return t

class Session:
    def __init__(self, l, system, user, role, prefill, keep=None):
        self.l = l; self.role = role; self.text = ""; self.n = 0; self.done = False; p = chat(system, user); self.tokens = []
        if keep: k = p.index("<|im_end|>\n<|im_start|>user"); page = keep == "page"; page and self._have(p, "page") or self._keep(p[:k], "kit" if page else keep, p[k:] if page else ""); p = "" if page else p[k:]
        self.tokens += l.ids(p); self.push(prefill)
    def _file(self, head, name): return f"{name}-{hashlib.sha256((head + os.path.basename(MODEL) + str(CTX)).encode()).hexdigest()[:20]}"
    def _have(self, head, name):
        """Everything up to the answer was read for the part before: go on from there."""
        l = self.l; f = self._file(head, name); T = l.pages.get(f)
        if T and os.path.exists(os.path.join(l.states, f)) and l._ask("POST", "/slots/0?action=restore", {"filename": f})[0] == 200: self.tokens = list(T); return True
    def _keep(self, head, name, rest=""):
        """`rest`: a page is filled in many short answers to the same question, so the question is kept too."""
        l = self.l; self.tokens = l.ids(head); f = self._file(head, name)
        if os.path.exists(os.path.join(l.states, f)) and l._ask("POST", "/slots/0?action=restore", {"filename": f})[0] == 200: os.utime(os.path.join(l.states, f))
        else: self._save(f, name)
        if rest: self.tokens += l.ids(rest); f = self._file(head + rest, "page"); self._save(f, "page"); l.pages = {f: list(self.tokens)}
    def _save(self, f, name):
        l = self.l; code, r = l._ask("POST", "/completion", {**SAMPLE, "prompt": self.tokens, "n_predict": 0})
        if code == 200 and l._ask("POST", "/slots/0?action=save", {"filename": f})[0] == 200:   # one per kind is enough; the talk of the agent grows and gets a few
            old = sorted((x for x in os.listdir(l.states) if x.startswith(name + "-") and x != f), key=lambda x: -os.path.getmtime(os.path.join(l.states, x)))
            for x in old[0 if name == "page" else 2:]: os.unlink(os.path.join(l.states, x))
    def push(self, text):
        """Force text into the answer."""
        if text: self.tokens += self.l.ids(text); self.text += text
    def run(self, max_tokens, temp=0.0, until=None, on=None):
        """Generate until the stop rule says so. Returns (new_text, finished?)."""
        l = self.l; start = self.text; new = ""; got = []; ok = False; t0 = time.time(); tp = None
        c = http.client.HTTPConnection("127.0.0.1", l.port, timeout=600)
        try:
            c.request("POST", "/completion", json.dumps({**SAMPLE, "prompt": self.tokens, "n_predict": max_tokens, "temperature": temp, "stream": True, "return_tokens": True}), {"Content-Type": "application/json", "Authorization": "Bearer " + l.key}); r = c.getresponse()
            if r.status != 200:
                e = r.read().decode(errors="replace"); raise RuntimeError("This is too much text for the model at once. Try a smaller part." if "exceed" in e else "The model did not answer. " + e[:120])
            for line in r:
                if l.stop.is_set(): raise M.Stopped()
                if not line.startswith(b"data: "): continue
                d = json.loads(line[6:]); got += d.get("tokens") or []; tp = tp or time.time()
                if d.get("content"):
                    new += d["content"]
                    if on: on(start + new)
                    if until and until(new): ok = True; break
                if d.get("stop"): self.done = ok = d.get("stop_type") == "eos"; break
        except (http.client.HTTPException, ConnectionError) as e: raise RuntimeError("The model stopped in the middle. Try again.") from e
        finally: c.close()
        self.tokens += got; self.text = start + new; self.n += len(got); dt = time.time() - (tp or t0)
        l.stats.append({"kind": "text", "role": self.role, "tokens": len(got), "seconds": round(time.time() - t0, 1), "tok_s": round(len(got) / dt, 1) if dt > .2 else None}); return new, ok
