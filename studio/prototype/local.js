// Where a change may happen. What is selected (one part, several, an area, an empty place) goes to the agent as a list of numbered things,
// and only those are written back into the screen. Everything else keeps its data as it was, whatever the model answers.
const DizzyLocal=(()=>{
let A,E,T,zone=null;const R=Math.round,$=i=>document.getElementById(i),AG=()=>A.AG,NEW=/\b(add|insert|include|put|place|append|new|another|more|extra)\b/i;
const kit=s=>E.kitHtml(s.html),rnd=()=>'k'+Math.random().toString(36).slice(2,8),pathKey=k=>k?k.slice(k.indexOf(':')+1):'';

/* ---- names that stay with a part: _k in the data of a component, data-i on freehand screens */
const kOf=e=>{try{return JSON.parse(e.dataset.p)._k}catch{return null}};
const comp=(root,k)=>[...root.querySelectorAll('[data-c]')].find(e=>(e.dataset.p||'').includes(`"_k":"${k}"`)&&kOf(e)===k)||null;
function mark1(root,e){let k=kOf(e);if(k&&[...root.querySelectorAll('[data-c]')].filter(x=>kOf(x)===k).length>1)k=null;if(!k){const p=JSON.parse(e.dataset.p);p._k=k=rnd();e.dataset.p=JSON.stringify(p)}return k}
function refOf(root,el){if(!E.isKit(el))return {i:A.idOf(el),label:A.nameOf(el)};const I=E.info(el),k=mark1(root,I.comp),key=I.key||'',cs=el.isConnected?getComputedStyle(el):null;return {k,key,label:E.nameOf(el),i:el.dataset.i||null,...(key&&cs?{now:/^(ic|im)/.test(key)?`size ${R(el.getBoundingClientRect().width/A.scale())}`:`size ${R(parseFloat(cs.fontSize))}, weight ${cs.fontWeight}`}:{})}}
// the data that carries the names is written into the screen without making a step in the history
const sync=()=>{const P=A.P.el,L=[...P.querySelectorAll('.im.ld')];L.forEach(e=>e.classList.remove('ld'));A.cur().html=P.innerHTML;L.forEach(e=>e.classList.add('ld'))};
const refs=L=>{const r=L.map(e=>refOf(A.P.el,e));sync();return r};
const find=(root,r)=>{if(r.k){const c=comp(root,r.k);return c&&E.sub(c,r.key)}const L=r.i?root.querySelectorAll(`[data-i="${r.i}"]`):[];return L.length===1?L[0]:null};

/* ---- what is picked now */
const live=()=>zone&&zone.sid===A.S.cur&&String(A.sel)===zone.sel&&A.side==='screens'?zone:null;
const picked=()=>{const z=live();if(z)return z.L.map(p=>A.at(p)).filter(Boolean);const M=E.many();if(M.length)return M;const s=A.selEl();return s?[s]:[]};
const clear=()=>{zone=null};
const names=L=>L.map(e=>A.nameOf(e)),short=(n,k=26)=>n.length>k?n.slice(0,k-1)+'…':n;
function label(){const z=live();if(z?.gap)return z.gap.name;const L=picked();return !L.length?'':L.length===1?short(names(L)[0]):`${L.length} parts`}
function chip(){let c=$('scp');if(!c){c=document.createElement('div');c.id='scp';$('bxp').after(c)}const n=label(),board=A.side==='board'&&DizzyBoard.many().length;c.hidden=A.tool==='play'||!!DizzyBox.mode||!!DizzyBox.ctx||A.side==='plan'||A.S.device==='all';c.className=n?'on':'';c.innerHTML=n?`<span>${live()?.gap?`Goes <b>${A.esc(n)}</b>`:`Only <b>${A.esc(n)}</b> changes`}</span><button type="button" aria-label="Change the whole screen instead" title="Change the whole screen instead">${A.ui('close')}</button>`:`<span>${board>1?`${board} screens`:A.esc(short(A.cur().name,22))+', the whole screen'}</span>`;const b=c.querySelector('button');if(b)b.onclick=()=>{clear();E.mark([]);A.sel=null;A.right();A.dock();A.draw();$('ask').focus()}}

/* ---- keep the selection when a screen is drawn again */
function hold(){const L=picked();if(!L.length)return live()?.gap?{sid:A.S.cur,zone}:null;return {sid:A.S.cur,zone:live(),many:E.many().length>1,L:L.map(e=>({i:e.dataset.i,p:A.pathOf(e)}))}}
function restore(h){if(!h||h.sid!==A.S.cur||!A.P)return;if(h.zone?.gap){zone=h.zone;return}const one=x=>{const q=x.i&&A.P.el.querySelectorAll(`[data-i="${x.i}"]`);return q&&q.length===1?q[0]:A.at(x.p)},L=h.L.map(one).filter(e=>e&&!e.matches('.m,.dz-b'));if(!L.length)return;if(h.zone)return set(L,h.zone.box);if(h.many)return E.mark(L);A.sel=A.pathOf(L[0])}
function set(L,box){A.sel=A.pathOf(L[L.length-1]);zone={sid:A.S.cur,sel:String(A.sel),L:L.map(A.pathOf),box}}

/* ---- an area drawn with the mouse -> the parts in it */
const seen=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0?r:null};
function inside(b){const root=A.P.el,cov=e=>{const r=seen(e);if(!r)return 0;const w=Math.min(r.right,b.r)-Math.max(r.left,b.l),h=Math.min(r.bottom,b.b)-Math.max(r.top,b.t);return w>0&&h>0?w*h/(r.width*r.height):0},mid=e=>{const r=seen(e);if(!r)return false;const x=r.left+r.width/2,y=r.top+r.height/2;return x>=b.l&&x<=b.r&&y>=b.t&&y<=b.b};
  const m=root.querySelector('.m,.main');if(!m)return [];const X=(b.l+b.r)/2,Y=(b.t+b.b)/2,under=()=>{const e=A.P.el.getRootNode().elementFromPoint(X,Y);return e&&root.contains(e)?e:null};
  if(E.isKit(m.querySelector('*')||m)){const bits=e=>{const own=x=>x.closest('[data-c]')===e,I=[...e.querySelectorAll('[data-n]')].filter(x=>own(x)&&cov(x)>=.6),N=I.filter(x=>!I.some(y=>y!==x&&y.contains(x))),O=[...e.querySelectorAll('[data-t],[data-ic],[data-im],[data-h]')].filter(x=>own(x)&&x.dataset.h!==''&&mid(x)&&!N.some(y=>y.contains(x)));return [...N,...O.filter(x=>!O.some(y=>y!==x&&y.contains(x)&&cov(y)>=.5))].filter((x,i,L)=>!L.some(y=>y!==x&&x.contains(y)&&cov(x)<.5))};
    const go=L=>L.flatMap(e=>{if(E.locked(e))return [];const c=cov(e);if(!c)return [];if(c>=.6)return [e];const K=E.kids(e);if(K.length){const r=go(K);if(r.length)return r}return bits(e)}),L=go(E.list());if(L.length)return L;const u=under(),V=u&&E.levels(u);return V&&V.length&&!E.locked(V[0])?[V[V.length-1]]:[]}
  const go=L=>L.flatMap(e=>{if(e.matches('style,script,.dz-st'))return [];const c=cov(e);if(!c)return [];if(c>=.6)return [e];if(e.matches('svg'))return mid(e)?[e]:[];const K=[...e.children].filter(seen);if(K.length)return go(K);return mid(e)?[e]:[]}),L=go([...m.children]);if(L.length)return L;const u=under(),v=u?.closest('svg')||u;return v&&v.closest('.m')&&!v.matches('.m,.dz-b')&&![...v.children].some(seen)?[v]:[]}
// nothing there: the place between two parts
function gapAt(b){const y=(b.t+b.b)/2,x=(b.l+b.r)/2,root=A.P.el,m=root.querySelector('.m');if(!m)return null;let L,cut=e=>A.nameOf(e);if(m.matches('.kit'))L=E.list().filter(e=>e.closest('.dz-b')&&!T.isAbs(e));else{let h=root.getRootNode().elementFromPoint(x,y);h=h&&h.closest('.m')&&!h.matches('.dz-st')?h:m.querySelector('.dz-b')||m;while(h.children.length<2&&h.parentElement&&!h.matches('.m'))h=h.parentElement;L=[...h.children].filter(e=>seen(e)&&!e.matches('style,.dz-st'))}
  const up=L.filter(e=>{const r=seen(e);return r&&r.top+r.height/2<y}).pop(),dn=L[up?L.indexOf(up)+1:0];return up||dn||m.matches('.kit')?{up:up?A.pathOf(up):null,dn:dn?A.pathOf(dn):null,name:up?`under “${short(cut(up),18)}”`:'at the top'}:null}
const content=()=>{const m=A.P.el.querySelector('.m,.main'),r=m.getBoundingClientRect();return {m,r,z:A.scale()}};
const toBox=b=>{const {m,r,z}=content();return {x:R((b.l-r.left)/z),y:R((b.t-r.top)/z+m.scrollTop),w:R((b.r-b.l)/z),h:R((b.b-b.t)/z)}};
const fromBox=q=>{const {m,r,z}=content(),o=A.ov.getBoundingClientRect();return {l:r.left-o.left+q.x*z,t:r.top-o.top+(q.y-m.scrollTop)*z,w:q.w*z,h:q.h*z}};
// drag a box; `done` gets the box in screen pixels, or null after a plain click
function drag(e0,done,look){const o=A.ov.getBoundingClientRect(),v=A.vp(),x0=e0.clientX,y0=e0.clientY;let d=null,b=null;e0.preventDefault();const cl=(n,a,z)=>Math.max(a,Math.min(z,n)),mv=e=>{if(!d){if(Math.hypot(e.clientX-x0,e.clientY-y0)<6)return;A.busy(true);d=document.createElement('div');d.id='mrq';A.ov.append(d)}const x=cl(e.clientX,v.l+o.left,v.r+o.left),y=cl(e.clientY,v.t+o.top,v.b+o.top);b={l:Math.min(x0,x),t:Math.min(y0,y),r:Math.max(x0,x),b:Math.max(y0,y)};d.style.cssText=`left:${b.l-o.left}px;top:${b.t-o.top}px;width:${b.r-b.l}px;height:${b.b-b.t}px`;look&&look(b)},
  up=()=>{removeEventListener('pointermove',mv,true);removeEventListener('pointerup',up,true);d?.remove();if(d)setTimeout(()=>A.busy(false),30);done(d?b:null)};addEventListener('pointermove',mv,true);addEventListener('pointerup',up,true)}
let shown=[];const look=b=>{shown=inside(b);A.draw()};
function area(b){shown=[];let L=inside(b);if(!L.length){const g=gapAt(b);if(!g)return A.toast('There is nothing here to change.');A.sel=null;zone={sid:A.S.cur,sel:String(null),L:[],box:toBox(b),gap:g}}else{if(L.length>12){L=L.slice(0,12);A.toast('That is a lot at once. The first 12 parts are selected.')}const h=E.isKit(L[0])&&L.every(e=>e.dataset.c)?E.up(L[0]):0;if(L.length===1){clear();E.mark([]);A.sel=A.pathOf(L[0])}else if(h!==0&&L.every(e=>E.up(e)===h)){clear();E.mark(L)}else set(L,toBox(b))}
  A.setTool('select',true);A.goTab('edit');A.right();A.dock();A.draw();$('ask').focus({preventScroll:true})}
// a place that was pointed at: between two parts, above or below one
function place(g,q){E.mark([]);A.sel=null;zone={sid:A.S.cur,sel:String(null),L:[],box:toBox(q),gap:g};if(A.tool!=='select')A.setTool('select',true);A.goTab('edit');A.right();A.dock();A.draw();$('ask').focus({preventScroll:true})}
const down=e=>drag(e,b=>{shown=[];b?area(b):A.draw()},look);
function draw(o,bx){const z=live();shown.forEach(e=>bx(e,'mm'));if(z){picked().forEach(e=>bx(e,'mm'));const q=fromBox(z.box),d=document.createElement('div');d.className='arb'+(z.gap?' gap':'');d.style.cssText=`left:${q.l}px;top:${q.t}px;width:${q.w}px;height:${q.h}px`;if(z.gap)d.innerHTML='<b>New part here</b>';o.append(d)}}
function panel(){const z=live();if(!z)return '';return z.gap?`<div class="gp"><h4>An empty place</h4><p>Describe below what should go here. Nothing else on this screen changes.</p></div>`:`<div class="gp"><h4>${z.L.length} parts in this area</h4><p>${A.esc(names(picked()).join(', '))}</p><p>What you write below changes only these. Click one of them to edit it by hand.</p><div class="bt"><button type="button" class="sec" data-ar="note">Comment on this area</button></div></div>`}
function bind(Q){Q.querySelectorAll('[data-ar=note]').forEach(b=>b.onclick=()=>{const z=live();z&&DizzyNotes.on(picked(),z.box)})}

/* ---- sending it */
function send(x){const s=A.scr(x.sid);x={...x};const where=(x.label?x.label+', ':'')+s.name;if(kit(s)&&(x.refs?.length||x.gap))return AG().push({...x,kind:'part',where});return AG().push({...x,kind:'edit',i:x.refs?.[0]?.i||null,targets:x.refs?.map(r=>r.i),how:x.how||null,where})}
async function ask(t,o={}){const z=o.L?null:live(),L=o.L||picked(),s=A.cur();if(z?.gap){const g=z.gap,u=g.up&&A.at(g.up),n=g.dn&&A.at(g.dn);if(kit(s)){const G={id:u?mark1(A.P.el,u):'',before:u?A.nameOf(u):'',after:n?A.nameOf(n):''};sync();await AG().need();send({sid:s.id,gap:G,refs:[],text:t,label:'New part'})}else{const e=u||n,r=refs([e]);await AG().need();send({sid:s.id,refs:r,how:u?'after':'before',text:t,label:'New part'})}return clear()}
  if(!z&&!o.alone&&DizzyHands.takes(t,L))return DizzyHands.ask(t,L);const r=refs(L);if(!E.isKit(L[0])&&r.length>8){r.length=8;A.toast('Only the first 8 parts are changed at once.')}await AG().need();send({sid:s.id,refs:r,text:t,label:L.length===1?r[0].label:r.length+' parts',note:o.note,...(o.alone?{alone:1,want:o.want||''}:{})})}
// a new part under the selected one, or at the end
async function addAfter(t){const s=A.cur(),L=picked(),B=E.list().filter(e=>e.closest('.dz-b')&&KIT.zone(e.dataset.c)==='body'&&!T.isAbs(e)),c=L[0]&&E.isKit(L[0])?B.find(b=>b.contains(L[0])):null,u=c||B[B.length-1],n=u&&B[B.indexOf(u)+1],G={id:u?mark1(A.P.el,u):'',before:u?A.nameOf(u):'',after:n?A.nameOf(n):''};sync();await AG().need();send({sid:s.id,gap:G,refs:[],text:t,label:'New part'})}
// a box that was drawn: the answer takes its place
async function fill(t,el){const p=KIT.read(el),L=DizzyPen.flow(T.body()),r=E.info(el).root,i=L.indexOf(r),n=L[i+1],u=L[i-1],G={id:mark1(A.P.el,el),before:u?A.nameOf(u):'',after:n?A.nameOf(n):''},full=!!p.items?.length;sync();await AG().need();send({sid:A.S.cur,gap:G,fill:full?'in':'as',refs:[],text:t,label:'New part'});A.reqsTab()}
// "outside the selection": the next larger thing
function wider(x){const s=A.scr(x.sid);if(!s||!x.refs?.length)return null;const d=E.holder(s.html),L=x.refs.map(r=>find(d,r)).filter(Boolean);if(!L.length)return {label:'the whole screen',refs:null};let e=L[0];if(kit(s)){const C=[...new Set(L.map(l=>l.closest('[data-c]')))];e=x.refs.some(r=>r.key)&&C.length===1?C[0]:C.length===1?E.up(C[0]):null}else{e=e.parentElement;while(e&&!L.every(l=>e.contains(l)))e=e.parentElement;while(e&&!e.dataset.i&&!e.matches('.m,.dz-b'))e=e.parentElement;if(e?.matches('.m,.dz-b'))e=null}
  if(!e)return {label:'the whole screen',refs:null};const r=E.isKit(e)?{k:mark1(d,e),key:'',label:E.nameOf(e),i:e.dataset.i}:{i:e.dataset.i,label:e.dataset.part?A.nameOf(e):'the block around it'};if(r.k)s.html=d.innerHTML;return {label:r.label,refs:[r]}}

/* ---- the selected things as data for the engine */
const go=v=>{if(v&&typeof v==='object'){if(Array.isArray(v))return v.map(go);const o={};for(const k in v)o[k]=k==='to'&&typeof v[k]==='string'&&v[k][0]==='@'?A.scr(v[k].slice(1))?.name||v[k]:go(v[k]);return o}return v};
const back=v=>{if(v&&typeof v==='object'){if(Array.isArray(v))return v.map(back);const o={};for(const k in v){const s=k==='to'&&typeof v[k]==='string'&&A.S.screens.find(s=>!s.of&&s.name.toLowerCase()===v[k].toLowerCase());o[k]=s?'@'+s.id:back(v[k])}return o}return v};
const sum=(e,on)=>{const p=KIT.read(e),t=typeof p.title==='string'?p.title:'';return `${KIT.D[p.c]?.title||p.c}${t?` “${t.slice(0,40)}”`:''}${Array.isArray(p.items)?`, ${p.items.length} items`:''}${on===2?' (selected)':on?' (the selected part is in it)':''}`};
function around(s,L=[]){const d=E.holder(s.html);if(!kit(s))return [...d.querySelectorAll('.m>*,.dz-b>*')].map(e=>e.matches('style,.dz-st,.dz-b')?'':e.textContent.trim().replace(/\s+/g,' ').slice(0,90)).filter(Boolean).slice(0,16);const S=L.map(r=>[r,find(d,r)]);return [...d.querySelectorAll('.m [data-c]')].filter(e=>!E.up(e)).map(e=>sum(e,S.some(([r,x])=>x===e&&!r.key)?2:S.some(([,x])=>x&&e.contains(x))?1:0))}
function data(x){const s=A.scr(x.sid),d=E.holder(s.html),sel=[];for(const r of x.refs||[]){const el=find(d,r);if(!el)return null;const c=el.closest('[data-c]'),node=go(KIT.read(c)),k=pathKey(r.key);let v;if(r.key){v=k?KIT.get(node,k):node;if(r.key.startsWith('t:'))v=v==null||typeof v==='object'?el.dataset.raw??el.textContent.trim():String(v);if(r.key.startsWith('im:'))v=KIT.pic(v)?.q||''}sel.push({id:r.k,key:r.key,label:r.label,now:r.now,node,value:v})}if(x.gap?.id&&!comp(d,x.gap.id))return null;return {sel,gap:x.gap||null,around:around(s,x.refs)}}

/* ---- writing the answer back: only the parts that were sent are drawn again */
function fresh(d,p){const w=document.createElement('template');w.innerHTML=KIT.render(KIT.props(back(p)));let n=0;d.querySelectorAll('[data-i]').forEach(e=>n=Math.max(n,+e.dataset.i||0));const el=w.content.firstElementChild;[el,...el.querySelectorAll('*')].forEach(e=>{if(e.namespaceURI.endsWith('xhtml'))e.dataset.i=++n});return el}
const okC=p=>{const c=KIT.ALIAS?.[p?.c]||p?.c;return !!(KIT.D[c]&&!KIT.D[c].hidden)},bodyC=p=>okC(p)&&KIT.zone(KIT.ALIAS?.[p.c]||p.c)==='body';
function put(d,ch,how){let n=0;for(const c of ch){
    if(how&&c.gap){const e=comp(d,c.gap),N=(c.add||[]).filter(bodyC).map(p=>KIT.props(back(p)));if(!e||!N.length)continue;const I=E.info(e),p=KIT.read(I.root);let q=p,par=null,ix=-1;for(const i of I.chain){par=q;ix=i;q=q.items[i]}if(how==='in'){q.items=[...(q.items||[]),...N];KIT.redraw(I.root,p)}else{const s=KIT.drawn.css(q._s?.['']),S={};['position','left','top','right','bottom','width','max-width','margin','align-self','flex','--cx','--cy'].forEach(k=>{const v=s.getPropertyValue(k);if(v)S[k]=v});if(N.length===1)T.merge(N[0],S);if(par){par.items.splice(ix,1,...N);KIT.redraw(I.root,p)}else{const F=N.map(x=>fresh(d,x));I.root.replaceWith(...F)}}n++;continue}
    if(c.gap!==undefined){const b=d.querySelector('.dz-b'),u=c.gap&&comp(d,c.gap);let at=u&&u.parentElement===b?u:b.querySelector('.dz-st');for(const p of (c.add||[]).filter(bodyC)){const e=fresh(d,p);at?at.after(e):b.prepend(e);at=e;n++}continue}
    const e=comp(d,c.id);if(!e)continue;const I=E.info(e),p=KIT.read(I.root);let q=p,par=null,ix=-1;for(const i of I.chain){par=q;ix=i;q=q.items[i]}let root=I.root,dirty=false;
    if(c.node){let w=back(c.node);if(!KIT.D[w.c]&&KIT.ALIAS?.[w.c])w.c=KIT.ALIAS[w.c];if(KIT.D[w.c]&&KIT.zone(w.c)===KIT.zone(q.c)&&(!KIT.D[w.c].hidden||w.c===q.c)){w=KIT.props(w);if(par)par.items[ix]=w;else{for(const k in p)delete p[k];Object.assign(p,w)}dirty=true}}
    const key=c.key||'',k=pathKey(key);
    if('value' in c){KIT.set(q,k,c.value);dirty=true}
    if(c.set){let o=k?KIT.get(q,k):q;if(typeof o==='string'){o={title:o};KIT.set(q,k,o)}if(o&&typeof o==='object'){const v=back(c.set);for(const f in v)v[f]===null?delete o[f]:o[f]=v[f];dirty=true}}
    if(c.style){T.merge(q,c.style,key);dirty=true}
    if(c.remove&&key){if(key[0]==='n'){const at=k.replace(/\.\d+$/,''),i=+k.split('.').pop(),L=KIT.get(q,at);if(Array.isArray(L)){L.splice(i,1);E.dropStyles(q,at,i)}}else KIT.set(q,/(button2?|action)\.(title|icon)$/.test(k)?k.replace(/\.\w+$/,''):k,undefined);dirty=true}
    const add=(c.add||[]).filter(bodyC);if(par){if(add.length){par.items.splice(ix+1,0,...add.map(p=>KIT.props(back(p))));dirty=true}if(c.remove&&!key){par.items.splice(ix,1);dirty=true}}
    if(dirty)root=KIT.redraw(root,p);if(dirty)n++;
    if(!par){let at=root.closest('.dz-b')?root:null;for(const p1 of add){const f=fresh(d,p1);at?at.after(f):d.querySelector('.dz-b').append(f);at=f;n++}if(c.remove&&!key){const b=root.closest('.dz-bar');root.remove();if(b&&!b.children.length)b.remove();n++}}}
  return n}
function arrive(x,e){const s=A.scr(x.sid);if(!s)return 0;const d=E.holder(s.html),C=e.changes.map(c=>c.at==null?c:{...c,key:x.refs[c.at]?.key||''});C.sort((a,b)=>{const i=k=>/^n:/.test(k.key||'')&&k.remove?+k.key.split('.').pop():-1;return i(b)-i(a)});KIT.use(A.S.brand,A.S.screens);const n=put(d,C,x.fill);if(n)s.html=d.innerHTML;return n}
/* a freehand screen that was edited elsewhere meanwhile: only the changed elements are taken over */
function graft(now,was,got,ids){const a=E.holder(now),b=E.holder(was),c=E.holder(got),q=(d,i)=>{const L=d.querySelectorAll(`[data-i="${i}"]`);return L.length===1?L[0]:null};let css='';for(const i of ids){const x=q(a,i),y=q(b,i),z=q(c,i);if(!x||!y||!z||x.outerHTML!==y.outerHTML)return null;x.replaceWith(z.cloneNode(true));css+=(c.querySelector('style')?.textContent.match(new RegExp(`/\\*cz${i}\\*/[\\s\\S]*?/\\*cz\\*/`))||[''])[0]}const st=a.querySelector('style');if(st){ids.forEach(i=>st.textContent=st.textContent.replace(new RegExp(`/\\*cz${i}\\*/[\\s\\S]*?/\\*cz\\*/`),''));st.textContent+=css}return a.innerHTML}
return {init(a,e){A=a;E=e;T=DizzyTools;T.cmd('area','Select an area','S',()=>A.setTool('area'),'region box space part agent')},picked,live,clear,place,label,chip,hold,restore,refs,refOf,find,down,drag,inside,area,draw,panel,bind,toBox,fromBox,send,ask,addAfter,fill,wider,data,around,arrive,graft,NEW};
})();
