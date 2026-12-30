"""One Qwen3.5-9B in memory (MLX 4-bit) with switchable LoRA adapters, streaming, and append-only sessions.

Session = one growing token cache. Text can be *forced* in (prefill) or *generated* until a stop rule fires, so a page is written
part by part in a single pass without re-reading anything."""
import copy, gc, glob, json, os, re, subprocess, sys, tempfile, threading, time
import pc
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MODEL = os.environ.get("DIZZY_MODEL", os.path.expanduser("~/dizzy-ai-eval/models/Qwen3.5-9B-4bit"))
ADAPTERS = {"design": "run19-design-*_output", "kit": "run34-*_output", "critic": "run8-critic4-*_output"}   # role -> newest matching training output. kit: chooses components; the same training as the released Dizzy UI alpha

class Stopped(Exception): pass

def adapter_path(role):
    if os.environ.get("DIZZY_ADAPTER"): return os.environ["DIZZY_ADAPTER"]   # the Mac app carries one training, the released one, for every role
    hits = sorted(glob.glob(os.path.join(ROOT, "dataset", "train", ADAPTERS[role], "adapter")))
    if not hits: raise FileNotFoundError(f"no adapter for {role}")
    return hits[-1]

def busy_elsewhere():
    """Another evaluation job on this Mac (16 GB cannot hold two models)."""
    if pc.WIN: return []
    r = subprocess.run(["pgrep", "-f", r"[Pp]ython.*(eval_design_local|agentic_claude|agentic_loop|eval_critic)[a-z0-9_]*\.py"], capture_output=True, text=True)
    return [p for p in r.stdout.split() if int(p) != os.getpid()]

SEAT = os.path.join(tempfile.gettempdir(), "dizzy-model")   # whoever has the model in memory holds SEAT.lock; whoever waits for it keeps touching SEAT.want
def wanted():
    """Another engine on this Mac waits for the memory."""
    try: return time.time() - os.path.getmtime(SEAT + ".want") < 12
    except OSError: return False

