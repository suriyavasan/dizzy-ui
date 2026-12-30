// Share: one zip with the playable prototype and everything a coding agent needs to build the real app in any language.
// No questions. What was asked for, what each screen is for, the design system, every word, every tap, pictures, and a page that says how to work with it.
const DizzyZip=(()=>{
let A,E,going=0;const $=i=>document.getElementById(i),esc=s=>A.esc(s),slug=s=>String(s||'').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'').slice(0,40)||'app',one=s=>String(s??'').replace(/\s+/g,' ').trim(),cap=s=>s?s[0].toUpperCase()+s.slice(1):s,n2=i=>String(i+1).padStart(2,'0'),many=(n,w)=>`${n} ${w}${n===1?'':'s'}`,cell=s=>one(s).replace(/\|/g,'/');

/* ---- the screens, in the order a person meets them. A state (empty, loading) stands behind its own screen */
function order(){const S=A.S,L=[];for(const f of S.flows)for(const s of S.screens.filter(x=>x.flow===f.id&&!x.of)){L.push(s);L.push(...S.screens.filter(x=>x.of===s.id))}for(const s of S.screens)if(!L.includes(s))L.push(s);const used={};return L.map((s,i)=>{const base=s.of?A.scr(s.of):null;let f=`${n2(i)}-${slug(base?`${base.name} ${s.state||s.name}`:s.name)}`;while(used[f])f+='-b';used[f]=1;return {s,base,file:f,name:s.name,flow:S.flows.find(x=>x.id===s.flow)}})}

/* ---- the content of a screen as plain data */
const STY={_s:'styles',_d:'shape',_x:'taps',_name:'layer'},DROP=/^(_ok|_of|_lock|_id)$/;
function tidy(v,name){if(Array.isArray(v))return v.map(x=>tidy(x,name));if(!v||typeof v!=='object')return v;const o={};if(v.c)o.component=v.c;if(v.v)o.look=v.v;for(const k in v){if(k==='c'||k==='v'||DROP.test(k))continue;let x=v[k];if(x===undefined||x==='')continue;if(k==='img'&&x&&typeof x==='object'){o.img=x.src?{file:pic(x.src),shows:x.q||''}:{shows:x.q||'',file:null};continue}
  if(k==='to'&&typeof x==='string'){o.opens=name(x);continue}if(k==='_x'){o.taps=steps(x['']||x,name);continue}if(k==='_s'&&x&&typeof x==='object'){const q=Object.fromEntries(Object.entries(x).filter(([,s])=>s).map(([p,s])=>[p||'whole part',s]));if(Object.keys(q).length)o.styles=q;continue}o[STY[k]||(k[0]==='_'?k.slice(1):k)]=tidy(x,name)}return o}
const ON={tap:'tap',hold:'press and hold',left:'swipe left',right:'swipe right',up:'swipe up',down:'swipe down',wait:'after a pause'},DO={go:'open a screen',back:'go back',over:'open on top',shut:'close what is on top',swap:'swap what is on top',scroll:'scroll to a part',url:'open a web address',set:'change a value',hide:'show or hide a part'};
const steps=(L,name)=>(Array.isArray(L)?L:[]).map(x=>{const o={when:ON[x.on||'tap']||x.on,does:DO[x.do||'go']||x.do};if(x.to)o.target=/^(go|over|swap)$/.test(x.do||'go')?name(x.to):x.to;if(x.v)Object.assign(o,{value:x.v,becomes:x.val??''});if(x.ifv)o.only_if=`${x.ifv} ${/^\s*[<>=!]/.test(x.is??'')?x.is:'= '+(x.is??'')}`;if(x.tr)o.motion=x.tr;if(x.ms)o.ms=+x.ms;if(x.at)o.place=x.at;if(x.wait)o.wait_ms=+x.wait;return o});
const words=d=>{const out=[],w=document.createTreeWalker(d,4);while(w.nextNode()){const t=w.currentNode;if(t.parentElement?.closest('style,script,svg'))continue;const s=one(t.data);if(s)out.push(s)}return out};
const label=e=>one(e.getAttribute('aria-label')||words(e).join(' · ')).slice(0,80)||'(no words)';
/* every control: what it says, where it is, where it leads */
function taps(d,name){const L=[];d.querySelectorAll('[data-go],[data-miss],[data-x]').forEach(e=>{const p=e.closest('[data-c]')||e.closest('[data-part]'),o={label:label(e),in:p?E.nameOf(p):''};if(e.dataset.x){try{o.steps=steps(JSON.parse(e.dataset.x),name)}catch{}}if(e.dataset.go)o.opens=e.dataset.go==='back'?'(back)':name('@'+e.dataset.go);else if(e.dataset.miss)Object.assign(o,{opens:null,wants:e.dataset.miss});if(o.steps||'opens' in o)L.push(o)});return L}

/* ---- pictures and signs that are really used */
let PIC=new Map();
const pic=src=>{const u=src.replace(/^\//,'');if(/^data:/.test(u))return null;if(!PIC.has(u)){let n=u.split('/').pop().replace(/[^\w.-]/g,''),i=2;const all=[...PIC.values()];while(all.includes('assets/pictures/'+n))n=n.replace(/(\.\w+)$/,`-${i++}$1`);PIC.set(u,'assets/pictures/'+n)}return PIC.get(u)};
const PICS=/(\/?(?:library\/photos|api\/pic)\/[^"')&\s]+)/g;
function signs(v,set=new Set()){if(Array.isArray(v))v.forEach(x=>signs(x,set));else if(v&&typeof v==='object')for(const k in v)k==='icon'&&typeof v[k]==='string'&&v[k]?set.add(v[k]):signs(v[k],set);return set}

/* ---- the page of a screen: readable, with the shared style sheet next to it */
const LINE=/^(DIV|SECTION|HEADER|FOOTER|NAV|MAIN|UL|OL|LI|ARTICLE|ASIDE|FORM|TABLE|TBODY|THEAD|TR|H[1-6]|P|BUTTON|IMG|LABEL|STYLE)$/;
function lay(e,pad=''){const k=[...e.childNodes].filter(n=>n.nodeType!==8),tag=e.cloneNode(false).outerHTML,end=tag.lastIndexOf('</');if(!k.length||e.localName==='svg'||e.localName==='style'||k.some(n=>n.nodeType===3&&n.data.trim()||n.nodeType===1&&!LINE.test(n.tagName)))return pad+e.outerHTML;return `${pad+tag.slice(0,end)}\n${k.filter(n=>n.nodeType===1).map(n=>lay(n,pad+'  ')).join('\n')}\n${pad+tag.slice(end)}`}
function page(x,L){const t=document.createElement('template');t.innerHTML=x.s.html;t.content.querySelectorAll('*').forEach(e=>{for(const k of ['data-p','data-i','data-h','data-n','data-m','data-t','data-k'])e.removeAttribute(k);if(e.dataset.go){const g=L.find(y=>y.s.id===e.dataset.go);e.setAttribute('data-opens',e.dataset.go==='back'?'back':g?g.file+'.html':'');e.removeAttribute('data-go')}e.removeAttribute('loading')});
  const body=[...t.content.children].map(e=>lay(e,'    ')).join('\n').replace(PICS,u=>'../'+pic(u));
  return `<!DOCTYPE html>\n<html lang="en">\n<head>\n  <meta charset="utf-8">\n  <meta name="viewport" content="width=device-width,initial-scale=1">\n  <title>${esc(x.name)}, ${esc(A.S.name)}</title>\n  <link rel="stylesheet" href="../design/fonts.css">\n  <link rel="stylesheet" href="../design/screens.css">\n</head>\n<body>\n  <div class="phone"><div class="scr sbr">\n${body}\n  </div></div>\n</body>\n</html>\n`}
const PHONE='html,body{margin:0;background:#e9e9ec}.phone{position:relative;width:390px;height:844px;margin:0 auto;overflow:hidden;background:var(--bg);--st:50px;--sb:26px;--zm:1}';

/* ---- the words around it */
function brief(L){const S=A.S,P=S.plan||{},f=S.brand.ds?.from,o=[`# What ${S.name} is`,'',S.about||'(Nothing was written about it.)',''];if(P.understood)o.push('## How it was understood','',P.understood,'');if(P.for||P.more)o.push('## Who it is for','',...[P.for,P.more].filter(Boolean),'');if(f)o.push('## The idea behind the look','',`**${f.title}.** ${f.idea||''}`,...(f.signature?['',`What people should remember: ${f.signature}`]:[]),'',...(f.why||[]).filter(w=>w.pick||w.why).map(w=>`- ${w.n}: ${w.pick||''}${w.why?`. ${w.why}`:''}`),'');else if(S.brand.say)o.push('## The look in words','',S.brand.say,'');
  if(P.facts?.length)o.push('## Facts that must be the same on every screen','',...P.facts.map(x=>'- '+x),'');if(P.risks?.length)o.push('## Things to be careful with','',...P.risks.map(x=>'- '+x),'');
  o.push('## Flows','');S.flows.forEach(w=>{const q=L.filter(x=>x.s.flow===w.id&&!x.s.of);o.push(`### ${w.name}`,'',...(w.goal?[w.goal,'']:[]),q.length?q.map(x=>x.name).join(' → '):'(No screens yet.)','')});return o.join('\n')}
const KINDS={plan:'Plan',examples:'Similar apps',replan:'Change the plan',screen:'Draw a screen',better:'Improve a page',edit:'Change',local:'Change a part',subflow:'Add a flow',part:'Make a component',hand:'Change',read:'Answer a comment',pics:'Change a picture',real:'Make a sketch real',newpart:'Make a component',versions:'Draw other versions',states:'Draw other states',walk:'Try the app',state:'Draw a state',alt:'Draw other versions'};
function asked(L){const S=A.S,T=(A.AG?.list||[]).filter(x=>x.text),nm=id=>L.find(x=>x.s.id===id)?.name||'',o=['# What the person asked for','','Oldest first. The later one wins when two disagree. The finished screens already follow these.',''];T.forEach((x,i)=>{const r=x.st==='done'?one(x.said||x.did||'Done.'):x.st==='fail'?`Not done: ${one(x.err)||'it was stopped'}`:'Not finished when this was exported.';o.push(`${i+1}. **${KINDS[x.kind]||'Request'}${x.sid&&nm(x.sid)?`, ${nm(x.sid)}`:''}:** ${one(x.text)}`,`   ${cap(r)}`)});if(!T.length)o.push('No requests are saved with this project.');
  if(S.reqs?.length)o.push('','## Wishes nobody has worked on yet','',...S.reqs.map(r=>`- ${r.where?r.where+': ':''}${one(r.text)}`));
  const N=(S.notes||[]).filter(n=>n.text);if(N.length){o.push('','## Comments on the screens','');N.forEach(n=>o.push(`- ${n.done?'[resolved]':'[open]'} ${nm(n.scr)}${n.on?`, ${n.on}`:''}: “${one(n.text)}”${(n.re||[]).map(r=>` ${r.agent?'Agent':'Answer'}: “${one(r.text)}”`).join('')}`))}return o.join('\n')+'\n'}
function screensMd(D){const o=['# The screens','','In the order a person meets them. Every picture is 390 points wide, two pixels per point.',''];D.forEach(x=>{const s=x.s;o.push(`## ${x.file.slice(0,2)} ${x.base?`${x.base.name}, when it is ${s.state||'in another state'}`:x.name}`,'');if(s.todo){o.push('**Not drawn yet.** Design it from the words below, in the same style as the others.','')}else o.push(`![${x.name}](../screens/${x.file}.png)`,'');if(s.about)o.push(s.about,'');if(s.points?.length)o.push('Planned to show:','',...s.points.map(p=>'- '+p),'');if(s.main)o.push(`The main action it is for: ${s.main}${x.said&&!x.said.includes(s.main.toLowerCase())?'. (This is the intent from the plan. On the screen the words are different, and those win.)':''}`,'');if(s.special)o.push(`Something special: ${s.special}`,'');
    if(x.parts?.length)o.push('Made of, from top to bottom:','',...x.parts.map(p=>`- ${KIT.D[p.component]?.title||p.component}${p.title?`: ${one(typeof p.title==='object'?p.title.title:p.title)}`:''}${p.items?.length?` (${many(p.items.length,'item')})`:''}`),'');
    if(x.taps?.length)o.push('| Tap on | In | What happens |','|---|---|---|',...x.taps.map(t=>`| ${cell(t.label)} | ${cell(t.in)} | ${cell(t.steps?.length?t.steps.map(q=>`${q.when}: ${q.does}${q.target?` “${q.target}”`:''}${q.value?` ${q.value} to ${q.becomes}`:''}${q.only_if?` if ${q.only_if}`:''}`).join('; '):t.opens?`opens ${t.opens}`:`not decided. It was meant for “${t.wants}”`)} |`),'');else if(!s.todo)o.push('Nothing on this screen leads to another one.','')});return o.join('\n')}
function behaviour(D){const S=A.S,V=S.brand.vars||[],tabs=(S.plan?.tabs||[]).map(i=>A.scr(i)?.name).filter(Boolean),dead=D.flatMap(x=>(x.taps||[]).filter(t=>!t.opens&&!t.steps?.length).map(t=>[x.name,t])),T=A.tokens(),o=['# How it behaves','','The prototype (index.html) does all of this. When these words and the prototype disagree, the prototype is right.','','## Moving around','',`- The app starts on **${A.scr(startOf())?.name}**.`,...(tabs.length?[`- The bar at the bottom always leads to: ${tabs.join(', ')}. Changing the tab does not slide.`]:[]),'- A tap that opens a screen slides the new one in from the right (260 ms, ease-out). Back slides it out again and returns to where the person was, with the same scroll position.','- “Open on top” brings a sheet from below (280 ms) with the screen dimmed behind it. A tap beside it, a pull down or Escape closes it.','- When the phone asks for less movement, screens change without sliding.','','## Controls','','- Switches, check marks, hearts and choices react at once, before any server answers. If the server says no, put them back and say why.','- In a group of choices only one is chosen, unless the screen shows check boxes.','- Plus and minus never go below 0. Folding rows open and close in place.','- A button that sends something shows that it is working and cannot be pressed twice.','- Fields show their mistake below the field, in words, after the person leaves the field.','','## When there is nothing, or something is wrong','','Every screen that loads something needs four more versions. Unless a screen for it is drawn, use these. Loading: grey shapes in the place of the content, no words. Empty: a small sign, one line that says what will be here, and the button that starts it. Error: “This did not load”, “Check your connection and try again.”, button “Try again”. Offline: keep what was loaded before, with one quiet line on top: “You are offline.” '+(D.some(x=>x.base)?`Drawn here: ${D.filter(x=>x.base).map(x=>`${x.base.name} (${x.s.state||x.name})`).join(', ')}. Make the missing ones in the same way.`:'None are drawn here. Make them from the same components: a sign, one sentence that says what happened, and one button that helps.')];
  if(V.length)o.push('','## Values that change','','| Name | Starts as |','|---|---|',...V.filter(v=>v.name||v.n).map(v=>`| ${cell(v.name||v.n)} | ${cell(v.value??v.v??'')} |`),'','`{name}` inside a text on a screen shows the value.');
  o.push('','## Motion','',`Card shadow \`${T.sh||'none'}\`. Times are in design/tokens.json under \`motion\`.`);if(dead.length)o.push('','## Not decided yet','','These controls lead nowhere in the design. Build the obvious thing when it is obvious, otherwise ask. Never leave a control that does nothing.','',...dead.map(([s,t])=>`- ${s}: “${t.label}”${t.wants?`, meant for “${t.wants}”`:''}`));return o.join('\n')+'\n'}
const startOf=()=>{const L=order().filter(x=>!x.s.of&&!x.s.todo);return (L[0]||{s:A.S.screens[0]}).s.id};
function agents(D,U){const S=A.S,todo=D.filter(x=>x.s.todo),C=Object.entries(U).sort((a,b)=>b[1].n-a[1].n);return `# Build ${S.name}

You are looking at a finished design for a phone app, made in Dizzy Studio. Your job is to build the real app from it, in the language and framework the person wants. This folder is complete: you do not need any other source.

${S.about||''}

## What is in here

| File | What it is |
|---|---|
| \`index.html\` | The prototype. Open it in a browser and tap through it. It needs no internet |
| \`screens/NN-name.png\` | How each screen looks, whole length, 780 pixels for 390 points |
| \`screens/NN-name.html\` | The same screen as readable HTML, for exact sizes and colours. Its styles are in \`design/screens.css\` |
| \`spec/app.json\` | Every screen as data: its purpose, components, words, taps, values |
| \`spec/screens.md\` | The same to read, screen by screen |
| \`spec/behaviour.md\` | Moving around, controls, motion, what is not decided |
| \`design/design-system.md\` | Colours, type, space, components, words, rules |
| \`design/measures.md\` | Real sizes of every component, measured on the screens |
| \`design/tokens.json\`, \`design/tokens.css\` | The same as values, light and dark |
| \`brief/brief.md\` | What the app is for, for whom, and facts that must stay the same |
| \`brief/requests.md\` | Everything the person asked for, and their comments |
| \`assets/\` | Pictures and icons that are used, with credits |

When two of them disagree: the picture and the prototype win for how it looks and moves, \`spec/app.json\` wins for words and content, and \`brief/requests.md\` tells you what the person cares about. What a screen is "planned to show" and its "main action" are the intent behind it: they help you to understand, the drawn screen decides. Fields listed under \`not_drawn\` are in the data, but this look does not show them.

## How to work

1. Read \`brief/brief.md\`, \`brief/requests.md\` and \`spec/behaviour.md\`. Open \`index.html\` and tap through every flow, or look at every picture in \`screens/\`.
2. If the person has not said what to build it with, ask that one question. Otherwise do not ask what this folder already answers.
3. Put the tokens in first, as the theme of your framework, for light and dark. No colour, size or corner is written by hand after that.
4. Build the components in the table below, once each, with the looks that are used. Use the native control of the platform where it fits (tab bar, switch, sheet, keyboard type).
5. Build the screens in their order. Take words, numbers and names from \`spec/app.json\` exactly as they are. They are sample data: keep them in one place, so that real data can replace them.
6. Connect every tap in \`spec/screens.md\`.
7. Add loading, empty, error and offline versions.
8. Compare each screen with its picture at 390 by 844 points, side by side, and fix what differs. Then try a small phone (360 wide), a large one (430 wide), dark mode and large text.

## Do not

- Do not copy the HTML line by line or place things by coordinates. The screens are stacks with spacing: use the stacks of your framework.
- Do not invent screens, features or words that are not here.
- Do not leave out the last few pixels: spacing, line height and weight are what make it look like the design.

## Screens

| No. | Screen | Flow | Opens | Files |
|---|---|---|---|---|
${D.map(x=>`| ${x.file.slice(0,2)} | ${cell(x.base?`${x.base.name} (${x.s.state||'state'})`:x.name)} | ${cell(x.flow?.name||'')} | ${cell([...new Set((x.taps||[]).map(t=>t.opens||t.steps?.map(q=>q.target).filter(Boolean).join(', ')).filter(Boolean))].join(', '))} | ${x.s.todo?'not drawn yet':`\`screens/${x.file}\``} |`).join('\n')}
${todo.length?`\n${many(todo.length,'screen')} ${todo.length===1?'is':'are'} described but not drawn. Design ${todo.length===1?'it':'them'} from \`spec/screens.md\` in the same style.\n`:''}
## Components used

| Component | Used | On | Looks |
|---|---|---|---|
${C.map(([c,u])=>`| ${KIT.D[c]?.title||c} \`${c}\` | ${u.n} | ${cell([...u.on].join(', '))} | ${cell([...u.looks].join(', '))} |`).join('\n')||'| (These screens are drawn freely. Find the parts that repeat in the pictures and make components of them.) | | | |'}

## Done means

- Every screen in the table exists and matches its picture.
- Every control does something, and Back always works.
- Text reaches 4.5 to 1 contrast (3 to 1 when it is large or bold and 19 points or more),${low()} everything to tap is at least 44 by 44 points, and every sign has a name for screen readers.
- Light, dark, small and large phones work.
`}
// a main colour with words on it that are a little hard to read: said here, so that nobody has to wonder
const low=()=>{const t=A.tokens(),c=/^#/.test(t.primary)&&/^#/.test(t.onp)?contrast(t.primary,t.onp):9;return c<4.5?` with one choice of the person that stays: words on the main colour have ${c.toFixed(1)} to 1. Keep the colour and keep those words semibold,`:''};

/* ---- all screens drawn once, out of sight: real sizes of the parts, and which styles are used at all */
const PSEUDO=/::?(?:hover|active|focus(?:-visible|-within)?|before|after|placeholder|marker|selection|disabled|checked|first-letter|first-line|-webkit-[\w-]+|-moz-[\w-]+)(?:\([^)]*\))?/g;
async function stage(css,L,f){const i=document.createElement('iframe');i.setAttribute('aria-hidden','true');i.tabIndex=-1;i.style.cssText='position:fixed;left:-9999px;top:0;width:390px;height:844px;border:0;visibility:hidden';document.body.append(i);try{const d=i.contentDocument;d.open();d.write(`<!DOCTYPE html><html><head><style>${css.replace(/<\/style/gi,'')}</style></head><body>${L.map(x=>`<div class="phone" data-scr="${esc(x.name)}"><div class="scr">${x.s.html.replace(/<script[\s\S]*?<\/script>/gi,'')}</div></div>`).join('')}</body></html>`);d.close();await new Promise(r=>setTimeout(r,60));return f(d,i.contentWindow)}finally{i.remove()}}
function slim(d){const used=s=>{for(const q of s.split(/,(?![^(]*\))/)){const t=q.replace(PSEUDO,'').trim();if(!t||/^(:root|html|body)/.test(t))return true;try{if(d.querySelector(t))return true}catch{return true}}return false},keep=R=>[...R].map(r=>{if(r.selectorText!==undefined)return used(r.selectorText)?r.cssText:'';if(r.cssRules&&r.type!==7){const k=keep(r.cssRules);return k?`${r.cssText.slice(0,r.cssText.indexOf('{')+1)}\n${k}\n}`:''}return r.type===7?'@KEY'+r.name+' '+r.cssText:r.cssText}).filter(Boolean).join('\n');const o=keep(d.styleSheets[0].cssRules);return o.split('\n@KEY').map((b,i)=>{if(!i)return b;const n=b.slice(0,b.indexOf(' '));return new RegExp(`animation[^;]*\\b${n.replace(/[^\w-]/g,'')}\\b`).test(o)?b.slice(b.indexOf(' ')+1):b.replace(/^[^}]*(?:\}[^}]*)*?\}\s*\}/,'').trim()}).filter(Boolean).join('\n')}
const px=v=>{if(/%/.test(v))return parseFloat(v)>=50?'round':v;const n=parseFloat(v);return isNaN(n)?v:String(Math.round(n*10)/10)},four=(c,k)=>{const v=['Top','Right','Bottom','Left'].map(s=>px(c[k+s]));return v.every(x=>x==='0')?'':v[0]===v[2]&&v[1]===v[3]?v[0]===v[1]?v[0]:`${v[0]} ${v[1]}`:v.join(' ')};
const hex=c=>{const m=/^rgba?\((\d+), (\d+), (\d+)(?:, ([\d.]+))?\)$/.exec(c);return !m||m[4]==='0'?'':'#'+[1,2,3].map(i=>(+m[i]).toString(16).padStart(2,'0')).join('')+(m[4]?` at ${Math.round(m[4]*100)}%`:'')};
function measures(d,W){const T=A.tokens(),role=h=>{const k=Object.keys(T).find(k=>/^(bg|surface|text|muted|line|primary|onp|link|soft|onsoft|accent|ok|warn|bad)$/.test(k)&&String(T[k]).toLowerCase()===h);return k?`${h} (${k})`:h},o=['# Sizes of the parts, measured on the screens','','In points, on a phone 390 wide. Width × height is what it measures there: a width of 350 or 390 means “as wide as the content” or “as wide as the phone”. Colours name their token. Rows are nested as they are on the screen.',''],seen=new Set();
  d.querySelectorAll('[data-c]').forEach(e=>{let p;try{p=JSON.parse(e.dataset.p)}catch{return}const look=KIT.lookOf?.(p)||p.v||'normal',id=p.c+'.'+look;if(seen.has(id)||/^(draw|frame)$/.test(p.c))return;seen.add(id);const R=[],had=new Set();(function go(n,lv){if(R.length>=26||lv>6)return;const r=n.getBoundingClientRect(),c=W.getComputedStyle(n);if(!r.width||!r.height||c.display==='none')return;
      const t=[...n.childNodes].filter(x=>x.nodeType===3&&x.data.trim()).map(x=>one(x.data)).join(' '),svg=n.localName==='svg',bg=hex(c.backgroundColor),rad=four({RTop:c.borderTopLeftRadius,RRight:c.borderTopRightRadius,RBottom:c.borderBottomRightRadius,RLeft:c.borderBottomLeftRadius},'R'),pad=four(c,'padding'),bw=['Top','Right','Bottom','Left'].filter(s=>parseFloat(c[`border${s}Width`])&&c[`border${s}Style`]!=='none'),row=/flex|grid/.test(c.display)&&n.children.length>1,sig=[n.className?.baseVal??n.className,n.localName,Math.round(r.height),c.fontSize,c.fontWeight,bg].join('|').replace(/\be\d\b|\bhas\b/g,'');
      if(t||svg||bg||pad||bw.length||row||n===e||/\bim\b/.test(n.className)){if(had.has(sig)&&n!==e)return;had.add(sig);R.push(`| ${'· '.repeat(lv)}${svg?`icon ${n.dataset.icon||''}`:t?`“${cell(t).slice(0,34)}”`:n===e?'**the whole part**':/\bim\b/.test(n.className)?'picture':row?(c.flexDirection==='column'?'column':c.display.includes('grid')?'grid':'row'):'box'} | ${px(r.width)} × ${px(r.height)} | ${[pad&&`padding ${pad}`,row&&parseFloat(c.columnGap||c.gap)&&`gap ${px(c.flexDirection==='column'?c.rowGap:c.columnGap)}`,rad&&`corners ${rad}`,bw.length&&`line ${px(c[`border${bw[0]}Width`])} ${bw.length<4?bw.join(', ').toLowerCase()+' ':''}${role(hex(c[`border${bw[0]}Color`]))}`,c.boxShadow!=='none'&&'shadow'].filter(Boolean).join(', ')} | ${t?`${px(c.fontSize)} / ${px(c.lineHeight)}, weight ${c.fontWeight}`:''} | ${[t||svg?role(hex(c.color)):'',bg&&`on ${role(bg)}`].filter(Boolean).join(' ')} |`)}
      if(!svg)[...n.children].forEach(k=>go(k,lv+1))})(e,0);
    o.push(`## ${KIT.D[p.c]?.title||p.c}, ${look}`,'',`On ${e.closest('[data-scr]').dataset.scr}. Component \`${p.c}\`.`,'','| Part | Size | Box | Text | Colour |','|---|---|---|---|---|',...R,'')});return seen.size?o.join('\n'):''}
// words that are in the data of a part and that its look does not draw
function hiddenIn(e,p){const said=(e.textContent+' '+[...e.querySelectorAll('[aria-label],[alt],[placeholder],[value]')].concat(e).map(x=>['aria-label','alt','placeholder','value'].map(k=>x.getAttribute(k)||'').join(' ')).join(' ')).replace(/\s+/g,'').toLowerCase(),out=[];const go=(v,at)=>{for(const k in v){const x=v[k];if(k[0]==='_'||/^(c|v|to|icon|img|look|state|c1|tone|align|size)$/.test(k))continue;const n=at?`${at}.${k}`:k;if(typeof x==='string'){if(x.length>1&&/\p{L}/u.test(x)&&!said.includes(x.replace(/\s+/g,'').toLowerCase()))out.push(n)}else if(x&&typeof x==='object'&&!x.c)go(x,n)}};go(p,'');return out}
const readme=(D)=>`# ${A.S.name}

This folder holds the design of ${A.S.name}: ${many(D.filter(x=>!x.s.of).length,'screen')} you can tap through, and everything a coding agent needs to build the real app.

- **To try it:** open \`index.html\` in any browser, also on a phone.
- **To build it:** give the whole zip to a coding agent and write:

> ${sentence()}

The agent starts with \`AGENTS.md\`.
`;
const sentence=()=>`Build this app from the zip. Read AGENTS.md first and follow it. Build it in [SwiftUI, Kotlin, React Native, Flutter, or another].`;

/* ---- putting it together. say(text, 0..1) tells how far it is */
async function make(say=()=>{}){const S=A.S,F=[],te=(n,t,type='text/plain')=>F.push([n,new Blob([t],{type})]),L=order(),pause=()=>new Promise(r=>setTimeout(r,0));PIC=new Map();
  const name=t=>{const v=String(t).replace(/^@/,'');if(v==='back')return '(back)';return (L.find(x=>x.s.id===v)||L.find(x=>x.name.toLowerCase()===v.toLowerCase()))?.name||v};
  say('Reading every screen',.03);const U={},icons=new Set();const D=[];
  for(const x of L){const s=x.s,d=E.holder(s.html||''),kit=!s.todo&&E.kitHtml(s.html),o={...x};if(!s.todo){if(kit){const R=E.roots(d).map(r=>KIT.read(r));signs(R,icons);o.parts=E.roots(d).map((r,i)=>{const h=hiddenIn(r,R[i]),q=tidy(R[i],name);return h.length?{...q,not_drawn:h}:q});const walk=p=>{if(!p||typeof p!=='object')return;if(Array.isArray(p))return p.forEach(walk);if(p.c){const u=U[p.c]??={n:0,on:new Set(),looks:new Set()};u.n++;u.on.add(x.name);u.looks.add(KIT.lookOf?.(p)||p.v||'normal')}for(const k in p)if(k[0]!=='_')walk(p[k])};walk(R)}else o.words=words(d);o.taps=taps(d,name);o.said=words(d).join(' ').toLowerCase();d.querySelectorAll('svg[data-icon]').forEach(g=>icons.add(g.dataset.icon));if(kit)d.querySelectorAll('svg').forEach((g,k)=>{if(g.dataset.icon||g.closest('[data-chart],.chart')||g.getAttribute('viewBox')!=='0 0 24 24')return;const m=/\blucide-([\w-]+)/.exec(g.getAttribute('class')||'');if(m)icons.add(m[1])})}D.push(o)}
  await pause();say('Making the prototype',.08);const start=startOf(),proto=await A.exportHtml(start,false);te('index.html',proto.html,'text/html');
  const draw=D.filter(x=>!x.s.todo);let i=0;for(const x of draw){say(`Taking a picture of ${x.name}`,.12+.62*i++/draw.length);te(`screens/${x.file}.html`,page(x,L),'text/html');try{const p=await DizzyOut.shot({html:x.s.html},'png',2,true);F.push([`screens/${x.file}.png`,p.blob])}catch(e){console.error(e);x.nopic=true}await pause();if(!going)throw 'stop'}
  say('Collecting pictures and icons',.78);const gone=[];await Promise.all([...PIC].map(async([u,n])=>{try{const r=await fetch('/'+u).then(r=>r.ok?r:fetch(u));if(!r.ok)throw 0;F.push([n,await r.blob()])}catch{gone.push(n)}}));for(const k of icons)try{const g=KIT.icons.svg(k);if(g)te(`assets/icons/${slug(k)}.svg`,g.includes('xmlns=')?g:g.replace('<svg','<svg xmlns="http://www.w3.org/2000/svg"'),'image/svg+xml')}catch{}
  const cr=E.credits();if(cr.length)te('assets/credits.md',`# Where the pictures come from\n\nName the people below in the app or its store page when the licence asks for it. Replace sample pictures with your own before you ship.\n\n${cr.map(c=>'- '+c).join('\n')}\n`);
  say('Writing the design system',.86);await pause();const font=await A.fontCss();te('design/fonts.css',font||`/* ${S.brand.font} could not be included. Get it from the maker of the font. */\n`,'text/css');te('design/tokens.css',DizzySystem.css(),'text/css');te('design/tokens.json',JSON.stringify(DizzySystem.json(),null,2),'application/json');te('design/design-system.md',DizzySystem.markdown());const all=`:root{${A.css1()}}\n${PHONE}\n${A.css()}`;let few='',size='';try{await stage(all,draw,(d,w)=>{few=slim(d);size=measures(d,w)})}catch(e){console.error(e)}te('design/screens.css',`/* everything the pages in screens/ need, and nothing else */\n${few||all}`,'text/css');if(size)te('design/measures.md',size);
  say('Writing down what you asked for',.93);await pause();te('brief/brief.md',brief(L));te('brief/requests.md',asked(L));te('spec/screens.md',screensMd(D));te('spec/behaviour.md',behaviour(D));
  te('spec/app.json',JSON.stringify({about_this_file:'Every screen as data. "component" names a part in design/design-system.md. "opens" is the name of a screen. "styles" are changes made by hand to that one part, as CSS. "file" points into this folder.',app:{name:S.name,about:S.about||'',for:S.plan?.for||'',facts:S.plan?.facts||[],starts_on:name(start),tabs:(S.plan?.tabs||[]).map(name),dark:!!S.brand.dark,made:new Date().toISOString().slice(0,10)},values:S.brand.vars||[],flows:S.flows.map(f=>({name:f.name,goal:f.goal||'',screens:D.filter(x=>x.s.flow===f.id&&!x.s.of).map(x=>x.name)})),screens:D.map(x=>({no:+x.file.slice(0,2),name:x.name,...(x.base?{state_of:x.base.name,state:x.s.state||''}:{}),flow:x.flow?.name||'',drawn:!x.s.todo,...(x.s.todo?{}:{picture:x.nopic?null:`screens/${x.file}.png`,html:`screens/${x.file}.html`}),purpose:x.s.about||'',shows:x.s.points||[],main_action:x.s.main||'',special:x.s.special||'',...(x.parts?{components:x.parts}:x.words?{words:x.words}:{}),taps:x.taps||[]}))},null,2),'application/json');
  F.unshift(['README.md',new Blob([readme(D)])],['AGENTS.md',new Blob([agents(D,U)])],['CLAUDE.md',new Blob(['Read AGENTS.md first. It says what is in this folder and how to work with it.\n'])]);
  say('Closing the zip',.97);const top=slug(S.name)+'-design',Z=await DizzyOut.zip(F.map(([n,b])=>[`${top}/${n}`,b]));say('Done',1);return {name:top+'.zip',blob:Z,files:F.map(f=>f[0]),font:!!font,gone,screens:draw.length,todo:D.length-draw.length}}

/* ---- the small panel under Share. It starts at once */
let last=null;
function shut(){going=0;const b=$('shz');if(!b)return;b.classList.add('go');$('bShare').setAttribute('aria-expanded','false');removeEventListener('pointerdown',away,true);removeEventListener('keydown',key,true);setTimeout(()=>b.remove(),160)}
const away=e=>{const b=$('shz');if(b&&!b.contains(e.target)&&!$('bShare').contains(e.target)&&!going)shut()},key=e=>{if(e.key==='Escape'&&$('shz')){e.stopPropagation();e.preventDefault();shut();$('bShare').focus()}};
const size=n=>n>1e6?(n/1e6).toFixed(1)+' MB':Math.round(n/1e3)+' KB';
async function open(){if($('shz'))return shut();if(!A.S.screens.some(s=>!s.todo))return A.toast('There is no finished screen to share yet.');const b=document.createElement('div'),r=$('bShare').getBoundingClientRect();b.id='shz';b.setAttribute('role','dialog');b.setAttribute('aria-label','Share');b.style.top=r.bottom+8+'px';b.style.right=Math.max(8,innerWidth-r.right)+'px';document.body.append(b);$('bShare').setAttribute('aria-expanded','true');addEventListener('pointerdown',away,true);addEventListener('keydown',key,true);
  b.innerHTML=`<div class="szh"><span class="szi">${A.ui('files')}</span><div><b>${esc(slug(A.S.name))}-design.zip</b><p id="szt" role="status">Starting</p></div></div><div class="szb"><i id="szp"></i></div>`;going=1;
  try{const z=last=await make((t,p)=>{const e=$('szt');if(e){e.textContent=t;$('szp').style.transform=`scaleX(${p})`}});if(!going||!$('shz'))return;going=0;window.__zip=z;await A.save(z.name,z.blob,'application/zip');done(b,z)}catch(e){going=0;if(e==='stop')return;console.error(e);if($('shz'))b.innerHTML=`<div class="szh"><div><b>The zip was not saved</b><p>${esc(typeof e==='string'?e:e.message||'Something went wrong.')}</p></div></div><div class="szf"><button type="button" class="sec" id="szr">Try again</button></div>`;if($('szr'))$('szr').onclick=()=>{b.remove();open()}}}
function done(b,z){b.innerHTML=`<div class="szh ok"><span class="szi">${A.ui('check')}</span><div><b>${esc(z.name)}</b><p role="status">Saved, ${size(z.blob.size)}. ${many(z.screens,'screen')}, ${many(z.files.length,'file')}${z.todo?`. ${z.todo} not drawn yet, they are described`:''}</p></div></div>
  <div class="szg"><b>Now give the zip to a coding agent</b><p>Claude Code, Codex, Cursor or any other. It builds the app in the language you want.</p><div class="szs"><span>${esc(sentence())}</span><button type="button" class="ib" id="szc" aria-label="Copy" title="Copy">${A.ui('copy')}</button></div></div>
  <div class="szf"><button type="button" class="tx" data-sz="again">Save again</button><button type="button" class="tx" data-sz="html">Only the prototype</button><button type="button" class="tx" data-sz="talk">Prototype for comments</button><button type="button" class="tx" data-sz="in">Bring in comments</button></div>`;
  b.classList.add('done');$('szc').onclick=async()=>{try{await navigator.clipboard.writeText(sentence());$('szc').innerHTML=A.ui('check');$('szc').classList.add('pop');setTimeout(()=>$('szc')&&($('szc').innerHTML=A.ui('copy'),$('szc').classList.remove('pop')),1400)}catch{A.toast('Copying is blocked here. Select the sentence instead.')}};
  b.querySelectorAll('[data-sz]').forEach(x=>x.onclick=async()=>{const k=x.dataset.sz;if(k==='again')return A.save(z.name,z.blob,'application/zip');if(k==='in'){shut();return A.bringIn()}x.disabled=true;const old=x.textContent;x.textContent='Making it…';try{const h=await A.exportHtml(startOf(),k==='talk'),n=slug(A.S.name)+'-prototype.html';window.__export=h.html;await A.save(n,h.html,'text/html');A.toast(`${n} is saved.`)}catch(e){A.toast('The file was not saved. Try again.')}x.disabled=false;x.textContent=old})}
return {init(a,e){A=a;E=e},open,shut,make,sentence,get last(){return last}}})();
