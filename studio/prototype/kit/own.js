/* Components the agent made for one app. They live in the project (brand.own), look like every other component to the editor, and take the app's colours.
   A part is a small piece of HTML with gaps: {{title}}, {{text}}, {{value}}, and {{#items}}...{{/items}} for what repeats. data-tap on an element makes it a button.
   The HTML comes from a model, so only plain drawing elements and plain styles are let through. */
Object.assign(KIT,(()=>{
const K=KIT,OKTAG=new Set('div span p b i strong em small ul ol li button svg g path circle ellipse rect line polyline polygon text tspan defs lineargradient radialgradient stop clippath mask'.split(' ')),VOID=/^(script|style|iframe|object|embed|link|meta|base|form|input|textarea|select|img|image|video|audio|canvas|foreignobject|a|use|animate|set|template)$/;
const OKATTR=/^(style|viewbox|width|height|d|cx|cy|r|rx|ry|x|y|x1|x2|y1|y2|dx|dy|points|fill|fill-opacity|fill-rule|clip-rule|clip-path|mask|stroke|stroke-width|stroke-linecap|stroke-linejoin|stroke-dasharray|stroke-dashoffset|stroke-opacity|opacity|transform|text-anchor|dominant-baseline|font-size|font-weight|offset|stop-color|stop-opacity|gradientunits|gradienttransform|preserveaspectratio|id|data-tap|data-icon|aria-hidden|role|aria-label)$/;
const css=s=>String(s).split(';').map(x=>x.trim()).filter(x=>x&&!/url\s*\(\s*(?!["']?#)|expression|@|\\|javascript|position\s*:\s*(fixed|sticky)|behavior|z-index|^font-family|animation|^content\b/i.test(x)&&/^-?[a-z-]+\s*:/i.test(x)).join(';');
/* -> clean HTML, or '' when nothing usable is left */
function clean(html){const d=new DOMParser().parseFromString(`<body>${String(html).slice(0,14000)}</body>`,'text/html'),root=[...d.body.children].find(e=>OKTAG.has(e.localName.toLowerCase()));if(!root)return '';
  const go=e=>{for(const c of [...e.childNodes]){if(c.nodeType===8){c.remove();continue}if(c.nodeType!==1)continue;const n=c.localName.toLowerCase();if(VOID.test(n)||!OKTAG.has(n)){if(VOID.test(n))c.remove();else{go(c);c.replaceWith(...c.childNodes)}continue}go(c)}
    for(const a of [...e.attributes]){const k=a.name.toLowerCase();if(!OKATTR.test(k)||/javascript:|data:/i.test(a.value))e.removeAttribute(a.name);else if(k==='style'){const v=css(a.value);v?e.setAttribute('style',v):e.removeAttribute('style')}else if(/^(fill|stroke|mask|clip-path)$/.test(k)&&/url\s*\(\s*["']?(?!#)/i.test(a.value))e.removeAttribute(a.name)}
    if(e.namespaceURI==='http://www.w3.org/2000/svg'&&/^(text|tspan)$/.test(e.localName))for(const c of e.childNodes)if(c.nodeType===3)c.data=c.data.replace(/\{\{\s*(\w+)\s*\}\}/g,'{{=$1}}')};
  go(root);return root.outerHTML}
const FIELD=/^(title|text|value|badge|hint|icon|max|total)$/,ALSO={name:'title',label:'title',heading:'title',subtitle:'text',description:'text',caption:'text',detail:'text',price:'value',amount:'value',number:'value'};
const fix=t=>t.replace(/\{\{\s*([#/=]?)\s*(\w+)\s*\}\}/g,(m,a,k)=>{const q=k==='items'?k:FIELD.test(k)?k:ALSO[k.toLowerCase()]||'';return q?`{{${a}${q}}}`:''});
const H=K.h,num=v=>/^[\w.%#-]*$/.test(String(v??''))?String(v??''):'';
const wide=(tag,a)=>/^(div|p)$/i.test(tag)?a.replace(/style=(["'])([^"']*)\1/,(m,q,s)=>/(^|;)\s*(width|flex|min-width)\s*:/.test(s)||!/display\s*:\s*(flex|grid|block)/.test(s)?m:`style=${q}width:-webkit-fill-available;${/padding/.test(s)?'':'padding:0 14px;'}${s}${q}`):a;
/* data-tap -> a button, up to the end tag that belongs to it: a box inside must not end it early, or the rest of the page falls out of its frame. A button cannot hold another one */
function taps(t,pre){for(let m,n=0;n<200&&(m=/<(\w+)([^>]*?) data-tap(?:="[^"]*")?([^>]*)>/.exec(t));n++){const at=m.index,from=at+m[0].length,R=new RegExp(`<(/?)${m[1]}\\b[^>]*>`,'gi');R.lastIndex=from;let d=1,e=null,x;
    while(d&&(x=R.exec(t))){d+=x[1]?-1:/\/>$/.test(x[0])?0:1;if(!d)e=x}
    const inner=t.slice(from,e?e.index:from).replace(/ data-tap(?:="[^"]*")?/g,'').replace(/<(\/?)button\b/g,'<$1div');
    t=t.slice(0,at)+`<button${wide(m[1],m[2]+m[3])}${H.h(pre)}>${inner}</button>`+t.slice(e?e.index+e[0].length:from)}
  return t}
function fill(t,p,pre=''){t=t.replace(/\{\{#items\}\}([\s\S]*?)\{\{\/items\}\}/g,(m,b)=>(p.items||[]).slice(0,40).map((it,i)=>fill(b,it||{},`items.${i}`)).join(''));
  t=taps(t,pre);
  t=t.replace(/="([^"]*)"/g,(m,v)=>v.includes('{{')?`="${v.replace(/\{\{=?(\w+)\}\}/g,(x,k)=>num(p[k]))}"`:m);   // inside an attribute only plain numbers and words
  t=t.replace(/\{\{=(\w+)\}\}/g,(m,k)=>H.esc(p[k]??''));
  return t.replace(/\{\{icon\}\}/g,()=>H.ic((pre?pre+'.':'')+'icon')).replace(/\{\{(\w+)\}\}/g,(m,k)=>H.t((pre?pre+'.':'')+k))}
let last='[]';
function own(L){L=Array.isArray(L)?L:[];const k=JSON.stringify(L);if(k===last)return;last=k;for(let i=K.order.length-1;i>=0;i--)if(K.D[K.order[i]].own){delete K.D[K.order[i]];K.order.splice(i,1)}
  for(const o of L){if(!/^own-[a-z0-9-]{2,40}$/.test(o.c||''))continue;const h=fix(clean(o.html));if(!h)continue;const f=['title','text','value','badge','icon'].filter(x=>h.replace(/\{\{#items\}\}[\s\S]*?\{\{\/items\}\}/g,'').includes(x+'}}')),sub=/\{\{#items\}\}([\s\S]*?)\{\{\/items\}\}/.exec(h),g=sub?['title','text','value','badge','icon'].filter(x=>sub[1].includes(x+'}}')):[];
    const demo=JSON.parse(JSON.stringify(o.demo||{}));delete demo.c;
    K.def(o.c,'Made for this app',String(o.title||o.c.slice(4)).slice(0,40),String(o.use||'made for this app').slice(0,160),f.concat(sub?[`items[${g.join(',')||'title'}]`]:[]).join(','),'',p=>{const bare=!f.some(x=>H.has(x))&&!(p.items||[]).length;const q=bare?K.props({...demo,c:o.c}):p;if(bare)for(const x in q)if(x!=='c'&&p[x]==null)p[x]=q[x];return `<div class="own">${fill(h,q)}</div>`},demo,{own:1,rare:1,say:String(o.say||'')+' '+String(o.title||'')})}}
const use=K.use;
return {own,cleanOwn:clean,use(brand,screens,more){own((brand||{}).own);return use.call(K,brand,screens,more)}}})());
