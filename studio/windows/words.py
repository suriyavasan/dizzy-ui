"""The studio is written for a Mac. This puts the words and the shortcut names of a copy of it into Windows form: words.py <resources folder>
Windows has no Command key. The page already takes Ctrl for it, so only the names change, and two shortcuts that would meet get another key."""
import os, re, sys
NAME = {"⌃": "Ctrl", "⌘": "Ctrl", "⌥": "Alt", "⇧": "Shift"}; ORDER = ["Ctrl", "Alt", "Shift"]
def keys(m):
    n = sorted({NAME[c] for c in m[1]}, key=ORDER.index); rest = m[2]
    return "+".join(n) + ("+" if rest.strip() and rest not in "'\"" else "") + rest
def say(t):
    for a, b in (("your Mac’s Keychain", "the Windows Credential Manager"), ("this Mac", "this PC"), ("This Mac", "This PC"), ("your Mac", "your PC"), ("Your Mac", "Your PC"), ("Hold Option", "Hold Alt")): t = t.replace(a, b)
    return t
def page(t):
    t = say(t)
    t = t.replace(".replace(/cmd/,'⌘').replace(/alt/,'⌥').replace(/shift/,'⇧').replace(/\\+/g,'').toUpperCase().replace(/ARROW/,'')",
                  ".split('+').map(p=>({cmd:'Ctrl',ctrl:'Ctrl',alt:'Alt',shift:'Shift'})[p]||p.toUpperCase().replace(/ARROW/,'')).join('+')")
    t = t.replace("'ctrl+g'", "'shift+g'").replace("'ctrl+cmd+m'", "'cmd+m'").replace("⌃G", "⇧G").replace("⌃⌘M", "⌘M")
    t = re.sub(r"([⌃⌘⌥⇧]+) (?=(?:Enter|Space|click|drag|arrows)\b)", lambda m: "+".join(sorted({NAME[c] for c in m[1]}, key=ORDER.index)) + "+", t)
    t = re.sub(r"([⌃⌘⌥⇧]+)( ?[−+](?=[ '\")]|$)|.)", keys, t)
    return re.sub(r"\b([ex])\.metaKey\b(?!\s*\|\|)(?<!\|\|[ex]\.metaKey)", r"(\1.metaKey||\1.ctrlKey)", t)   # Command alone, where Ctrl was not asked for as well
def run(root):
    left = []
    for top in ("studio", "setup"):
        for d, _, F in os.walk(os.path.join(root, top)):
            if os.path.basename(d) == "photos" or "vendor" in d or "examples" in d or os.path.join("library", "icons") in d: continue
            for f in F:
                if not f.endswith((".js", ".html", ".py")): continue
                p = os.path.join(d, f); a = open(p, encoding="utf-8", newline="").read(); b = say(a) if f.endswith(".py") else page(a)
                if a != b: open(p, "w", encoding="utf-8", newline="").write(b)
                if not f.endswith(".py"): left += [f"{f}: {m[0]}" for m in re.finditer(r".{0,30}(?:[⌃⌘⌥⇧]|\bMac\b).{0,30}", b)]
    return left
if __name__ == "__main__":
    L = run(sys.argv[1]); print("\n".join(L) or "Windows words: all done")
    if L: sys.exit(1)
