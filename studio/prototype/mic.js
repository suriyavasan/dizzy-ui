// Speak instead of typing. The words appear in the message box while you talk; nothing is sent until you press Send.
// The sound goes to the engine on this Mac (engine/speech.py, Moonshine tiny) and is not kept.
const DizzyMic=(()=>{
const $=i=>document.getElementById(i),RATE=16000;let A,st=null,b=null,pend=null;
const WORK="registerProcessor('dz-mic',class extends AudioWorkletProcessor{constructor(){super();this.a=[];this.n=0}process(i){const c=i[0][0];if(c){this.a.push(c.slice());this.n+=c.length;if(this.n>=sampleRate*.064){const o=new Float32Array(this.n);let k=0;for(const x of this.a){o.set(x,k);k+=x.length}this.port.postMessage(o,[o.buffer]);this.a=[];this.n=0}}return true}})";
const down=(a,from)=>{if(from===RATE)return a;const r=from/RATE,o=new Float32Array(Math.floor(a.length/r));for(let i=0;i<o.length;i++){const s=Math.floor(i*r),e=Math.max(s+1,Math.floor((i+1)*r));let v=0;for(let k=s;k<e;k++)v+=a[k];o[i]=v/(e-s)}return o};
const len=L=>L.reduce((n,x)=>n+x.length,0),pcm=L=>{const o=new Int16Array(len(L));let k=0;for(const x of L)for(const v of x)o[k++]=Math.max(-1,Math.min(1,v))*32767;return o.buffer};
async function hear(L){const r=await fetch('/api/speech',{method:'POST',headers:{'Content-Type':'application/octet-stream','X-Dizzy':'1'},body:pcm(L)}),d=await r.json().catch(()=>({}));if(!r.ok)throw Error(d.error||'The engine could not listen.');return d.text||''}
const join=(...t)=>t.filter(Boolean).join(' '),put=(s,now='')=>{if(st!==s&&!s.ending)return;const e=$('ask');e.value=join(s.base,...s.done,now);s.shown=e.value;DizzyBox.draw();e.scrollTop=e.scrollHeight};
function look(){if(!b)return;const on=!!st;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);b.title=on?'Stop listening':'Speak (⌥ Space)';b.setAttribute('aria-label',on?'Stop listening':'Speak');if(on)$('ask').placeholder=st.ctx?'Listening':'One moment';else{b.style.removeProperty('--lv');A.dock()}}
// a part of the speech is finished: its words stay. Parts are heard one after another
function close(s){const L=s.seg;if(!L.length)return;const spoke=s.spoke;s.seg=[];s.spoke=s.still=s.last=0;if(!spoke)return;s.gen++;s.work=s.work.then(()=>hear(L)).then(t=>{if(!s.dropped){if(t)s.done.push(t);put(s)}}).catch(x=>fail(s,x))}
function fail(s,x){if(s.dropped)return;s.dropped=true;if(st===s){st=null;free(s);look()}A.toast(x.message)}
function take(s,x){let e=0;for(const v of x)e+=v*v;e=Math.sqrt(e/x.length);const t=x.length/RATE;s.floor=Math.min(.02,e<s.floor?e*.5+s.floor*.5:s.floor*1.004+1e-6);const loud=e>Math.max(.006,s.floor*3);
  b.style.setProperty('--lv',Math.min(1,e*9).toFixed(2));s.seg.push(x);if(loud){s.spoke+=t;s.still=0;s.quiet=0}else{s.still+=t;s.quiet+=t}
  if(!s.spoke){while(len(s.seg)>RATE*.45)s.seg.shift()}   // keep just enough from before the first word
  const n=len(s.seg)/RATE;if(s.spoke&&(s.still>.8&&n>1.2||n>24))close(s);
  else if(s.spoke>.25&&!s.busy&&n-s.last>.5){s.last=n;s.busy=true;const g=s.gen,L=[...s.seg];s.work=s.work.then(()=>hear(L)).then(t=>{if(g===s.gen&&t&&st===s)put(s,t)}).catch(x=>fail(s,x)).finally(()=>s.busy=false)}
  if(!$('dock').getClientRects().length)return stop();if(s.quiet>(s.done.length||s.spoke?6:9)){if(!s.done.length&&!s.spoke)A.toast('I did not hear anything. Is the right microphone chosen?');stop()}}
async function start(){if(st)return;const s=st={base:$('ask').value.trim(),done:[],seg:[],spoke:0,still:0,quiet:0,last:0,floor:.004,gen:0,busy:false,work:Promise.resolve()};look();
  fetch('/api/speech/warm',{method:'POST',headers:{'X-Dizzy':'1'}}).catch(()=>{});
  try{if(!navigator.mediaDevices?.getUserMedia)throw Object.assign(Error(),{name:'NotSupported'});s.media=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true,autoGainControl:true}});if(st!==s)return free(s);
    try{s.ctx=new AudioContext({sampleRate:RATE});s.src=s.ctx.createMediaStreamSource(s.media)}catch{s.ctx?.close();s.ctx=new AudioContext();s.src=s.ctx.createMediaStreamSource(s.media)}
    const u=URL.createObjectURL(new Blob([WORK],{type:'text/javascript'}));await s.ctx.audioWorklet.addModule(u);URL.revokeObjectURL(u);if(st!==s)return free(s);await s.ctx.resume();s.node=new AudioWorkletNode(s.ctx,'dz-mic');s.node.port.onmessage=e=>{if(st===s)take(s,down(e.data,s.ctx.sampleRate))};s.src.connect(s.node);s.media.getAudioTracks()[0].onended=()=>stop();look()}
  catch(e){free(s);if(st===s){st=null;look()}A.toast(/NotAllowed|Security/.test(e.name)?'The microphone is blocked. Allow it for this page in your browser, and for the browser in System Settings.':/NotFound|Overconstrained/.test(e.name)?'No microphone found.':e.name==='NotSupported'?'This browser cannot use the microphone here.':'The microphone did not start.')}}
