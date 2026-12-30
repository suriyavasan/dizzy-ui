// What the person hands over on the first step: Word, PDF, text files, long text, pictures, links. Everything is read on this Mac; the agent takes its notes from it later.
const DizzySources=(()=>{
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])),many=(n,w)=>`${n.toLocaleString('en')} ${w}${n===1?'':'s'}`;
const MAX=8,LONG=1500,TYPES='.pdf,.docx,.doc,.rtf,.odt,.txt,.md,.csv,image/*',isUrl=t=>/^(https?:\/\/|www\.)\S+$/i.test(t);
let id=0;
const send=(u,o)=>fetch(u,{method:'POST',...o,headers:{'X-Dizzy':'1',...o.headers}}).then(async r=>{const d=await r.json().catch(()=>({}));if(!r.ok)throw Error(d.error||'This could not be read.');return d}).catch(e=>{throw Error(e instanceof TypeError?'The engine did not answer. Try again.':e.message)});
/* st.src: [{id,name,kind,text|pic,words,pages,cut,url,wait,err}] */
function add(st,x,work,draw){if(st.src.length>=MAX){draw(`At most ${MAX} things. Take one out first.`);return}const s={id:++id,wait:null,...x};st.src.push(s);if(work)s.wait=work().then(d=>{Object.assign(s,d)},e=>{s.err=e.message}).finally(()=>{s.wait=null;draw()});draw();return s}
const file=(st,f,draw)=>add(st,{name:f.name||'Picture',kind:/^image\//.test(f.type)?'pic':'text'},()=>f.size>4e7?Promise.reject(Error('This file is too large (40 MB at most).')):send('/api/source?name='+encodeURIComponent(f.name||'picture.png'),{body:f}),draw);
const link=(st,u,draw)=>st.src.some(s=>s.url===u)?0:add(st,{name:u.replace(/^https?:\/\/(www\.)?/i,'').slice(0,60),kind:'text',url:u},()=>send('/api/source/link',{headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})}),draw);
const paste=(st,t,draw)=>add(st,{name:`Pasted text ${st.src.filter(s=>/^Pasted/.test(s.name)).length+1}`,kind:'text',text:t.slice(0,120000),words:t.trim().split(/\s+/).length,cut:t.length>120000},null,draw);
const good=st=>st.src.filter(s=>!s.err&&!s.wait&&(s.text||s.pic)),settled=st=>Promise.all(st.src.map(s=>s.wait).filter(Boolean)),key=st=>good(st).map(s=>s.id).join(','),pack=st=>good(st).map(({name,kind,text,pic})=>({name,kind,...(kind==='pic'?{pic}:{text})}));
const about=s=>s.wait?(s.url?'Reading the page':'Reading'):s.err?s.err:s.kind==='pic'?'Image':[s.pages&&many(s.pages,'page'),many(s.words||0,'word'),s.cut&&'only the beginning is used'].filter(Boolean).join(', ');
/* box: where it stands. area: the field for the idea, which takes pasted and dropped things as well */
function mount(box,area,drop,st,A,changed){let open=false,said='';
  const draw=t=>{said=typeof t==='string'?t:'';if(!box.isConnected)return;const typed=box.querySelector('#nSu')?.value||'',foc=document.activeElement?.id;
    box.innerHTML=`<div class="srb"><label class="sec fil1">${A.ui('plus')||''}<span>Add files or images</span><input type="file" id="nSf" multiple accept="${TYPES}"></label><button type="button" class="sec" id="nSl" aria-expanded="${open}">Add a link</button><small>Word, PDF, long text, screenshots, sketches. You can also paste or drop them here.</small></div>
    ${open?`<form class="srl" id="nSg"><input id="nSu" type="text" inputmode="url" autocomplete="off" placeholder="https://" aria-label="Link to read" value="${esc(typed)}"><button class="pri">Read it</button></form>`:''}${said?`<p class="sre" role="alert">${esc(said)}</p>`:''}
    ${st.src.length?`<ul class="srq">${st.src.map(s=>`<li class="${s.err?'bad':''}">${s.wait?'<span class="spin"></span>':s.pic?`<img src="${s.pic}" alt="">`:`<span class="ext">${esc(s.url?'WEB':s.kind==='pic'?'IMG':(/\.(\w{2,4})$/.exec(s.name)||[,'TXT'])[1].toUpperCase())}</span>`}<div><b>${esc(s.name)}</b><small>${esc(about(s))}</small></div><button type="button" class="ib" data-x="${s.id}" aria-label="Remove ${esc(s.name)}">${A.ui('close')||'×'}</button></li>`).join('')}</ul>`:''}`;
    box.querySelector('#nSf').onchange=e=>{[...e.target.files].forEach(f=>file(st,f,draw))};box.querySelector('#nSl').onclick=()=>{open=!open;draw();box.querySelector('#nSu')?.focus()};
    const g=box.querySelector('#nSg');if(g)g.onsubmit=e=>{e.preventDefault();const u=box.querySelector('#nSu').value.trim();if(!/^(https?:\/\/)?[^\s/]+\.[^\s/]{2,}/i.test(u))return draw('This does not look like a link.');box.querySelector('#nSu').value='';open=false;link(st,u,draw)};
    box.querySelectorAll('[data-x]').forEach(b=>b.onclick=()=>{st.src=st.src.filter(s=>s.id!==+b.dataset.x);draw()});if(foc)document.getElementById(foc)?.focus();changed()};
  area.addEventListener('paste',e=>{const D=e.clipboardData;if(!D)return;const F=[...D.files];if(F.length){e.preventDefault();return F.forEach(f=>file(st,f,draw))}const t=D.getData('text/plain');if(isUrl(t.trim())){e.preventDefault();return link(st,t.trim(),draw)}if(t.length>LONG){e.preventDefault();paste(st,t,draw)}});
  drop.ondragover=e=>{if([...e.dataTransfer?.types||[]].some(t=>/Files|uri-list/.test(t))){e.preventDefault();drop.classList.add('drp')}};drop.ondragleave=e=>{if(!drop.contains(e.relatedTarget))drop.classList.remove('drp')};
  drop.ondrop=e=>{drop.classList.remove('drp');const D=e.dataTransfer;if(!D)return;if(D.files.length){e.preventDefault();[...D.files].forEach(f=>file(st,f,draw))}else{const u=(D.getData('text/uri-list')||'').split('\n')[0].trim();if(isUrl(u)){e.preventDefault();link(st,u,draw)}}};
  draw();return draw}
return {mount,settled,key,pack,good}})();
