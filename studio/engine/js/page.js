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
function makeMap(brand,prev){const sys=system(brand),t=sys.t,{m,page}=census(),map={...(prev||{}).map},info={page};
  const all=Object.keys(m),lch=Object.fromEntries(all.map(h=>[h,toLch(h)]));let acc=(prev||{}).accent,sup=(prev||{}).support;
  if(!acc){let best=0;for(const h of all){const [L,C]=lch[h];if(isNeutral(L,C)||C<.05)continue;if(L<.3||L>.9)continue;const u=m[h],sc=(u.btn*3+u.bg+u.text*.8+u.gfx*.5)*(L<.38&&!u.btn?.2:1)*Math.min(1,C/.09);if(sc>best){best=sc;acc=h}}}
  const P=toLch(t.primary);let fam=null;if(!acc){let b=0;for(const h of all){const [L,C,H]=lch[h],w=m[h].bg+m[h].text;if(!isNeutral(L,C)&&w>b){b=w;fam=h}}}
  const A=acc?toLch(acc):fam?[P[0],.1,toLch(fam)[2]]:null,sysHex={};for(const k of ['bg','surface','text','muted','line','primary','soft','onsoft'])sysHex[k]=t[k];
  if(A&&!sup){let best=0;for(const h of all){const [L,C,H]=lch[h];if(isNeutral(L,C)||C<.05||hueD(H,A[2])<45||(hueD(H,27)<13&&C>.14)||hueD(H,150)<17)continue;const u=m[h],sc=u.bg+u.gfx+u.text;if(sc>best){best=sc;sup=h}}}
  const ex=l=>{const o={};for(const k of l)o[(t[k]||'').toLowerCase()]??=k;return o},EX={bg:ex(['bg','surface','primary','soft','s300','s100','text','bad','ok','warn','muted','line']),text:ex(['text','muted','link','primary','onp','onsoft','bad','ok','warn']),line:ex(['line','primary','bad','soft']),gfx:ex(['primary','soft','s300','text','muted','line','surface','bad','ok','warn'])};
  const Pg=toLch(norm(page))[0],step=(pre,L)=>{let b=0;STEPS.forEach((s,i)=>{if(Math.abs(toLch(t['p'+s])[0]*0+ (pre==='u'?LS[i]:toLch(system({...brand,dark:false}).t['p'+s])[0])-L)<Math.abs((pre==='u'?LS[b]:toLch(system({...brand,dark:false}).t['p'+STEPS[b]])[0])-L))b=i});return pre+STEPS[b]};
  const pick=(h,role)=>{const key=h+'|'+role;if(map[key]!==undefined)return map[key];const [L,C,H]=lch[h]||toLch(h);let r=EX[role]?.[h];if(r)return map[key]=r;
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
function radius(v,corner){const n=px(v);if(!/px|rem/.test(v)||n===0)return v;const p=/rem/.test(v)?n*16:n;if(p>=40||p<5)return v;return p<=11?'var(--rs)':p<=19?'var(--r)':'var(--rl)'}

/* ---- css: compiled utilities, bound to tokens and limited to this screen ---- */
function css(pick,sid,mclass){const S=`[data-m="${sid}"]`,own=new Set((mclass||'').split(' ').filter(Boolean).map(c=>'.'+CSS.escape(c)));let out='';
  const decls=(st,sel)=>{let o='';for(const x of st.cssText.split(/;(?![^(]*\))/)){const j=x.indexOf(':');if(j<1)continue;const p=x.slice(0,j).trim();let v=x.slice(j+1).trim(),im='';if(/!important$/.test(v)){im='!important';v=v.replace(/\s*!important$/,'')}
      if(p==='font-family'){v=/mono/i.test(v)&&!/system|sans/i.test(v)?v:sel?'var(--font)':'inherit'}
      else if(/radius$/.test(p))v=radius(v);else if(p==='font-size'||p==='line-height')v=tsize(p,v);else if(p==='font-weight'&&v==='500')v='600';else v=recolour(p,v,pick);o+=`${p}:${v}${im};`}return o};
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
  const H=Math.max(844,document.documentElement.scrollHeight),cand=els().filter(e=>{const r=R(e),pos=getComputedStyle(e).position;const atEnd=Math.abs(r.bottom-844)<6||Math.abs(r.bottom-H)<6;return atEnd&&r.top>560&&r.width>=350&&r.height>=44&&r.height<=230&&T(e.innerText||'').length>0});
  const NB=/(tab|nav|bar|action|button|cta|footer|bottom|input|compos)/i,sc=e=>{const s=getComputedStyle(e),f=[...e.querySelectorAll('*'),e].some(x=>{const c=nums(getComputedStyle(x).backgroundColor),r=R(x);return c&&(c.length<4||c[3]>.6)&&r.height>=36&&r.height<=64&&r.width>=90&&toLch(hexOf('rgb('+c.slice(0,3)+')'))[1]>.05});
    const pin=/absolute|fixed|sticky/.test(s.position);if(!pin&&!f&&!/^(nav|footer)$/i.test(e.tagName)&&!(e.children.length>=3&&R(e).height<100))return 0;return (e.dataset.part==='tab-bar'?30:0)+(pin?10:0)+(NB.test(e.dataset.part||'')||/^(nav|footer)$/i.test(e.tagName)?8:0)+(f?3:0)+(e.children.length>=3&&R(e).height<100?3:0)-R(e).height/200};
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
function photos(){for(const e of document.body.querySelectorAll('img')){if(/^data:/.test(e.getAttribute('src')||''))continue;const r=e.getBoundingClientRect(),d=document.createElement('div');d.className=e.className;d.setAttribute('role','img');d.setAttribute('aria-label',e.alt||'Picture');d.style.cssText=(e.getAttribute('style')||'')+';background:linear-gradient(135deg,var(--soft),var(--s300));display:block;'+(r.height<8?'min-height:120px;width:100%':'');e.replaceWith(d)}}
// a screen is a picture with taps: nothing in it may run code or load things from elsewhere
function safe(){for(const e of document.body.querySelectorAll('iframe,object,embed,base,form>input[type=hidden]'))e.remove();for(const e of document.body.querySelectorAll('*'))for(const a of [...e.attributes])if(/^on/i.test(a.name)||(/^(href|action|formaction|xlink:href)$/i.test(a.name)&&!a.value.startsWith('#')))e.removeAttribute(a.name)}
window.dzCompile=function(o){window.DZTOP=!!o.top;safe();photos();if(o.again){const st=document.createElement('style');st.dataset.dz=1;st.textContent=screenCss()+':root{'+cssVars(system(o.brand).t)+'}#p{position:fixed;inset:0;overflow:hidden;--st:54px;--sb:26px}';document.head.append(st)}const first=!o.again,rep=first?structure():{};if(o.icons!==false)rep.icons=dzIcons();let n=Math.max(0,...[...document.querySelectorAll('[data-i]')].map(e=>+e.dataset.i||0));
  const bt=document.querySelector('.dz-bar'),mark=e=>{if(!e.dataset.i&&!(e.closest('svg')&&e.tagName!=='svg'))e.setAttribute('data-i',++n)};(o.again?document.querySelector('.m'):document.body).querySelectorAll('*').forEach(mark);
  const info=makeMap(o.brand,o.prev),list=taps();
  const sheet=css(info.pick,o.sid,first?rep.mclass:o.prev.mclass);
  document.body.querySelectorAll('[style]').forEach(e=>{const s=e.getAttribute('style');e.setAttribute('style',s.split(/;(?![^(]*\))/).filter(x=>x.trim()).map(x=>{const j=x.indexOf(':'),p=x.slice(0,j).trim();let v=x.slice(j+1).trim();if(/radius/.test(p))v=radius(v);else if(p==='font-size'||p==='line-height')v=tsize(p,v);else if(p==='font-family')v='inherit';else if(!/var\(--/.test(v))v=recolour(p,v,info.pick);return p+':'+v}).join(';'))});
  const shades=[];document.body.querySelectorAll('svg,svg *').forEach(e=>['fill','stroke','stop-color'].forEach(a=>{const v=e.getAttribute(a);if(v&&/^(#|rgb|white$|black$)/.test(v)){const c=recolour(a,/^rgb/.test(v)?v.replace(/\s*,\s*/g,', '):v,info.pick);if(c!==v){e.removeAttribute(a);e.style.setProperty(a,c);shades.push([e,a,v.toLowerCase(),c])}}}));
  // maps and drawings use several close greys. When they all land on one system colour the drawing disappears, so the second and later ones get a step apart
  {const by=new Map();for(const [e,a,v,c] of shades){const g=e.closest('svg'),w=g.getBoundingClientRect().width;if(w<150||!/--(surface|bg|line)C/.test(c))continue;const k=by.get(g)||by.set(g,{}).get(g),l=k[c]=k[c]||[];if(!l.includes(v))l.push(v);const n=l.indexOf(v);if(n)e.style.setProperty(a,`color-mix(in srgb, ${c}, rgb(var(--textC)) ${Math.min(22,5+n*5)}%)`)}}
  const T2=list.map(({e,...x})=>({i:+e.dataset.i,...x}));
  if(first)list.forEach(({e,kind})=>{e.setAttribute('data-k',kind)});
  const inner=(o.again?document.querySelector('.m'):document.body).innerHTML;
  return {inner,css:sheet,mclass:rep.mclass,mstyle:rep.mstyle,status:rep.status,bar:rep.bar,map:info.map,accent:info.accent,support:info.support,taps:T2,icons:rep.icons,height:document.documentElement.scrollHeight}};

window.dzTone=()=>{const e=document.elementsFromPoint(30,20).find(x=>!x.classList.contains('dz-st'));const b=e&&bgOf(e);return b&&toLch(b)[0]<.5?'light':'dark'};
/* ---- contrast after matching: repair what the new colours broke ---- */
window.dzContrast=function(fix){const out=[],m=document.querySelector('.m');for(const e of m.querySelectorAll('*')){if(!leafText(e)||e.closest('svg,.dz-st')||!vis(e))continue;const s=getComputedStyle(e),b=bgOf(e),f=hexOf(s.color);if(!b||!f)continue;const big=px(s.fontSize)>=18||(px(s.fontSize)>=14&&+s.fontWeight>=700),need=big?3:4.5,c=contrast(f,b);if(c>=need-.05)continue;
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
  return done};
/* text whose middle is hidden under something else that is not the fixed bar */
window.dzCovered=function(){const m=document.querySelector('.m'),b=m.querySelector('.dz-b'),out=[];if(b)b.scrollTop=0;for(const e of m.querySelectorAll('*')){if(!leafText(e)||e.closest('svg,.dz-st,.dz-bar')||!vis(e))continue;const g=document.createRange();g.selectNodeContents(e);const r=g.getBoundingClientRect();if(r.width<8||r.bottom<54||r.top>740)continue;let n=0;for(const q of [.15,.3,.5,.7,.85]){const x=r.left+r.width*q,y=r.top+r.height/2;if(x<0||x>389)continue;const h=document.elementFromPoint(x,y);if(h&&!e.contains(h)&&!h.contains(e)&&!h.closest('.dz-bar,.dz-st'))n++}if(n)out.push(e.innerText.trim().slice(0,40))}return out}
}
