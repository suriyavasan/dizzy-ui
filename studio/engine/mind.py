"""What the agent thinks before it changes something. One agent works on the whole app, in one session: it reads everything that was asked and done so far.
The thought is short, it is shown while it is written, and it is used: the plan goes into the step that makes the change.
Other screens can be looked at, or put on the agent's own list when a change belongs there too."""
import json, re
import agents as A

SYS = "You are the design agent of a phone app. You work on all its screens, one at a time. Before you change anything you think for a moment and say in short, plain sentences what you will do. You answer with one JSON object."
FORM = """Answer with one JSON object:
{"think":"one or two short sentences: what the person wants, and what on this screen matters for it","do":"one sentence: exactly what you will change, with the words, numbers and colours of the request","keep":"a few words: what stays as it is","look":[],"call":[]}"""
LOOK = '"look" names the parts of the other screens that are useful as an example, for example ["a1"]. Leave it empty when none is.'
CALL = '"call" is only for a request that names another screen as a place to change, or says that something must change everywhere: [{"screen":"name of that screen","ask":"what to change there"}]. Nearly always it is empty. Never list the screen you are working on.'
EVERY = re.compile(r"\b(every|all|each|other|both)\b.{0,24}\bscreens?\b|\beverywhere\b|\bwhole app\b|\bacross the app\b", re.I)
KEYS = ("think", "do", "keep")


def session(app, about, memory="", log=()):
    """What the agent has in its head: who it is, the app, its notes from earlier sessions, and everything of this session."""
    return SYS + f"\n\nApp: {app}, {A.app_kind(about)}.\n" + (f"\nYour notes from earlier sessions:\n{str(memory).strip()}\n" if memory else "") + ("\nThis session so far, oldest first:\n" + "\n".join("- " + str(x) for x in log) + "\n" if log else "")


def spoken(t):
    """The sentences that are already there in a half-written answer."""
    out = {}
    for k in KEYS:
        m = re.search(rf'"{k}"\s*:\s*"((?:[^"\\]|\\.)*)', t)
        if m:
            try: out[k] = json.loads('"' + m.group(1) + '"')
            except ValueError: out[k] = m.group(1)
    return out


def named(name, ask): return bool(re.search(rf"(?<!\w){re.escape(name)}(?!\w)", ask, re.I))


def think(llm, app, about, me, ask, parts=(), sel=(), past=(), seen=(), others=(), by="", new=False, calls=True, facts=(), on=None, log=(), memory=""):
    """-> {think, do, keep, look: [ids], call: [{screen, ask, named}]}. Without a usable answer everything is empty and the work goes on without it."""
    q = f"App: {app}, {A.app_kind(about)}.\nYou now work on the screen \"{me}\", and change only \"{me}\"."
    if facts: q += "\nFacts of this app: " + "; ".join(map(str, facts)) + "."
    if new: q += " The screen is still empty: you design it now. In \"do\", name the four to six things on it from top to bottom."
    elif parts: q += "\n\nThe screen from top to bottom:\n" + "\n".join("- " + str(p)[:110] for p in parts[:16])
    if sel: q += "\n\nThe person selected only this, and only this may change:\n" + "\n".join("- " + str(p)[:760 if len(sel) < 3 else 200] for p in sel[:8])
    if past: q += "\n\nEarlier on this screen, oldest first:\n" + "\n".join(f'- Asked: "{p["ask"][:140]}". ' + ("The person took it back." if p.get("undone") else f'Done: {p["did"][:140]}' if p.get("did") else "Done.") for p in past[-4:])
    for s in seen: q += f"\n\nThe screen \"{s['name']}\", to look at only:\n" + "\n".join(f"{i}. {t[:110]}" for i, t in s["parts"][:14])
    if others and calls: q += "\n\nOther screens: " + ", ".join(others) + "."
    q += "\n\n" + (f'This follows from your work on "{by}"' if by else "Request") + f": {ask}\n\n{FORM}" + ("\n" + LOOK if seen else "") + ("\n" + CALL if others and calls and (EVERY.search(ask) or any(named(n, ask) for n in others)) else "") + "\nDo not add wishes that nobody asked for."
    d = llm.json(session(app, about, memory, log), q, None, 320, '{"think":"', .1, on=on, keep="session") or {}; out = {k: re.sub(r"\s+", " ", str(d.get(k) or "")).strip()[:400] for k in KEYS}
    ids = {i for s in seen for i, _ in s["parts"]}; out["look"] = [i for i in (d.get("look") if isinstance(d.get("look"), list) else []) if i in ids][:3]; out["call"] = []
    if calls:
        low = {n.lower(): n for n in others}; wide = bool(EVERY.search(ask))
        for c in d.get("call") if isinstance(d.get("call"), list) else []:
            n = low.get(str(c.get("screen", "")).strip().lower()) if isinstance(c, dict) else None; a = str(c.get("ask") or "").strip()[:300] if n else ""
            # a call the person did not ask for in words is only a proposal
            if n and a and n not in [x["screen"] for x in out["call"]]: out["call"].append({"screen": n, "ask": a, "named": wide or named(n, ask)})
        out["call"] = out["call"][:12 if wide else 3]
    return out


def plan(m, look=""):
    """The thought as a line for the step that makes the change."""
    return (f"\nYour plan for this: {m['do']}" if m.get("do") else "") + look
