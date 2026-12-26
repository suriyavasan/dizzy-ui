// Small wishes about looks: "reduce the button size", "make the title bigger and the button red". They are done here at once, exactly, without the model,
// and still are a turn of the agent with before, after and undo. Every word has to be understood and the result has to be visible, otherwise the model gets the wish.
const DizzyQuick=(()=>{
let A,E,off=false;
const SET=t=>new Set(t.split(' ')),FILL=SET('please can could you we i want would like need should to the a an this that these those it its them they all every each both of in on at for from by my our your make makes making set change turn give put use have has so look looks looking feel be is are am here now just really quite there size sizes sizing sized and also color colour colored coloured screen page into with up down shape very still even again');
const DOWN=SET('reduce reduced reducing decrease decreased shrink shrunk smaller tinier'),UP=SET('increase increased enlarge enlarged bigger larger grow'),BIT=SET('bit little slightly somewhat touch tad'),MUCH=SET('much lot way far significantly');
const THING={button:'button',buttons:'button',btn:'button',cta:'button',title:'title',titles:'title',heading:'title',headings:'title',headline:'title',text:'text',texts:'text',font:'text',words:'text',letters:'text',icon:'icon',icons:'icon',photo:'pic',photos:'pic',picture:'pic',pictures:'pic',image:'pic',images:'pic'};
const NOW={bold:{w:'700'},bolder:{w:'+'},heavier:{w:'+'},thinner:{w:'-'},italic:{i:1},underlined:{u:1},underline:{u:1},centered:{al:'center'},centred:{al:'center'},center:{al:'center'},centre:{al:'center'},middle:{al:'center'},rounder:{r:'+'},rounded:{r:'+'},round:{r:'+'},square:{r:'0'},sharp:{r:'0'},pill:{r:'999'},wider:{wide:1},wide:{wide:1},narrower:{wide:-1},narrow:{wide:-1},taller:{tall:1},higher:{tall:1},lower:{tall:-1},small:{sz:'small'},compact:{sz:'small'},tiny:{sz:'small'},medium:{sz:'medium'}};
// a few plain colours that look right on a screen. Everything else a browser knows works too
const NICE={red:'#d92d20',green:'#16803c',blue:'#2563eb',orange:'#e8590c',yellow:'#facc15',purple:'#7c3aed',violet:'#7c3aed',pink:'#db2777',teal:'#0f766e',brown:'#7c4a21',grey:'#6b7280',gray:'#6b7280',navy:'#14213d',gold:'#c9a227',black:'#111111',white:'#ffffff'};
const lum=c=>{const m=/rgba?\(([\d.]+)[, ]+([\d.]+)[, ]+([\d.]+)/.exec(c);if(!m)return 1;const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[1])+.7152*f(m[2])+.0722*f(m[3])};

/* one part of the sentence -> {on: [things], ...what to do}, or null when a word is not understood */
function clause(t){t=' '+t+' ';const o={on:[],nm:[]};let m;
  if((m=/ (?:to |by )?(\d+(?:\.\d+)?) ?% /.exec(t))){o.pc=+m[1];o.by=!/ to \d/.test(m[0]);t=t.replace(m[0],' ')}
  if((m=/ (?:to |at )?(\d+(?:\.\d+)?) ?(?:px|pixels?|pt|points?) (?:high |tall |big )?/.exec(t))){if(/ by \d/.test(t))return null;o.px=+m[1];t=t.replace(m[0],' ')}
  t=t.replace(/ (?:is |are |looks? |feels? |seems? )?(?:still )?(?:much |way |far )?too (?:big|large|huge|tall|wide|long) | (?:is|are|looks?|feels?|seems?) (?:still )?(?:very |so |really |quite |super |extremely |way )*(?:big|large|huge|tall|wide|long) /,' §big ').replace(/ (?:is|are|looks?|feels?)? ?(?:much |way |far )?too (?:small|tiny) /,' bigger ').replace(/ (?:full|whole) width | as wide as the screen /,' §full ').replace(/ half (?:the |its |as )?(?:size|big)? /,' §half ').replace(/ (?:twice|double) (?:the |its |as )?(?:size|big)? /,' §double ').replace(/ (?:not|less) (?:so )?(?:round(?:ed)?) /,' §less ').replace(/ more (rounded|round|bold) /,' $1 ').replace(/ (?:fully|completely) round(?:ed)? /,' pill ').replace(/ in (?:the )?(?:middle|center|centre) /,' center ');
  for(const w of t.split(/\s+/).filter(Boolean)){
    if(w==='§full')o.wide=2;else if(w==='§big'){o.d=-1;o.big=1}else if(w==='§half')o.f=.5;else if(w==='§double')o.f=2;else if(w==='§less')o.r='-';
    else if(DOWN.has(w))o.d=-1;else if(UP.has(w))o.d=1;else if(BIT.has(w))o.a=.5;else if(MUCH.has(w))o.a=2;
    else if(THING[w]){if(!o.on.includes(THING[w]))o.on.push(THING[w])}else if(NOW[w])Object.assign(o,NOW[w]);
    else if(NICE[w]||/^#([0-9a-f]{3}|[0-9a-f]{6})$/.test(w)){if(o.c)return null;o.c=NICE[w]||w}else if(!FILL.has(w)){if(!/^[a-z]{3,}$/.test(w))return null;o.nm.push(w)}}
  // other words may only say which button is meant: "the save button", "the buttons in the cards"
  if(o.nm.length&&(o.on[0]!=='button'||o.nm.length>3))return null;if(o.sz&&(o.c||o.w||o.i||o.u||o.r||o.al||o.wide||o.tall||o.px||o.pc!==undefined))return null;
  if(o.on.includes('text')&&o.on.includes('button')){o.on=['button'];o.words=1}
  if(o.on.length>1)return null;o.does=['d','f','px','pc','w','i','u','al','r','wide','tall','c','sz'].some(k=>o[k]!==undefined);return o}
/* "make the title bigger and the button red" -> two clauses. The second takes the thing over from the first when it names none */
const LEAD=/^\s*(?:(?:i mean|hey|hi|ok(?:ay)?|no|actually|hmm|well)\b[,. ]*)+/,IDLE=/\b(?:can you |could you )?(?:please )?do something(?: about (?:it|this|that))?\b|\bone step\b/g,LESS=/\b(?:doesn['’]?t|don['’]?t|does not|do not|needn['’]?t|shouldn['’]?t|should not)(?: need)?(?: to)?(?: be)? (?:so |that |this |as )?(?:big|wide|large|tall|full[- ]width)\b|\bnot (?:be )?(?:so |that |this |as )?(?:big|wide|large|tall|full[- ]width)\b/g;
function read(t){t=t.toLowerCase().replace(LEAD,'').replace(IDLE,' ').replace(LESS,' compact ').replace(/[’']s\b/g,'').replace(/[.!?]+(?=\s|$)/g,' ').replace(/[“”"']/g,' ').trim();if(!t||t.length>120||/\b(don'?t|not?|never|without|except|only|than|unless|if)\b/.test(t.replace(/\bnot (so )?round(ed)?\b/,'')))return null;
  const one=clause(t.replace(/,/g,' '));if(one?.does)return [one];const L=t.replace(/compact\s*,\s*compact/,'compact').split(/\s*(?:,\s*(?:and\s+)?|;\s*|\s+and\s+|\s+then\s+)\s*/).filter(Boolean).map(clause);if(L.length<2||L.some(x=>!x))return null;
  for(let i=0;i<L.length;i++){if(!L[i].on.length&&i)L[i].on=L[i-1].on;if(!L[i].does)return null}return L}

/* ---- where. Only inside what is selected; without a selection, on the whole screen */
const seen1=e=>{const r=e.getBoundingClientRect();return r.width>1&&r.height>1},inside=(r,q)=>[...(r.matches(q)?[r]:[]),...r.querySelectorAll(q)].filter(seen1);
const Q={button:'.bt',icon:'[data-ic]',pic:'[data-im]:not(.av)',text:'[data-t]'};
function find(o,L){const k=o.on[0];if(!k)return L.length?L:null;const from=L.length?L:[A.P.el];
  if(k==='title'){let R=from.flatMap(r=>inside(r,'[data-t$="title"]')).filter(e=>!e.closest('.bt,.k-tab-bar'));if(!R.length)return null;const depth=e=>(e.dataset.t.match(/\./g)||[]).length,d=Math.min(...R.map(depth));R=R.filter(e=>depth(e)===d);
    // without a selection "the title" is the one of the screen, or else the biggest one
    if(!L.length){const own=R.filter(e=>e.closest('.k-nav-bar'));if(own.length)return own.slice(0,1);const s=e=>parseFloat(getComputedStyle(e).fontSize);R=[R.reduce((a,b)=>s(b)>s(a)+.5?b:a)]}return R}
  let R=[...new Set(from.flatMap(r=>inside(r,Q[k])))];if(k==='button'&&!R.length)R=L.map(e=>e.closest('.bt')).filter(Boolean);if(o.nm.length)R=R.filter(e=>o.nm.every(w=>` ${e.textContent.toLowerCase().replace(/[^a-z0-9]+/g,' ')} `.includes(` ${w} `)||e.closest('[data-c]').dataset.c.split('-').includes(w.replace(/s$/,''))));if(o.nm.length&&k==='button'){const X=R.filter(e=>{const W=(e.textContent.toLowerCase().match(/[a-z0-9]+/g)||[]).filter(w=>!FILL.has(w));return W.length&&W.every(w=>o.nm.includes(w))});if(X.length)R=X}if(k==='text')R=R.filter(e=>!e.closest('.bt,.k-tab-bar'));if(k==='icon')R=R.filter(e=>!e.closest('.k-tab-bar'));return R.length?R:null}
const kind=e=>e.matches('.bt')?'button':e.dataset.ic!==undefined?'icon':e.dataset.im!==undefined?'pic':e.dataset.t!==undefined?'text':'part';

/* ---- how: the styles for one element */
// the size in the layout, whatever the zoom and the phone
const dim=e=>e.offsetWidth!==undefined?[e.offsetWidth,e.offsetHeight]:(c=>[Math.round(parseFloat(c.width)),Math.round(parseFloat(c.height))])(getComputedStyle(e));
const px=n=>Math.round(n*2)/2+'px',near=(v,a,b)=>Math.min(b,Math.max(a,v));
/* the size of all buttons of a part is one setting of that part ("Buttons" in Look, "buttons" in the agent's answers). One button of several gets its own size */
const HAND={small:[36,14,14],medium:[44,20,15]},floor=e=>{const k=kind(e),h=dim(e)[1];return k==='button'?h<=33:k==='text'?parseFloat(getComputedStyle(e).fontSize)<=10.5:false};
// "smaller" without a number is a step people can see: small, or medium for "a bit"
const wideBt=e=>dim(e)[0]>180&&dim(e)[0]>e.parentElement.clientWidth*.6&&e.style.width!=='fit-content'&&!/small|medium/.test(btnOf(KIT.read(e.closest('[data-c]')))),plain=o=>o.d<0&&!o.px&&!o.words&&o.pc===undefined&&o.f===undefined,step=(o,e)=>o.sz||(o.big?'small':kind(e)==='button'&&plain(o)?o.a!==.5?'small':dim(e)[1]>44?'medium':wideBt(e)?(dim(e)[1]>43?'medium':'small'):'':'');
function styles(o,e,all){const k=kind(e),z=step(o,e);if(z){const h=dim(e)[1];if(k==='button'&&(z==='medium'||h>37)){if(all)return {'--btn':z};const [H,p,f]=HAND[z];return {'min-height':H+'px',height:H+'px','padding-top':'2px','padding-bottom':'2px','padding-left':p+'px','padding-right':p+'px','font-size':f+'px',width:'fit-content',flex:'none'}}if(z==='medium')return null;o={...o,d:-1}}return fine(o,e)}
function fine(o,e){const k=kind(e),cs=getComputedStyle(e),[w,h]=dim(e),fs=parseFloat(cs.fontSize),S={},f=o.f??(o.pc!==undefined?(o.by?1+(o.d||0)*o.pc/100:o.pc/100):o.d?(o.d<0?1-.16*(o.a||1):1+.18*(o.a||1)):null);
  if(k==='part'&&(f||o.px||o.w||o.i||o.u||o.c||o.r||o.al||o.wide||o.tall))return null;
  if(f&&f!==1||o.px){if(k==='button'&&o.words)S['font-size']=px(o.px||near(fs*f,10,34));
    else if(k==='button'){const H=o.px||near(h*f,h>44&&f>.6&&f<1?44:32,96);S['min-height']=px(H);S.height=px(H);S['padding-top']=S['padding-bottom']='2px';const q=o.px?near(H/h,.8,1.4):f;S['font-size']=px(near(fs*(1+(q-1)*.55),12,28));if(w<300||h<=45&&q<1){const p=parseFloat(cs.paddingLeft);S['padding-left']=S['padding-right']=px(near(p*q,8,48));if(h<=45&&q<1&&w>=300){S.width='auto';S.flex='none';S['align-self']='center';S['margin-left']=S['margin-right']='auto'}}}
    else if(k==='text')S['font-size']=px(o.px||near(fs*f,10,80));else if(k==='icon')S.width=S.height=px(o.px||near(w*f,12,96));
    else if(k==='pic'){const H=o.px||near(h*f,24,560);S.height=px(H);S['aspect-ratio']='auto';if(w<200)S.width=px(near(w*H/h,24,350))}}
  if(o.tall&&(k==='button'||k==='pic')){S.height=px(near(h*(o.tall>0?1.2:.84),k==='button'?36:24,560));if(k==='button')S['min-height']=S.height;else S['aspect-ratio']='auto'}else if(o.tall)return null;
  if(o.wide){if(k!=='button'&&k!=='pic')return null;S.width=o.wide===2?'100%':px(near(w*(o.wide>0?1.25:.75),64,350));S.flex='none';if(o.wide<2){S['margin-left']=S['margin-right']='auto'}}
  if(o.w||o.i||o.u){if(k!=='text'&&k!=='button')return null;const n=+cs.fontWeight||400;if(o.w)S['font-weight']=o.w==='+'?String(near(n+200,600,900)):o.w==='-'?String(near(n-200,300,500)):o.w;if(o.i)S['font-style']='italic';if(o.u)S['text-decoration']='underline'}
  if(o.r){if(k!=='button'&&k!=='pic')return null;const R=parseFloat(cs.borderTopLeftRadius)||0;S['border-radius']=o.r==='+'?px(R+10>=h/2?999:Math.max(R+10,16)):o.r==='-'?px(Math.min(R,h/2)*.5):o.r+'px'}
  if(o.al){if(k!=='text')return null;S.display='block';S.width='100%';S['text-align']=o.al}
  if(o.c){if(k==='button'){S['background-color']=o.c;S['background-image']='none';const d=document.createElement('i');d.style.color=o.c;document.body.append(d);const c=getComputedStyle(d).color;d.remove();S.color=lum(c)>.4?'#111111':'#ffffff';S['border-color']='transparent';if(o.words)return {color:o.c}}else if(k==='text'||k==='icon')S.color=o.c;else return null}
  return S}
const look=e=>{const c=getComputedStyle(e);return [...dim(e),c.fontSize,c.fontWeight,c.fontStyle,c.textDecorationLine,c.color,c.backgroundColor,c.borderTopLeftRadius,c.textAlign].join('|')};
const parse=s=>{const d=document.createElement('i');d.style.cssText=s||'';return d.style};
const SZ=/^(min-height|height|width|flex(-\w+)?|align-self|margin(-\w+)?|padding(-\w+)?|font-size)$/;
function setBtn(p,z){const s={...(p._s||{})};for(const k in s)if(k.startsWith('h:'))s[k]=s[k].split(';').filter(d=>d.trim()&&!SZ.test(d.split(':')[0].trim())).join(';');const own=(s['']||'').replace(/--btn:\s*\w+;?\s*/,'').trim();s['']=z?(own?own.replace(/;?$/,';'):'')+'--btn:'+z:own;for(const k in s)if(!s[k])delete s[k];if(Object.keys(s).length)p._s=s;else delete p._s}
const btnOf=p=>(/--btn:\s*(\w+)/.exec(p._s?.['']||'')||[])[1]||'';
/* puts them on, part by part. Several elements of one part are changed together, because the part is drawn again */
function put(M){const G=new Map(),out=[];for(const [e,S] of M){const I=E.info(e);if(I.key===null)return null;(G.get(I.root)||G.set(I.root,[]).get(I.root)).push([I,S])}
  G.forEach((P,root)=>{const p=KIT.read(root);for(const [I,S] of P){let q=p;for(const i of I.chain)q=q.items[i];if(S['--btn']){setBtn(q,S['--btn']);continue}const s=parse(q._s?.[I.key]);for(const c in S)s.setProperty(c,S[c]);q._s={...(q._s||{}),[I.key]:s.cssText}}
    const n=KIT.redraw(root,p);for(const [I] of P){let c=n;for(const i of I.chain)c=E.kids(c)[i]||c;out.push(E.sub(c,I.key)||c)}});return out}

const NAME={button:'button',text:'text',icon:'icon',pic:'picture',part:'part'},many=(n,w)=>`${n} ${w}${n===1?'':'s'}`;
function said(R,o){const k=R[0].k,n=R.length,a=R[0].was,b=R[0].now,who=n>1?`${many(n,NAME[k])}`:k==='text'&&R[0].t?`“${R[0].t}”`:`The ${NAME[k]}${k==='button'&&R[0].t?` “${R[0].t}”`:''}`,L=[],v=s=>s.split('|'),[aw,ah,af]=v(a),[bw,bh,bf]=v(b);
  if(k==='text'||o.words){if(af!==bf)L.push(`${parseFloat(af)} → ${parseFloat(bf)} px`)}else if(ah!==bh)L.push(R.every(r=>v(r.was)[1]===ah&&v(r.now)[1]===bh)?`${ah} → ${bh} px high`:R.every(r=>v(r.now)[1]===bh)?`now ${bh} px high`:o.d>0?'higher now':'lower now');if(n>1&&k==='button'&&aw!==bw)L.push(R.every(r=>+v(r.now)[0]<+v(r.was)[0])&&(o.sz==='small'||o.big||plain(o)&&o.a!==.5)?'only as wide as their words':'');else if(k!=='text'&&aw!==bw&&(ah===bh||o.wide||o.sz||o.big||k==='button'&&plain(o)))L.push(`${aw} → ${bw} px wide`);
  if(o.c)L.push('in the new colour');if(o.w)L.push(`weight ${v(b)[3]}`);if(o.i)L.push('italic');if(o.u)L.push('underlined');if(o.al)L.push('centred');if(o.r)L.push(o.r==='0'?'square corners':o.r==='-'?'less round':'rounder');return `${who}: ${L.filter(Boolean).join(', ')||'changed'}.${k==='button'&&+bh<44&&+bh<+ah?' The area for the finger stays 44 px high.':''}`}

let prev=null;const parts=()=>[...A.P.el.querySelectorAll('[data-c]')],idOf=e=>{const I=E.info(e);return [KIT.read(I.comp)._k,I.key,parts().indexOf(I.comp),I.comp.dataset.c]},again=([k,key,i,n])=>{const L=parts(),c=k&&L.find(r=>KIT.read(r)._k===k)||(L[i]?.dataset.c===n?L[i]:null);return c?E.sub(c,key):null};const AGAIN=/^(?:please |and |do (?:it|that) |once |one )*(?:again|more|more time|the same(?: again)?|same again|even more|a (?:bit|little) more|still not enough|keep going)[ .!]*$/i;
/* true when the wish is done */
function asked(t,L){if(off||A.side!=='screens'||!A.AG.on||A.cur().todo||!E.kitHtml(A.cur().html))return false;const s0=A.cur(),T=A.AG.list,last1=T[T.length-1],here=last1?.sid===s0.id?last1:null,P=prev&&here&&prev.id===here.id?prev:null,more=P&&AGAIN.test(t.trim());
  const W=more?[{...P.o}]:read(t);if(!W)return false;let old=null;
  // "still too big", "smaller", "again": the same thing as just before
  if(more||!W[0].on.length&&(!L.length||kind(L[0])==='part')){const o=W[0];if(P&&!L.length){old=P.els.map((e,i)=>e.isConnected?e:again(P.ids[i])).filter(Boolean);if(!old.length)return false;o.on=P.o.on}else if(P){o.on=P.o.on;o.nm=P.o.nm}else if(here&&/\bbuttons?\b/i.test(here.text||''))o.on=['button'];if(P&&P.o.on[0]==='button'&&o.big){o.big=0}}
  if(L.some(e=>!E.isKit(e)||e.closest('[data-c=draw],[data-c=frame]')))return false;
  const s=A.cur(),before=s.html,sel=A.sel,refs=L.length?DizzyLocal.refs(L):[],keep=P0(),says=[],back=()=>{s.html=before;A.sel=sel;A.shown(s.id);return false};let last=null;
  for(const o of W){const now=o===W[0]?L:L.length?DizzyLocal.picked():[],F=o===W[0]&&old||find(o,now);if(!F?.length)return last?back():false;
    if(!last&&W.length===1&&(o.d<0||o.sz==='small'||o.big)&&F.every(floor)){const k=kind(F[0]),n=F.length>1,rec=A.AG.record({kind:'tune',sid:s.id,text:t,where:s.name},before,`${n?'These '+NAME[k]+'s are':'This '+NAME[k]+' is'} already as small as ${n?'they':'it'} can get here${k==='button'?`, ${dim(F[0])[1]} px high`:''}. Nothing was changed.`,['Done at once, without the model']);prev={id:rec.id,o,els:F,ids:F.map(idOf)};return true}
    const M=F.map(e=>[e,styles(o,e,[...e.closest('[data-c]').querySelectorAll('.bt')].every(b=>F.includes(b)))]);if(M.some(x=>!x[1]||!Object.keys(x[1]).length))return last?back():false;
    const was=F.map(look),txt=F.map(e=>e.textContent.trim().slice(0,28)),k=F.map(kind),N=put(M);if(!N)return last?back():false;last=N;
    const R=N.map((e,i)=>({k:k[i],t:txt[i],was:was[i],now:look(e)})).filter(r=>r.was!==r.now);if(!R.length){A.put();return back()}says.push(said(R,o))}
  A.sel=sel;A.put();const m=A.P.el.querySelector('.main,.m');if(m&&keep)m.scrollTop=keep;const what=L.length?DizzyLocal.refs(DizzyLocal.picked()).map(r=>r.label).join(', '):'';
  const rec=A.AG.record({kind:'tune',sid:s.id,text:t,where:old?here.where:(what||'The whole screen')+', '+s.name,...(refs.length?{refs}:{})},before,says.join(' '),['Done at once, without the model']);prev={id:rec.id,o:W[W.length-1],els:last,ids:last.map(idOf)};if(last[0]?.isConnected)DizzyBox.land(last[0],true);return true}
const P0=()=>A.P?.el.querySelector('.main,.m')?.scrollTop||0;
return {init(a,e){A=a;E=e},asked,read,setBtn,btnOf,get off(){return off},set off(v){off=v}}})();