function free(s){s.media?.getTracks().forEach(t=>{t.onended=null;t.stop()});if(s.node)s.node.port.onmessage=null;if(s.ctx&&s.ctx.state!=='closed')s.ctx.close()}
// the last words are still being written when the microphone is already off
function stop(){const s=st;if(!s)return Promise.resolve();s.ending=true;close(s);st=null;free(s);look();return pend=s.work.then(()=>{pend=null;if(s.dropped)return;const e=$('ask');if(e.value===s.shown&&s.done.length===1&&!s.base)e.value=e.value.replace(/^([^.!?]*)\.$/,'$1');if(!document.querySelector('dialog[open]'))e.focus({preventScroll:true})})}
function cancel(){const s=st;if(!s)return;s.dropped=true;st=null;free(s);$('ask').value=s.base;look();DizzyBox.draw()}
function show(on){if(b)b.hidden=!on}
return {init(a){A=a;b=document.createElement('button');b.type='button';b.id='mic';b.className='ib';b.hidden=true;b.innerHTML='<svg class="ui" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19v3"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><rect x="9" y="2" width="6" height="13" rx="3"/></svg>';$('send').before(b);b.onclick=()=>st?stop():start();look();
  document.addEventListener('submit',e=>{if((st||pend)&&e.target===$('dock')){e.preventDefault();e.stopImmediatePropagation();(st?stop():pend).then(()=>{if($('ask').value.trim())$('dock').requestSubmit()})}},true);
  $('ask').addEventListener('input',()=>{const s=st;if(s){s.dropped=true;st=null;free(s);look()}});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&st){e.preventDefault();e.stopImmediatePropagation();cancel()}else if(e.altKey&&e.code==='Space'&&!e.metaKey&&!e.ctrlKey&&!b.hidden&&!document.querySelector('dialog[open]')&&!!$('dock').getClientRects().length){e.preventDefault();e.stopImmediatePropagation();st?stop():start()}},true);addEventListener('pagehide',cancel)},
  show,start,stop,cancel,get on(){return !!st}}})();
