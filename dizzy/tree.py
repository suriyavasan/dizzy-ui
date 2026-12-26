import re
VOID={'br','img','input','meta','link','hr','path','rect','circle','line','polyline','polygon','ellipse','stop','use','source','col'}
TK=re.compile(r'<!--.*?-->|<(/?)([a-zA-Z][\w-]*)((?:"[^"]*"|\'[^\']*\'|[^>"\'])*?)(/?)>',re.S)
class E:
    __slots__=('t','a','s','oe','e','p','c')
    def cls(self): m=re.search(r'\bclass="([^"]*)"',self.a); return m.group(1) if m else ''
    def sty(self): m=re.search(r'\bstyle="([^"]*)"',self.a); return m.group(1) if m else ''
def tree(h):
    root=E(); root.t='';root.a='';root.s=root.oe=0;root.e=len(h);root.p=None;root.c=[]; cur=root; A=[]
    skip=None
    for m in TK.finditer(h):
        if m.group(0).startswith('<!--'): continue
        cl,t,a,sc=m.group(1),m.group(2).lower(),m.group(3),m.group(4)
        if skip:
            if cl and t==skip: skip=None
            else: continue
        if not cl:
            n=E(); n.t=t;n.a=a;n.s=m.start();n.oe=m.end();n.e=m.end();n.p=cur;n.c=[]; cur.c.append(n); A.append(n)
            if t in('script','style'): skip=t
            if not sc and t not in VOID: cur=n
        else:
            q=cur
            while q.p is not None and q.t!=t: q=q.p
            if q.p is not None: q.e=m.end(); cur=q.p
    return root,A
def hpx(n):
    s=n.cls()+' '+n.sty(); m=re.search(r'(?:^|\s)h-\[([\d.]+)(px|%)\]|(?:^|\s)h-([\d.]+)(?=\s|$)|height:\s*([\d.]+)(px|%)',s)
    if not m: return None
    if m.group(1): return float(m.group(1)),m.group(2)
    if m.group(3): return float(m.group(3))*4,'px'
    return float(m.group(4)),m.group(5)
