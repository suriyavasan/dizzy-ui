// Runs inside a rendered model page (390 x 844). Turns it into a playable, design-system-bound screen.
// Needs design.js in the same page. Entry points: dzCompile(opts), dzAudit(before).
{
const T=(s)=>s.trim().replace(/\s+/g,' '),px=v=>parseFloat(v)||0;
const vis=e=>{const s=getComputedStyle(e);if(s.display==='none'||s.visibility==='hidden'||+s.opacity<.05)return false;const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
const nums=c=>{const m=String(c).match(/[\d.]+/g);return m?m.map(Number):null};
const hexOf=c=>{const n=nums(c);if(!n||/^#/.test(c))return null;if(n.length>3&&n[3]<.05)return null;return '#'+n.slice(0,3).map(v=>Math.round(v).toString(16).padStart(2,'0')).join('')};
const norm=h=>{h=h.toLowerCase();if(h.length===4||h.length===5)h='#'+[...h.slice(1)].map(c=>c+c).join('');return h.slice(0,7)};
const bgOf=e=>{for(let x=e;x&&x.nodeType===1;x=x.parentElement){const s=getComputedStyle(x);if(s.backgroundImage!=='none')return null;const n=nums(s.backgroundColor);if(n&&(n.length<4||n[3]>.6))return hexOf('rgb('+n.slice(0,3)+')')}return '#ffffff'};
const hueD=(a,b)=>{const d=Math.abs(a-b)%360;return d>180?360-d:d};
const leafText=e=>[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());

/* ---- colours: which role does each colour play, and which system value is closest ---- */
function census(){const m={};const add=(h,k,w)=>{if(!h)return;h=norm(h);(m[h]??={bg:0,text:0,line:0,gfx:0,btn:0})[k]+=w};
  for(const e of document.body.querySelectorAll('*')){if(!vis(e))continue;const s=getComputedStyle(e),r=e.getBoundingClientRect(),a=Math.sqrt(r.width*r.height);
    if(e.closest('svg')){if(e.tagName!=='svg'){for(const p of [s.fill,s.stroke])if(p&&p!=='none')add(hexOf(p),'gfx',Math.min(a,80))}continue}
    const b=hexOf(s.backgroundColor);add(b,'bg',a);if(b&&r.height>=30&&r.height<=70&&r.width>=60&&T(e.innerText||'')&&getComputedStyle(e).color.match(/255, 255, 255/))add(b,'btn',a*4);
    if(px(s.borderTopWidth)||px(s.borderBottomWidth))add(hexOf(px(s.borderTopWidth)?s.borderTopColor:s.borderBottomColor),'line',a/2);
    if(leafText(e))add(hexOf(s.color),'text',Math.min(200,T(e.innerText||'').length*px(s.fontSize)/4))}
  const pb=hexOf(getComputedStyle(document.body).backgroundColor)||hexOf(getComputedStyle(document.documentElement).backgroundColor)||'#ffffff';
  // a full-screen wrapper may carry the real page colour
  const w=[...document.body.querySelectorAll('*')].find(e=>{const r=e.getBoundingClientRect();return r.width>=386&&r.height>=780&&hexOf(getComputedStyle(e).backgroundColor)});
  return {m,page:w?hexOf(getComputedStyle(w).backgroundColor):pb}}
const isNeutral=(L,C)=>C<.028||(L>.93&&C<.022)||(L<.3&&C<.045);
// a page drawn freely keeps what the designer chose. Only colours, corners and letters that ARE the design system's are bound to it, so they still follow when it is changed
let DZF=null;
function freely(b){if(b.draw!=='free'||!b.art)return null;const t=system(b).t,c=b.art.colors||{},M={},put=(h,k)=>{if(/^#[0-9a-f]{6}$/i.test(h||''))M[h.toLowerCase()]??=k};
  [['bg','ground'],['surface','surface'],['text','text'],['muted','muted'],['primary','main'],['onp','onmain'],['s500','accent']].forEach(([k,a])=>{put(t[k],k);if(c[a]&&t[k]&&far(c[a],t[k])<.03)put(c[a],k)});put(t.line,'line');
  return {pick:h=>{if(M[h])return M[h];for(const k in M)if(far(k,h)<.012)return M[k];return ''},corner:+b.corner||0,hf:(b.hfont||'').toLowerCase(),f:(b.font||'').toLowerCase()}}
const far=(a,b)=>{const p=h=>{const [L,C,H]=toLch(norm(h));return [L,C*Math.cos(H*Math.PI/180),C*Math.sin(H*Math.PI/180)]},x=p(a),y=p(b);return Math.hypot(x[0]-y[0],x[1]-y[1],x[2]-y[2])};
const family=(v,root)=>{const n=v.toLowerCase().replace(/["']/g,'').split(',')[0].trim();if(root||!n||/^(inherit|initial|ui-sans-serif|system-ui|sans-serif|-apple-system|var\()/.test(n)||n===DZF.f)return root?'var(--font)':'inherit';if(/^(ui-monospace|monospace|sfmono)/.test(n))return v;return 'var(--hf)'};
function makeMap(brand,prev){const sys=system(brand),t=sys.t,{m,page}=census(),map={...(prev||{}).map},info={page};
  const all=Object.keys(m),lch=Object.fromEntries(all.map(h=>[h,toLch(h)]));let acc=(prev||{}).accent,sup=(prev||{}).support;
  if(!acc){let best=0;for(const h of all){const [L,C]=lch[h];if(isNeutral(L,C)||C<.05)continue;if(L<.3||L>.9)continue;const u=m[h],sc=(u.btn*3+u.bg+u.text*.8+u.gfx*.5)*(L<.38&&!u.btn?.2:1)*Math.min(1,C/.09);if(sc>best){best=sc;acc=h}}}
  const P=toLch(t.primary);let fam=null;if(!acc){let b=0;for(const h of all){const [L,C,H]=lch[h],w=m[h].bg+m[h].text;if(!isNeutral(L,C)&&w>b){b=w;fam=h}}}
  const A=acc?toLch(acc):fam?[P[0],.1,toLch(fam)[2]]:null,sysHex={};for(const k of ['bg','surface','text','muted','line','primary','soft','onsoft'])sysHex[k]=t[k];
  if(A&&!sup){let best=0;for(const h of all){const [L,C,H]=lch[h];if(isNeutral(L,C)||C<.05||hueD(H,A[2])<45||(hueD(H,27)<13&&C>.14)||hueD(H,150)<17)continue;const u=m[h],sc=u.bg+u.gfx+u.text;if(sc>best){best=sc;sup=h}}}
  const ex=l=>{const o={};for(const k of l)o[(t[k]||'').toLowerCase()]??=k;return o},EX={bg:ex(['bg','surface','primary','soft','s300','s100','text','bad','ok','warn','muted','line']),text:ex(['text','muted','link','primary','onp','onsoft','bad','ok','warn']),line:ex(['line','primary','bad','soft']),gfx:ex(['primary','soft','s300','text','muted','line','surface','bad','ok','warn'])};
  const Pg=toLch(norm(page))[0],step=(pre,L)=>{let b=0;STEPS.forEach((s,i)=>{if(Math.abs(toLch(t['p'+s])[0]*0+ (pre==='u'?LS[i]:toLch(system({...brand,dark:false}).t['p'+s])[0])-L)<Math.abs((pre==='u'?LS[b]:toLch(system({...brand,dark:false}).t['p'+STEPS[b]])[0])-L))b=i});return pre+STEPS[b]};
  const pick=(h,role)=>{const key=h+'|'+role;if(DZF)return DZF.pick(h);if(map[key]!==undefined)return map[key];const [L,C,H]=lch[h]||toLch(h);let r=EX[role]?.[h];if(r)return map[key]=r;
    const lightPage=Pg>.5,v=lightPage?0:Math.max(0,(L-Pg)/(1-Pg));
    if(lightPage&&role==='bg'&&A&&C>.016&&L>.8&&L<.962&&h!==norm(page)&&hueD(H,A[2])<=38)r='soft';
    else if(role!=='text'&&hueD(H,24)<16&&C>.008&&(lightPage?L>.9&&L<.985:L<.4&&C>.03)&&!(A&&hueD(H,A[2])<25))r='bads';   // pale red behind an error
    else if(!lightPage&&isNeutral(L,C)){   // dark design: keep the distance from the page colour, let the system decide light or dark
      if(role==='text')r=L<.35?'onp':v>.72?'text':v>.4?'muted':'u400';
      else if(role==='line')r=v<.45?'line':step('u',.975-v*.7);
      else r=v<.018&&role==='bg'?'bg':v<.16?'surface':step('u',.975-v*.7)}
    else if(isNeutral(L,C)||(role==='text'&&C<.06&&L<.62&&key.slice(0,7)!==acc)){
      if(role==='text')r=L>.9?(lightPage?'onp':'text'):lightPage?(L<.42?'text':L<.62?'muted':'u400'):(L>.8?'text':'muted');
      else if(role==='line')r=L>.8?'line':step('u',L);
      else if(role==='gfx')r=L>.985?'surface':step('u',L);
      else if(lightPage)r=h===norm(page)||(L>.955&&Math.abs(L-Pg)<.012&&L<.995)?'bg':L>.985?'surface':L<.32?'text':step('u',L);
      else r=h===norm(page)?'n900':step('n',L)}
    else if(A&&!lightPage&&hueD(H,A[2])<=38){r=role==='text'?(L<.35?'onp':'link'):Math.abs(L-A[0])<.08?'primary':L<A[0]?(L<Pg+.16?'soft':L<Pg+.32?'q200':role==='gfx'?'p400':'q400'):role==='gfx'?'p300':'q300'}
    else if(A&&role!=='text'&&L>.86&&hueD(H,A[2])<=38)r=role==='line'?'q200':L>.965&&Math.abs(L-Pg)<.012?'bg':L>.965?'q50':'soft';
    else if(A&&hueD(H,A[2])<=38){
      if(h===acc||(Math.abs(L-A[0])<.045&&C>.6*A[1]))r=role==='text'?'link':'primary';
      else{const l=L<A[0]?L/A[0]*P[0]:P[0]+(L-A[0])/(1-A[0])*(1-P[0]);r=role==='text'?(L>.8?'onp':L<A[0]?'onsoft':'link'):step('q',l).replace(/^q/,role==='gfx'?'p':'q')}}
    else if(hueD(H,27)<13&&C>.14)r=L>.88?'':'bad';
    else if(hueD(H,150)<17&&C>.09&&(!sup||h!==sup))r=L>.88?'':'ok';
    else if(sup&&hueD(H,toLch(sup)[2])<=30)r=role==='text'?'':L>.9?'s100':L>.78?'s300':'s500';
    else r=role==='bg'&&lightPage&&L>.86&&hueD(H,85)>30?'soft':'';
    return map[key]=r};
  Object.assign(info,{accent:acc,support:sup,pick,map});return info}
const roleOf=p=>/^(color|caret-color|--tw-text)/.test(p)?'text':/border|outline|divide|ring/.test(p)?'line':/^(fill|stroke|stop-color)/.test(p)?'gfx':'bg';
function recolour(prop,val,pick){if(/shadow|text-decoration/.test(prop)&&!/^color/.test(prop))return val;const role=roleOf(prop),
  tok=(h,a)=>{const k=pick(norm(h),role);return k?`rgb(var(--${k}C)${a!==undefined&&a!==''?` / ${a}`:''})`:null};
  return val.replace(/rgb\((\d+) (\d+) (\d+) \/ (var\((?:[^()]|\([^()]*\))*\)|[\d.]+%?)\)/g,(s,r,g,b,a)=>tok('#'+[r,g,b].map(v=>(+v).toString(16).padStart(2,'0')).join(''),a)||s)
    .replace(/rgba?\((\d+), ?(\d+), ?(\d+)(?:, ?([\d.]+))?\)/g,(s,r,g,b,a)=>a==='0'?s:tok('#'+[r,g,b].map(v=>(+v).toString(16).padStart(2,'0')).join(''),a)||s)
    .replace(/#([0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{3,4})\b/gi,s=>{const a=s.length===9?(parseInt(s.slice(7),16)/255).toFixed(2):undefined;return tok(s.slice(0,s.length===9?7:s.length),a)||s})
    .replace(/^(white|black)$/,s=>tok(s==='white'?'#ffffff':'#000000')||s)}
// text on model screens follows the system's text size, but never drops under 12px because of it
function tsize(p,v){if(/var\(--tz/.test(v)||!/^[\d.]+(px|rem)$/.test(v)||p==='line-height'&&px(v)<8)return v;return p==='font-size'?`max(min(12px,${v}),calc(${v}*var(--tz,1)))`:`calc(${v}*var(--tz,1))`}
function radius(v,corner){const n=px(v);if(DZF)return n&&n===DZF.corner&&/px/.test(v)?'var(--r)':v;if(!/px|rem/.test(v)||n===0)return v;const p=/rem/.test(v)?n*16:n;if(p>=40||p<5)return v;return p<=11?'var(--rs)':p<=19?'var(--r)':'var(--rl)'}

/* ---- css: compiled utilities, bound to tokens and limited to this screen ---- */
function css(pick,sid,mclass){const S=`[data-m="${sid}"]`,own=new Set((mclass||'').split(' ').filter(Boolean).map(c=>'.'+CSS.escape(c)));let out='';
  const decls=(st,sel)=>{let o='';for(const x of st.cssText.split(/;(?![^(]*\))/)){const j=x.indexOf(':');if(j<1)continue;const p=x.slice(0,j).trim();let v=x.slice(j+1).trim(),im='';if(/!important$/.test(v)){im='!important';v=v.replace(/\s*!important$/,'')}
      if(p==='font-family'&&DZF)v=family(v,sel);else if(p==='font-family'){v=/mono/i.test(v)&&!/system|sans/i.test(v)?v:sel?'var(--font)':'inherit'}
      else if(/radius$/.test(p))v=radius(v);else if(p==='font-size'||p==='line-height')v=tsize(p,v);else if(p==='font-weight'&&v==='500'&&!DZF)v='600';else v=recolour(p,v,pick);o+=`${p}:${v}${im};`}return o};
  const scope=s=>s.split(/,(?![^(\[]*[)\]])/).map(x=>{x=x.trim();if(/^(html|:root|:host|body)\b/.test(x))return S+x.replace(/^(html|:root|:host|body)( body)?/,'');return x.startsWith('::backdrop')?'':`${S} ${x}`+(own.has(x)?`,${S}${x}`:'')}).filter(Boolean).join(',');
  const walk=(rules)=>{let o='';for(const r of rules){if(r.type===1){const root=/^(html|:root|:host|body)\b/.test(r.selectorText.trim());let d=decls(r.style,root);
        if(root)d=d.split(/;(?![^(]*\))/).filter(x=>!/^\s*(width|height|min-height|max-width|min-width|overflow|overflow-x|overflow-y|display|position|margin|margin-[a-z]+)\s*:/.test(x)).join(';');const s=scope(r.selectorText);if(s&&d)o+=`${s}{${d}}`}
      else if(r.type===4)o+=`@media ${r.conditionText}{${walk(r.cssRules)}}`;else if(r.type===7)o+=r.cssText;else if(r.type===12)o+=`@supports ${r.conditionText}{${walk(r.cssRules)}}`}return o};
  for(const s of document.styleSheets){if(s.ownerNode?.dataset?.dz)continue;let r;try{r=s.cssRules}catch{continue}out+=walk(r)}
  return out}

/* ---- structure: fake status bar, home indicator, bottom bar, body ---- */
const SIZING=/^(relative|absolute|fixed|static|h-|min-h-|max-h-|w-|min-w-|max-w-|overflow|mx-auto|m-0|inset-|top-|bottom-)/;
function structure(){const B=document.body,rep={},R=e=>e.getBoundingClientRect();
  document.querySelectorAll('body script,body link,body noscript').forEach(e=>e.remove());
  const els=()=>[...B.querySelectorAll('*')].filter(e=>!e.parentElement.closest('svg')&&vis(e));
  let st=els().filter(e=>{const r=R(e);return r.top<14&&r.height<=70&&r.width>=300&&/\b\d{1,2}:\d{2}\b/.test(e.innerText||'')&&T(e.innerText).length<46}).sort((a,b)=>R(b).width*R(b).height-R(a).width*R(a).height)[0];
  if(!st){const n=B.querySelector('[data-part="status-bar"]');if(n&&R(n).height<=80)st=n}
  const tone=e=>{const b=bgOf(e);return b&&toLch(b)[0]<.45?'light':'dark'};
  if(st){rep.status=tone(st);st.textContent='';st.classList.add('dz-st')}else{rep.status='dark'}
  for(const e of els()){const r=R(e);if(r.width>=90&&r.width<=170&&r.height>=2&&r.height<=8&&r.top>800&&!T(e.innerText||'')){const p=e.parentElement;e.remove();if(p&&p!==B&&!p.children.length&&!T(p.innerText||'')&&R(p).height<40)p.remove()}}
  // bottom bar: reaches the bottom edge of the page or the screen, full width, not tall
  const H=Math.max(844,document.documentElement.scrollHeight),cand=els().filter(e=>{const r=R(e),pos=getComputedStyle(e).position;const atEnd=Math.abs(r.bottom-844)<6||Math.abs(r.bottom-H)<6;if(!(atEnd&&r.top>560&&r.width>=350&&r.height>=44&&r.height<=230&&T(e.innerText||'').length>0))return false;
    let free=false;for(let k=e;k&&k!==document.body;k=k.parentElement)if(/absolute|fixed|sticky/.test(getComputedStyle(k).position)&&R(k).height<=230)free=true;   // a row of a list that ends at the edge of the screen by chance is no bar: the page goes on below it
    return free||!els().some(x=>!e.contains(x)&&!x.contains(e)&&leafText(x)&&T(x.innerText||'')&&R(x).top>=r.bottom-2&&(e.compareDocumentPosition(x)&4))});
  const NB=/(tab|nav|bar|action|button|cta|footer|bottom|input|compos)/i,sc=e=>{const s=getComputedStyle(e),f=[...e.querySelectorAll('*'),e].some(x=>{const c=nums(getComputedStyle(x).backgroundColor),r=R(x);return c&&(c.length<4||c[3]>.6)&&r.height>=36&&r.height<=64&&r.width>=90&&toLch(hexOf('rgb('+c.slice(0,3)+')'))[1]>.05});
    const pin=/absolute|fixed|sticky/.test(s.position);if(!pin&&!f&&!/^(nav|footer)$/i.test(e.tagName)&&!(e.children.length>=3&&R(e).height<100&&(w=>Math.max(...w)<=1.6*Math.min(...w))([...e.children].map(x=>Math.max(1,R(x).width)))))return 0;return (e.dataset.part==='tab-bar'?30:0)+(pin?10:0)+(NB.test(e.dataset.part||'')||/^(nav|footer)$/i.test(e.tagName)?8:0)+(f?3:0)+(e.children.length>=3&&R(e).height<100?3:0)-R(e).height/200};
  // our own tab bar replaces one the model drew by itself
  const mine=B.querySelector('[data-part="tab-bar"]');if(mine)for(const e of cand){if(e===mine||e.contains(mine)||mine.contains(e)||!e.isConnected)continue;let row=e;while(row.children.length===1)row=row.children[0];const k=[...row.children].filter(vis);if(k.length>=3&&k.length<=6&&R(e).height<=110&&k.every(x=>R(x).width<150&&T(x.innerText||'').length<16)){e.remove()}}
  let bar=cand.filter(e=>e.isConnected&&sc(e)>2).sort((a,b)=>sc(b)-sc(a)||R(b).height-R(a).height)[0];
  if(!bar){const l=[...B.children].filter(vis).pop();if(l&&R(l).height<=200&&R(l).width>=350&&NB.test(l.dataset.part||l.tagName)&&sc(l)>2)bar=l}
  if(bar){rep.bar=T(bar.innerText).slice(0,60);let p=bar.parentElement;const cs=getComputedStyle(bar),own=nums(cs.backgroundColor);
    bar.classList.add('dz-bar');if((!own||(own.length>3&&own[3]<.05))&&cs.backgroundImage==='none')bar.classList.add('dz-nb')}
  // body -> two plain boxes: .m keeps colour and type, .dz-b keeps inner layout
  const cl=[...B.classList],keep=c=>/^(bg-|text-|font-|leading-|tracking-|antialiased)/.test(c),mc=cl.filter(keep),bc=cl.filter(c=>!keep(c)&&!SIZING.test(c)),b=document.createElement('div');b.className=['dz-b',...bc].join(' ');
  [...B.childNodes].forEach(n=>{if(n!==bar)b.append(n)});b.querySelectorAll('*').forEach(e=>{if(typeof e.className==='string'&&/(^|\s)(min-)?h-(\[8\d\dpx\]|screen|full)(\s|$)/.test(e.className)&&e.parentElement===b){e.className=e.className.replace(/(^|\s)(min-)?h-(\[8\d\dpx\]|screen|full)(?=\s|$)/g,'$1min-h-full').replace(/(^|\s)overflow-hidden(?=\s|$)/,'$1')}});
  const bs=B.getAttribute('style');B.textContent='';B.append(b);if(bar)B.append(bar);rep.mclass=mc.join(' ');rep.mstyle=(bs||'').split(';').filter(x=>/^\s*(background|color|font|line-height|letter)/.test(x)).join(';');return rep}

/* ---- what can be tapped ---- */
const BACK=/^(back|cancel|close|done|‹|<|←|⟨|❮|〈|×|✕|✖|x)$/i;
function taps(){const R=e=>e.getBoundingClientRect(),out=[],seen=new Set(),bar=document.querySelector('.dz-bar');
  const els=[...document.body.querySelectorAll('*')].filter(e=>!e.closest('svg')&&vis(e)&&!e.classList.contains('dz-b')&&!e.classList.contains('dz-st')&&!e.classList.contains('dz-bar'));
  const fill=e=>{const n=nums(getComputedStyle(e).backgroundColor);return n&&(n.length<4||n[3]>.05)?hexOf(getComputedStyle(e).backgroundColor):null};
  const add=(e,kind)=>{if(seen.has(e))return;seen.add(e);const r=R(e),t=T(e.innerText||e.value||'')||e.getAttribute('aria-label')||e.title||'';out.push({e,kind,text:t.slice(0,70),x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),bar:!!(bar&&bar.contains(e)),fill:fill(e)})};
  const glyph=t=>/^[‹›<>←→×✕✖⋯…⋮+♡♥❤☆★🔍⚙✎🔔☰≡]$/u.test(t);
  for(const e of els){const r=R(e),s=getComputedStyle(e),t=T(e.innerText||''),rd=px(s.borderTopLeftRadius),f=fill(e),bd=px(s.borderTopWidth)&&px(s.borderLeftWidth),pf=e.parentElement?fill(e.parentElement):null,k=e.children.length;
    if(r.width>=38&&r.width<=66&&r.height>=20&&r.height<=38&&rd>=r.height/2-2&&k===1&&!t){const c=R(e.firstElementChild);if(Math.abs(c.width-c.height)<3&&c.height<r.height+1){add(e,'switch');continue}}
    if(e.matches('input,textarea,select')){add(e,'field');continue}
    if(e.matches('button,a,[role=button]')){add(e,t.length<2||glyph(t)?'icon':'button');continue}
    if(r.width>=20&&r.width<=60&&r.height>=20&&r.height<=60&&((k===1&&e.firstElementChild.matches('svg')&&!t)||glyph(t))&&(r.top<130||f||bd||BACK.test(t))&&!(e.parentElement.children.length>1&&r.left>300&&/›|>/.test(t))){add(e,'icon');continue}
    if(bar&&bar.contains(e)&&e.parentElement.children.length>=3&&[...e.parentElement.children].filter(c=>R(c).height>24).length>=3&&t.length<18&&r.width>=36&&r.width<=140){add(e,'tab');continue}
    const sentence=/[.!?](\s|$)|,\s/.test(t)&&!/^\S+@/.test(t);   // not a label
    if(/^[A-Z+]{1,3}$/.test(t)&&Math.abs(r.width-r.height)<4&&rd>=r.height/2-2)continue;   // an avatar
    if(t&&!sentence&&t.length<=42&&r.height>=26&&r.height<=74&&r.width>=36&&rd>=5&&((f&&f!==pf)||bd)&&k<=3&&!e.querySelector('div div')){const rg=document.createRange();rg.selectNodeContents(e);const tr=rg.getBoundingClientRect(),left=tr.left-r.left<44&&r.right-tr.right>r.width*.3,pale=f===null||toLch(f)[0]>.85;
      const fld=pale&&r.width>150&&r.height>=38&&(left&&k<=1||/^(search|enter |type |message|email|password|promo|your |e\.g|ask)/i.test(t));add(e,fld?'field':r.width<150&&r.height<46&&e.parentElement.children.length>1&&!bar?.contains(e)?'chip':'button');continue}
    if(r.width>=270&&r.height>=38&&r.height<=120&&t&&k>=1&&k<=5){const last=[...e.querySelectorAll('*')].filter(c=>!c.closest('svg')||c.tagName==='svg').pop(),lr=last&&R(last),lt=last?T(last.innerText||last.textContent||''):'';if((/[›>❯→]$/.test(t)||(lr&&lr.right>r.right-34&&lr.width<=24&&lr.width>=5&&!lt&&last.tagName==='svg')))add(e,'row')}}
  // short accent-coloured words: See all, Change, Edit
  const pr=out.filter(o=>o.kind==='button'&&o.fill).sort((a,b)=>b.w*b.h-a.w*a.h)[0];
  for(const e of els){if(!leafText(e)||e.children.length)continue;const t=T(e.innerText||''),c=hexOf(getComputedStyle(e).color);if(!t||t.length>26||/[.!]$/.test(t)||!c||out.some(o=>o.e.contains(e)))continue;const [L,C]=toLch(norm(c));if(/^(skip|save|filters?|cancel|done|edit|see all|view all|not now|maybe later|clear all|reset|log ?out|sign ?out|sign ?up|log ?in|sign ?in|notifications)$/i.test(t)&&px(getComputedStyle(e).fontSize)<19){add(e,'link');continue}if(C>.07&&/^(see|view|show|edit|change|add|skip|forgot|sign|log|create|manage|clear|remove|apply|save|cancel|done|next|back|continue|select|use|get|learn|track|share|help|resend|try|all)\b/i.test(t))add(e,'link')}
  // repeated rows (orders, people, options) and icon-over-label shortcuts
  for(const e of els){if(e.children.length<2||e.children.length>12||(bar&&bar.contains(e)))continue;const ks=[...e.children].filter(k=>vis(k)&&T(k.innerText||''));if(ks.length<2)continue;const rs=ks.map(R);
    const rows=ks.filter((k,i)=>rs[i].width>=270&&rs[i].height>=44&&rs[i].height<=112&&k.children.length>=2&&T(k.innerText).length<90&&!/[.!?](\s|$)/.test(T(k.innerText))),same=rows.length>=2&&rows.length>=ks.length*.6&&Math.max(...rows.map(k=>R(k).height))-Math.min(...rows.map(k=>R(k).height))<26&&rows.every(k=>k.querySelector('svg,img')||/\p{Extended_Pictographic}/u.test(k.innerText)||[...k.querySelectorAll('*')].some(x=>{const q=R(x);return Math.abs(q.width-q.height)<4&&q.width>=28&&q.width<=60}));
    if(same&&!rows.some(k=>k.querySelector('input'))){rows.forEach(k=>{if(!out.some(o=>o.e===k||o.e.contains(k)))add(k,'row')})}
    if(ks.length>=3&&ks.length<=8&&ks.every((k,i)=>rs[i].width>=44&&rs[i].width<=124&&rs[i].height>=48&&rs[i].height<=120&&T(k.innerText).length<=16&&(k.querySelector('svg')||/\p{Extended_Pictographic}/u.test(k.innerText)))&&rs.every(q=>Math.abs(q.top-rs[0].top)<4))ks.forEach(k=>add(k,'action'))}
  // repeated cards
  for(const e of els){if(e.children.length<2)continue;const ks=[...e.children].filter(vis),c0=ks[0];if(ks.length<2||ks.length>8)continue;const h0=R(c0).height,same=ks.filter(k=>k.tagName===c0.tagName&&Math.abs(R(k).height-h0)<16&&Math.abs(R(k).width-R(c0).width)<16);if(same.length!==ks.length)continue;for(const k of ks){const r=R(k),s=getComputedStyle(k);if(r.width>=110&&r.height>=60&&r.height<=330&&T(k.innerText||'').length>2&&px(s.borderTopLeftRadius)>=8&&(fill(k)||px(s.borderTopWidth)||k.querySelector('svg,img')))add(k,'card')}}
  // groups where exactly one looks chosen -> a choice, not a link
  const byP=new Map();out.forEach(o=>{if(['chip','button','card','row'].includes(o.kind)&&!o.bar){const p=o.e.parentElement;(byP.get(p)||byP.set(p,[]).get(p)).push(o)}});
  for(const [p,g] of byP){if(g.length<2)continue;const look=o=>{const s=getComputedStyle(o.e);return o.kind==='row'?s.backgroundColor+s.borderTopLeftRadius:s.backgroundColor+s.borderColor+s.borderWidth},cnt={};g.forEach(o=>cnt[look(o)]=(cnt[look(o)]||0)+1);const odd=g.filter(o=>cnt[look(o)]===1);
    if(g.length===2&&odd.length===2&&Math.abs(g[0].y-g[1].y)<6&&Math.abs(g[0].w-g[1].w)<8&&!g.some(o=>/^(back|cancel|close|save|continue|next|confirm|accept|decline|pay|send|book|buy|add|skip|sign|log|get|edit|call|message|share|try|view|see|start|remove|delete)/i.test(o.text))){const st=o=>toLch(o.fill||'#ffffff');const a=st(g[0]),b=st(g[1]);g.forEach(o=>{o.kind='choice'});g[(a[1]-a[0]*.3)>=(b[1]-b[0]*.3)?0:1].on=true;continue}
    const same=g.every(o=>Math.abs(o.h-g[0].h)<8);if(same&&g.length>=3&&odd.length===1){g.forEach(o=>{o.kind='choice';o.on=o===odd[0]})}else if(same&&g.length===2&&odd.length===2&&g[0].h<46&&g[0].w<200)g.forEach(o=>o.kind='choice')}
  // drop things inside a bigger tappable thing, except switches, icons and buttons inside rows and cards
  const rank={action:2,switch:0,icon:0,field:0,link:1,button:1,chip:1,choice:1,tab:1,row:2,card:2};
  const cards=out.filter(o=>['card','row','choice','action'].includes(o.kind));
  const res=out.filter(o=>!(o.kind==='icon'&&cards.some(c=>c.e!==o.e&&c.e.contains(o.e)&&o.x<c.x+c.w-64))&&!out.some(q=>q!==o&&q.e.contains(o.e)&&(rank[q.kind]<2||rank[o.kind]===2||(o.kind==='chip'))));
  return res.sort((a,b)=>a.y-b.y||a.x-b.x)}

/* ---- all together ---- */
let prevInfo=null;
// photos from other sites would break offline and tell those sites when a prototype is opened: they become a soft picture block
function photos(){for(const e of document.body.querySelectorAll('img')){if(/^(data:|library\/|\/api\/|\/pics\/)/.test(e.getAttribute('src')||''))continue;const r=e.getBoundingClientRect(),d=document.createElement('div');d.className=e.className;d.setAttribute('role','img');d.setAttribute('aria-label',e.alt||'Picture');d.style.cssText=(e.getAttribute('style')||'')+';background:linear-gradient(135deg,var(--soft),var(--s300));display:block;'+(r.height<8?'min-height:120px;width:100%':'');e.replaceWith(d)}}
// a screen is a picture with taps: nothing in it may run code or load things from elsewhere
function safe(){for(const e of document.body.querySelectorAll('iframe,object,embed,base,form>input[type=hidden]'))e.remove();for(const e of document.body.querySelectorAll('*'))for(const a of [...e.attributes])if(/^on/i.test(a.name)||(/^(href|action|formaction|xlink:href)$/i.test(a.name)&&!a.value.startsWith('#')))e.removeAttribute(a.name)}
window.dzCompile=function(o){window.DZTOP=!!o.top;DZF=freely(o.brand);safe();photos();if(o.again){const st=document.createElement('style');st.dataset.dz=1;st.textContent=screenCss()+':root{'+cssVars(system(o.brand).t)+'}#p{position:fixed;inset:0;overflow:hidden;--st:50px;--sb:26px}';document.head.append(st)}const first=!o.again,rep=first?structure():{};if(o.icons!==false)rep.icons=dzIcons();let n=Math.max(0,...[...document.querySelectorAll('[data-i]')].map(e=>+e.dataset.i||0));
  const bt=document.querySelector('.dz-bar'),mark=e=>{if(!e.dataset.i&&!(e.closest('svg')&&e.tagName!=='svg'))e.setAttribute('data-i',++n)};(o.again?document.querySelector('.m'):document.body).querySelectorAll('*').forEach(mark);
  const info=makeMap(o.brand,o.prev),list=taps();
  const sheet=css(info.pick,o.sid,first?rep.mclass:o.prev.mclass);
  document.body.querySelectorAll('[style]').forEach(e=>{const s=e.getAttribute('style');e.setAttribute('style',s.split(/;(?![^(]*\))/).filter(x=>x.trim()).map(x=>{const j=x.indexOf(':'),p=x.slice(0,j).trim();let v=x.slice(j+1).trim();if(/radius/.test(p))v=radius(v);else if(p==='font-size'||p==='line-height')v=tsize(p,v);else if(p==='font-family')v=DZF?family(v):'inherit';else if(!/var\(--/.test(v))v=recolour(p,v,info.pick);return p+':'+v}).join(';'))});
  const shades=[];document.body.querySelectorAll('svg,svg *').forEach(e=>['fill','stroke','stop-color'].forEach(a=>{const v=e.getAttribute(a);if(v&&/^(#|rgb|white$|black$)/.test(v)){const c=recolour(a,/^rgb/.test(v)?v.replace(/\s*,\s*/g,', '):v,info.pick);if(c!==v){e.removeAttribute(a);e.style.setProperty(a,c);shades.push([e,a,v.toLowerCase(),c])}}}));
  // maps and drawings use several close greys. When they all land on one system colour the drawing disappears, so the second and later ones get a step apart
  {const by=new Map();for(const [e,a,v,c] of shades){const g=e.closest('svg'),w=g.getBoundingClientRect().width;if(w<150||!/--(surface|bg|line)C/.test(c))continue;const k=by.get(g)||by.set(g,{}).get(g),l=k[c]=k[c]||[];if(!l.includes(v))l.push(v);const n=l.indexOf(v);if(n)e.style.setProperty(a,`color-mix(in srgb, ${c}, rgb(var(--textC)) ${Math.min(22,5+n*5)}%)`)}}
  const T2=list.map(({e,...x})=>({i:+e.dataset.i,...x}));
  if(first)list.forEach(({e,kind})=>{e.setAttribute('data-k',kind)});
  const inner=(o.again?document.querySelector('.m'):document.body).innerHTML;
  return {inner,css:sheet,mclass:rep.mclass,mstyle:rep.mstyle,status:rep.status,bar:rep.bar,map:info.map,accent:info.accent,support:info.support,taps:T2,icons:rep.icons,height:document.documentElement.scrollHeight}};

window.dzTone=()=>{const e=document.elementsFromPoint(30,20).find(x=>!x.classList.contains('dz-st'));const b=e&&bgOf(e);return b&&toLch(b)[0]<.5?'light':'dark'};
/* ---- a page drawn freely: large words that do not fit their box, and room that is left over at the end. Measured, so no model is needed */
window.dzLoose=function(){const m=document.querySelector('.m'),b=m.querySelector('.dz-b'),done=[],R=e=>e.getBoundingClientRect(),C=e=>getComputedStyle(e),box=e=>{const g=document.createRange();g.selectNodeContents(e);return g.getBoundingClientRect()},lines=e=>{const g=document.createRange();g.selectNodeContents(e);return new Set([...g.getClientRects()].map(r=>Math.round(r.top/6))).size};
  const leaves=()=>[...m.querySelectorAll('*')].filter(e=>!e.closest('svg,.dz-st,[role=img]')&&vis(e)&&leafText(e)&&T(e.innerText||''));
  const roomOf=e=>{let r=R(m).right-14;for(let p=e.parentElement;p&&p!==m;p=p.parentElement){const s=C(p),q=R(p);if(/auto|scroll/.test(s.overflowX))return 1e4;if(q.width>40)r=Math.min(r,q.right-Math.max(0,px(s.paddingRight)))}return r};
  // short words in a field made for one line (days, times): smaller letters, the same for all of them, not a second line
  // full width and a margin at the side: the block would stick out of the phone, so it gets the width that is left
  for(const e of m.querySelectorAll('div,section,img,button,a,ul,table')){if(!vis(e)||e.closest('svg,.dz-st,.dz-bar')||e.parentElement.closest('[role=img]'))continue;const s=C(e),r=R(e),M=R(m),p=e.parentElement,q=R(p);if(/absolute|fixed/.test(s.position)||r.right<=M.right+1||r.left<M.left-1||q.right>M.right+1)continue;let sw=false;for(let k=p;k&&k!==m&&!k.matches('.dz-b');k=k.parentElement)if(/auto|scroll/.test(C(k).overflowX))sw=true;if(sw||/flex/.test(C(p).display)&&!C(p).flexDirection.startsWith('column')||/grid/.test(C(p).display))continue;
    const room=q.right-px(C(p).paddingRight)-Math.max(px(s.marginRight),r.left-M.left<=24?r.left-M.left:0)-r.left;if(room>120){e.style.width=Math.round(room)+'px';e.style.maxWidth='none';e.style.minWidth='0';e.style.boxSizing='border-box';done.push('inside the phone')}}
  // a map or a photo that takes the whole page leaves no room for what the page is for
  for(const e of m.querySelectorAll('[role=img]')){if(!vis(e)||e.parentElement.closest('[role=img]'))continue;const q=R(e);for(let k=e;k&&k!==m;k=k.parentElement)if(+C(k).opacity<.9&&R(k).height<q.height+40)k.style.opacity='1';if(q.height<=360||q.width<200)continue;const on=leaves().filter(x=>{const r=R(x);return r.top>=q.top&&r.bottom<=q.bottom&&!e.contains(x)}),low=Math.max(0,...on.map(x=>R(x).bottom-q.top));if(on.length>3)continue;
    const h=Math.max(300,Math.min(q.height,low+20)),cut=q.height-h;if(cut<30)continue;let k=e;for(;k.parentElement&&k.parentElement!==m&&!k.parentElement.matches('.dz-b')&&Math.abs(R(k.parentElement).height-q.height)<40;k=k.parentElement);k.style.height=Math.round(R(k).height-cut)+'px';k.style.minHeight='0';if(k!==e&&!/absolute/.test(C(e).position)&&R(e).height>h+4)e.style.height=Math.round(h)+'px';done.push('picture made smaller')}
  const short=new Map();for(const row of m.querySelectorAll('div,ul,li')){const k=[...row.children].filter(vis);if(k.length<3||row.closest('svg,.dz-st,.dz-bar,[role=img]')||!k.every(x=>leafText(x)&&!x.children.length&&T(x.innerText).length<=12))continue;const q=row.parentElement,key=q;if(!short.has(key))short.set(key,[]);short.get(key).push(k)}
  for(const rows of short.values()){let low=1e3;for(const k of rows){if(!k.some(x=>lines(x)>1&&R(x).height<px(C(x).fontSize)*2.3||x.clientWidth&&box(x).width>x.clientWidth+1))continue;let f=Math.max(...k.map(x=>px(C(x).fontSize)));for(const x of k)x.style.whiteSpace='nowrap';while(f>12&&k.some(x=>box(x).width>x.clientWidth-2)){f-=1;for(const x of k)if(px(C(x).fontSize)>f)x.style.fontSize=f+'px'}low=Math.min(low,f)}
    if(low<1e3){for(const k of rows)for(const x of k){x.style.whiteSpace='nowrap';if(px(C(x).fontSize)>low)x.style.fontSize=low+'px'}done.push('one line')}}
  // a field that is lower than what stands in it grows with it, from the inside out
  const grow=()=>{for(const e of [...m.querySelectorAll('*')].reverse()){if(e.closest('svg,.dz-st,.dz-bar,[role=img]')||e.matches('img,.dz-b')||!e.children.length||!vis(e))continue;const s=C(e);if(/auto|scroll/.test(s.overflowX+s.overflowY)||s.display==='inline')continue;
    const free1=x=>{for(let p=x;p&&p!==e;p=p.parentElement){const k=C(p);if(/absolute|fixed/.test(k.position)||p!==x&&/hidden|auto|scroll/.test(k.overflowY))return false}return true};
    const q=R(e),low=Math.max(...[...e.querySelectorAll('*')].filter(x=>vis(x)&&(leafText(x)||x.matches('svg,[role=img],img'))&&!(x.closest('svg,[role=img]')||x).contains(e)&&(x.matches('svg,[role=img],img')||!x.closest('svg,[role=img]'))&&free1(x)).map(x=>leafText(x)?box(x).bottom-Math.min(6,box(x).height*.12):R(x).bottom),0);if(low<=q.bottom+3)continue;const h=e.style.height;e.style.height='auto';if(Math.abs(R(e).height-q.height)<2){e.style.height=h;continue}e.style.minHeight=Math.round(q.height)+'px';if(/flex|grid/.test(C(e.parentElement).display))e.style.flexShrink=0;done.push('field grown')}};
  // a small line squeezed into a narrow column by what stands beside it: the row may take a second line
  for(const e of leaves()){const w=T(e.innerText),p=e.parentElement;if(px(C(e).fontSize)>17||w.length>34||w.length<5||lines(e)<3||!p||!/flex/.test(C(p).display)||C(p).flexDirection.startsWith('column')||p.closest('.dz-bar'))continue;p.style.flexWrap='wrap';p.style.rowGap='2px';p.style.height='auto';for(const k of [...p.children])if(leafText(k)&&T(k.innerText).length<=40){k.style.whiteSpace='nowrap';k.style.flex='0 1 auto';k.style.width='auto'}done.push('row may wrap')}
  for(const e of leaves()){const s=C(e),f=px(s.fontSize),w=T(e.innerText);if(f<28)continue;
    if(w.length<=12&&lines(e)>1&&!e.querySelector('br')&&!e.children.length){e.style.whiteSpace='nowrap';done.push('one line')}
    let t=box(e),r=R(e);
    if(s.display!=='inline'&&(t.width>r.width+3||t.height>r.height+3)){if(t.width>r.width+3){e.style.width='auto';e.style.maxWidth='none'}if(t.height>r.height+3)e.style.height='auto';e.style.flexShrink=0;done.push('box too small');t=box(e)}
    const room=roomOf(e),x=t.left;if(t.right>room+2&&room-x>60&&!/ /.test(w.length>12?w:'')){const k=Math.max(.45,(room-x)/t.width);e.style.fontSize=Math.floor(f*k)+'px';e.style.lineHeight='1';done.push('too wide')}}
  grow();
  // words that touch the edge of their field, or of the phone
  const pad=new Set();for(const e of leaves()){const t=box(e);let p=e;while(p!==m&&p.parentElement!==m&&p.parentElement!==b&&R(p.parentElement).height<R(m).height*.55&&!(p!==e&&((h=>h&&h!==bgOf(p.parentElement))(bgOf(p))||px(C(p).borderLeftWidth)>0)))p=p.parentElement;if(p===m||!/^(div|section|article|li|header|a|button|main|p|h1|h2|h3)$/.test(p.localName)||/absolute|fixed/.test(C(p).position))continue;
    const q=R(p),edge=q.width>R(m).width-6,l=t.left-q.left,seen=(h=>h&&h!==bgOf(p.parentElement))(bgOf(p))||px(C(p).borderLeftWidth)>0,near=t.left-R(m).left<9||(seen&&l>=0&&l<7);const far=edge&&R(m).right-t.right<6&&t.right<=R(m).right+1&&!p.querySelector('[role=img]');if((near||far)&&q.width>90&&q.height>(edge?14:28)&&!pad.has(p)){pad.add(p)}}
  for(const p of pad){const top=C(p),k=R(p).width>R(m).width-6?18:12;let host=p;if(p.closest('.dz-bar'))continue;if(p===b||p.contains(b))continue;const l=px(top.paddingLeft),r=px(top.paddingRight);host.style.boxSizing='border-box';if(l<k)host.style.paddingLeft=k+'px';if(r<k)host.style.paddingRight=k+'px';if(px(top.paddingTop)<8&&k===12){host.style.paddingTop='10px';host.style.paddingBottom='10px'}done.push('room at the sides')}
  // the last value of a row that touches the frame around the list
  for(const e of leaves()){const t=box(e);let p=e.parentElement,row=null;for(let k=0;p&&p!==m&&p!==b&&k<5;k++,p=p.parentElement){const s=C(p),q=R(p);if(!row&&/flex|grid/.test(s.display)&&q.width>200)row=p;if(px(s.borderRightWidth)>0&&q.width>200){const h=row||p;if(q.right-t.right<6&&q.right-t.right>-2&&t.left>q.left+q.width*.5&&!h.closest('.dz-bar')){h.style.boxSizing='border-box';h.style.paddingRight='12px';done.push('room at the frame')}
    if(t.left-q.left<6&&t.left-q.left>-2&&t.right<q.right-q.width*.25&&!(row||p).closest('.dz-bar')){const h=row||p;h.style.boxSizing='border-box';h.style.paddingLeft='12px';done.push('room at the frame')}break}}}
  // a back button that lies on the words beside it: the words make room
  for(const e of m.querySelectorAll('button,a,div,span')){if(!/absolute|fixed/.test(C(e).position)||!vis(e)||e.closest('.dz-bar,[role=img]')||leafText(e)||!e.querySelector('svg'))continue;const q=R(e);if(q.width>60||q.height>60||q.left-R(m).left>40||q.top-R(m).top>130)continue;
    for(const x of leaves()){const t=box(x);if(e.contains(x)||t.left>=q.right+4||t.bottom<=q.top+3||t.top>=q.bottom-3)continue;let p=x.parentElement;while(p.parentElement!==m&&R(p).width<R(m).width-60&&p.parentElement.clientHeight<90)p=p.parentElement;if(!R(p).width||p.contains(e)||R(p).height>90){x.style.display='block';x.style.paddingLeft=Math.round(q.right+12-R(x).left)+'px'}else{p.style.boxSizing='border-box';p.style.paddingLeft=Math.round(q.right+12-R(p).left)+'px'}done.push('beside the button')}}
  // the one large line without the letters of the app
  for(const e of leaves()){const s=C(e);if(px(s.fontSize)>=26&&!e.closest('[role=img],.dz-bar'))e.style.fontFamily='var(--hf,var(--font))'}
  // an icon in the colour of its field
  for(const v of m.querySelectorAll('svg')){if(!vis(v)||v.closest('[role=img],.dz-st')||!/currentColor/.test(v.getAttribute('stroke')||v.getAttribute('fill')||''))continue;const b1=bgOf(v),f=hexOf(C(v).color);if(b1&&f&&contrast(f,b1)<2.2){const g=k=>C(m).getPropertyValue('--'+k).trim(),k=['text','bg','onp','surface'].filter(k=>/^#/.test(g(k))).sort((x,y)=>contrast(g(y),b1)-contrast(g(x),b1))[0];if(k){v.style.color=`var(--${k})`;done.push('icon seen')}}}
  // a word next to a large figure must not run into it
  for(const p of new Set(leaves().map(e=>e.parentElement))){const s=C(p);if(!/flex/.test(s.display)||s.flexDirection!=='row')continue;const K=[...p.children].filter(vis);for(let i=1;i<K.length;i++){const a=box(K[i-1]),c=box(K[i]);if(a.width&&c.width&&c.left<a.right-2&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>4){p.style.gap='10px';p.style.flexWrap='wrap';done.push('ran together');break}}}
  // the last row of a list that was never finished
  for(const p of m.querySelectorAll('div,ul,section,main')){const K=[...p.children].filter(x=>vis(x)&&!/absolute|fixed/.test(C(x).position));if(K.length<4||p.closest('.dz-bar,svg,[role=img]'))continue;const z=K.at(-1),like=K.slice(0,-1).filter(x=>x.className===z.className&&x.localName===z.localName),n=x=>[...x.querySelectorAll('*'),x].filter(y=>vis(y)&&leafText(y)).length;if(like.length>=3&&z.className&&n(z)<=1&&Math.min(...like.map(n))>=2&&!z.querySelector('button,img,input')){z.remove();done.push('unfinished row')}}
  // neighbours in a row keep a little distance
  for(const p of new Set([...m.querySelectorAll('div,li,button,a')])){const s=C(p);if(!/flex/.test(s.display)||s.flexDirection!=='row'||!vis(p)||p.closest('.dz-bar,.dz-st,svg,[role=img]')||px(s.columnGap)>=6)continue;const K=[...p.children].filter(x=>vis(x)&&!/absolute|fixed/.test(C(x).position)&&(T(x.innerText||'')||x.matches('svg')||x.querySelector('svg')));if(K.length<2)continue;
    const ed=(x,k)=>{const L=[...x.querySelectorAll('*'),x].filter(y=>vis(y)&&leafText(y)),f=bgOf(x)!==bgOf(p)||x.matches('svg')||px(C(x).borderLeftWidth)>0;return f||!L.length?R(x)[k]:k==='left'?Math.min(...L.map(y=>box(y).left)):Math.max(...L.map(y=>box(y).right))};
    let hit=false;for(let i=1;i<K.length;i++){const a=R(K[i-1]),c=R(K[i]);if(Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)<6)continue;const g=ed(K[i],'left')-ed(K[i-1],'right');if(g<5&&g>-3&&R(K[i-1]).width+R(K[i]).width>60&&!(C(K[i-1]).borderLeftWidth!=='0px'&&C(K[i]).borderLeftWidth!=='0px'))hit=true}
    if(hit){p.style.columnGap='10px';done.push('room between')}}
  // a button that lies on top of the content goes to its end; one that lies free at the bottom is where the room ends
  const loose=[...m.querySelectorAll('*')].filter(e=>/absolute|fixed/.test(C(e).position)&&vis(e)&&!e.closest('.dz-bar,.dz-st,svg,[role=img]')&&R(e).width>120&&(e.matches('button,a')||e.querySelector('button,a'))&&R(e).top-R(m).top>300&&!e.parentElement.closest('.dz-loose'));let floor=1e9;
  for(const e of loose){const q=R(e),hit=leaves().some(x=>!e.contains(x)&&!x.contains(e)&&(t=>t.bottom>q.top+2&&t.top<q.bottom-2&&t.right>q.left&&t.left<q.right)(box(x)));if(hit){const w=q.width,p=e.parentElement;e.style.position='relative';e.style.inset='auto';e.style.transform='none';e.style.marginTop='20px';e.style.flexShrink=0;if(w>240&&e.matches('button,a')){e.style.width='100%'}p.append(e);done.push('button freed')}else floor=Math.min(floor,q.top)}
  grow();
  // room left over at the end goes between the blocks
  const bar=m.querySelector('.dz-bar'),end=Math.min(floor,bar?R(bar).top:R(m).bottom)-R(m).top,top=R(m).top;let F=b;while(F){const K=[...F.children].filter(x=>vis(x)&&!x.matches('.dz-st')&&!/absolute|fixed/.test(C(x).position));const big=K.find(x=>R(x).height>R(b).height*.7);if(K.length>=3&&!big||!K.length){break}F=big||(K.length===1?K[0]:null)}
  if(F&&/block|flex/.test(C(F).display)&&!(C(F).display==='flex'&&C(F).flexDirection==='row')){const K=[...F.children].filter(x=>vis(x)&&!x.matches('.dz-st')&&!/absolute|fixed/.test(C(x).position)),low=!K.length?0:Math.max(...[...K.at(-1).querySelectorAll('*'),K.at(-1)].filter(vis).map(x=>R(x).bottom),0)-top,left=end-20-low,n=K.length-1;if(left>24&&n>0&&low>end*.55&&low<end){const add=Math.min(26,left/n);K.slice(1).forEach(x=>{x.style.marginTop=px(C(x).marginTop)+add+'px'});done.push('room spread')}}
  return {html:document.querySelector('.scr').innerHTML,done}};
/* parts of a finished page alone, with only the rules they need: for the page of the design system. want: name -> [tag, its words] */
window.dzPieces=function(want){const m=document.querySelector('.m'),out={},clean=t=>t.replace(/\s+/g,'').toLowerCase(),all=[...m.querySelectorAll('*')].filter(e=>!e.closest('svg'));
  const rules=[];for(const s of document.querySelectorAll('.scr style'))for(const r of s.sheet.cssRules)if(r.type===1)rules.push(r);
  for(const k in want){const [tag,w]=want[k],e=all.find(e=>e.localName===tag&&clean(e.textContent)===clean(w)&&vis(e));if(!e)continue;const E=[e,...e.querySelectorAll('*')],css=rules.filter(r=>r.selectorText&&(/^\[data-m[^\]]*\]( \*)?$/.test(r.selectorText.split(',')[0])||E.some(x=>{try{return x.matches(r.selectorText.replace(/::?(before|after|placeholder)/g,''))}catch{return false}}))).map(r=>r.cssText).join('');
    const c=e.cloneNode(true);[c,...c.querySelectorAll('*')].forEach(x=>[...x.attributes].forEach(a=>/^data-/.test(a.name)&&x.removeAttribute(a.name)));const r=e.getBoundingClientRect(),wide=r.width>300;if(css.length+c.outerHTML.length<9000)out[k]=`<style>${css}</style><div class="m ${m.className.replace(/\bm\b/,'').trim()}" data-m="${m.dataset.m}" style="padding:14px ${wide?0:16}px">${c.outerHTML}</div>`}
  return out};
/* how far down the page goes, 0 to 1 of the room above the bar at the bottom, and its largest letters */
window.dzDepth=function(){const m=document.querySelector('.m'),R=e=>e.getBoundingClientRect(),bar=m.querySelector('.dz-bar'),end=bar?R(bar).top:R(m).bottom,E=[...m.querySelectorAll('*')].filter(e=>vis(e)&&!e.closest('.dz-bar,.dz-st')&&(leafText(e)||e.matches('svg,img,[role=img]')));const Y=E.map(e=>[R(e).top-R(m).top,R(e).bottom-R(m).top]).filter(a=>a[1]>0&&a[0]<844).sort((a,b)=>a[0]-b[0]);const pic=()=>Math.max(0,...[...m.querySelectorAll('[role=img],img')].filter(e=>vis(e)&&R(e).width>200).map(e=>{const q=R(e),on=E.filter(x=>leafText(x)&&!e.contains(x)&&R(x).top>=q.top&&R(x).bottom<=q.bottom).length;return on>3?0:Math.max(0,Math.min(q.bottom,end)-Math.max(q.top,R(m).top))/end}));let at=54,hole=0;for(const [a,z] of Y){hole=Math.max(hole,a-at);at=Math.max(at,z)}return {hole:Math.round(hole),full:E.length?Math.min(1,Math.max(...E.map(e=>R(e).bottom))/Math.max(200,end)):0,words:E.filter(leafText).length,first:E.filter(e=>leafText(e)&&R(e).top>=R(m).top&&R(e).bottom<=end+2).length,pic:pic(),big:Math.max(0,...E.filter(leafText).map(e=>px(getComputedStyle(e).fontSize)))}};
/* ---- contrast after matching: repair what the new colours broke ---- */
window.dzContrast=function(fix){const out=[],m=document.querySelector('.m');for(const e of m.querySelectorAll('*')){if(!leafText(e)||e.closest('svg,.dz-st')||!vis(e))continue;const s=getComputedStyle(e),b=bgOf(e),f=hexOf(s.color);if(!b||!f)continue;const big=px(s.fontSize)>=18||(px(s.fontSize)>=14&&+s.fontWeight>=700),need=big?(DZF?4:3):4.5,c=contrast(f,b);if(c>=need-.05)continue;
    const g=k=>{const v=getComputedStyle(m).getPropertyValue('--'+k).trim();return /^#/.test(v)?v:null};let k=(/^var\(--/.test(e.style.color)?['text','p900','p50','onp','u50']:['muted','link','onsoft','text','onp','u50','p50']).find(k=>g(k)&&contrast(g(k),b)>=need);if(!k)k=['text','onp','n50','n900'].filter(g).sort((x,y)=>contrast(g(y),b)-contrast(g(x),b))[0];
    out.push({i:e.dataset.i,text:T(e.innerText).slice(0,30),was:+c.toFixed(2),to:k});if(fix&&k)e.style.color=`var(--${k})`}
  return out}

/* ---- repairs that need no model: measured in the finished screen, written as inline styles */
window.dzPolish=function(){const m=document.querySelector('.m'),done=[],zoom=1,els=()=>[...m.querySelectorAll('*')].filter(e=>!e.closest('svg,.dz-st')&&vis(e)),R=e=>e.getBoundingClientRect(),log=(k,e)=>done.push([k,e.dataset.i]);
  const text=e=>(e.innerText||'').trim().length>0;
  // 1. a fixed height that cuts its own text
  for(const e of els()){if(!text(e)||e.matches('.m,.dz-b'))continue;const s=getComputedStyle(e),h=R(e).height;if(!/hidden|clip/.test(s.overflowY)||h<14||h>400||/auto|scroll/.test(s.overflowX))continue;
    const last=Math.max(...[...e.querySelectorAll('*')].filter(x=>vis(x)&&leafText(x)&&getComputedStyle(x).position!=='absolute').map(x=>R(x).bottom),0);if(last>R(e).bottom+3){e.style.height='auto';e.style.maxHeight='none';e.style.minHeight=Math.round(h)+'px';log('text was cut',e)}}
  // 2. a fixed height whose text runs out of the box and over the next one
  for(const e of els()){const s=getComputedStyle(e);if(s.position==='absolute'||!text(e)||e.matches('.m,.dz-b,.dz-bar'))continue;const r=R(e);if(r.height<20||r.height>300)continue;const kids=[...e.children].filter(x=>vis(x)&&getComputedStyle(x).position!=='absolute'&&text(x));const b=Math.max(...kids.map(x=>R(x).bottom),0),t=Math.min(...kids.map(x=>R(x).top),1e9);if(kids.length&&(b>r.bottom+6&&e.nextElementSibling&&vis(e.nextElementSibling)||t<r.top-2&&b>r.bottom+2)&&/block|flex|grid/.test(s.display)){e.style.height='auto';e.style.minHeight=Math.round(r.height)+'px';log('content ran out of its box',e)}}
  // 3. cards that touch: same parent, both with their own background or border and round corners
  const card=e=>{const s=getComputedStyle(e),r=R(e);return r.width>=140&&r.height>=36&&px(s.borderTopLeftRadius)>=8&&px(s.borderBottomLeftRadius)>=8&&(px(s.borderTopWidth)>0||s.boxShadow!=='none'||(nums(s.backgroundColor)||[0,0,0,0])[3]!==0)};
  const cards=els().filter(card).sort((a,b)=>R(a).top-R(b).top);for(let i=0;i<cards.length;i++)for(let j=i+1;j<cards.length;j++){const x=cards[i],y=cards[j];if(x.contains(y)||y.contains(x))continue;const a=R(x),b=R(y),g=b.top-a.bottom;if(Math.abs(a.left-b.left)>2||Math.abs(a.width-b.width)>4||g>=4||g<-4)continue;
    let p=x.parentElement;while(!p.contains(y))p=p.parentElement;let q=y;while(q.parentElement!==p)q=q.parentElement;if(getComputedStyle(q).position==='absolute')continue;q.style.marginTop=px(getComputedStyle(q).marginTop)+10+'px';log('cards touched',q)}
  // 3b. blocks placed by hand on top of each other: move the lower one down
  for(const p of [m.querySelector('.dz-b'),...els()]){if(!p||p.closest('.dz-bar'))continue;const k=[...p.children].filter(x=>vis(x)&&getComputedStyle(x).position==='absolute'&&R(x).width>=300&&text(x)&&R(x).height<340).sort((a,b)=>R(a).top-R(b).top);let low=0,was=-1e9;for(const e of k){let r=R(e);const top0=r.top;const inner=[...e.children].filter(vis),last=Math.max(r.bottom,...inner.map(x=>R(x).bottom));if(low&&top0<low-2&&top0>was+12){e.style.top=Math.round(e.offsetTop+low-r.top+10)+'px';e.style.bottom='auto';log('blocks overlapped',e);r=R(e)}low=Math.max(low,Math.max(R(e).bottom,...inner.map(x=>R(x).bottom)));was=top0}
    if(k.length&&low>R(p).bottom){p.style.minHeight=Math.ceil(low-R(p).top+16)+'px'}}
  // 4. wider than the phone
  for(const e of els()){const r=R(e),s=getComputedStyle(e);if(s.position==='absolute'||r.width<=391||e.closest('[style*="overflow"]'))continue;let q=e.parentElement,sc=false;while(q&&q!==m){if(/auto|scroll/.test(getComputedStyle(q).overflowX)){sc=true;break}q=q.parentElement}if(!sc&&r.width<900){e.style.maxWidth='100%';log('too wide',e)}}
  // 4a. a wide button that is larger than the padded box around it sits off centre
  for(const e of els()){const r=R(e),p=e.parentElement;if(r.width<240||r.height>70||!p||p.matches('.m'))continue;const q=R(p),s=getComputedStyle(p),room=q.right-px(s.paddingRight);if(px(s.paddingRight)>=8&&r.right>room+3&&getComputedStyle(e).position!=='absolute'&&r.width<392){e.style.width='100%';e.style.maxWidth='100%';log('wider than its box',e)}}
  // 4d. text that wraps out of a small label
  for(const e of els()){if(e.children.length||!text(e))continue;const r=R(e),s=getComputedStyle(e);if(r.height<18||r.height>60||(nums(s.backgroundColor)||[0,0,0,0])[3]===0)continue;const g=document.createRange();g.selectNodeContents(e);const q=g.getBoundingClientRect();if(q.height>r.height+4&&s.overflowY==='visible'){e.style.height='auto';e.style.minHeight=Math.round(r.height)+'px';e.style.paddingBlock='6px';e.style.borderRadius='14px';e.style.textAlign='center';if(s.position==='absolute'&&r.width<180){e.style.left='50%';e.style.right='auto';e.style.width='max-content';e.style.maxWidth='80%';e.style.transform='translateX(-50%)'}log('text ran out of its label',e)}}
  // 4e. a frame that is exactly as high as what stands in it gets room above and below
  for(const e of els()){const s=getComputedStyle(e),r=R(e);if(s.position==='absolute'||e.closest('.dz-bar,.dz-st,button,[data-k=button]')||r.width<90||r.height<40||r.height>140||!(px(s.borderTopWidth)>=1&&px(s.borderBottomWidth)>=1)||/inline/.test(s.display)||/auto|scroll|hidden/.test(s.overflowY))continue;
    const k=[...e.querySelectorAll('*')].filter(x=>vis(x)&&!x.closest('svg')&&(text(x)&&!x.children.length||x.children.length&&px(getComputedStyle(x).borderTopWidth)>=1)&&getComputedStyle(x).position!=='absolute'),t=Math.min(...k.map(x=>R(x).top)),b=Math.max(...k.map(x=>R(x).bottom));if(k.length<2||t-r.top>6||r.bottom-b>6)continue;e.style.boxSizing='border-box';e.style.height='auto';e.style.minHeight=Math.round(r.height)+'px';e.style.paddingBlock=r.width<200?'8px':'12px';log('no room in its frame',e)}
  // 4c. a label and its value glued together
  for(const e of els()){const k=[...e.children].filter(x=>vis(x)&&!x.children.length&&text(x));if(k.length!==2||e.children.length!==2||[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim()))continue;const a=R(k[0]),b=R(k[1]);if(Math.abs(a.top-b.top)>8||b.left-a.right>2.5||b.left<a.left+4)continue;const s=getComputedStyle(e);
    if(/flex/.test(s.display)&&!s.flexDirection.startsWith('column')&&R(e).width>a.width+b.width+16){e.style.justifyContent='space-between';e.style.gap='8px'}else k[1].style.marginLeft='8px';const p=e.parentElement,ps=getComputedStyle(p);if(/flex/.test(ps.display)&&!ps.flexDirection.startsWith('column')&&p.lastElementChild===e&&R(p).width>260&&R(e).width<R(p).width*.8){e.style.flex='1';e.style.display='flex';e.style.justifyContent='space-between'}log('label and value were glued',e)}
  // 4b. a row of small chips that runs past the edge becomes a row you can swipe
  for(const e of els()){const s=getComputedStyle(e),k=[...e.children].filter(vis);if(!/flex/.test(s.display)||s.flexDirection.startsWith('column')||s.flexWrap!=='nowrap'||k.length<3||/auto|scroll/.test(s.overflowX)||e.closest('.dz-bar'))continue;const right=Math.max(...k.map(x=>R(x).right));if(right<392||k.some(x=>R(x).height>200||getComputedStyle(x).position==='absolute')||Math.max(...k.map(x=>R(x).top))-Math.min(...k.map(x=>R(x).top))>12)continue;
    e.style.overflowX='auto';e.style.scrollbarWidth='none';e.style.maxWidth='100%';k.forEach(x=>x.style.flexShrink='0');log('row ran past the edge',e)}
  // 5. short text stuck to the left edge of its own box: it was meant to be centred
  for(const e of els()){const s=getComputedStyle(e),r=R(e);if(r.width<34||r.width>260||r.height<28||r.height>90||px(s.paddingLeft)>3||e.matches('.dz-b,.dz-bar'))continue;const box=px(s.borderLeftWidth)>0||(px(s.borderTopLeftRadius)>=6&&(nums(s.backgroundColor)||[0,0,0,0])[3]!==0);if(!box||e.querySelector('svg,img,input')||e.innerText.trim().length>28)continue;
    const g=document.createRange();g.selectNodeContents(e);const q=[...g.getClientRects()].filter(x=>x.width>1&&x.width<r.width-2);if(!q.length)continue;const L=Math.min(...q.map(x=>x.left)),Rr=Math.max(...q.map(x=>x.right));if(L-r.left<4&&r.right-Rr>10){e.style.textAlign='center';if(/flex/.test(s.display))e.style[s.flexDirection.startsWith('column')?'alignItems':'justifyContent']='center';log('text was not centred',e)}}
  // 6. a bottom bar in the main colour hides the button on it: the bar becomes plain and the button carries the colour
  {const pr=document.createElement('i');pr.style.cssText='position:absolute;background:rgb(var(--primaryC))';m.append(pr);const P=nums(getComputedStyle(pr).backgroundColor),near=c=>c&&(c.length<4||c[3]>.5)&&Math.abs(c[0]-P[0])+Math.abs(c[1]-P[1])+Math.abs(c[2]-P[2])<40;pr.remove();
    for(const e of m.querySelectorAll('*')){if(!e.matches('.dz-bar')){const r=R(e);if(getComputedStyle(e).position!=='absolute'||r.width<380||r.height<60||r.height>140||r.top<560)continue}if(!near(nums(getComputedStyle(e).backgroundColor)))continue;const b=[...e.querySelectorAll('button,[role=button],div')].filter(x=>R(x).width>=200&&R(x).height>=40&&R(x).height<=66&&(nums(getComputedStyle(x).backgroundColor)||[0,0,0,0])[3]!==0);if(b.length!==1)continue;
      e.style.background='rgb(var(--surfaceC))';e.style.borderColor='rgb(var(--lineC))';e.style.color='rgb(var(--textC))';b[0].style.background='rgb(var(--primaryC))';b[0].style.color='rgb(var(--onpC))';log('button was hidden on its bar',e)}}
  // last: a page that begins with a picture has no strip for the clock. Words and buttons pinned near its top go below the clock, the picture stays behind it
  const body=m.querySelector('.dz-b'),st0=px(getComputedStyle(m).getPropertyValue('--st'))||50;if(body&&!m.matches('.kit')&&!m.querySelector('.dz-st')){const top=R(m).top,Z=new Map();
    for(const e of body.querySelectorAll('*')){if(e.closest('[role=img],.dz-bar')||e.parentElement.closest('svg')||!vis(e)||!(leafText(e)&&text(e)||e.matches('button')||e.matches('svg')&&R(e).width<=44))continue;let q=R(e);if(leafText(e)&&!e.matches('button')){const g=document.createRange();g.selectNodeContents(e);q=g.getBoundingClientRect()}const y=q.top-top;if(!q.width||y>=st0-3||q.bottom-top<4)continue;
      let a=e;while(a!==body&&!/absolute|fixed/.test(getComputedStyle(a).position))a=a.parentElement;if(a===body){a=e;while(a.parentElement!==body)a=a.parentElement}Z.set(a,Math.min(y,Z.get(a)??1e9))}
    for(const [a,y] of Z){if([...Z.keys()].some(b=>b!==a&&b.contains(a)))continue;const s=getComputedStyle(a),d=Math.round(st0+6-y),h=R(a).height;if(/absolute|fixed/.test(s.position)&&h<R(a.offsetParent||body).height*.7)a.style.marginTop=Math.round(px(s.marginTop)+d)+'px';else{a.style.paddingTop=Math.round(px(s.paddingTop)+d)+'px';if(!/absolute|fixed/.test(s.position)&&R(a).height<h+d-3)a.style.height=Math.round(h+d)+'px'}log('stood behind the clock',a)}}
  return done};
/* text whose middle is hidden under something else that is not the fixed bar */
window.dzCovered=function(){
  // the empty air around large letters hides nothing: only a filled box, a picture, or letters that really touch
  const hides=(h,e,r)=>{if(h.closest('svg,img,[role=img]'))return true;for(let k=h;k&&!k.contains(e);k=k.parentElement){const s=getComputedStyle(k),c=(s.backgroundColor.match(/[\d.]+/g)||[]).map(Number);if(s.backgroundImage!=='none'||c.length&&(c.length<4||c[3]>.3))return true}
    if(!leafText(h))return false;const g=document.createRange();g.selectNodeContents(h);const t=g.getBoundingClientRect(),air=Math.max(0,(t.height-parseFloat(getComputedStyle(h).fontSize)*.78)/2);return Math.min(t.bottom-air,r.bottom-3)-Math.max(t.top+air,r.top+3)>1&&Math.min(t.right,r.right)-Math.max(t.left,r.left)>3};
  const m=document.querySelector('.m'),b=m.querySelector('.dz-b'),out=[];if(b)b.scrollTop=0;for(const e of m.querySelectorAll('*')){if(!leafText(e)||e.closest('svg,.dz-st,.dz-bar')||!vis(e))continue;const g=document.createRange();g.selectNodeContents(e);const r=g.getBoundingClientRect();if(r.width<8||r.bottom<50||r.top>740)continue;let n=0;for(const q of [.15,.3,.5,.7,.85]){const x=r.left+r.width*q,y=r.top+r.height/2;if(x<0||x>389)continue;const h=document.elementFromPoint(x,y);if(h&&!e.contains(h)&&!h.contains(e)&&!h.closest('.dz-bar,.dz-st')&&hides(h,e,r))n++}if(n)out.push(e.innerText.trim().slice(0,40))}return out}
// words that stand on a photo: the photo gets a dark veil and the words become white. -> the page again, or null when no words stand on one
window.dzOver=function(){const m=document.querySelector('.m'),R=e=>e.getBoundingClientRect();let n=0;
  const L=[...m.querySelectorAll('*')].filter(e=>vis(e)&&leafText(e)&&!e.closest('svg,.dz-st,.dz-bar,[role=img]'));
  for(const p of m.querySelectorAll('[data-ph]')){const q=R(p);if(q.height<36||q.width<90||!p.querySelector('img'))continue;
    const on=L.filter(e=>{const g=document.createRange();g.selectNodeContents(e);const r=g.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2;if(x<q.left||x>q.right||y<q.top||y>q.bottom||e.contains(p))return false;
      for(let k=e;k&&!k.contains(p);k=k.parentElement){const c=(getComputedStyle(k).backgroundColor.match(/[\d.]+/g)||[]).map(Number);if(c.length&&(c.length<4||c[3]>.5))return false}return true});
    if(!on.length)continue;const v=document.createElement('div');v.style.cssText='position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.5),rgba(0,0,0,.42))';p.append(v);for(const e of on){e.style.color='#ffffff';n++}}
  return n?document.querySelector('.scr').innerHTML:null};
// ---- what stands on the page, as numbered lines. The agent points at a line and code does the rest. within: ids, only these elements and what is in them
const picE=e=>e.matches('img,[role=img],[data-ph]'),lineE=e=>/flex/.test(getComputedStyle(e).display)&&!/column/.test(getComputedStyle(e).flexDirection);
const fillE=e=>{const s=getComputedStyle(e),n=nums(s.backgroundColor);return s.backgroundImage!=='none'||!!(n&&(n.length<4||n[3]>.04))},boxE=e=>{const s=getComputedStyle(e);return fillE(e)||s.boxShadow!=='none'||['Top','Left','Right','Bottom'].every(k=>px(s['border'+k+'Width'])>0&&(nums(s['border'+k+'Color'])||[0,0,0,1])[3]!==0)};
const seenK=e=>[...e.children].filter(x=>x.localName!=='style'&&x.dataset.i&&!x.matches('.dz-st')&&vis(x));
window.dzOutline=function(within){const m=document.querySelector('.m'),b=m.querySelector('.dz-b')||m,R=e=>e.getBoundingClientRect(),L=[];b.scrollTop=0;
  const say=e=>T(e.innerText||'').slice(0,90),icon=e=>e.dataset.icon||(e.getAttribute('class')||'').match(/lucide-([\w-]+)/)?.[1]||'';
  const walk=(e,d,row)=>{if(L.length>150)return;const r=R(e),o={i:e.dataset.i,d,x:Math.round(r.left),y:Math.round(r.top),w:Math.round(r.width),h:Math.round(r.height),row};
    if(e.localName==='svg'){L.push({...o,k:r.width<=56?'icon':'drawing',icon:icon(e)});return}
    if(picE(e)){L.push({...o,k:'photo',t:(e.getAttribute('aria-label')||e.dataset.ph||e.alt||'').slice(0,50)});return}
    const K=seenK(e),t=say(e),btn=e.matches('button,a,[role=button]')||e.dataset.go!==undefined||e.dataset.miss!==undefined,small=r.height<=76&&t.length<=40,own=leafText(e);
    if(!K.length||own&&K.every(x=>/^(span|b|i|em|strong|small|br|svg)$/.test(x.localName))){if(!t&&!K.length){if(boxE(e)&&r.width>6&&r.height>1)L.push({...o,k:r.height<4?'line':'shape'});return}
      L.push({...o,k:btn&&boxE(e)&&small?'button':'text',t,size:Math.round(px(getComputedStyle(e).fontSize))});for(const x of K)if(x.localName==='svg')walk(x,d+1,true);return}
    if(K.length===1&&!boxE(e)&&!btn&&!(within||[]).includes(e.dataset.i)){walk(K[0],d,row);return}
    const line=lineE(e);L.push({...o,k:btn&&boxE(e)&&small?'button':line?'row':/grid/.test(getComputedStyle(e).display)?'grid':'block',t,n:K.length,fill:fillE(e)});for(const x of K)walk(x,d+1,line)};
  const S=(within||[]).map(i=>m.querySelector(`[data-i="${CSS.escape(String(i))}"]`)).filter(Boolean);let root=b;for(let K=seenK(root);K.length===1&&!leafText(root)&&K[0].localName!=='svg'&&!picE(K[0])&&seenK(K[0]).length;K=seenK(root))root=K[0];
  if(S.length)S.forEach(e=>walk(e,0,lineE(e.parentElement)));else{seenK(root).forEach(e=>walk(e,0,lineE(root)));const f=m.querySelector('.dz-bar');if(f&&!f.matches('[data-part="tab-bar"]')&&!f.querySelector('[data-part="tab-bar"]'))walk(f,0,false)}
  // where something new goes that belongs to the very top: inside a coloured head, not above it
  let top=seenK(root)[0]||null;for(;top&&fillE(top)&&R(top).width>=380&&R(top).top<=64&&!lineE(top);){const K=seenK(top);if(!K.length||K[0].localName==='svg'||picE(K[0]))break;top=K[0]}
  const E={},G=[];for(const e of m.querySelectorAll('.dz-b *'))if(vis(e)&&leafText(e)&&!e.closest('svg,.dz-bar')){const x=Math.round(R(e).left);if(x>=8&&x<=64)E[x]=(E[x]||0)+1}
  const K=seenK(root);for(let i=1;i<K.length;i++){const g=Math.round(R(K[i]).top-R(K[i-1]).bottom);if(g>=4&&g<=48)G.push(g)}G.sort((a,b)=>a-b);
  const nav=m.querySelector('[data-part="tab-bar"]')||m.querySelector('.dz-bar [data-to]')?.closest('.dz-bar');
  const btn=[...m.querySelectorAll('button,a,[role=button],[data-go],[data-miss]')].filter(e=>vis(e)&&fillE(e)&&!e.closest('[data-part="tab-bar"]')&&R(e).height>=30&&R(e).height<=76&&R(e).width>60&&say(e)).map(e=>px(getComputedStyle(e).borderRadius)).sort((a,b)=>a-b);
  return {L,top:top&&top.dataset.i,edge:+(Object.entries(E).sort((a,b)=>b[1]-a[1]||a[0]-b[0])[0]||[20])[0],gap:G.length?G[G.length>>1]:16,nav:nav?[...nav.querySelectorAll('[data-to]')].map(e=>T(e.innerText||'')||e.getAttribute('aria-label')||''):[],r:btn.length?btn[btn.length>>1]:null}};
// a new part takes its place: the same edge as the rest of the page, and air above and below. -> the page and how the part stands
window.dzSeat=function(ids,o){const m=document.querySelector('.m'),R=e=>e.getBoundingClientRect(),out=[];const b=m.querySelector('.dz-b');if(b)b.scrollTop=0;
  for(const id of ids){const e=m.querySelector(`[data-i="${id}"]`);if(!e){out.push({id,gone:true});continue}const p=e.parentElement,P=R(p),row=lineE(p);
    for(const x of [e,...e.querySelectorAll('*')])if(/fixed|sticky/.test(getComputedStyle(x).position)||x===e&&getComputedStyle(x).position==='absolute')x.style.position='relative';
    if(e.localName!=='svg'&&!row&&!o.keep){
      const inside=[...e.querySelectorAll('*')].filter(x=>vis(x)&&(leafText(x)||boxE(x)||x.localName==='svg')&&!x.parentElement.closest('svg')),whole=boxE(e),r=R(e),left=whole?r.left:Math.min(r.right,...inside.map(x=>R(x).left)),bleed=[...e.querySelectorAll('*')].some(x=>boxE(x)&&R(x).width>=386);
      if(P.width>=386&&left-P.left<o.edge-3&&!(bleed&&!whole)){if(whole){e.style.marginLeft=e.style.marginRight=o.edge+'px';e.style.width='auto';e.style.maxWidth=`calc(100% - ${2*o.edge}px)`;if(/flex/.test(getComputedStyle(p).display))e.style.alignSelf='stretch'}else{const c=getComputedStyle(e);e.style.boxSizing='border-box';e.style.paddingLeft=Math.max(0,o.edge-(left-P.left)+px(c.paddingLeft))+'px';if(px(c.paddingRight)<o.edge)e.style.paddingRight=o.edge+'px'}}
      const sib=(k)=>{let x=e[k];while(x&&(!vis(x)||x.localName==='style'))x=x[k];return x},before=sib('previousElementSibling'),after=sib('nextElementSibling'),want=Math.min(o.gap,24);
      const air=(a,b)=>R(b).top-R(a).bottom;if(before&&air(before,e)<want-4){const st=before.matches('.dz-st');e.style.marginTop=Math.round(px(getComputedStyle(e).marginTop)+(st?Math.min(want,12):want)-air(before,e))+'px'}
      if(after&&!fillE(after)&&air(e,after)<want-4)e.style.marginBottom=Math.round(px(getComputedStyle(e).marginBottom)+want-air(e,after))+'px'}
    const r=R(e),q=R(p);out.push({id,x:r.left,y:r.top,w:r.width,h:r.height,wide:e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).overflowX==='visible'||r.right>391||r.left<-1||[...e.querySelectorAll('*')].some(x=>{if(!vis(x)||x.closest('svg')!==null&&x.localName!=='svg')return false;let k=x.parentElement;for(;k&&k!==m;k=k.parentElement)if(/auto|scroll|hidden/.test(getComputedStyle(k).overflowX)&&k!==b)return false;return R(x).right>392}),cut:r.bottom>q.bottom+2&&/hidden/.test(getComputedStyle(p).overflowY),text:T(e.innerText||''),part:e.outerHTML})}
  return out};
// a drawn part -> HTML that needs no style sheet: every look that differs from a bare element stands on the element itself, the app's colours by name. So it can live in the library
window.dzFlat=function(id,o){const root=document.querySelector(`.m [data-i="${id}"]`);if(!root)return null;
  const probe=document.createElement('div');probe.style.cssText='all:initial';document.body.append(probe);const zero=probe.computedStyleMap(),V=(m,k)=>{try{return String(m.get(k)??'')}catch(e){return ''}};
  const hex=c=>{const m=/rgba?\(([\d.]+)[, ]+([\d.]+)[, ]+([\d.]+)(?:[,/ ]+([\d.]+))?\)/.exec(c);return m?[...m.slice(1,4).map(x=>Math.round(+x)),m[4]===undefined?1:+m[4]]:null},near=(a,b)=>Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])+Math.abs(a[2]-b[2])<=6;
  const T=Object.entries(o.colors).map(([k,v])=>{const n=parseInt(v.slice(1),16);return [k,[n>>16,n>>8&255,n&255]]}),col=(c,kind)=>{const h=hex(c);if(!h)return c;if(!h[3])return 'transparent';if(h[3]<1)return c;const L=T.filter(x=>near(x[1],h)),pick=(kind==='text'?['text','muted','onp','primary']:kind==='line'?['line','text','muted']:['surface','primary','soft','text']);const f=pick.map(k=>L.find(x=>x[0]===k)).find(Boolean)||L[0];return f?`var(--${f[0]})`:c};
  const IN=['font-size','font-weight','line-height','letter-spacing','text-transform','font-style','text-align','white-space','font-variant-numeric'],OWN=['flex-direction','flex-wrap','flex-grow','flex-shrink','flex-basis','align-items','align-self','align-content','justify-content','justify-items','justify-self','place-self','grid-template-columns','grid-template-rows','grid-column-start','grid-column-end','grid-row-start','grid-row-end','order','width','height','min-width','min-height','max-width','max-height','aspect-ratio','opacity','overflow-x','overflow-y','transform','rotate','translate','scale','text-decoration-line','text-overflow','box-shadow','mask-image','clip-path','-webkit-line-clamp'];
  const four=(m,a,b='')=>{const L=['top','right','bottom','left'].map(s=>V(m,`${a}-${s}${b}`));return L.every(x=>x===L[0])?L[0]:L[0]===L[2]&&L[1]===L[3]?`${L[0]} ${L[1]}`:L.join(' ')};
  const fam=f=>o.head&&f.split(',')[0].replace(/["']/g,'').trim().toLowerCase()===o.head.toLowerCase();
  const go=(e,top)=>{const s=[],svg=e.namespaceURI==='http://www.w3.org/2000/svg',in1=svg&&e.localName!=='svg',m=e.computedStyleMap(),c=getComputedStyle(e),P=top?null:e.parentElement.computedStyleMap(),pc=top?null:getComputedStyle(e.parentElement),add=(k,v)=>v&&s.push(`${k}:${v}`);
    if(in1){for(const k of ['fill','stroke'])if(e.className?.baseVal||e.style[k])add(k,hex(c[k])?col(c[k]):c[k]);const w=V(m,'stroke-width');if(e.className?.baseVal&&w!=='1px')add('stroke-width',w)}
    else{
      const d=c.display,abs=/absolute|fixed|sticky/.test(c.position);if(d!==({div:'block',p:'block',span:'inline',b:'inline',i:'inline',strong:'inline',em:'inline'})[e.localName]||svg)add('display',d);
      if(abs||c.position==='relative'&&!top){add('position',abs?'absolute':'relative');if(abs)for(const k of ['top','right','bottom','left']){const v=V(m,k);if(v&&v!=='auto')add(k,v)}}
      for(const k of OWN){const v=V(m,k);if(v&&v!==V(zero,k)&&!(top&&/^(width|max-width|min-width|align-self|flex-(grow|shrink|basis)|order|justify-self)/.test(k)))add(k,v)}
      if(/flex|grid/.test(d)){const a=V(m,'row-gap'),b=V(m,'column-gap');if(a!=='normal'||b!=='normal')add('gap',a===b?a:`${a==='normal'?0:a} ${b==='normal'?0:b}`)}
      for(const k of ['margin','padding']){const v=four(m,k);if(top&&k==='margin')continue;if(!/^0(px)?$/.test(v)||/^(p|ul|ol|button)$/.test(e.localName))add(k,v)}
      const r=['top-left','top-right','bottom-right','bottom-left'].map(k=>c.getPropertyValue(`border-${k}-radius`).split(' ')[0]);if(r.some(x=>parseFloat(x)))add('border-radius',r.every(x=>x===r[0])?r[0]:r.join(' '));
      const W=['top','right','bottom','left'].map(k=>[parseFloat(c[`border-${k}-width`]),c[`border-${k}-style`],c[`border-${k}-color`],k]),w1=W.filter(x=>x[0]&&x[1]!=='none');if(w1.length===4&&W.every(x=>x.slice(0,3).join()===W[0].slice(0,3).join()))add('border',`${W[0][0]}px ${W[0][1]} ${col(W[0][2],'line')}`);else{for(const x of w1)add('border-'+x[3],`${x[0]}px ${x[1]} ${col(x[2],'line')}`);if(!w1.length&&e.localName==='button')add('border','0')}
      const bg=hex(c.backgroundColor);if(bg&&bg[3])add('background-color',col(c.backgroundColor));else if(e.localName==='button')add('background','transparent');if(/gradient/.test(c.backgroundImage)&&!/url/.test(c.backgroundImage))add('background-image',c.backgroundImage.replace(/rgba?\([^)]*\)/g,x=>col(x)));
      for(const k of IN){const v=V(m,k);if(v&&(top?v!==V(zero,k):v!==V(P,k)||e.localName==='button'))add(k,v)}
      if(top||c.color!==pc.color||e.localName==='button')add('color',col(c.color,'text'));if(fam(c.fontFamily)&&(top||!fam(pc.fontFamily)))add('font-family','var(--hf)');
    }
    const n=document.createElementNS(e.namespaceURI,e.localName==='a'?'span':/^h[1-6]$|^(section|article|header|footer|main|aside|figure|figcaption|label|dl|dt|dd|nav|table|tbody|thead|tr|td|th|time|h\d)$/.test(e.localName)?'div':e.localName);
    if(svg)for(const a of e.attributes)if(!/^(class|style|data-|xmlns)/.test(a.name))n.setAttribute(a.name,a.value);if(e.dataset?.icon)n.setAttribute('data-icon',e.dataset.icon);if(s.length)n.setAttribute('style',s.join(';'));if(e.localName==='button')n.setAttribute('data-tap','');
    for(const k of e.childNodes){if(k.nodeType===3){if(k.data.trim())n.append(k.data.replace(/\s+/g,' '))}else if(k.nodeType===1&&!/^(style|script)$/.test(k.localName)&&(k.closest('svg')||getComputedStyle(k).display!=='none'))n.append(go(k))}
    return n};
  const out=go(root,true);probe.remove();const B=root.getBoundingClientRect(),hung=[...root.querySelectorAll('*')].some(e=>{const r=e.getBoundingClientRect();return r.width&&r.height&&(!e.closest('svg')||e.localName==='svg')&&(r.bottom>B.bottom+24||r.right>B.right+8||r.left<B.left-8)});const tight=[...root.querySelectorAll('*')].some(e=>{if(e.closest('svg')||!leafText(e))return false;const r=e.getBoundingClientRect(),lh=parseFloat(getComputedStyle(e).lineHeight)||20;if(e.scrollWidth>e.clientWidth+3&&getComputedStyle(e).display!=='inline')return true;return r.width<120&&r.height>lh*2.6&&(e.innerText||'').trim().split(/\s+/).length>2});return {html:out.outerHTML,out:hung,tight,h:B.height,t:(root.innerText||'').replace(/\s+/g,' ').trim()}};
}
