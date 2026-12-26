// One agent works on the whole app, in one session. This file keeps what it was asked, thought and did, and shows it in the Agent tab while it happens.
// What the agent can keep in its head is limited. When the session is nearly full it is summed up by itself, and a new session starts with that summary.
// You write "@Cart ..." for another screen, and the agent offers a change elsewhere when the same words stand there. The queue itself is in agent.js.
const DizzySessions=(()=>{
let A,Q,all=false,pinned=true,shownKey='',sv,ses={no:1,list:[]},sesFor='';const open=new Map(),$=i=>document.getElementById(i),TK='dizzy-think';
const esc=s=>A.esc(s==null?'':String(s)),scr=id=>A.scr(id),nm=id=>scr(id)?.name||'a deleted screen',turns=()=>Q.list().filter(x=>x.st!=='gone'),of=id=>turns().filter(x=>x.sid===id),busy=x=>x.st==='run'||x.st==='wait';
const thinks=()=>{try{return localStorage.getItem(TK)!=='0'}catch{return true}};
const cut=(t,n)=>t.length>n?t.slice(0,n-1).trimEnd()+'…':t,cap=t=>t?t[0].toUpperCase()+t.slice(1):'';
const drawn=s=>s&&!s.todo&&s.html.includes('class="m');

/* ---- one session at a time. `list` holds the ones that are finished: {n, count, at, memory} */
const WIN=3000,mine=()=>{if(A.S.id!==sesFor){sesFor=A.S.id;ses={no:1,list:[]}}return ses},no=x=>x.ses||1,memory=()=>mine().list[mine().list.length-1]?.memory||'';
const home=()=>{all=false},follow=()=>{all=false;pinned=true};
/* one request as the agent remembers it. Lines are only added at the end, so the model never has to read the same words twice */
const line=x=>{const on=x.sid&&scr(x.sid)?.name;if(x.kind==='plan')return `Planned the app. ${x.did||''}`;if(x.kind==='replan')return `The person said about the plan: "${cut(plain(x.text),160)}". ${x.did||''}`;if(x.kind==='screen'&&!x.again)return `Drew ${on||x.text}. ${cut(x.did||'',130)}`;return `${on?on+': ':''}"${cut(plain(x.text),170)}". ${x.undone?'Done, and the person took it back.':cut(x.did||'Done.',150)}`};
const told=x=>turns().filter(t=>t!==x&&t.st==='done'&&t.kind!=='compact'&&no(t)===mine().no).sort((a,b)=>(a.fin||a.at||0)-(b.fin||b.at||0)).map(line);
const used=()=>Math.round((1500+memory().length+told().reduce((a,l)=>a+l.length+4,0))/3.7),full=()=>used()>WIN*.88;
const compact=()=>({memory:memory(),turns:told().slice(-70)});
function next(text){const s=mine();s.list.push({n:s.no,count:turns().filter(t=>no(t)===s.no&&t.kind!=='compact').length,at:Date.now(),memory:text});s.no++;save()}

/* ---- what happens, written down as it happens */
const last=(x,k)=>{const T=x.trace||[];for(let i=T.length-1;i>=0;i--)if(T[i].k===k)return T[i]};
const endStep=x=>{const s=last(x,'step');if(s&&s.s==null)s.s=Math.round((Date.now()-s.t)/1000)};
function begin(x,d){x.ses=mine().no;x.trace=[];x.calls=[];x.t0=Date.now();const b=d.brand||{},sel=(x.refs||[]).map(r=>r.label),L=[];
  if(sel.length)L.push(['Selected',sel.join(', ')]);else if(x.gap)L.push(['Place',x.gap.before?'after '+x.gap.before:'at the top']);
  const R=String(b.rules||'').split('\n').filter(t=>/^\s*[-•\d]/.test(t)).length;if(b.kit)L.push(['Design system',`${KIT.count} components${b.own?.length?`, ${b.own.length} made for this app`:''}, its colours, sizes and words`+(R?`, ${R} rules`:'')]);else if(b.rules||b.primary)L.push(['Design system','colours, sizes and words'+(R?`, ${R} rules`:'')]);
  if(d.facts?.length)L.push(['Facts',d.facts.join('; ')]);if(d.ctx?.log?.length||d.ctx?.memory)L.push(['Remembers',[d.ctx.memory&&'its notes from earlier sessions',d.ctx.log.length&&`${d.ctx.log.length} thing${d.ctx.log.length>1?'s':''} from this session`].filter(Boolean).join(' and ')]);if(d.s?.shows?.length)L.push(['From the plan',d.s.shows.join('; ')]);if(d.ctx?.seen?.length)L.push(['Looks at',d.ctx.seen.map(s=>s.name).join(', ')]);
  if(L.length)x.trace.push({k:'given',L})}
function hear(x,e){const T=x.trace=x.trace||[];
  if(e.type==='step'){endStep(x);T.push({k:'step',text:e.label,at:e.phase||'',t:Date.now()})}
  else if(e.type==='think'){let t=last(x,'think');if(!t||t.done)T.push(t={k:'think'});for(const k of ['think','do','keep'])if(e[k])t[k]=e[k];t.done=!!e.done;if(e.done&&!t.think&&!t.do)T.splice(T.indexOf(t),1)}
  else if(e.type==='write'){let t=T.find(t=>t.k==='write'&&t.n===e.k);if(!t)T.push(t={k:'write',n:e.k,at:e.at,role:e.role});t.text=e.text;t.done=!!e.done;t.s=Math.round(e.seconds)}
  else if(e.type==='check')T.push({k:'check',bad:e.bad||[],small:e.small||0,taps:e.taps,missing:e.missing||[]});
  else if(e.type==='asked')T.push({k:'asked',name:e.name,n:e.count});
  else if(e.type==='muse'){let t=last(x,'muse');if(!t||t.done||e.by&&t.by&&t.by!==e.by&&!e.done)T.push(t={k:'muse',by:e.by});if(e.text)t.text=e.text;t.size=Math.max(t.size||0,e.size||0);if(e.gone){t.gone=true;t.done=true}if(e.done){t.done=true;if(!e.by)t.gone=true}}
  else if(e.type==='own')T.push({k:'own',c:e.part.c,title:e.part.title,by:e.by});
  else if(e.type==='noown')T.push({k:'own',title:e.name,why:e.why});
  else if(e.type==='page')T.push({k:'page',shows:e.shows});
  else if(e.type==='said')T.push({k:'said',text:e.text,did:e.did||[]});
  else if(e.type==='notes'){const n=e.notes[e.notes.length-1];T.push({k:'notes',name:n.name,say:n.say,points:n.points})}
  else if(e.type==='call'){if(scr(e.to)&&e.named)(x.calls=x.calls||[]).push({to:e.to,ask:e.ask,named:true})}
  else return false;
  paint(x);return true}
// something that happened to a finished request, for example pictures that were found
function note(sid,t){const x=[...turns()].reverse().find(x=>x.sid===sid&&x.st==='done');if(!x)return;(x.trace=x.trace||[]).push(t);save();paint(x)}
/* a name or a number that changed here and still stands on another screen */
const texts=h=>{const d=new DOMParser().parseFromString(h||'','text/html'),L=[];d.querySelectorAll('style,script,svg').forEach(e=>e.remove());const w=d.createTreeWalker(d.body,4);while(w.nextNode()){const t=w.currentNode.data.trim();if(t)L.push(t)}return L};
function changed(x,before,after){const a=texts(before),b=texts(after);const gone=[...new Set(a)].filter(t=>!b.includes(t)),come=[...new Set(b)].filter(t=>!a.includes(t));x.diff=gone.length===come.length?gone.map((t,i)=>[t,come[i]]).filter(([o,n])=>o.length<60&&n.length<60&&(/\d/.test(o)||/\S\s+\S/.test(o))).slice(0,8):[]}
function propose(x){const D=x.diff||[];delete x.diff;if(!D.length||x.by||x.refs?.length||x.gap||x.targets?.length)return;for(const s of A.S.screens){if(s.id===x.sid||s.of||!drawn(s)||(x.calls||[]).some(c=>c.to===s.id)||x.calls?.filter(c=>!c.named).length>1)continue;const T=texts(s.html),P=D.filter(([o])=>T.includes(o));if(P.length)(x.calls=x.calls||[]).push({to:s.id,ask:P.slice(0,3).map(([o,n])=>`Change “${o}” to “${n}”`).join('. '),named:false})}}
function ended(x){x.fin=Date.now();endStep(x);(x.trace||[]).forEach(t=>t.done=true);if(x.st==='done')propose(x);if(x.st==='done')(x.calls||[]).forEach(c=>c.named&&!c.q&&call(x,c));save()}
/* ---- the same change on another screen: a request of its own, which does not lead to more */
function call(x,c){const s=scr(c.to);if(!s)return;c.no=false;const base={sid:s.id,text:c.ask,by:x.sid,parent:x.id,where:s.name};c.q=(drawn(s)?Q.push({...base,kind:'edit',i:null}):Q.push({...base,kind:'screen',s:DizzyPlan.plus(s,c.ask)})).id;save()}

/* ---- what the agent gets to know besides the request */
const RX=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const plain=t=>t.replace(/@(?=[\p{L}\d])/gu,'');
function mentioned(t,sid){return A.S.screens.filter(s=>s.id!==sid&&!s.of&&drawn(s)&&(new RegExp('@'+RX(s.name)+'(?![\\p{L}\\d])','iu').test(t)||new RegExp(`\\b(like|as|from|on|in|match(es|ing)?|copy)\\s+(the\\s+)?["“]?${RX(s.name)}["”]?(\\s+(screen|page)|['’]s|[.,!?]|$)`,'iu').test(t)))}
function ctx(x){if(!thinks())return null;const L=[...new Set([x.from,x.by].map(scr).filter(s=>s&&s.id!==x.sid&&drawn(s)).concat(mentioned(x.text||'',x.sid)))].slice(0,2);
  return {memory:memory(),log:told(x),seen:L.map(s=>({name:s.name,html:s.html})),by:x.by?nm(x.by):'',calls:!x.by}}
const words=x=>plain(x.text)+(x.here?` ("this" means ${x.here})`:'');

/* ---- kept beside the design in the project folder */
const slim=(x,i,n)=>{const {was,...y}=x;if(y.trace)y.trace=y.trace.map(t=>t.k==='write'&&t.text?.length>400&&i<n-30?{...t,text:t.text.slice(0,400)+'\n…'}:t);return y};
function save(){clearTimeout(sv);sv=setTimeout(()=>{const id=A.S.id,L=turns().filter(x=>!busy(x)).slice(-300);if(id&&L.length)fetch('/api/projects/'+id+'/agents',{method:'POST',headers:{'Content-Type':'application/json','X-Dizzy':'1'},body:JSON.stringify({turns:L.map((x,i)=>slim(x,i,L.length)),sessions:mine().list})}).catch(()=>{})},400)}
const light=x=>{const {was,trace,...y}=x;return trace?{...y,trace:trace.filter(t=>t.k!=='write').slice(-12)}:y};   // for the browser's own small store
async function load(){const id=A.S.id;if(!id)return;const d=await fetch('/api/projects/'+id+'/agents').then(r=>r.json()).catch(()=>null);if(!d||A.S.id!==id)return;Q.merge((d.turns||[]).filter(t=>t&&t.id&&t.project===id));if(d.sessions?.length>mine().list.length)ses={no:d.sessions[d.sessions.length-1].n+1,list:d.sessions};if(A.tab==='reqs')A.right()}

/* ---- the panel */
const STEPS={plan:'Planning',draw:'Drawing',check:'Checking',look:'Looking',fix:'Changing',walk:'Trying it',think:'Thinking',pics:'Looking for a picture'};
const what=d=>{const t=typeof d.title==='string'?d.title:typeof d.text==='string'?d.text:'',n=d.c&&(KIT.D[d.c]?.title||String(d.c).replace(/-/g,' '));return [n,t&&`“${cut(t,44)}”`,Array.isArray(d.items)&&`${d.items.length} items`].filter(Boolean).join(', ')};
function said(l){let d;try{d=JSON.parse(l.trim().replace(/,$/,''))}catch{return null}if(!d||typeof d!=='object')return null;if(d.do==='remove'||d.remove)return `Take out part ${d.n||''}`;if(d.do==='outside'||d.outside)return 'This is about something else';if(d.do==='after')return `Add ${what(d)}`;if(d.do==='replace')return `Change part ${d.n||''} to ${what(d)||'new values'}`;if(d.c)return cap(what(d));if(d.n&&(d.text||d.icon||d.img))return `Part ${d.n}: ${d.text?`“${cut(String(d.text),60)}”`:d.icon||d.img}`;if(d.n&&(d.set||d.style))return `Part ${d.n}: ${Object.entries({...d.set,...d.style}).map(([k,v])=>k+' '+(v&&typeof v==='object'?'':v)).join(', ')}`;return null}
const det=(key,sum,body,def)=>`<details data-det="${key}"${(open.has(key)?open.get(key):def)?' open':''}><summary>${sum}</summary>${body}</details>`;
function write(x,t,i){const s=t.text||'',tm=t.s?`, ${t.s} s`:'';if(/^\s*(<|<!)/.test(s)){const kb=s.length.toLocaleString('en');return t.done?`<li>${det(x.id+i,`Wrote ${kb} characters of the screen${tm}`,`<pre>${esc(s)}</pre>`)}</li>`:`<li class="on"><span>Writing the screen, ${kb} characters</span><pre class="lv">${esc(s.slice(-420))}</pre></li>`}
  if(/^\s*\{/.test(s)){const L=s.split('\n').filter(l=>l.trim()),W=L.map(said).filter(Boolean);if(W.length)return `<li${t.done?'':' class="on"'}><ul>${W.map(w=>`<li>${esc(w)}</li>`).join('')}</ul>${t.done?det(x.id+i,`Exactly what it wrote${tm}`,`<pre>${esc(s)}</pre>`):''}</li>`;return t.done?`<li>${det(x.id+i,`${t.at==='check'?'Decided where taps lead':t.at==='plan'?'Decided what this is about':'Answer'}${tm}`,`<pre>${esc(s)}</pre>`)}</li>`:`<li class="on"><pre class="lv">${esc(s)}</pre></li>`}
  return `<li${t.done?'':' class="on"'}><p>${esc(s)}</p></li>`}
function trace(x){return (x.trace||[]).map((t,i)=>{
  if(t.k==='step')return `<li class="st${t.s==null&&x.st==='run'?' on':''}"><b>${esc(t.text)}</b>${t.s?`<small>${t.s} s</small>`:''}</li>`;
  if(t.k==='think')return `<li class="th">${t.think?`<p>${esc(t.think)}</p>`:''}${t.do?`<p><b>Will do</b> ${esc(t.do)}</p>`:''}${t.keep?`<p><b>Stays</b> ${esc(t.keep)}</p>`:''}${!t.think&&!t.do?'<p>…</p>':''}</li>`;
  if(t.k==='write')return t.text?write(x,t,i):'';
  if(t.k==='given')return `<li>${det(x.id+'g','What it was given',`<dl>${t.L.map(([a,b])=>`<dt>${esc(a)}</dt><dd>${esc(cut(b,260))}</dd>`).join('')}</dl>`)}</li>`;
  if(t.k==='asked')return `<li class="ask1">Looked at <b>${esc(t.name)}</b> as an example, ${t.n} part${t.n===1?'':'s'}.</li>`;
  if(t.k==='muse')return t.gone?`<li>${esc(t.by||'The online thinker')} did not answer.</li>`:t.done?`<li>${t.text?det(x.id+i,`${esc(t.by)} thought it through online, ${(t.size||0).toLocaleString('en')} characters`,`<p class="mu1">… ${esc(t.text)}</p>`):`Answered by ${esc(t.by)}, a free online service.`}</li>`:`<li class="on"><small>${t.by?`Thinking with ${esc(t.by)}, a free online service`:'Looking for a free online thinker'}</small>${t.text?`<p class="mu1">${esc(t.text)}</p>`:t.size?`<p>Writing it down, ${t.size.toLocaleString('en')} characters</p>`:''}</li>`;
  if(t.k==='own')return `<li class="own1">${t.c?`Made a new component, <button class="tx" data-se="own" data-v="${esc(t.c)}">${esc(t.title)}</button>. It is in your design system now.`:`“${esc(t.title)}” did not come out right, so the closest component is used.`}</li>`;
  if(t.k==='page')return `<li>Worked out what belongs here: ${esc(t.shows.join('. '))}</li>`;
  if(t.k==='said')return `<li><p>${esc(t.text)}</p>${t.did?.length?`<small>${esc(cut(t.did.join(', '),200))}</small>`:''}</li>`;
  if(t.k==='notes')return `<li>${t.points?.length?det(x.id+i,`Read ${esc(t.name)}, ${t.points.length} point${t.points.length===1?'':'s'} for the design`,`<ul>${t.points.map(p=>`<li>${esc(p)}</li>`).join('')}</ul>`):`Read ${esc(t.name)}.`}</li>`;
  if(t.k==='pics')return `<li>Pictures: ${esc(t.text)}</li>`;
  if(t.k==='check')return `<li>${t.bad.length?`Measured the result. ${esc(t.bad.join('. '))}`:'Measured the result: no clear problems'}${t.taps!=null?`. ${t.taps} taps linked`:''}${t.missing.length?`. Not drawn yet: ${esc(t.missing.join(', '))}`:''}.</li>`;return ''}).join('')}
const callRow=(x,c,i)=>{const y=c.q&&Q.list().find(z=>z.id===c.q),n=esc(nm(c.to));return `<div class="cl1"><span>${c.q?'Also for':'The same stands on'} <b>${n}</b></span><p>${esc(c.ask)}</p>${c.q?`<small>${y?({wait:'Waiting',run:'Working now',done:y.did||'Done',fail:y.err||'Did not work',stop:'Stopped'})[y.st]||'':''}</small><div class="bt"><button class="sec" data-se="see" data-v="${c.to}">Show ${n}</button></div>`:c.no?'<small>Left as it is.</small>':`<div class="bt"><button class="pri" data-se="call" data-id="${x.id}" data-v="${i}">Change it there too</button><button class="sec" data-se="nocall" data-id="${x.id}" data-v="${i}">No</button></div>`}</div>`};
const clock=t=>t?new Date(t).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}):'';
const who=x=>x.by?`Because of the change on ${nm(x.by)}`:x.kind==='compact'?'Agent':'You';
function turn(x,newest){const w=x.trace?.length,steps=(x.trace||[]).filter(t=>t.k==='step').length,run=x.st==='run',body=`<ol class="tr" data-tr="${x.id}">${w?trace(x):''}</ol>`,on=x.where&&x.where!=='Screen'&&x.where!==nm(x.sid)?x.where.replace(new RegExp(`, ${RX(nm(x.sid))}$`),''):'';
  const pg=x.sid&&scr(x.sid);if(x.kind==='compact')return `<article class="tu by" data-turn="${x.id}"><div class="me"><small>Agent</small><span>My session was nearly full, so I wrote a summary and went on with it.</span></div>${run?body:''}${Q.result(x)}</article>`;
  return `<article class="tu${x.by?' by':''}" data-turn="${x.id}"><div class="me"><small>${esc(who(x))}${pg?` · <button class="tx" data-se="open" data-v="${x.sid}">${esc(pg.name)}</button>`:x.kind==='plan'||x.kind==='replan'?' · Plan':''}${on?', '+esc(on):''}</small><span>${esc(asks(x))}</span>${atts(x)}</div>${run?body:w?det(x.id,`${thought(x)?'Thought, then ':''}${steps} step${steps===1?'':'s'}${x.took?`, ${x.took} s`:''}`,body,newest):''}${(x.calls||[]).map((c,i)=>callRow(x,c,i)).join('')}${Q.result(x)}${DizzyHunt.more(x)}</article>`}
const asks=x=>x.show||(x.kind==='screen'&&x.s&&x.text===x.s.name?`Draw “${x.text}”`:x.text);
const atts=x=>x.att?.length?`<div class="at1">${x.att.map(a=>`<span>${a.src?`<img src="${esc(a.src)}" alt="">`:A.ui(a.k==='link'?'link':a.k==='img'||a.k==='pic'?'image':'component')}${esc(cut(a.label||'',26))}</span>`).join('')}</div>`:'';
const thought=x=>(x.trace||[]).some(t=>t.k==='think');
const status=()=>{const r=Q.running(),w=Q.list().filter(x=>x.st==='wait').length;return r?r.kind==='plan'?'Planning the app':(STEPS[Q.now().phase]||'Working')+(r.sid&&scr(r.sid)?` on ${nm(r.sid)}`:''):w?`${w} waiting`:''};
const meter=()=>{const p=Math.min(100,Math.round(used()/WIN*100));return `<button class="mtr" data-se="all" title="How much of its memory the agent uses. When it is full, it sums the session up and goes on by itself."><i style="--p:${p}"></i><span>Session ${mine().no}<small>${p}% full</small></span></button>`};
function head(){const st=status();return `<div class="sh"><i class="av${st&&!/waiting/.test(st)?' on':''}">${A.ui('sparkles')}</i><div><b>Dizzy agent</b><small>${esc(st||'On all screens')}</small></div>${meter()}</div>`}
const old=s=>{const k='ses'+s.n;return `<details class="os1" data-det="${k}"${open.get(k)?' open':''}><summary><b>Session ${s.n}</b><small>${s.count} request${s.count===1?'':'s'}, summed up</small></summary><div><p class="mem">${esc(s.memory).replace(/^- /gm,'• ')}</p>${open.get(k)?`<div class="ses">${turns().filter(x=>no(x)===s.n&&x.kind!=='compact').slice(-40).map(x=>turn(x,false)).join('')}</div>`:''}</div></details>`};
function one(){const L=turns().filter(x=>no(x)===mine().no||busy(x)).slice(-40),n=DizzyPlan.next();
  return head()+mine().list.map(old).join('')+`<div class="ses">${memory()?`<p class="mt from">Started with the summary of session ${mine().no-1}.</p>`:''}${L.length?L.map((x,i)=>turn(x,i===L.length-1)).join(''):memory()?'':`<p class="mt">I work on the whole app and remember what you ask here.</p><p class="mt">Write in the bar below. Select a part first to change only that. Type @ to send me to another screen.</p>`}${n?`<div class="nx1"><p>${esc(n.t)}</p><div class="bt">${n.b.map(([t,,s],i)=>`<button class="${i?'sec':'pri'}" data-se="nx" data-v="${i}">${esc(t)}${s?`<small>${esc(s)}</small>`:''}</button>`).join('')}</div></div>`:''}</div>`}
function every(){const T=turns(),s=mine(),h=Q.thinker();
  return `<div class="sh"><div><b>Memory and settings</b><small>One agent, one session at a time</small></div><button class="sec" data-se="one">Back</button></div>
  <div class="gp"><h4>What I have in my head</h4><div class="bar1"><i style="width:${Math.min(100,used()/WIN*100)}%"></i></div><p>${used().toLocaleString('en')} of ${WIN.toLocaleString('en')} tokens: ${told().length} finished request${told().length===1?'':'s'}${memory()?' and the summary of earlier sessions':''}. When this is nearly full I sum it up and start session ${s.no+1} by myself.</p>${memory()?`<p class="mem">${esc(memory()).replace(/^- /gm,'• ')}</p>`:''}<button class="sec" data-se="sum"${told().length>1&&!Q.list().some(x=>x.kind==='compact'&&busy(x))?'':' disabled'}>Sum up now</button></div>
  <div class="gp"><h4>How I think</h4><label class="ck"><input type="checkbox" data-se="think"${thinks()?' checked':''}><span>Think before changing something<br><small>Better results. Takes a few seconds more.</small></span></label>${h?`<label class="ck"><input type="checkbox" data-se="muse"${h.on?' checked':''}><span>Think big things through online<br><small>Plans, new pages and new components go to a free service without an account (${esc(h.services.join(', then '))}). It gets the name, the idea, your answers, your rules and the plan of the app, never your screens or pictures, and may keep what it gets. What files say goes there only if you allowed it at the start. Without it I plan on this Mac.</small></span></label><button class="tx" data-se="mine">Use my own service first</button>`:''}</div>
  <div class="gp"><h4>Everything that happened</h4>${T.length?`<ol class="lg">${T.slice(-60).reverse().map(x=>`<li><small>${clock(x.at)} · ${esc(x.kind==='plan'||x.kind==='replan'?'Plan':x.sid&&scr(x.sid)?nm(x.sid):'App')}</small><button class="tx" data-se="turn" data-v="${x.sid||''}" data-id="${x.id}">${esc(cut(asks(x),90))}</button><small>${esc(x.st==='done'?x.undone?'You took this back':x.did||`Done${x.took?` in ${x.took} s`:''}`:x.st==='run'?Q.now().label||'Working':x.st==='wait'?'Waiting':x.st==='stop'?'Stopped':x.err||'Did not work')}</small></li>`).join('')}</ol>`:'<p>Nothing yet.</p>'}</div>`}
const tab=()=>all?every():one();
function bind(R){const k=all?'*':A.S.id;if(k!==shownKey){shownKey=k;pinned=!all;if(all)R.scrollTop=0}
  R.querySelectorAll('details[data-det]').forEach(d=>d.ontoggle=()=>{const was=open.get(d.dataset.det);open.set(d.dataset.det,d.open);if(d.matches('.os1')&&d.open&&!was)A.right()});R.onscroll=()=>{if(A.tab==='reqs'&&!all)pinned=R.scrollHeight-R.scrollTop-R.clientHeight<70};DizzyHunt.bind(R);
  R.querySelectorAll('[data-se]').forEach(b=>b.type==='checkbox'?b.onchange=()=>{if(b.dataset.se==='muse')return Q.think(b.checked);try{localStorage.setItem(TK,b.checked?'1':'0')}catch{}}:b.onclick=()=>{const g=b.dataset.se,v=b.dataset.v,x=b.dataset.id&&Q.list().find(x=>x.id===b.dataset.id);
    if(g==='mine')return Q.service();if(g==='nx')return DizzyPlan.next()?.b[v]?.[1]();if(g==='sum'){all=false;return Q.compact()}if(g==='own'){A.flip('ds');return DizzySystem.open(v)}
    if(g==='all')all=true;if(g==='one')all=false;if((g==='open'||g==='see')&&scr(v)){all=false;A.side==='plan'&&A.flip('screens');A.open(v)}
    if(g==='turn'){all=false;open.set(b.dataset.id,true);if(no(x)<mine().no)open.set('ses'+no(x),true)}if(g==='call')call(x,x.calls[v]);if(g==='nocall'){x.calls[v].no=true;save()}A.right();
    if(g==='turn'){pinned=false;$('right').querySelector(`[data-turn="${b.dataset.id}"]`)?.scrollIntoView({block:'start'})}});down(R)}
const down=R=>{if(!all&&pinned&&A.tab==='reqs')R.scrollTop=R.scrollHeight;R.querySelectorAll('pre.lv').forEach(p=>p.scrollTop=p.scrollHeight)};
// while the agent writes only its own lines are drawn again
function paint(x){if(A.tab!=='reqs')return;const R=$('right'),el=R.querySelector(`[data-tr="${x.id}"]`);if(!el){if(!all)A.right();return}const g=getSelection();if(g&&!g.isCollapsed&&R.contains(g.anchorNode))return;el.innerHTML=trace(x);el.querySelectorAll('details[data-det]').forEach(d=>d.ontoggle=()=>open.set(d.dataset.det,d.open));const st=R.querySelector('.sh small'),s=status();if(st&&s&&!all)st.textContent=s;down(R)}

/* ---- "@Cart make the total bigger", "ask Cart to ...", "@all ..." */
const starts=(t,n)=>t.slice(0,n.length).toLowerCase()===n.toLowerCase()&&!/^[\p{L}\d]/u.test(t.slice(n.length));
function address(t){const L=A.S.screens.filter(s=>!s.of).sort((a,b)=>b.name.length-a.name.length),to=[];let r=t.trim(),m;
  while(m=/^(?:,\s*|and\s+)?@/i.exec(r)){const q=r.slice(m[0].length),e=/^(all screens|all agents|everything|all)(?![\p{L}\d])/iu.exec(q),s=!e&&L.find(s=>starts(q,s.name));if(e){L.filter(drawn).forEach(s=>to.includes(s)||to.push(s));r=q.slice(e[0].length).trim()}else if(s){to.includes(s)||to.push(s);r=q.slice(s.name.length).trim()}else break}
  if(!to.length&&(m=/^(?:please\s+)?(?:ask|tell|call)\s+(?:the\s+)?(?:agent\s+(?:of|for)\s+)?@?/i.exec(r))){const q=r.slice(m[0].length),s=L.find(s=>starts(q,s.name)),e=s&&/^(?:['’]s)?\s*(?:screen|page)?\s*(?:agent)?\s*(?:to|that|:)\s+/i.exec(q.slice(s.name.length));if(e){to.push(s);r=q.slice(s.name.length+e[0].length)}}
  return to.length?{to,text:cap(r.replace(/^[\s,:]+/,'').replace(/^to\s+/i,''))}:null}
// -> true when it was for other screens, a text when it was for this one, false when no screen was named
async function send(t){const a=address(t),S=A.S,c=S.cur;if(!a)return false;const here=A.side==='screens'?DizzyLocal.label():'';if(a.to.length===1&&a.to[0].id===c)return a.text||false;A.goTab('reqs');all=false;
  if(!a.text){A.open(a.to[0].id);return true}await A.need();
  a.to.forEach(s=>{const b={sid:s.id,text:a.text,from:s.id===c?null:c,here:s.id===c?'':here&&here!=='The screen'?`${here} on ${nm(c)}`:'',where:s.name};drawn(s)?Q.push({...b,kind:'edit',i:null}):Q.push({...b,kind:'screen',s:DizzyPlan.plus(s,a.text)})});if(a.to.length>1)A.toast(`I will change ${a.to.length} screens, one after the other.`);return true}
/* the list that opens after "@" */
let M=null;const closeM=()=>{M?.el.remove();M=null;$('ask').removeAttribute('aria-activedescendant')};
function menu(){const e=$('ask'),v=e.value.slice(0,e.selectionStart),m=/(?:^|[\s,(])@([\p{L}\d ]{0,30})$/u.exec(v);if(!m||!Q.on())return closeM();const f=m[1].toLowerCase(),L=[...A.S.screens.filter(s=>!s.of).map(s=>[s.name,s.id===A.S.cur?'This screen':s.todo?'Not drawn yet':'']),['all screens','One after the other']].filter(([n])=>n.toLowerCase().startsWith(f)&&!(f&&n.toLowerCase()===f.trimEnd()&&/ $/.test(f)));if(!L.length)return closeM();
  const at=v.length-m[1].length;if(!M){M={k:0,el:document.createElement('div')};M.el.id='atm';M.el.setAttribute('role','listbox');M.el.setAttribute('aria-label','Screens');$('dock').append(M.el)}M.L=L;M.at=at;M.k=Math.min(M.k,L.length-1);drawM()}
function drawM(){M.el.innerHTML=M.L.map(([n,s],i)=>`<button type="button" role="option" id="atm${i}" aria-selected="${i===M.k}" data-i="${i}"><span>${esc(n)}</span><small>${esc(s)}</small></button>`).join('');$('ask').setAttribute('aria-activedescendant','atm'+M.k);M.el.querySelectorAll('button').forEach(b=>{b.onpointerdown=e=>e.preventDefault();b.onclick=()=>take(+b.dataset.i)});M.el.children[M.k].scrollIntoView({block:'nearest'})}
function take(i){const e=$('ask'),n=M.L[i][0],a=e.value.slice(0,M.at),z=e.value.slice(e.selectionStart).replace(/^ /,'');e.value=a+n+' '+z;const p=(a+n+' ').length;closeM();e.focus();e.setSelectionRange(p,p)}
function key(e){if(!M)return;const k=e.key;if(k==='ArrowDown'||k==='ArrowUp'){M.k=(M.k+(k==='ArrowDown'?1:-1)+M.L.length)%M.L.length;drawM()}else if(k==='Enter'||k==='Tab')take(M.k);else if(k==='Escape')closeM();else return;e.preventDefault();e.stopImmediatePropagation()}
function init(a,q){A=a;Q=q;const e=$('ask');e.addEventListener('input',menu);e.addEventListener('click',menu);e.addEventListener('keydown',key,true);e.addEventListener('blur',()=>setTimeout(()=>document.activeElement!==e&&closeM(),150))}
return {init,changed,home,note,full,compact,next,used,get no(){return mine().no},get sessions(){return mine().list},begin,hear,ended,ctx,words,save,light,load,tab,bind,follow,send,address,get all(){return all},STEPS}})();