class LLM:
    def __init__(self):
        self.model = None; self.role = None; self.lock = threading.RLock(); self.stop = threading.Event(); self.mods = []; self.stats = []; self.kept = {}; self.tap = None; self.wait = None   # wait: told when another job has the memory; tap: hears every answer while it is written, tap(text, done, seconds, role)
    # ---- loading
    def load(self):
        if self.model is not None: return
        import mlx.core as mx, mlx.nn as nn
        from mlx_vlm import load
        from mlx_vlm.utils import load_config
        self.mx = mx; self.model, self.proc = load(MODEL); self.config = load_config(MODEL); self.tok = getattr(self.proc, "tokenizer", self.proc)
        owner = self
        class Switch(nn.Module):
            def __init__(s, base): super().__init__(); s.base = base; s._w = {}
            def __call__(s, x):
                y = s.base(x); w = s._w.get(owner.role)
                return y if w is None else y + w[2] * ((x @ w[0]) @ w[1])
        read = {}
        for role in ADAPTERS:
            d = adapter_path(role)
            if d in read:   # the same training again: share it, not a second copy in memory
                for m in read[d]: m._w[role] = m._w[read[d][0]._first]
                continue
            read[d] = []; cfg = json.load(open(os.path.join(d, "adapter_config.json"))); sc = cfg["lora_alpha"] / cfg["r"]
            w = mx.load(os.path.join(d, "adapter_model.safetensors")); n = 0
            for k in w:
                if not k.endswith(".lora_A.weight"): continue
                parts = k[len("base_model.model.model.language_model."):-len(".lora_A.weight")].split("."); node = self.model.language_model.model
                for p in parts[:-1]: node = node[int(p)] if p.isdigit() else getattr(node, p)
                cur = getattr(node, parts[-1])
                if type(cur).__name__ != "Switch": cur = Switch(cur); setattr(node, parts[-1], cur)
                A, B = w[k].T.astype(mx.bfloat16), w[k.replace("lora_A", "lora_B")].T.astype(mx.bfloat16); mx.eval(A, B); cur._w[role] = (A, B, sc); n += 1; cur._first = role; read[d].append(cur)
            assert n, f"adapter {role} patched nothing"
        print(f"[llm] loaded, adapters {list(ADAPTERS)}, {mx.get_active_memory()/1e9:.1f} GB", flush=True)
    def unload(self):
        if self.model is None: return
        self.model = self.proc = self.tok = None; self.kept = {}; gc.collect(); self.mx.clear_cache(); self.stand(); print("[llm] unloaded", flush=True)
    seat = None
    def sit(self):
        if self.seat: return True
        f = open(SEAT + ".lock", "w")
        try: pc.lock(f); self.seat = f; return True
        except OSError: f.close(); return False
    def stand(self):
        if self.seat: self.seat.close(); self.seat = None
    def ready(self):
        """Give way to other model jobs on this Mac, then make sure we are loaded."""
        waited = False
        while busy_elsewhere():
            if not waited: print("[llm] another model job is running: waiting", flush=True); self.unload(); waited = True; self.wait and self.wait()
            if self.stop.is_set(): raise Stopped()
            time.sleep(20)
        while not self.sit():   # two engines at once would push each other out of memory
            open(SEAT + ".want", "w").close()
            if not waited: print("[llm] another Dizzy engine has the model: waiting", flush=True); waited = True; self.wait and self.wait()
            if self.stop.wait(2): raise Stopped()
        try: self.load()
        except BaseException: self.model = None; self.stand(); raise
    # ---- text sessions
    def session(self, system, user, role=None, prefill="", keep=None):
        self.ready(); return Session(self, system, user, role, prefill, keep)
    def text(self, system, user, role=None, prefill="", max_tokens=1000, temp=0.0, until=None, on=None, keep=None):
        """One answer. `keep` remembers the system text already read, for prompts that start with the same long text. Returns prefill + generated text."""
        with self.lock:
            s = self.session(system, user, role, prefill, keep); tap = self.tap; t0 = time.time()
            s.run(max_tokens, temp, until, (lambda x: (on and on(x), tap(x, False, 0, role))) if tap else on); tap and tap(s.text, True, time.time() - t0, role); return s.text
    def json(self, system, user, role=None, max_tokens=1000, prefill="{", temp=0.0, on=None, keep=None, half=False):
        """Forced JSON object: starts at '{', stops when the braces balance; one retry with a little randomness."""
        for t in (temp, 0.5):
            raw = self.text(system, user, role, prefill, max_tokens, t, until=balanced_json, on=on, keep=keep); v = parse_json(raw)
            if v is not None: return v
            if half:   # what is whole in a long answer with a wrong bracket counts; the caller asks for the rest
                import agents as A
                print("  half an answer:", raw[:160].replace("\n", " "), "…", raw[-160:].replace("\n", " "), flush=True); return A.mend(raw)
        return None
    # ---- pictures (critic)
    def look(self, system, user, images, role="critic", max_tokens=900):
        with self.lock:
            self.ready(); self.role = role
            from mlx_vlm import generate
            from mlx_vlm.prompt_utils import apply_chat_template
            p = apply_chat_template(self.proc, self.config, [{"role": "system", "content": system}, {"role": "user", "content": user}], add_generation_prompt=True, num_images=len(images), enable_thinking=False)
            lm = self.model.language_model; lm._position_ids = None; lm._rope_deltas = None; t0 = time.time()
            o = generate(self.model, self.proc, p, image=images, max_tokens=max_tokens, temperature=0.0, verbose=False)
            lm._position_ids = None; lm._rope_deltas = None; self.mx.clear_cache()
            self.stats.append({"kind": "look", "role": role, "seconds": round(time.time() - t0, 1)})
            r = re.sub(r"<think>.*?</think>", "", o.text if hasattr(o, "text") else str(o), flags=re.S).strip(); self.tap and self.tap(r, True, time.time() - t0, role); return r

def make():
    """The model of this folder (MLX), or the released file from Ollama when the Mac app says where it is."""
    return __import__("gguf").LLM() if os.environ.get("DIZZY_GGUF") else LLM()

