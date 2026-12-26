// Pictures by asking: "use a photo of a lake", "another picture", "search online for sushi". The words are read here, the photos come from the engine,
// and the change is a turn of the agent like any other: steps, result, undo, and a few other photos to pick from.
const DizzyHunt=(()=>{
let A,E;const PIC=/\b(photo(?:graph)?|picture|image|pic|cover)s?\b/i,seen=new Map(),esc=t=>A.esc(t),wait=n=>new Promise(r=>setTimeout(r,n));
const NOT=/\b(add|insert|remove|delete|hide|without|bigger|smaller|larger|wider|taller|round(?:ed|er)?|corners?|crop|shadow|border|above|below|under|gallery|screens?|pages?|text|title|button|icon|size|height|dark(?:er)?|light(?:er)?|blur)\b/i;
const DO=/\b(use|change|replace|swap|find|search|look|show|different|another|other|new|better|get|pick|try|put|make|set|give|suggest)\b/i,WEB=/\b(online|internet|web|google)\b/i;
const tidy=t=>{t=(t||'').replace(/^[\s,:]+|[\s.!?,]+$/g,'').replace(/^(?:(?:an?|the|some|one|of|with|please|me)\s+)+/i,'').replace(/\s+(instead|please|here|there|for this|for it|now)$/i,'').replace(/^(?:different|another|other|new|better|nicer?|one|photo|picture|image)$/i,'').trim();return t.slice(0,60)};
/* what the words ask for: {q: what it shows ('' = another one), web, of: which picture is meant} */
function read(t){t=t.trim();const web=WEB.test(t);if(t.length>140||!DO.test(t)||NOT.test(t)||!(PIC.test(t)||/\b(another|different|other) one\b/i.test(t)||web&&/\bfor\b/i.test(t)))return null;
  let s=t.replace(/\b(?:(?:from|on|in|over)\s+)?(?:the\s+)?(?:internet|web|google|online)\b/ig,' ').replace(/\s+/g,' ').trim(),of='',q='',m;
  // "change the photo of Mia to a lake": the first name says which one is meant
  if((m=/\b(?:change|replace|swap)\s+(?:the\s+|this\s+)?(?:photo|picture|image|pic|cover)s?\s+(?:of|on|in|at|next to)\s+(.+?)(?:\s+(?:to|with|by|for|into)\s+(.+))?$/i.exec(s))){of=tidy(m[1]);q=m[2]||''}
  else if((m=/\b(?:photo|picture|image|pic|cover)s?\s+(?:that\s+shows?|of|with|showing|about|to|into|by)\s+(.+)$/i.exec(s)))q=m[1];
  else if((m=/\b(?:search|look)\s+(?:for\s+)(.+)$/i.exec(s)))q=m[1];
  else if((m=/\b(?:use|find|get|show|try|pick|put|give|suggest|want|with|to)\s+(?:me\s+)?(?:an?|some|the)?\s*(.+?)\s+(?:photo|picture|image|pic|cover)s?\b/i.exec(s)))q=m[1];
  if((m=/^(?:an?\s+)?(?:.*?\b)?(?:photo|picture|image|pic)s?\s+(?:of|with|showing)\s+(.+)$/i.exec(q)))q=m[1];
  q=tidy(q.replace(/\b(?:photo|picture|image|pic)s?$/i,''));q=q.split(/\s+/).filter(w=>!/^(different|another|other|new|better|nicer|this|that)$/i.test(w)).join(' ');return {q,web,of}}

/* which picture: the selected one, the only one in the selected part, the named one, or the only one on the screen */
const isPic=e=>e.dataset?.im!==undefined||e.matches?.('img'),cards=e=>{const c=e.closest('[data-n]')||e.closest('[data-c]')||e.parentElement;return c?c.textContent:''};
function target(L,of){const root=A.P?.el;if(!root)return null;const all=r=>[...(isPic(r)?[r]:[]),...r.querySelectorAll('[data-im],img')].filter(e=>isPic(e)&&!(e.matches('img')&&e.closest('[data-im]')));let R=L.length?L.flatMap(all):all(root);R=[...new Set(R)];if(!R.length&&L.length){const u=L[0].closest('[data-im],img');if(u)R=[u]}
  if(of){const w=of.toLowerCase().replace(/^(?:the|first|top)\s+/,''),H=(R.length?R:all(root)).filter(e=>cards(e).toLowerCase().includes(w));if(H.length)R=[H.sort((a,b)=>cards(a).length-cards(b).length)[0]];else if(!L.length)return null}
  if(!R.length)return null;return R.length===1?R[0]:L.length===1&&!L[0].matches('.m')&&L[0].dataset.c!=='carousel'&&R.length<2?R[0]:null}

/* true when this was about a picture and is taken care of */
function asked(t,L){const w=A.AG.on&&!A.cur().todo&&read(t);if(!w)return false;const e=target(L,w.of);if(!e){if(!w.web)return false;A.toast('Click the picture you mean, then say it again.');const a=document.getElementById('ask');if(!a.value)a.value=t;return true}
  const [r]=DizzyLocal.refs([e]),s=A.cur(),lab=(cards(e).trim().replace(/\s+/g,' ').split(/(?<=[a-z])(?=[A-Z\d])/)[0]||'').slice(0,26);r.label='Picture';A.AG.need().then(()=>A.AG.push({kind:'pics',sid:s.id,refs:[r],text:t,want:{q:w.q,web:w.web},of:lab,where:'Picture, '+s.name}));A.goTab('reqs');return true}

/* ---- the work itself. `say` sends what happens to the same place the engine's messages go */
const post=async(u,d)=>(await E.post(u,d)).json().catch(()=>({}));
function now(x){const s=A.scr(x.sid),d=s&&E.holder(s.html),el=d&&DizzyLocal.find(d,x.refs[0]);if(!el)return null;if(el.dataset.im===undefined||!E.kitHtml(s.html))return {src:el.getAttribute('src')||'',q:el.getAttribute('alt')||'',free:true};const v=KIT.pic(KIT.get(KIT.read(el.closest('[data-c]')),el.dataset.im));return {src:v?.src||'',q:v?.q||''}}
async function run(x,say){const t0=Date.now(),end=(ok,error)=>say({type:'done',ok,error,stopped:x.halt||undefined,seconds:Math.round((Date.now()-t0)/1000)});
  try{const n=now(x);if(!n)return end(false,'The picture is not on the screen any more.');const w=x.want,q=(w.q||n.q||x.of||'').trim(),key=x.sid+(x.refs[0].k||'')+(x.refs[0].key||x.refs[0].i),S=seen.get(key)||seen.set(key,new Set).get(key);if(n.src)S.add(n.src);let list=[],web=w.web,err='',t=w.pick;
    if(!t){const look=async(q,on)=>{say({type:'step',label:`${on?'Searching online for':'Looking on this Mac for'} “${q||'any photo'}”`,phase:'pics'});const r=await post('/api/pics/find',{q,web:on});if(r.error)err=r.error;return r.list||[]},id=p=>p.src||p.page;
      if(!q&&web)return end(false,'Say what the picture should show, for example “search online for a red bicycle”.');list=await look(q,web);if(x.halt)return end(false);
      if(!list.filter(p=>!S.has(id(p))).length&&!web&&q){web=true;if(A.S.brand.pics==='auto'||A.S.brand.pics==='web')list=await look(q,true);else if(!list.length)return end(false,`No photo of “${q}” on this Mac. Say “search online for ${q}” and I look on the internet.`)}
      if(x.halt)return end(false);if(!list.length)return end(false,err||`I found no photo of “${q}”. Try one or two simple words.`);const F=list.filter(p=>!S.has(id(p)));if(!F.length)S.clear();t=(F.length?F:list)[0];S.add(id(t));x.opts=(F.length?F:list).filter(p=>p!==t).slice(0,5);x.q=q}
    say({type:'step',label:'Putting it on the screen',phase:'pics'});let k={src:t.src,by:t.by,lic:t.lic,page:t.page};if(!t.src){k=await post('/api/pics/keep',{project:A.S.id,...t});if(!k.src)return end(false,k.error||'The photo could not be saved. Try another one.')}
    if(x.halt)return end(false);S.add(k.src);const {src,by,lic,page}=k,v={q:x.q||q,src,...(by?{by}:{}),...(lic?{lic}:{}),...(page?{page}:{})},who=by&&by!=='Your picture'?` Photo by ${String(by).slice(0,40)}.`:'';await wait(120);
    say({type:'part',changes:[{id:x.refs[0].k,key:x.refs[0].key,value:v}],said:`${w.pick?'Now the photo you picked':q?`Now a photo of “${q}”`:'Now another photo'}${t.src?'':', found online'}.${who}`});end(true)}
  catch(e){console.error(e);end(false,'The photo search did not answer. Try again.')}}
/* a screen that is not made of parts: the picture itself is changed. The parts go the usual way */
function arrive(x,e){const s=A.scr(x.sid);if(!s)return 0;if(E.kitHtml(s.html))return DizzyLocal.arrive(x,e);const d=E.holder(s.html),el=DizzyLocal.find(d,x.refs[0]);if(!el)return 0;el.setAttribute('src',e.changes[0].value.src);el.removeAttribute('srcset');s.html=d.innerHTML;return 1}
/* other photos under the answer, one click away */
const more=x=>x.kind==='pics'&&x.st==='done'&&x.opts?.length&&!x.undone?`<div class="opt1" role="group" aria-label="Other photos">${x.opts.map((p,i)=>`<button type="button" data-hp="${x.id}:${i}" aria-label="Use photo ${i+2} instead" title="${esc([p.by,p.lic].filter(Boolean).join(', ')||'Use this one')}"><img src="${esc(p.thumb)}" alt="" loading="lazy"></button>`).join('')}<button type="button" class="tx" data-hn="${x.id}">Others</button></div>`:'';
function bind(R){const get=i=>A.AG.list.find(x=>x.id===i),go=(x,want,text)=>A.AG.push({kind:'pics',sid:x.sid,refs:x.refs,q:x.q,of:x.of,want,text,where:x.where});
  R.querySelectorAll('[data-hp]').forEach(b=>b.onclick=()=>{const [i,k]=b.dataset.hp.split(':'),x=get(i),p=x?.opts?.[k];if(!p)return;b.classList.add('wait');go(x,{q:x.q,pick:p},'This photo instead')});
  R.querySelectorAll('[data-hn]').forEach(b=>b.onclick=()=>{const x=get(b.dataset.hn);x&&go(x,{q:x.q,web:x.want.web},`Another photo of “${x.q}”`)})}
return {init(a,e){A=a;E=e},asked,read,run,arrive,more,bind}})();
