"""Optional online helper. Off by default. It only turns a short idea into a fuller brief; it never sees or writes screens.
Any OpenAI-compatible service. The key lives in the Keychain (Windows: the Credential Manager), never in a file."""
import json, os, home, pc
import httpx
CFG = home.inside("online.json", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "online.json")); SVC = "Dizzy Studio online helper"
def config():
    try: c = json.load(open(CFG))
    except Exception: c = {"on": False, "url": "https://openrouter.ai/api/v1", "model": ""}
    c["has_key"] = bool(key()); return c
def key(): return pc.key(SVC)
def save(on, url, model, new_key=None):
    if not url.startswith("https://") and not url.startswith(("http://127.0.0.1", "http://localhost")): raise ValueError("The address must start with https://")
    if new_key:
        if any(c in new_key for c in "\"\\\n\r"): raise ValueError("This key has characters that cannot be stored")
        pc.keep_key(SVC, new_key)
    os.makedirs(os.path.dirname(CFG), exist_ok=True); json.dump({"on": bool(on), "url": url.rstrip("/"), "model": model}, open(CFG, "w"), indent=1); return config()
def message(name, about):
    return [{"role": "system", "content": "You are a senior product designer. You turn a short app idea into a clear brief for a phone app prototype. Plain text, under 220 words."},
            {"role": "user", "content": f"App name: {name}\nIdea: {about}\n\nWrite the brief: who it is for and what they want, the main job step by step, the 5 to 8 screens needed, what each screen shows with concrete example content (names, prices, dates in one currency), and the tone. No code, no colours."}]
def expand(name, about):
    c = config()
    if not c["on"] or not c["model"]: return None
    r = httpx.post(c["url"] + "/chat/completions", headers={"Authorization": "Bearer " + key()} if key() else {}, json={"model": c["model"], "messages": message(name, about), "max_tokens": 700, "temperature": .5}, timeout=60)
    r.raise_for_status(); t = r.json()["choices"][0]["message"]["content"]; return t.strip()[:3000] if t else None
