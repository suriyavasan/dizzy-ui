"""Emoji and text symbols the model used as icons -> named icons (from dataset/slots_v1/convert30.py)."""
import collections,html,json,os,re,unicodedata
from .tree import tree,hpx
ST=collections.Counter(); EMO=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"data","emoji.json"),encoding="utf-8"))
KEEP=re.compile(r'^-?(w|h|size|min-w|min-h|max-w|max-h|m|mx|my|mt|mb|ml|mr|top|left|right|bottom|inset|inset-x|inset-y|z|rounded(-[a-z]+)?|aspect|flex-(none|1|shrink-0)|shrink|grow|order|col-span|row-span|self|border(-[a-z]+)?|ring|translate-x|translate-y|rotate)(-|$)|^(absolute|relative|block|inline-block|flex-none|shrink-0|flex-1|rounded|border|hidden)$')
def keep(c): return [k for k in c.split() if KEEP.match(k)]
SZ=re.compile(r'(^|\s)-?(h|size|aspect|inset|inset-y|min-h)-')
def px(v): v=round(float(v)); return {40:'10',44:'11',48:'12',56:'14',64:'16',80:'20',96:'24',112:'28',128:'32'}.get(v,f'[{v}px]')
def esc(s): return html.escape(html.unescape(s),quote=True)
def boxclass(n):
    c=' '.join(keep(n.cls())); s=n.sty()
    if n.t!='svg':
        for a,b in (('width','w'),('height','h')):
            m=re.search(rf'(?:^|[;\s]){a}:\s*([\d.]+)px',s)
            if m and not re.search(rf'(^|\s)({b}|size)-',c): c+=f' {b}-{px(m.group(1))}'
        if not re.search(r'(^|\s)(w|size|inset|inset-x|flex-1|left)(-|\s|$)',c): c+=' w-full'
    if n.t=='span' and not re.search(r'(^|\s)(absolute|block)(\s|$)',c): c+=' block'
    return c.strip()
SB='<span class="flex items-center gap-1"><i data-lucide="status-signal" class="w-[18px] h-[18px]"></i><i data-lucide="status-wifi" class="w-[18px] h-[18px]"></i><i data-lucide="status-battery" class="w-6 h-6"></i></span>'
G='▒░▁▂▃▄▅▆▇█▮▯▭▰▱◢◣▲▼▾◉◔●○◐⏚⌃📶🔋⚡'
STAT=re.compile(rf'^(?:&nbsp;|\s|[{G}]|\ufe0e|\ufe0f|5G|4G|LTE|\d{{1,3}}\s?%|·|̸|✕|•)+$')
def uname(e):
    try: return re.sub(r'\b(face|with|of|sign|symbol|emoji|slice)\b','',unicodedata.name(e[0]).lower()).strip().replace('  ',' ')
    except ValueError: return 'item'
def fontpx(n):
    while n is not None and n.p is not None:
        m=re.search(r'(?:^|\s)text-(?:\[([\d.]+)px\]|(xs|sm|base|lg|xl|2xl|3xl|4xl|5xl|6xl))(?=\s|$)',n.cls())
        if m: return float(m.group(1)) if m.group(1) else {'xs':12,'sm':14,'base':16,'lg':18,'xl':20,'2xl':24,'3xl':30,'4xl':36,'5xl':48,'6xl':60}[m.group(2)]
        n=n.p
    return 16
def icls(p):
    s=min((16,20,24,28,32,40,48),key=lambda k:abs(k-p*1.12)); return f'w-{s//4} h-{s//4}'
FACE=re.compile('[\U0001F600-\U0001F64F\U0001F900-\U0001F92F\U0001F970-\U0001F97A👋👏🎉💜💋👻🤝]')
PICT=re.compile('^[\U0001F300-\U0001FAFF\u26F8\u26FA]')
def ent(m):
    v=int(m.group(1)[1:],16) if m.group(1)[0] in 'xX' else int(m.group(1)); return chr(v) if v>8000 else m.group(0)
