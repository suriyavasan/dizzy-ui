"""Speech to text with Moonshine tiny (27M parameters, MIT licence), on this Mac only. English.
It runs in a process of its own, on the processor and not on the graphics chip, so it never waits for the design model and cannot disturb it.
The process starts with the first word, and ends after five quiet minutes (it holds about 300 MB)."""
import os, re, struct, subprocess, sys, threading, time

DIR = os.path.expanduser(os.environ.get("DIZZY_SPEECH", "~/dizzy-ai-eval/moonshine-tiny")); RATE = 16000; IDLE = 300; LONGEST = 30


def ready(): return os.path.exists(os.path.join(DIR, "model.safetensors"))


def clean(t):
    """Moonshine can get stuck on a word, and says a small word when there is only noise."""
    t = re.sub(r"\s+", " ", t).strip(); t = re.sub(r"\b(\w+(?:[ ,]+\w+){0,4})(?:[ ,.]+\1\b){3,}", r"\1", t, flags=re.I)
    return "" if re.fullmatch(r"(you|uh|um|oh|the|a|i|thank you|bye)?[.!?, ]*", t, re.I) else t


class Speech:
    def __init__(self): self.p = None; self.lock = threading.Lock(); self.used = 0
    def _start(self):
        self.p = subprocess.Popen([sys.executable, os.path.abspath(__file__), "--listen"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env={**os.environ, "HF_HUB_OFFLINE": "1"})
        if self._read() != "ready": self.close(); raise RuntimeError("The speech model did not start.")
        threading.Thread(target=self._rest, args=(self.p,), daemon=True).start()
    def _read(self):
        h = self.p.stdout.read(4)
        if len(h) < 4: raise RuntimeError("The speech model stopped.")
        return self.p.stdout.read(struct.unpack("<I", h)[0]).decode()
    def _rest(self, p):
        while p.poll() is None:
            time.sleep(10)
            with self.lock:
                if self.p is p and time.time() - self.used > IDLE: self.close()
    def close(self):
        p, self.p = self.p, None
        if p:
            for f in (p.stdin, p.stdout):
                try: f.close()
                except OSError: pass
            try: p.wait(3)
            except subprocess.TimeoutExpired: p.kill(); p.wait(3)
    def warm(self):
        with self.lock:
            self.used = time.time()
            if not self.p or self.p.poll() is not None: self._start()
    def text(self, pcm):
        """16 bit, one channel, 16,000 a second -> words"""
        pcm = pcm[:RATE * 2 * LONGEST]; pcm = pcm[:len(pcm) // 2 * 2]
        if len(pcm) < RATE * 2 * .2: return ""
        with self.lock:
            self.used = time.time()
            for again in (0, 1):
                if not self.p or self.p.poll() is not None: self._start()
                try: self.p.stdin.write(struct.pack("<I", len(pcm)) + pcm); self.p.stdin.flush(); t = self._read(); self.used = time.time(); return t
                except (OSError, RuntimeError):
                    self.close()
                    if again: raise RuntimeError("The speech model stopped.")


def listen():
    out = os.fdopen(os.dup(1), "wb"); os.dup2(2, 1)   # whatever a library prints must not get between the answers
    say = lambda t: (out.write(struct.pack("<I", len(t.encode())) + t.encode()), out.flush())
    import numpy as np, mlx.core as mx
    mx.set_default_device(mx.cpu)
    from mlx_audio.stt.utils import load_model
    m = load_model(DIR); quiet = np.zeros(RATE // 4, np.float32); hear = lambda a: m.generate(mx.array(a), max_tokens=max(12, int(len(a) / RATE * 7))).text
    hear(np.zeros(RATE, np.float32)); say("ready"); inp = sys.stdin.buffer
    while True:
        h = inp.read(4)
        if len(h) < 4: return
        a = np.frombuffer(inp.read(struct.unpack("<I", h)[0]), np.int16).astype(np.float32) / 32768; top = float(np.abs(a).max()) if len(a) else 0
        if top < .004: say(""); continue
        if top < .3: a = a * min(8, .3 / top)   # a quiet microphone
        try: say(clean(hear(np.concatenate([quiet, a, quiet]))))
        except Exception: say("")


if __name__ == "__main__" and "--listen" in sys.argv: listen()
