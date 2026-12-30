/* A component the local model wrote (one <section> with Tailwind classes) -> plain HTML with inline styles that belongs to the app:
   its colours become the app's colours, its words become fields that can be edited, fixed heights, loose layers and glows go away.
   craftPart(demo, tokens) reads the page it runs in. -> {html, demo, lost: [words of the content that are not in it]} */
function craftPart(demo,tok){demo=JSON.parse(JSON.stringify(demo||{}));
  const root=document.querySelector('section');if(!root)return null;
  const N=v=>parseFloat(v)||0,said=e=>(e.textContent||'').replace(/\s+/g,' ').trim(),html=e=>e.nodeType===1&&e.namespaceURI!=='http://www.w3.org/2000/svg';
  const lab=c=>{const f=c.map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4),l=Math.cbrt(.4122*f[0]+.5363*f[1]+.0514*f[2]),m=Math.cbrt(.2119*f[0]+.6807*f[1]+.1074*f[2]),s=Math.cbrt(.0883*f[0]+.2817*f[1]+.63*f[2]);return [.2105*l+.7936*m-.0041*s,1.978*l-2.4286*m+.4506*s,.0259*l+.7828*m-.8087*s]};
  const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255),cv=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),memo={};
  const rgba=c=>memo[c]??=(()=>{cv.clearRect(0,0,1,1);cv.fillStyle='#000';cv.fillStyle=c;cv.fillRect(0,0,1,1);const d=cv.getImageData(0,0,1,1).data;return [d[0]/255,d[1]/255,d[2]/255,d[3]/255]})();
  const lum=c=>{const f=c.map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4);return .2126*f[0]+.7152*f[1]+.0722*f[2]},ratio=(a,b)=>{const x=lum(hex(tok[a])),y=lum(hex(tok[b]));return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
  const near=(c,L)=>{const a=lab(c);return L.filter(k=>/^#[0-9a-f]{6}$/i.test(tok[k]||'')).map(k=>{const b=lab(hex(tok[k]));return [Math.hypot(a[0]-b[0],2.2*(a[1]-b[1]),2.2*(a[2]-b[2])),k]}).sort((x,y)=>x[0]-y[0])[0][1]};
  const GROUND=['bg','surface','soft','e1','e2','primary','s500','text','line'],LINE=['line','primary','s500','text','soft'],pair={bg:'text',surface:'text',soft:'onsoft',e1:'o1',e2:'o2',primary:'onp',s500:'ons',text:'bg',line:'text'};
  tok.ons=ratio('text','s500')>ratio('bg','s500')?tok.text:tok.bg;const onsName=tok.ons===tok.text?'text':'bg';
  /* the ink for words on a ground: what the model wanted when it can be read there, otherwise the one that can */
  const ink=(c,g,big)=>{const want=near(c,['text','muted','primary','s500','onp','bg','onsoft']);const need=big?3:4.5;if(ratio(want,g)>=need&&!(g==='bg'||g==='surface'?/^(onp|bg)$/.test(want):0))return want;const q=pair[g]==='ons'?onsName:pair[g];if(want==='primary'&&ratio('primary',g)>=need)return 'primary';if(want==='muted'&&/^(primary|text|s500)$/.test(g)&&ratio(q,g)>=need)return q;return ratio(q,g)>=need?q:ratio('text',g)>ratio('bg',g)?'text':'bg'};
  /* 1. what is only decoration and floats, glows or hides goes */
  const bad=e=>{const s=getComputedStyle(e),t=said(e);return /absolute|fixed/.test(s.position)&&!t&&!e.querySelector('i[data-lucide]')||/blur/.test(s.filter)||s.display==='none'||s.visibility==='hidden'||(!t&&!e.querySelector('svg,i,[data-lucide]')&&e.offsetHeight>90&&!e.children.length)};
  for(const e of [...root.querySelectorAll('*')])if(html(e)&&e.isConnected&&bad(e))e.remove();
  for(const e of [...root.querySelectorAll('svg')])if(!e.closest('i')&&/^(0 0 24 24|0 0 20 20|0 0 16 16)$/.test(e.getAttribute('viewBox')||'')||e.querySelectorAll('*').length>40)e.remove();
  for(const e of root.querySelectorAll('img,picture,video,canvas,input,script,style,iframe'))e.remove();
  /* 2. styles that were written in the page, read rule by rule: percentages and flex stay what they are */
  const RULES=[];for(const s of document.styleSheets){let R;try{R=s.cssRules}catch{continue}for(const r of R)if(r.selectorText&&!/::|:hover|:focus|:active|^\*|^html|^body|^:root/.test(r.selectorText))RULES.push(r)}
  const KEEP=/^(display|flex(-.+)?|order|gap|row-gap|column-gap|grid-template-columns|grid-column.*|align-.+|justify-.+|place-.+|padding.*|margin.*|width|min-width|max-width|height|min-height|aspect-ratio|font-size|font-weight|font-style|font-variant.*|line-height|letter-spacing|text-align|text-transform|text-decoration.*|white-space|border.*|border-.*radius|opacity|transform|overflow.*|color|background-color|box-shadow)$/;
  const decl=e=>{const D={};for(const r of RULES){let ok=false;try{ok=e.matches(r.selectorText)}catch{}if(ok&&r.style.length>0&&!/^(h[1-6]|p|button|section|div|ul|ol|li|a|b|i|svg|span|hr)(,|$)/i.test(r.selectorText))for(const k of r.style)if(KEEP.test(k))D[k]=r.style.getPropertyValue(k)}for(const k of e.style)if(KEEP.test(k))D[k]=e.style.getPropertyValue(k);return D};
  const px=v=>String(v).replace(/(-?[\d.]+)rem/g,(m,n)=>Math.round(n*16*10)/10+'px');
  const big=e=>{const s=getComputedStyle(e);return N(s.fontSize)>=24||N(s.fontSize)>=18.6&&+s.fontWeight>=700};
  const plans=new Map(),walk=(e,g)=>{const s=getComputedStyle(e),D=decl(e),o={},c=rgba(s.backgroundColor),im=s.backgroundImage,words=said(e),kids=[...e.children].filter(html),small=e.offsetWidth<=72&&e.offsetHeight<=72;
    let G=g;const grad=/gradient/.test(im)&&/rgba?\([^)]*\)/.exec(im);const bc=c[3]>.03?c:grad?rgba(grad[0]):null;
    if(bc){const solid=bc.slice(0,3).map((v,i)=>v*bc[3]+hex(tok[g])[i]*(1-bc[3]));const k=near(solid,GROUND);if(e===root&&(k==='bg'||k===g)){}else{o['background']=`var(--${k==='surface'?'cb':k})`;G=k}}
    for(const k in D){let v=px(D[k]);if(/var\(--tw|calc/.test(v)&&!/^(padding|margin|gap)/.test(k))v=s.getPropertyValue(k);if(/^(background|color|border-.*color|border-color|box-shadow)/.test(k))continue;o[k]=v}
    for(const k of ['position','inset','top','left','right','bottom'])delete o[k];
    /* sizes: nothing is cut, nothing is wider than the phone */
    const h=N(o.height),w=N(o.width);if(o.height&&!small||h>72){if(words&&h&&h<=72)o['min-height']=o.height;if(words||kids.length||h>140)delete o.height}if(/vh|100%|screen/.test(o.height||'')&&!/%/.test(o.height||''))delete o.height;
    if(/px$/.test(o.width||'')&&w>150||/vw/.test(o.width||''))o.width='100%';if(N(o['min-width'])>150)delete o['min-width'];if(N(o['max-width'])>200)delete o['max-width'];if(N(o['min-height'])>200)delete o['min-height'];
    for(const k in o)if(/^margin/.test(k)&&N(o[k])<0)delete o[k];delete o.overflow;delete o['overflow-x'];delete o['overflow-y'];
    if(small&&w&&h&&Math.abs(w-h)<2)o.flex='none';
    if(/translate|scale/.test(o.transform||'')||/matrix/.test(o.transform||'')){const m=/matrix\(([^)]+)\)/.exec(s.transform),q=m&&m[1].split(',').map(Number),a=q&&Math.atan2(q[1],q[0])*180/Math.PI;if(a&&Math.abs(a)>.4&&Math.abs(a)<7)o.transform=`rotate(${Math.round(a*10)/10}deg)`;else delete o.transform}
    const f=N(s.fontSize);if(o['font-size']||[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())){const own=[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim());if(own){o['font-size']=Math.min(64,Math.max(12,Math.round(f*10)/10))+'px';const lh=N(s.lineHeight)/f;o['line-height']=lh&&lh<3?Math.max(f>=28?1.05:1.2,Math.round(lh*100)/100):f>=24?1.1:1.35;o['font-weight']=s.fontWeight;const serif=/Fraunces|heading/i.test(s.fontFamily)||f>=22;if(serif)o['font-family']='var(--hf)';
      o.color=`var(--${ink(rgba(s.color).slice(0,3),G,big(e))})`;if(rgba(s.color)[3]<.7||+s.opacity<.75)delete o.opacity}}
    if(o.opacity&&words)delete o.opacity;
    const B=['top','right','bottom','left'].map(x=>[x,N(s['border-'+x+'-width']),s['border-'+x+'-style']]).filter(b=>b[1]>0&&b[2]!=='none');for(const k in o)if(/^border(-(top|right|bottom|left))?(-(width|style))?$/.test(k))delete o[k];
    if(B.length){const k=near(rgba(s['border-'+B[0][0]+'-color']).slice(0,3),LINE),v=`${Math.min(8,B[0][1])}px ${/dash|dot/.test(B[0][2])?B[0][2]:'solid'} var(--${k})`;if(B.length===4)o.border=v;else for(const b of B)o['border-'+b[0]]=v}
    if(s.boxShadow&&s.boxShadow!=='none'&&/^(surface|bg)$/.test(G))o['box-shadow']='var(--sh)';
    const R=['border-top-left-radius','border-top-right-radius','border-bottom-right-radius','border-bottom-left-radius'].map(k=>N(s[k]));for(const k in o)if(/radius/.test(k))delete o[k];
    if(R.some(Boolean)){const same=R.every(r=>r===R[0]),q=r=>r>=500||small&&r>=e.offsetHeight/2-1?'99px':r+'px';o['border-radius']=same?(R[0]>=10&&R[0]<=32&&!small?(e.offsetHeight>90?'var(--rl)':'var(--r)'):q(R[0])):R.map(q).join(' ')}
    if(!R.some(Boolean)&&o.background&&e!==root&&!small&&!open.has(e.parentElement)&&![...e.parentElement.children].some(x=>x!==e&&rgba(getComputedStyle(x).backgroundColor)[3]>.03))o['border-radius']='var(--rl)';
    if(e===root){for(const k of ['margin','margin-left','margin-right','margin-top','margin-bottom','min-height','max-width'])delete o[k];o.width='100%';o['box-sizing']='border-box';if(!o.background&&!o.border)for(const k of Object.keys(o))if(/^padding/.test(k))delete o[k]}
    if(e!==root&&!o.background&&!o.border&&!o['border-left']&&!open.has(e.parentElement)&&e.offsetWidth>=root.offsetWidth-2)for(const k of Object.keys(o)){if(/^padding(-left|-right)?$/.test(k))delete o[k];if(k==='padding-top'&&e===root.firstElementChild||k==='padding-bottom'&&e===root.lastElementChild)delete o[k]}
    if(!open.has(e.parentElement)&&e.offsetWidth>=root.offsetWidth*.86)for(const k of ['margin','margin-left','margin-right','margin-inline'])delete o[k];
    if(o.background||o.border||open.has(e.parentElement))open.add(e);
    if(/grid|flex/.test(s.display)&&!/column/.test(s.flexDirection)&&kids.length>1&&N(s.columnGap)<8&&kids.some(x=>rgba(getComputedStyle(x).backgroundColor)[3]>.03)&&!kids.every(x=>rgba(getComputedStyle(x).backgroundColor)[3]>.03)&&!/between|around|evenly/.test(s.justifyContent))o['column-gap']='16px';
    plans.set(e,o);for(const x of kids)walk(x,G)};
  const open=new Set,flat=root.offsetWidth>0;if(!flat)return null;walk(root,'bg');
  /* words do not touch the edge of their box */
  const span=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
  for(const [e,o] of plans){if(!o.background&&!o.border||!said(e)||e.offsetWidth<80||e.offsetHeight<48)continue;const b=e.getBoundingClientRect(),W=[...e.querySelectorAll('*'),e].filter(x=>html(x)&&[...x.childNodes].some(n=>n.nodeType===3&&n.data.trim())).map(span).filter(r=>r.width);if(!W.length)continue;
    if(Math.min(...W.map(r=>r.left))-b.left<8||Math.min(...W.map(r=>r.top))-b.top<6||b.bottom-Math.max(...W.map(r=>r.bottom))<6){for(const k of Object.keys(o))if(/^padding/.test(k))delete o[k];o.padding='14px';o['box-sizing']='border-box'}}
  /* 3. rows that belong to the content become one row that repeats */
  const eq=(a,b)=>String(a).trim().toLowerCase()===String(b).trim().toLowerCase(),I=Array.isArray(demo.items)?demo.items:[],gone=[];let P=null;
  if(I.length>1){for(const e of [root,...root.querySelectorAll('*')]){if(!html(e))continue;const C=[...e.children].filter(html),at=I.map(it=>C.findIndex(c=>[...c.querySelectorAll('*'),c].some(x=>!x.children.length&&eq(said(x),it.title))));if(at.every((k,i)=>k>=0&&at.indexOf(k)===i)){P={e,C,at};break}}}
  const leaves=e=>[e,...e.querySelectorAll('*')].filter(x=>html(x)&&!x.children.length&&said(x)),FF=['title','text','value','badge'];
  const styles=e=>JSON.stringify([e,...e.querySelectorAll('*')].map(x=>x.localName+(plans.get(x)?.background||'')+leaves(e).length));
  let iconic=false;
  if(P){const rows=P.at.map(k=>P.C[k]),count={};rows.forEach(r=>count[styles(r)]=(count[styles(r)]||0)+1);const full=(r,i)=>FF.filter(f=>I[i][f]!=null&&leaves(r).some(x=>eq(said(x),I[i][f]))).length;
    const bi=rows.map((r,i)=>[count[styles(r)]*10+full(r,i),i]).sort((a,b)=>b[0]-a[0])[0][1],row=rows[bi],it=I[bi];
    for(const x of leaves(row)){const f=FF.find(f=>it[f]!=null&&it[f]!==''&&eq(said(x),it[f]));if(f)x.textContent=`{{${f}}}`;else if(!/\{\{/.test(said(x))){const k=FF.find(f=>it[f]&&said(x).includes(String(it[f])));if(k)x.textContent=x.textContent.replace(String(it[k]),`{{${k}}}`);else if(said(x).length<3&&/^[A-Z]{1,2}$/.test(said(x))){iconic=true;x.textContent='{{icon}}'}else if(rows.length>1)x.remove()}}
    for(const f of ['title','value','text']){const D=leaves(row).filter(x=>said(x)===`{{${f}}}`);if(D.length>1){const z=x=>N(plans.get(x)?.['font-size'])||N(getComputedStyle(x).fontSize),keep=D.reduce((a,b)=>z(b)>z(a)?b:a);for(const x of D)if(x!==keep){let e=x;do{const up=e.parentElement;e.remove();e=up}while(e&&e!==row&&!said(e)&&!e.querySelector('i[data-lucide],svg'))}}}   // the same word twice in a row: the larger one stays
    for(const f of ['value','text'])if(I.every(i=>i[f]!=null&&i[f]!=='')&&!said(row).includes(`{{${f}}}`))gone.push(I[0][f]);   // rows that lost what they were there to say
    if(/flex/.test(plans.get(row)?.display||'')&&!/column/.test(plans.get(row)['flex-direction']||''))for(const x of leaves(row)){const o=plans.get(x);if(o&&said(x)==='{{value}}'&&[...row.children].some(c=>!c.contains(x)&&said(c).includes('{{title}}'))&&N(o['font-size'])>30){o['font-size']='28px';o['line-height']=1.15}}   // next to a name, not above it
    const ics=rows.map(r=>r.querySelector('i[data-lucide]')?.getAttribute('data-lucide'));if(ics[bi]){const i=row.querySelector('i[data-lucide]');i.setAttribute('data-lucide','{{icon}}');I.forEach((x,k)=>{if(!x.icon)x.icon=ics[k]||ics[bi]});for(const j of [...row.querySelectorAll('i[data-lucide]')].slice(1))if(j.getAttribute('data-lucide')!=='chevron-right')j.remove()}
    if(iconic)I.forEach(x=>{x.icon=x.icon||'user'});
    for(const x of [row,...row.querySelectorAll('*')]){const o=plans.get(x);if(o&&/%$/.test(o.width||'')&&it.level!=null&&Math.abs(N(o.width)-it.level)<=6)o.width='{{level}}%'}
    const o=plans.get(row);if(o)for(const k of ['border-top','border-bottom'])if(o[k]&&rows.length>1&&!plans.get(rows[bi===0?1:0])?.[k])delete o[k];
    row.before('{{#items}}');row.after('{{/items}}');for(const c of P.C)if(c!==row&&(rows.includes(c)||P.C.indexOf(c)>Math.min(...P.at)&&P.C.indexOf(c)<Math.max(...P.at)))c.remove();row.setAttribute('data-row','');
    const po=plans.get(P.e)||{};if(!/flex|grid/.test(po.display||'')){po.display='flex';po['flex-direction']='column';po.gap=po.gap||(o&&(o.background||o.border)?'10px':'0px');plans.set(P.e,po);if(o&&!(o.background||o.border)&&!/padding/.test(Object.keys(o).join()))o.padding='10px 0'}else if(!po.gap&&!/between|around|evenly/.test(po['justify-content']||''))po.gap='10px';
    /* three cards with sentences do not fit next to each other on a phone */
    const long=Math.max(...I.map(x=>Math.max(...String(x.title||'').split(' ').map(w=>w.length))),0),said1=I.some(x=>String(x.text||'').length>12);
    if(/flex/.test(po.display||'')&&!/column/.test(po['flex-direction']||'')&&I.length>2&&(said1||long>11)){po['flex-direction']='column';po['align-items']='stretch';if(o)for(const k of ['flex','flex-grow','flex-basis','width'])delete o[k]}
    if(/grid/.test(po.display||'')&&/repeat\(3|(minmax[^)]*\)\s*){3}/.test(po['grid-template-columns']||'')&&said1)po['grid-template-columns']='minmax(0,1fr)';
    if(/grid/.test(po.display||'')&&/grid-template/.test(Object.keys(po).join()))po['grid-template-columns']=(po['grid-template-columns']||'').replace(/minmax\(0px?,/g,'minmax(0,')}
  /* 4. the other words */
  const lost=[...gone],inside=x=>P&&x.closest('[data-row]');for(const f of [...FF,'button']){const v=demo[f];if(v==null||v==='')continue;const L=leaves(root).filter(x=>!inside(x)&&!/\{\{/.test(said(x))),x=L.find(x=>eq(said(x),v));if(f==='button'){const y=(x&&x.closest('button,a')?x:null)||L.find(x=>x.closest('button,a')&&said(x).includes(String(v)))||[...root.querySelectorAll('button,a')].map(b=>leaves(b)[0]).find(Boolean);if(y){y.textContent='{{button}}';demo.button={title:String(v)}}else lost.push(v);continue}if(x)x.textContent=`{{${f}}}`;else{const y=L.find(x=>said(x).includes(String(v)));if(y)y.textContent=y.textContent.replace(String(v),`{{${f}}}`);else lost.push(v)}}
  if(I.length>1&&!P)lost.push(...I.map(i=>i.title).filter(t=>!said(root).includes(t)));
  if(P&&demo.title&&lost.includes(demo.title)){lost.splice(lost.indexOf(demo.title),1);const h=document.createElement('div');h.textContent='{{title}}';plans.set(h,{'font-size':'22px','font-weight':'700','line-height':1.2,'font-family':'var(--hf)',color:`var(--${plans.get(root)?.background?'text':'text'})`,'margin-bottom':'12px'});root.prepend(h)}   // the rows came without their heading
  /* words nobody asked for would be wrong on the next page: they go, and the boxes that held only them */
  const known=x=>/\{\{/.test(said(x)),extra=[];
  const empty=e=>e!==root&&!said(e)&&!e.querySelector('i[data-lucide],svg')&&!e.hasAttribute('data-row');
  for(const x of leaves(root)){if(inside(x)||known(x))continue;extra.push(said(x));let e=x;do{const up=e.parentElement;e.remove();e=up}while(e&&empty(e))}
  const ghosts=[...root.querySelectorAll('i[data-lucide]')].filter(i=>!inside(i)&&i.closest('button')===null).filter((i,k)=>k||/arrow|chevron|circle$|^more|dots/.test(i.getAttribute('data-lucide')));ghosts.forEach(i=>{let e=i;do{const up=e.parentElement;e.remove();e=up}while(e&&empty(e))});
  if(P)for(const c of [...P.e.children])if(!c.hasAttribute('data-row')&&!said(c)&&c.offsetHeight>20)c.remove();   // a tile without words that only filled a hole beside the rows
  /* 5. write it down */
  const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;'),TAG={section:'div',a:'div',header:'div',footer:'div',article:'div',h1:'div',h2:'div',h3:'div',h4:'div',label:'div',li:'div',ul:'div',ol:'div',main:'div',dl:'div',dt:'div',dd:'div'};
  const icon=e=>{const mid=/auto/.test((plans.get(e)?.['margin-left']||'')+(plans.get(e)?.margin||'')+(plans.get(e)?.['margin-inline']||'')),n=e.getAttribute('data-lucide'),s=getComputedStyle(e),z=Math.min(40,Math.max(16,N(s.width)||22)),g=(()=>{for(let p=e.parentElement;p;p=p.parentElement){const b=plans.get(p)?.background;if(b)return b.slice(6,-1).replace('cb','surface');if(p===root)break}return 'bg'})();return `<span style="display:${mid?'flex;margin:0 auto':'inline-flex'};flex:none;width:${z}px;height:${z}px;font-size:${z}px;color:var(--${ink(rgba(s.color).slice(0,3),g,true)})">${n==='{{icon}}'?'{{icon}}':`{{@${n.replace(/[^a-z0-9-]/g,'')}}}`}</span>`};
  const out=e=>{if(e.nodeType===3)return e.data.trim()?esc(e.data.replace(/\s+/g,' ')):'';if(e.nodeType!==1)return '';if(e.matches('i[data-lucide]'))return icon(e);if(e.localName==='br')return ' ';if(!html(e))return e.outerHTML;const n=TAG[e.localName]||e.localName,o=plans.get(e)||{},b=e.localName==='button'||e.localName==='a';
    let inner=[...e.childNodes].map(out).join('');if(!inner&&!Object.keys(o).some(k=>/background|border/.test(k)))return '';if(e.localName==='button'&&!/flex|grid/.test(o.display||'')){o.display='flex';o['justify-content']='center';o['align-items']='center'}
    if(e.localName==='button'&&said(e)){o['min-height']=Math.max(44,N(o['min-height']||o.height))+'px';if(e.offsetHeight>=40&&/background/.test(Object.keys(o).join()))o['border-radius']='var(--rb)'}
    return `<${n} style="${Object.entries(o).filter(([,v])=>v!==''&&v!=null).map(([k,v])=>`${k}:${String(v).replace(/"/g,"'")}`).join(';')}"${b?' data-tap':''}${e.hasAttribute('data-row')?' data-row':''}>${inner}</${n}>`};
  return {html:out(root),demo:{...demo,...(I.length?{items:I}:{})},lost,extra,rows:I.length<2||!!P}}