def texts(h):
    h=re.sub(r'&#([xX]?[0-9A-Fa-f]+);',ent,h)
    root,A=tree(h); ed=[]; body=next((n for n in A if n.t=='body'),root)
    for n in A:
        if n.t in('title','style','script','svg','option','i','textarea') or n.s<body.s or any(True for q in [n.p] if q and q.t=='svg'): continue
        # own text pieces
        pos=n.oe; pieces=[]
        for c in n.c+[None]:
            end=c.s if c else n.e-len(n.t)-3
            if end>pos: pieces.append((pos,end))
            if c: pos=c.e
        for a,b in pieces:
            raw=h[a:b]; t=raw.replace('\ufe0f','').replace('\ufe0e','').strip()
            if not t or '<' in raw: continue
            if n.s<body.oe+2200 and re.search(r'[▂▄▆█▮▭▰◢📶▒░]|●●●',t) and STAT.match(t) and not re.fullmatch(r'[▾▼▲●○⚡◉\s]+',t) or (n.s<body.oe+1200 and re.fullmatch(r'[●▲▼◉▮▰◔◢▾\s]{3,}',t)):
                k=n if not n.c and n.p and n.t in('span','div') else None
                if k and re.search(r'\d:\d\d',re.sub(r'<[^>]+>',' ',h[k.p.s:k.p.e])): ed.append((k.s,k.e,SB)); ST['status text']+=1
                elif not n.c: ed.append((a,b,SB)); ST['status text']+=1
                continue
            alone=not n.c and len(pieces)==1
            if t in EMO:
                hp=hpx(n) if alone else None; food=False
                ed.append((a,b,f'<i data-lucide="{EMO[t]}" class="{icls(fontpx(n))}{" fill-current" if t in "★⭐❤♥" else ""}{"" if alone and re.search("flex|grid",n.cls()) else " inline-block align-middle"}"></i>')); ST['emoji alone']+=1; continue
            if alone and PICT.match(t) and len(re.sub('[\u200d\U0001F3FB-\U0001F3FF]','',t))==1 and not FACE.search(t):
                hp=hpx(n)
                if hp and hp[1]=='px' and hp[0]>=32: ed.append((n.s,n.e,f'<div data-photo="{esc(uname(t))}" class="{boxclass(n)}"></div>')); ST['emoji picture']+=1
                else: s=max(24,round(fontpx(n)*1.3)); ed.append((a,b,f'<span data-photo="{esc(uname(t))}" class="inline-block w-[{s}px] h-[{s}px] rounded-lg align-middle"></span>')); ST['emoji picture small']+=1
                continue
            if len(t)>60: continue
            m=re.match(r'^([^\w\s<&]{1,3})(?:\s|&nbsp;)+(\S.*)$',t,re.S)
            if m and m.group(1) in EMO and (PICT.match(m.group(1)) or m.group(1) in '⚡☕✈☀⚙⚠❄☁⏱⏰♡♥❤☾') and not FACE.search(t):
                ed.append((a,b,f'<i data-lucide="{EMO[m.group(1)]}" class="inline-block align-[-3px] w-4 h-4 mr-1"></i>{m.group(2)}')); ST['emoji leading']+=1; continue
            m=re.match(r'^(\S.*?)\s*([▾⌄▼])$',t,re.S)
            if m and not re.search(r'\d%?$',m.group(1)[:0]): ed.append((a,b,f'{m.group(1)}<i data-lucide="chevron-down" class="inline-block align-[-3px] w-4 h-4 ml-1"></i>')); ST['chevron']+=1
    return apply(h,ed)
def apply(h,ed):
    o=[];last=-1
    for a,b,s in sorted(ed,key=lambda x:(x[0],-x[1])):
        if a<last: ST['overlap skipped']+=1; continue
        o.append((a,b,s)); last=b
    for a,b,s in reversed(o): h=h[:a]+s+h[b:]
    return h