class Session:
    def __init__(self, llm, system, user, role, prefill, keep=None):
        self.l = llm; self.role = role; self.text = ""; self.n = 0; mx = llm.mx; lm = llm.model.language_model
        lm._position_ids = None; lm._rope_deltas = None; self.cache = lm.make_cache()
        p = llm.tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": user}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        self.pending = llm.tok.encode(p, add_special_tokens=False); self.eos = {llm.tok.eos_token_id} | {llm.tok.convert_tokens_to_ids(t) for t in ("<|im_end|>", "<|endoftext|>")}
        self.done = False; self.t0 = time.time()
        if keep: self._keep(system, role, keep)
        self.push(prefill)
    def _keep(self, system, role, name):
        """Read the unchanging beginning once, then start every later answer from a copy of that state."""
        l = self.l; have = l.kept.get(name)
        if name == "session": return self._grow(system, role, have)
        if name == "page":   # the same question for every part of a page: kept as a whole
            if not have or have[0] != self.pending: whole = list(self.pending); self._keep(system, role, "kit"); self._feed(self.pending, last=False); have = l.kept["page"] = (whole, copy.deepcopy(self.cache))
            self.cache = copy.deepcopy(have[1]); self.pending = []; return
        if not have or have[0] != (system, role):
            a, b = (l.tok.encode(l.tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": x}], tokenize=False, add_generation_prompt=True, enable_thinking=False), add_special_tokens=False) for x in ("App", "Zebra")); n = next(i for i, (x, y) in enumerate(zip(a, b)) if x != y)
            self._feed(self.pending[:n], last=False); have = l.kept[name] = ((system, role), n, self.pending[:n], copy.deepcopy(self.cache))
        if self.pending[:have[1]] == have[2]: self.cache = copy.deepcopy(have[3]); self.pending = self.pending[have[1]:]
    def _grow(self, system, role, have):
        """The session of the agent only gets longer: what was read before is not read again, only the new lines are."""
        l = self.l; text = l.tok.decode(self.pending); k = text.find(system[-200:]); k = k + len(system[-200:]) if k >= 0 else 0
        if not k: return
        a = l.tok.encode(text[:k], add_special_tokens=False); b = l.tok.encode(text[k:], add_special_tokens=False)
        old = have[1] if have and have[0] == role and a[:len(have[1])] == have[1] else []
        if old: self.cache = copy.deepcopy(have[2])
        self._feed(a[len(old):], last=False); l.kept["session"] = (role, a, copy.deepcopy(self.cache)); self.pending = b
    def push(self, text):
        """Force text into the answer."""
        if text: self.pending += self.l.tok.encode(text, add_special_tokens=False); self.text += text
    def _feed(self, ids, last=True):
        mx = self.l.mx; lm = self.l.model.language_model; self.l.role = self.role
        while len(ids) > (1 if last else 0):
            head = ids[:min(512, len(ids) - (1 if last else 0))]; ids = ids[len(head):]
            lm(mx.array([head]), cache=self.cache, logits_to_keep=1); mx.eval([c.state for c in self.cache])
            if self.l.stop.is_set(): raise Stopped()
        if last: return lm(mx.array([ids]), cache=self.cache, logits_to_keep=1).logits[:, -1, :]
    def run(self, max_tokens, temp=0.0, until=None, on=None):
        """Generate until the stop rule says so. `until(new_text)` returns True to stop. Returns (new_text, finished?)."""
        mx = self.l.mx; lm = self.l.model.language_model; ids = []; new = ""; start = len(self.text); ok = False; t0 = time.time()
        pick = (lambda lo: mx.argmax(lo, axis=-1)) if temp == 0 else (lambda lo: mx.random.categorical(lo * (1 / temp)))
        y = pick(self._feed(self.pending)); self.pending = []; mx.async_eval(y); tp = None
        for i in range(max_tokens):
            nxt = pick(lm(y[:, None], cache=self.cache, logits_to_keep=1).logits[:, -1, :]); mx.async_eval(nxt)   # one step ahead
            t = int(y.item()); tp = tp or time.time()
            if t in self.eos: self.done = ok = True; break
            ids.append(t); s = self.l.tok.decode(ids)
            if not s.endswith("\ufffd"):
                new = s
                if on: on(self.text[:start] + new)
                if until and until(new): ok = True; break
            if self.l.stop.is_set(): raise Stopped()
            y = nxt
        # the look-ahead step has already put token t (and nothing after it) into the cache, so forced text can follow directly
        self.text = self.text[:start] + new; self.n += len(ids); dt = time.time() - (tp or t0)
        self.l.stats.append({"kind": "text", "role": self.role, "tokens": len(ids), "seconds": round(time.time() - t0, 1), "tok_s": round(len(ids) / dt, 1) if dt > 0.2 else None}); mx.clear_cache()
        return new, ok

def balanced_json(s, start="{"):
    d = 1 if start else 0; q = esc = False
    for c in s:
        if q:
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': q = False
        elif c == '"': q = True
        elif c in "{[": d += 1
        elif c in "}]":
            d -= 1
            if d == 0: return True
    return False

def parse_json(t):
    m = re.search(r"\{.*\}", t, re.S)
    if not m: return None
    s = m.group(0); q = re.sub("[\u201c\u201d\u201e\u201f]", '"', s)   # an answer in curly quotes is an answer too
    for f in (s, re.sub(r",\s*([}\]])", r"\1", s), q, re.sub(r",\s*([}\]])", r"\1", q)):
        try: return json.loads(f)
        except Exception: pass
    return None
