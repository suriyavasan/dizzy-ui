// Frames and drawn shapes. They are components like all others, so undo, layers, export and the agent treat them the same way.
// Place, size, fill, line and effects are CSS in the part's own style (_s['']). What CSS cannot say sits in _d:
//   {k:'rect|ellipse|poly|star|line|path|text|img', n: corners, q: how deep a star is cut, subs: outlines, ends: line ends, list: 'ul|ol'}
// An outline is {p:[{x,y,a:[dx,dy],b:[dx,dy]}],z:closed}. Numbers are parts of the width and height, so a shape follows its size.
const DizzyPath=(()=>{
const R=n=>Math.round(n*100)/100;
const pt=(x,y,a,b)=>({x,y,...(a&&(a[0]||a[1])?{a}:{}),...(b&&(b[0]||b[1])?{b}:{})});
const K=.5522847;
// the outline of any kind of shape, in pixels
function outline(d,w,h,rad=[0,0,0,0]){const k=d.k;
  if(k==='ellipse'){const x=w/2,y=h/2,a=x*K,b=y*K;return [{z:1,p:[pt(x,0,[-a,0],[a,0]),pt(w,y,[0,-b],[0,b]),pt(x,h,[a,0],[-a,0]),pt(0,y,[0,b],[0,-b])]}]}
  if(k==='poly'||k==='star'){const n=Math.max(3,Math.min(60,d.n||(k==='star'?5:3))),V=[],m=k==='star'?n*2:n,q=d.q??.45;for(let i=0;i<m;i++){const t=-Math.PI/2+i*2*Math.PI/m,f=k==='star'&&i%2?q:1;V.push([w/2+Math.cos(t)*w/2*f,h/2+Math.sin(t)*h/2*f])}return [{z:1,p:rounded(V,d.r||0)}]}
  if(d.subs)return d.subs.map(s=>({z:s.z,p:s.p.map(o=>pt(o.x*w,o.y*h,o.a&&[o.a[0]*w,o.a[1]*h],o.b&&[o.b[0]*w,o.b[1]*h]))}));
  const f=Math.min(1,w/Math.max(1,rad[0]+rad[1]),w/Math.max(1,rad[2]+rad[3]),h/Math.max(1,rad[0]+rad[3]),h/Math.max(1,rad[1]+rad[2])),[a,b,c,e]=rad.map(r=>r*f),P=[];
  const c1=(r,x1,y1,h1,x2,y2,h2)=>r?P.push(pt(x1,y1,0,h1.map(v=>v*r*K)),pt(x2,y2,h2.map(v=>v*r*K))):P.push(pt(x1,y1));
  c1(b,w-b,0,[1,0],w,b,[0,-1]);c1(c,w,h-c,[0,1],w-c,h,[1,0]);c1(e,e,h,[-1,0],0,h-e,[0,1]);c1(a,0,a,[0,-1],a,0,[-1,0]);return [{z:1,p:P}]}
function rounded(V,r){if(!r)return V.map(v=>pt(v[0],v[1]));const P=[],n=V.length;V.forEach((v,i)=>{const go=u=>{const dx=u[0]-v[0],dy=u[1]-v[1],l=Math.hypot(dx,dy)||1,t=Math.min(r,l/2)/l;return [dx*t,dy*t]},a=go(V[(i+n-1)%n]),b=go(V[(i+1)%n]);P.push(pt(v[0]+a[0],v[1]+a[1],0,[-a[0]*.67,-a[1]*.67]),pt(v[0]+b[0],v[1]+b[1],[-b[0]*.67,-b[1]*.67]))});return P}
const str=S=>S.map(s=>{const n=s.p.length;if(!n)return '';let o=`M${R(s.p[0].x)} ${R(s.p[0].y)}`;for(let i=1;i<n+(s.z?1:0);i++){const a=s.p[i-1],b=s.p[i%n];o+=a.b||b.a?`C${R(a.x+(a.b?.[0]||0))} ${R(a.y+(a.b?.[1]||0))} ${R(b.x+(b.a?.[0]||0))} ${R(b.y+(b.a?.[1]||0))} ${R(b.x)} ${R(b.y)}`:i===n?'':`L${R(b.x)} ${R(b.y)}`}return o+(s.z?'Z':'')}).join('');
// curves as many short lines, for measuring and for joining shapes
const flat=(S,step=24)=>S.map(s=>{const n=s.p.length,O=[];for(let i=0;i<n-(s.z?0:1);i++){const a=s.p[i],b=s.p[(i+1)%n];O.push([a.x,a.y]);if(a.b||b.a){const P=[[a.x,a.y],[a.x+(a.b?.[0]||0),a.y+(a.b?.[1]||0)],[b.x+(b.a?.[0]||0),b.y+(b.a?.[1]||0)],[b.x,b.y]];for(let k=1;k<step;k++){const t=k/step,u=1-t;O.push([0,1].map(j=>u*u*u*P[0][j]+3*u*u*t*P[1][j]+3*u*t*t*P[2][j]+t*t*t*P[3][j]))}}}if(!s.z&&n)O.push([s.p[n-1].x,s.p[n-1].y]);return O});
const bounds=L=>{const x=L.flat().map(p=>p[0]),y=L.flat().map(p=>p[1]);return {x:Math.min(...x),y:Math.min(...y),w:Math.max(...x)-Math.min(...x),h:Math.max(...y)-Math.min(...y)}};
// pixels -> place, size and outline in parts of that size
function fit(S){const b=bounds(flat(S)),w=Math.max(b.w,.01),h=Math.max(b.h,.01),k=v=>Math.round(v*1e5)/1e5,o=v=>v&&[k(v[0]/w),k(v[1]/h)];return {x:R(b.x),y:R(b.y),w:R(b.w),h:R(b.h),subs:S.map(s=>({z:s.z?1:0,p:s.p.map(p=>pt(k((p.x-b.x)/w),k((p.y-b.y)/h),o(p.a),o(p.b)))}))}}

/* joining shapes. Every edge is cut where it meets the other shape; the pieces that belong to the result are strung together again */
const inIt=(L,x,y)=>{let c=false;for(const P of L)for(let i=0,j=P.length-1;i<P.length;j=i++){const [a,b]=P[i],[d,e]=P[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c};
const area=P=>P.reduce((s,p,i)=>{const q=P[(i+1)%P.length];return s+p[0]*q[1]-q[0]*p[1]},0)/2;
const tidy=L=>{L=L.map(P=>P.filter((p,i)=>{const q=P[(i+1)%P.length];return Math.hypot(p[0]-q[0],p[1]-q[1])>1e-7})).filter(P=>P.length>2&&Math.abs(area(P))>1e-4);return L.map((P,i)=>{const deep=L.reduce((n,Q,j)=>n+(j!==i&&inIt([Q],P[0][0]+1e-9,P[0][1]+1e-9)?1:0),0);return (area(P)>0)===(deep%2===0)?P:[...P].reverse()})};
function join(A,B,op){A=tidy(A);B=tidy(B.map(P=>P.map(p=>[p[0]+1.37e-5,p[1]+2.11e-5])));if(op==='exclude')return [...A,...B];
  const E=L=>L.flatMap(P=>P.map((p,i)=>({a:p,b:P[(i+1)%P.length],c:[]}))),X=E(A),Y=E(B);
  for(const e of X)for(const f of Y){const [x1,y1]=e.a,[x2,y2]=e.b,[x3,y3]=f.a,[x4,y4]=f.b;if(Math.max(x1,x2)<Math.min(x3,x4)||Math.min(x1,x2)>Math.max(x3,x4)||Math.max(y1,y2)<Math.min(y3,y4)||Math.min(y1,y2)>Math.max(y3,y4))continue;const D=(x2-x1)*(y4-y3)-(y2-y1)*(x4-x3);if(!D)continue;const t=((x3-x1)*(y4-y3)-(y3-y1)*(x4-x3))/D,u=((x3-x1)*(y2-y1)-(y3-y1)*(x2-x1))/D;if(t<=0||t>=1||u<=0||u>=1)continue;const q=[x1+(x2-x1)*t,y1+(y2-y1)*t];e.c.push([t,q]);f.c.push([u,q])}
  const cut=(L,other,want,turn)=>L.flatMap(e=>{const P=[e.a,...e.c.sort((a,b)=>a[0]-b[0]).map(x=>x[1]),e.b],o=[];for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i];if(inIt(other,(a[0]+b[0])/2,(a[1]+b[1])/2)===want)o.push(turn?[b,a]:[a,b])}return o});
  const S=op==='union'?[...cut(X,B,false),...cut(Y,A,false)]:op==='intersect'?[...cut(X,B,true),...cut(Y,A,true)]:[...cut(X,B,false),...cut(Y,A,true,true)];
  const from=new Map(),out=[];S.forEach(s=>from.has(s[0])?from.get(s[0]).push(s):from.set(s[0],[s]));const used=new Set();
  for(const s of S){if(used.has(s))continue;const P=[];let c=s;while(c&&!used.has(c)){used.add(c);P.push(c[0]);c=(from.get(c[1])||[]).find(x=>!used.has(x))}if(P.length>2)out.push(P)}
  return out.map(thin).filter(P=>P.length>2&&Math.abs(area(P))>.05)}
// points on a straight line are not needed
const thin=P=>P.filter((p,i)=>{const a=P[(i+P.length-1)%P.length],b=P[(i+1)%P.length],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return Math.abs((b[0]-a[0])*(a[1]-p[1])-(a[0]-p[0])*(b[1]-a[1]))/l>.004||Math.hypot(p[0]-a[0],p[1]-a[1])>l});
const lines=L=>L.map(P=>({z:1,p:P.map(p=>pt(p[0],p[1]))}));
// a hand-drawn stroke: fewer points, then a smooth curve through them
function simple(P,tol){if(P.length<3)return P;let k=0,m=0;const [a,b]=[P[0],P[P.length-1]],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1e-6;for(let i=1;i<P.length-1;i++){const d=l<1e-3?Math.hypot(P[i][0]-a[0],P[i][1]-a[1]):Math.abs((b[0]-a[0])*(a[1]-P[i][1])-(a[0]-P[i][0])*(b[1]-a[1]))/l;if(d>m){m=d;k=i}}return m>tol?[...simple(P.slice(0,k+1),tol).slice(0,-1),...simple(P.slice(k),tol)]:[a,b]}
function smooth(P,z){const n=P.length;return {z:z?1:0,p:P.map((p,i)=>{const a=P[i-1]||(z?P[n-1]:null),b=P[i+1]||(z?P[0]:null);if(!a||!b)return pt(p[0],p[1]);const t=[(b[0]-a[0]),(b[1]-a[1])],l=Math.hypot(...t)||1,la=Math.hypot(p[0]-a[0],p[1]-a[1])/3/l,lb=Math.hypot(b[0]-p[0],b[1]-p[1])/3/l;return pt(p[0],p[1],[-t[0]*la,-t[1]*la],[t[0]*lb,t[1]*lb])})}}
// a line as a filled shape
function band(S,w){const out=[];for(const [i,P0] of flat(S,16).entries()){const z=S[i].z,P=P0.filter((p,k)=>!k||Math.hypot(p[0]-P0[k-1][0],p[1]-P0[k-1][1])>.01),n=P.length;if(n<2)continue;const side=s=>P.map((p,k)=>{const a=P[k-1]||(z?P[n-1]:null),b=P[k+1]||(z?P[0]:null),N=(u,v)=>{const l=Math.hypot(v[0]-u[0],v[1]-u[1])||1;return [-(v[1]-u[1])/l,(v[0]-u[0])/l]},x=a&&N(a,p),y=b&&N(p,b),m=x&&y?[x[0]+y[0],x[1]+y[1]]:x||y,q=x&&y?Math.min(3,2/Math.max(.2,m[0]*m[0]+m[1]*m[1])):1;return [p[0]+m[0]*q*s*w/2,p[1]+m[1]*q*s*w/2]});if(z)out.push(side(1),side(-1).reverse());else out.push([...side(1),...side(-1).reverse()])}return lines(out)}
// ends of a line
function tips(S,ends,w){let o='';if(!ends||!S[0]||S[0].z)return o;const F=flat(S,12)[0],n=F.length,L=Math.max(7,w*3.4),one=(p,q,k)=>{if(!k||k==='none')return;const a=Math.atan2(p[1]-q[1],p[0]-q[0]),at=(r,t)=>`${R(p[0]+Math.cos(a+t)*r)} ${R(p[1]+Math.sin(a+t)*r)}`;if(k==='arrow')o+=`<path d="M${at(L,Math.PI-.55)}L${R(p[0])} ${R(p[1])}L${at(L,Math.PI+.55)}" fill="none"/>`;if(k==='tri')o+=`<path d="M${at(L,Math.PI-.5)}L${at(w*.4,0)}L${at(L,Math.PI+.5)}Z" fill="currentColor" stroke-dasharray="none"/>`;if(k==='dot')o+=`<circle cx="${R(p[0])}" cy="${R(p[1])}" r="${R(L*.42)}" fill="currentColor" stroke="none"/>`;if(k==='bar')o+=`<path d="M${at(L*.7,Math.PI/2)}L${at(L*.7,-Math.PI/2)}" stroke-dasharray="none"/>`};
  const back=(i,d)=>{let k=i;while(F[k+d]&&Math.hypot(F[k][0]-F[i][0],F[k][1]-F[i][1])<L*.6)k+=d;return F[k]===F[i]?F[i+d]:F[k]};if(n>1){one(F[0],back(0,1),ends[0]);one(F[n-1],back(n-1,-1),ends[1])}return o}
return {outline,str,flat,bounds,fit,join,lines,simple,smooth,band,tips,pt,round:R}})();
{
const {def,h:{kids,esc,im,get}}=KIT,Y='Layout';
const css=s=>{const d=document.createElement('i');d.style.cssText=s||'';return d.style};
const px=v=>parseFloat(v)||0;
const NAMES={rect:'Box',ellipse:'Ellipse',poly:'Polygon',star:'Star',line:'Line',path:'Path',text:'Text',img:'Picture'};
const cornersOf=s=>['borderTopLeftRadius','borderTopRightRadius','borderBottomRightRadius','borderBottomLeftRadius'].map(k=>/%/.test(s[k])?0:px(s[k]));
// a shape that CSS boxes cannot draw becomes a path
const isPath=(d,s)=>!/^(rect|ellipse|text|img)$/.test(d.k)||/^(rect|ellipse)$/.test(d.k)&&!!s.getPropertyValue('--da');
const size=(s,d)=>[px(s.width)||d.w||100,px(s.height)||(d.k==='line'||d.k==='path'?0:d.h||100)];
const stroke=s=>{const m=!s.outlineStyle&&/^([\d.]+)px (\w+) (.+)$/.exec(s.getPropertyValue('outline').trim());if(m){const w=+m[1];return {w,c:m[3],at:!w?0:Math.round(px(s.outlineOffset)/w*2)/2,dash:m[2]==='dashed'?`${w*3} ${w*2}`:m[2]==='dotted'?`0 ${w*2}`:''}}const w=/none/.test(s.outlineStyle||'none')?0:px(s.outlineWidth);return {w,c:s.outlineColor||'currentColor',at:!w?0:Math.round(px(s.outlineOffset)/w*2)/2,dash:s.outlineStyle==='dashed'?`${w*3} ${w*2}`:s.outlineStyle==='dotted'?`0 ${w*2}`:''}};
function vector(p,d,s){const [w,h]=size(s,d),S=DizzyPath.outline(d,w,h,cornersOf(s)),t=DizzyPath.str(S),k=stroke(s),shut=S.every(x=>x.z),at=shut?k.at:-.5,da=s.getPropertyValue('--da').trim()||k.dash,bg=['background-color','background-image','background-size','background-position','background-repeat','background-blend-mode'].map(q=>s.getPropertyValue(q)&&`${q}:${s.getPropertyValue(q)}`).filter(Boolean).join(';');
  const clip=at===-1?`clip-path:path(evenodd,'${t}')`:at===0?`clip-path:path(evenodd,'M-4000 -4000H9000V9000H-4000Z${t}')`:'';
  return (bg&&shut||bg&&d.k==='path'?`<i class="df" style="clip-path:path(evenodd,'${t}');${esc(bg)}"></i>`:'')+(k.w?`<i class="ds" style="color:${esc(k.c)};${clip}"><svg aria-hidden="true" fill="none" stroke="currentColor" stroke-width="${at===-.5?k.w:k.w*2}" stroke-linecap="${s.getPropertyValue('--cap')||(da.startsWith('0 ')?'round':'butt')}" stroke-linejoin="${s.getPropertyValue('--join')||'miter'}"${da?` stroke-dasharray="${esc(da)}"`:''}><path d="${t}"/>${DizzyPath.tips(S,d.ends,k.w)}</svg></i>`:'')}
const drop=v=>v&&v!=='none'?v.split(/,(?![^(]*\))/).filter(x=>!/\binset\b/.test(x)).map(x=>{const N=x.match(/-?[\d.]+px/g)||[],c=x.replace(/-?[\d.]+(px)?(?=\s|$)(?![^(]*\))/g,'').trim();return `drop-shadow(${N[0]||0} ${N[1]||0} ${N[2]||0} ${c||'#0005'})`}).join(' '):'';
def('draw',Y,'Shape','a drawn shape','title,img','',p=>{const d=p._d||{k:'rect'},s=css(p._s?.['']);
  if(d.k==='text'){const v=String(p.title??'');return `<div class="txt" role="note"><span data-t="title"${d.list?` class="lst" data-raw="${esc(v)}"`:''}>${d.list?v.split('\n').map((x,i)=>`<i class="li"><b>${d.list==='ol'?i+1+'.':'•'}</b>${esc(x)}</i>`).join(''):esc(v)}</span></div>`}
  if(d.k==='img')return `<div>${im('img','fil')}</div>`;
  return isPath(d,s)?`<div class="vec">${vector(p,d,s)}</div>`:`<div class="${d.k==='ellipse'?'el1':'re'}"></div>`},
 {_d:{k:'rect'}},{hidden:true,name:p=>p._d?.k==='text'?String(p.title||'Text').slice(0,24):NAMES[p._d?.k]||'Shape',
  // paint of a path belongs to its outline, not to the box around it
  css(p,own){const d=p._d||{},s=css(own);if(!isPath(d,s))return own;const sh=drop(s.boxShadow),f=[s.filter&&s.filter!=='none'?s.filter:'',sh].filter(Boolean).join(' ');['background-color','background-image','background-size','background-position','background-repeat','background-blend-mode','outline','outline-offset','box-shadow','border-radius','filter'].forEach(k=>s.removeProperty(k));if(f)s.setProperty('filter',f);return s.cssText}});
def('frame',Y,'Frame','a box that holds other parts','items[components]','',p=>`<div${p.to?KIT.h.h('','card'):''}>${kids()}</div>`,{items:[]},{hidden:true,box:true,free:true,fix(p){p.items=(p.items||[]).filter(x=>x&&x.c)},
  css(p,own){const m=p._d?.mask;if(!m)return own;const s=css(own),[w,h]=size(s,{}),k=[w/m.w,h/m.h],S=DizzyPath.outline(m.d,m.bw,m.bh,m.rad||[0,0,0,0]).map(o=>({z:o.z,p:o.p.map(q=>({x:(q.x+m.x)*k[0],y:(q.y+m.y)*k[1],...(q.a?{a:[q.a[0]*k[0],q.a[1]*k[1]]}:{}),...(q.b?{b:[q.b[0]*k[0],q.b[1]*k[1]]}:{})}))}));return own.replace(/;?\s*$/,';')+`clip-path:path(evenodd,'${DizzyPath.str(S)}')`}});
KIT.drawn={css,cornersOf,size,stroke,isPath,NAMES};
}
