"""Icon library -> prototype/library/icons.  python3 -I build_icons.py <folder with the unpacked npm packages>
Lucide (ISC) and Phosphor in six weights (MIT). One file per look: {name: [drawing, category, words to find it by]}."""
import json, os, re, subprocess, sys
D = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prototype", "library", "icons")
CAT = [("Arrows", r"arrow|chevron|caret|direction|move|corner|undo|redo|rotate|refresh|expand|minimize|maximize|swap|shuffle"), ("Money", r"money|currency|coin|bank|wallet|credit|payment|finance|dollar|euro|receipt|invoice|percent|piggy|savings"), ("Shopping", r"shop|cart|basket|bag|store|sale|discount|tag|price|barcode|package|delivery|gift|truck"),
       ("People", r"\buser|person|people|profile|account|contact|group|team|baby|child|identification|face|smiley|emoji|hand"), ("Chat", r"chat|message|mail|envelope|phone|call|comment|inbox|send|megaphone|speech|telephone"), ("Media", r"music|video|camera|image|photo|picture|play|pause|record|volume|sound|speaker|microphone|headphone|film|podcast|radio|audio|gallery|skip|rewind"),
       ("Food", r"food|coffee|drink|cook|kitchen|restaurant|fruit|vegetable|meal|pizza|beer|wine|cup|egg|bread|cake|fork|knife|fish|carrot|apple"), ("Health", r"health|heart|medical|doctor|hospital|pill|medicine|fitness|gym|exercise|barbell|dumbbell|pulse|first aid|yoga|sport|ball|bandage|tooth|brain|bicycle|running|sleep"), ("Travel", r"map|travel|plane|airplane|flight|car\b|bus|train|bike|boat|ship|hotel|bed|luggage|suitcase|compass|location|pin|gps|navigation|globe|tent|camp|route|fuel|taxi|vehicle|anchor"),
       ("Nature", r"weather|sun|moon|cloud|rain|snow|wind|storm|tree|leaf|flower|plant|animal|dog|cat|bird|paw|mountain|water|drop|fire|flame|star\b|umbrella|temperature|thermometer"), ("Home", r"home|house|building|door|lamp|light|sofa|couch|chair|bath|shower|toilet|garage|key|furniture|appliance|washing|city|church"), ("Time", r"calendar|clock|time|timer|alarm|watch|hourglass|schedule|date|history"),
       ("Security", r"lock|security|shield|password|fingerprint|privacy|protect|key|eye|scan|warning|alert|danger|bug|police"), ("Files", r"file|folder|document|page|note|paper|clipboard|archive|save|download|upload|attachment|paperclip|book|read|library|article|newspaper|bookmark|print|cloud"), ("Charts", r"chart|graph|analytics|statistics|trend|data|presentation|table|report"), ("Devices", r"computer|laptop|desktop|monitor|tablet|smartphone|device|keyboard|mouse|printer|tv|television|battery|bluetooth|wifi|signal|server|database|cpu|chip|plug|usb|robot|network|router"),
       ("Editing", r"edit|pencil|pen\b|text|font|bold|italic|align|list|paragraph|brush|paint|color|crop|cut|scissors|copy|paste|eraser|format|heading|quote|ruler|design|layer|align|highlighter"), ("Code", r"code|terminal|git|brackets|developer|command|function|webhook|api|variable"), ("Games", r"game|dice|controller|puzzle|trophy|medal|award|crown|chess|toy|sword|joystick|target|flag"), ("Controls", r"menu|settings|setting|gear|slider|toggle|switch|filter|sort|search|magnify|check|plus|minus|close|\bx\b|add|remove|delete|trash|dots|more|info|question|help|circle|square|cursor|click|link|share|grid|layout|sidebar|panel|loader|notification|bell")]
def cat(name, words):
    n = name.replace("-", " ")
    for t in (n, n + " " + words):
        for c, r in CAT:
            if re.search(r, t): return c
    return "Other"
def tight(b): return re.sub(r"(\d)\.0+(?=\D)", r"\1", b)
def words(name, tags): w = []; [w.append(x) for t in tags for x in re.findall(r"[a-z0-9]+", str(t).lower()) if x not in w and x not in name.split("-")]; return " ".join(w[:26])
J = lambda *p: json.load(open(os.path.join(D, *p)))
# ---- Lucide
L = J("x-iconify-json-lucide-1.2.169", "package", "icons.json"); T = J("lucide-tags.json"); out, STD = {}, {"fill": "none", "stroke": "currentColor", "stroke-linecap": "round", "stroke-linejoin": "round", "stroke-width": "2"}; odd = 0
for n, v in L["icons"].items():
    b = v["body"]
    def f(m):
        a = m.group(0)
        for k, x in STD.items(): a = a.replace(f' {k}="{x}"', "")
        return a
    b = re.sub(r"<[a-z][^>]*>", f, b); b = re.sub(r"^<g>(.*)</g>$", r"\1", b, flags=re.S); odd += "stroke-width" in b; w = words(n, T.get(n, [])); out[n] = [tight(b), cat(n, w), w]
json.dump(out, open(os.path.join(OUT, "lucide.json"), "w"), separators=(",", ":")); print("lucide", len(out), "different line width", odd, os.path.getsize(os.path.join(OUT, "lucide.json")) // 1024, "KB")
# ---- Phosphor: the words come from the core package
js = "import * as c from '" + os.path.join(os.path.abspath(D), "x-phosphor-icons-core-2.1.1/package/dist/index.mjs") + "';const L=c.icons||c.default||Object.values(c).find(Array.isArray);console.log(JSON.stringify(L.map(i=>[i.name,i.categories,i.tags])))"
W = {n: (c, t) for n, c, t in json.loads(subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True).stdout)}
P = J("x-iconify-json-ph-1.2.2", "package", "icons.json")["icons"]
for s in ("", "bold", "fill", "duotone", "light", "thin"):
    out = {}
    for n, (c, t) in W.items():
        v = P.get(n + (f"-{s}" if s else ""))
        if v:
            w = words(n, [x for x in t if x != "*new*"]); out[n] = [tight(v["body"].replace(' fill="currentColor"', "")), cat(n, w), w]
    f = os.path.join(OUT, f"ph-{s or 'regular'}.json"); json.dump(out, open(f, "w"), separators=(",", ":")); print("phosphor", s or "regular", len(out), os.path.getsize(f) // 1024, "KB")
from collections import Counter
print(Counter(x[1] for x in json.load(open(os.path.join(OUT, "lucide.json"))).values()))
# the same set as a script, for pages that may not fetch files (the shared online copy)
open(os.path.join(OUT, "lucide.js"), "w").write("window.LUCIDE=" + open(os.path.join(OUT, "lucide.json")).read() + ";\n")
