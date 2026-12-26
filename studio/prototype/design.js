// Design system generator, the CSS every phone screen uses, and the player that runs screens (in the editor and in exported files).
const lin=v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4, gam=v=>v<=.0031308?12.92*v:1.055*v**(1/2.4)-.055;
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255);
function toLch(hex){const [r,g,b]=rgb(hex).map(lin);
  const l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b),m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b),s=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b);
  const L=.2104542553*l+.793617785*m-.0040720468*s,A=1.9779984951*l-2.428592205*m+.4505937099*s,B=.0259040371*l+.7827717662*m-.808675766*s;
  return [L,Math.hypot(A,B),(Math.atan2(B,A)*180/Math.PI+360)%360]}
function toHex(L,C,H){for(let c=C;;c-=.004){const a=Math.max(c,0)*Math.cos(H*Math.PI/180),b=Math.max(c,0)*Math.sin(H*Math.PI/180);
  const l=(L+.3963377774*a+.2158037573*b)**3,m=(L-.1055613458*a-.0638541728*b)**3,s=(L-.0894841775*a-1.291485548*b)**3;
  const o=[4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s];
  if(c<=0||o.every(v=>v>-.001&&v<1.001))return '#'+o.map(v=>Math.round(Math.min(1,Math.max(0,gam(Math.max(v,0))))*255).toString(16).padStart(2,'0')).join('')}}
const lum=h=>{const [r,g,b]=rgb(h).map(lin);return .2126*r+.7152*g+.0722*b};
const contrast=(a,b)=>{const x=lum(a),y=lum(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const STEPS=[50,100,200,300,400,500,600,700,800,900], LS=[.975,.945,.89,.82,.73,.64,.55,.46,.37,.28];
const mix=(a,b,t)=>a+(b-a)*t;
// The chosen colour stays exact at the step closest to its lightness; the others are spread around it.
function ramp(hex){const [L,C,H]=toLch(hex);let k=0;LS.forEach((v,i)=>{if(Math.abs(v-L)<Math.abs(LS[k]-L))k=i});
  return {k,c:STEPS.map((_,i)=>i===k?hex.toLowerCase():i<k?toHex(mix(.977,L,i/k),C*mix(.16,1,(i/k)**.8),H):toHex(mix(L,.23,(i-k)/(9-k)),C*mix(1,.5,(i-k)/(9-k)),H))}}
const SYSFONT=['SF Pro'];   // on the device already, nothing to load
const FONTS={'SF Pro':'sans-serif',Roboto:'sans-serif','Roboto Flex':'sans-serif',Geist:'sans-serif','Source Sans 3':'sans-serif','Public Sans':'sans-serif','Open Sans':'sans-serif',Figtree:'sans-serif',Inter:'sans-serif',Sora:'sans-serif','Nunito Sans':'sans-serif','DM Sans':'sans-serif','Plus Jakarta Sans':'sans-serif',Manrope:'sans-serif',Outfit:'sans-serif',Rubik:'sans-serif',Quicksand:'sans-serif','Space Grotesk':'sans-serif',Archivo:'sans-serif','Bricolage Grotesque':'sans-serif','Source Serif 4':'serif',Fraunces:'serif','Playfair Display':'serif',Lora:'serif','JetBrains Mono':'monospace','Space Mono':'monospace','Poppins':'sans-serif','Lexend':'sans-serif','Work Sans':'sans-serif','Hanken Grotesk':'sans-serif','Red Hat Display':'sans-serif','Urbanist':'sans-serif','Onest':'sans-serif','Syne':'sans-serif','Unbounded':'sans-serif','Epilogue':'sans-serif','Karla':'sans-serif','Mulish':'sans-serif','Barlow':'sans-serif','Barlow Condensed':'sans-serif','Oswald':'sans-serif','Fredoka':'sans-serif','Baloo 2':'sans-serif','Comfortaa':'sans-serif','Exo 2':'sans-serif','Chakra Petch':'sans-serif','Orbitron':'sans-serif','Rajdhani':'sans-serif','IBM Plex Sans':'sans-serif','IBM Plex Mono':'monospace','Roboto Slab':'serif','Zilla Slab':'serif','Cormorant Garamond':'serif','Bodoni Moda':'serif','Libre Baskerville':'serif','Crimson Pro':'serif','Newsreader':'serif','Literata':'serif','Caveat':'sans-serif','Instrument Serif':'serif','DM Serif Display':'serif','Abril Fatface':'serif','Gloock':'serif','Bebas Neue':'sans-serif','Anton':'sans-serif','Righteous':'sans-serif','Shrikhand':'sans-serif','Pixelify Sans':'monospace','VT323':'monospace','Special Elite':'serif','Permanent Marker':'sans-serif','Courier Prime':'monospace','Limelight':'serif','Monoton':'sans-serif','Chewy':'sans-serif','Marcellus':'serif','Cinzel':'serif','Italiana':'sans-serif','Archivo Black':'sans-serif','Bungee':'sans-serif','Josefin Sans':'sans-serif','Jost':'sans-serif','Albert Sans':'sans-serif','Atkinson Hyperlegible':'sans-serif'};
const FONTW={'Atkinson Hyperlegible':'400;700','Libre Baskerville':'400;700','Instrument Serif':'400','DM Serif Display':'400','Abril Fatface':'400','Gloock':'400','Bebas Neue':'400','Anton':'400','Righteous':'400','Shrikhand':'400','VT323':'400','Special Elite':'400','Permanent Marker':'400','Courier Prime':'400;700','Limelight':'400','Monoton':'400','Chewy':'400','Marcellus':'400','Italiana':'400','Archivo Black':'400','Bungee':'400','Space Mono':'400;700'};   // fonts that do not come in every weight
const fontUrl=b=>SYSFONT.includes(b.font)&&(!b.hfont||SYSFONT.includes(b.hfont))&&!(b.fonts||[]).length?'data:text/css,':'https://fonts.googleapis.com/css2?'+[...new Set([b.font,b.hfont,...(b.fonts||[])].filter(f=>f&&!SYSFONT.includes(f)))].map(f=>'family='+f.replace(/ /g,'+')+(':wght@'+(FONTW[f]||'400;500;600;700'))).join('&')+'&display=swap';
function system(b){if(b.paper&&(toLch(b.paper)[0]<.5)!==!!b.dark)b={...b,paper:undefined,panel:undefined,txt:undefined,back:undefined};const p=ramp(b.primary),[,C,H]=toLch(b.primary),t={},o=b.over||{};
  STEPS.forEach((s,i)=>{t['p'+s]=o['p'+s]||p.c[i];t['n'+s]=o['n'+s]||toHex(LS[i],Math.min(.007,C*.08),H)});
  const ac=/^#[0-9a-f]{6}$/i.test(b.accent||'')?toLch(b.accent):null,sh=ac?ac[2]:(b.kit&&H>38&&H<112?H+98:H+265)%360;   // an accent colour of its own, else a neighbour: warm brands get a leaf green next to them, not a pink
  t.s100=o.s100||toHex(.95,.045,sh);t.s300=o.s300||toHex(.85,.12,sh);t.s500=o.s500||(ac?b.accent.toLowerCase():toHex(.72,.15,sh));
  t.ok=o.ok||(b.dark?toHex(.76,.14,150):toHex(.5,.13,150));t.warn=o.warn||(b.dark?toHex(.8,.13,75):toHex(.54,.12,70));t.bad=o.bad||(b.dark?toHex(.74,.14,25):toHex(.53,.19,27));t.bads=b.dark?toHex(.3,.07,27):toHex(.95,.03,27);
  const D=b.dark;t.bg=D?toHex(.17,.01,H):t.n50;t.surface=D?toHex(.225,.012,H):'#ffffff';t.text=D?t.n50:toHex(.22,.015,H);t.muted=D?t.n300:t.n600;t.line=D?toHex(.33,.014,H):t.n200;
  if(b.paper)paper(t,b);
  t.primary=D&&contrast(t['p'+STEPS[p.k]],t.bg)<3?t.p400:t['p'+STEPS[p.k]];
  t.onp=contrast(t.primary,'#ffffff')>=4.5||contrast(t.primary,'#ffffff')>contrast(t.primary,'#111111')?'#ffffff':'#111111';
  [t.a1,t.a2,t.a3,t.a4,t.a5]=D?[t.p800,t.p700,t.p600,t.p900,t.bg]:[t.p100,t.p300,t.p500,t.p700,t.p800];t.soft=D?t.p800:t.p100;t.onsoft=D?t.p100:t.p800;
  STEPS.forEach((x,i)=>{const y=D?STEPS[9-i]:x;t['u'+x]=t['n'+y];t['q'+x]=t['p'+y]});   // u and q swap ends in dark mode
  (b.vars||[]).forEach(v=>{if(v.k==='color')t['v-'+v.id]=D?v.d:v.v;if(v.k==='number')t['v-'+v.id]=(parseFloat(v.v)||0)+'px'});
  t.link=(D?[...STEPS].reverse():STEPS).map(s=>t['p'+s]).find(c=>contrast(c,t.bg)>=4.5)||t.text;
  const z=b.size||1;Object.assign(t,{tz:z,r:b.corner+'px',rs:Math.round(b.corner*.6)+'px',rl:Math.round(b.corner*1.5)+'px',t1:Math.round(30*z)+'px',t2:Math.round(20*z)+'px',t3:Math.round(16*z)+'px',t4:Math.max(13,Math.round(13.5*z))+'px',font:`"${b.font}",system-ui,${FONTS[b.font]||'sans-serif'}`});
  look(t,b,H,sh,ac);exact(t,b);return {t,k:p.k}}
/* exact values of a known design system (b.tok). A group only counts as long as the setting it belongs to was not changed: p main colour, g paper, c corners and button form, x always */
function exact(t,b){const k=b.tok;if(!k)return;const o=k.of||{};if(k.p&&b.primary===o.primary&&!b.dark)Object.assign(t,k.p);if(k.g&&b.paper===o.paper&&!b.dark&&!b.back)Object.assign(t,k.g);if(k.c&&+b.corner===+o.corner&&(b.btn||'')===(o.btn||''))Object.assign(t,k.c);if(k.x)Object.assign(t,k.x);if(k.p&&k.p.primary)t.pf=b.fill==='gradient'?t.pf:t.primary}
/* a look with a paper colour of its own: every grey is mixed from the paper and the ink on it, so nothing looks borrowed */
const mixHex=(a,b,t)=>'#'+rgb(a).map((v,i)=>Math.round((v+(rgb(b)[i]-v)*t)*255).toString(16).padStart(2,'0')).join('');
function paper(t,b){const D=b.dark,[L,C,H]=toLch(b.paper);t.bg=b.paper.toLowerCase();t.text=b.txt||toHex(D?.965:.2,Math.min(.025,C),H);t.surface=b.panel||toHex(D?L+.05:Math.min(1,L+(1-L)*.62),D?C:C*.5,H);
  const M=[.025,.06,.12,.2,.34,.5,.62,.74,.85,.93];STEPS.forEach((s,i)=>t['n'+s]=mixHex(t.bg,t.text,D?1-M[i]:M[i]));t.line=mixHex(t.bg,t.text,D?.17:.15);
  for(let m=.6;m<=1;m+=.05){t.muted=mixHex(t.bg,t.text,m);if(Math.min(contrast(t.muted,t.bg),contrast(t.muted,t.surface))>=4.7)break}}
// Chart colours: each new one is the candidate that is furthest from all earlier ones, also for people who see red and green alike.
const SEE=[null,[[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]],[[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.01182,.04294,.968881]]];
function seen(hex){const c=rgb(hex).map(lin);return SEE.map(M=>{const [r,g,b]=M?M.map(w=>Math.min(1,Math.max(0,w[0]*c[0]+w[1]*c[1]+w[2]*c[2]))):c;
  const l=Math.cbrt(.4122214708*r+.5363325363*g+.0514459929*b),m=Math.cbrt(.2119034982*r+.6806995451*g+.1073969566*b),s=Math.cbrt(.0883024619*r+.2817188376*g+.6299787005*b);
  return [.2104542553*l+.793617785*m-.0040720468*s,1.9779984951*l-2.428592205*m+.4505937099*s,.0259040371*l+.7827717662*m-.808675766*s]})}
const apart=(a,b)=>Math.min(...[15,8,8].map((goal,i)=>100*Math.hypot(a[i][0]-b[i][0],a[i][1]-b[i][1],a[i][2]-b[i][2])/goal));   // 1 or more: easy to tell apart
const chartMemo={};
function chartColours(first,D,like){const key=first+(D?1:0)+like.map(Math.round);if(chartMemo[key])return chartMemo[key];
  const near=h=>Math.min(...like.map(x=>{const d=Math.abs(h-x)%360;return Math.min(d,360-d)})),pool=[];
  for(const L of D?[.5,.59,.69]:[.46,.56,.66,.76])for(let h=0;h<360;h+=15){const c=toHex(L,.14,h);if(toLch(c)[1]>=.102)pool.push({c,s:seen(c),n:near(h)/180})}
  const out=[{c:first,s:seen(first)}];while(out.length<5){let best=null,top=-9;for(const p of pool){const v=Math.min(1.25,...out.map(o=>apart(o.s,p.s)))-p.n*.25;if(v>top){top=v;best=p}}out.push(best)}
  return chartMemo[key]=out.map(o=>o.c)}
// The style of the components: everything a look can change besides colour. A project without these settings gets the plain look.
function look(t,b,H,sh,ac){const D=b.dark,c=b.corner,o=b.over||{},put=(k,v)=>{t[k]=v};
  if(b.paper){}else if(b.back==='white'&&!D){t.bg='#ffffff';t.surface='#ffffff'}else if(b.back==='tint'&&!D){t.bg=t.p50;t.surface='#ffffff'}else if(b.back==='black'&&D){t.bg='#050506';t.surface=toHex(.2,.008,H)}
  const h2=(H+140)%360;[t.e1,t.o1,t.e2,t.o2]=D?[toHex(.32,.055,sh),toHex(.88,.08,sh),toHex(.32,.05,h2),toHex(.88,.07,h2)]:[toHex(.93,.05,sh),toHex(.43,.095,sh),toHex(.935,.04,h2),toHex(.42,.085,h2)];
  t.oks=D?toHex(.29,.05,150):toHex(.95,.04,150);t.warns=D?toHex(.31,.05,75):toHex(.95,.05,80);
  [t.c1,t.c2,t.c3,t.c4,t.c5]=chartColours(t.primary,D,[sh,h2]);
  if(ac&&!D&&!b.over?.s100){const [l,c]=toLch(b.accent);if(l>.7&&c>.05)t.e1=toHex(.9,Math.min(.11,c),sh)}
  [t.mapb,t.mapw,t.mapg,t.mapr]=D?[toHex(.26,.012,H),toHex(.34,.045,240),toHex(.33,.045,150),toHex(.36,.012,H)]:[toHex(.945,.008,90),toHex(.86,.05,235),toHex(.89,.055,145),'#ffffff'];
  const d={compact:[16,16,12,46,54],normal:[24,20,16,52,62],roomy:[32,24,20,56,70]}[b.dens]||[24,20,16,52,62];put('sg',d[0]+'px');put('sp',d[1]+'px');put('ip',d[2]+'px');put('bh',d[3]+'px');put('fh',d[3]+'px');put('rh',d[4]+'px');
  const w=b.line??(b.back==='white'?1:0),ink=b.ink?t.text:t.line;put('bw',Math.max(w,0)+'px');put('cl',w?ink:'transparent');put('cl2',b.ink?t.text:D?t.line:t.n300);put('bl',b.ink?t.text:'transparent');put('fl',b.ink?t.text:D?t.n600:t.n300);
  put('sh',{soft:D?'0 6px 22px rgb(0 0 0/.35)':'0 6px 22px rgb(20 20 40/.08)',hard:`4px 4px 0 ${t.text}`,glow:`0 8px 30px rgb(${[1,3,5].map(i=>parseInt(t.primary.slice(i,i+2),16)).join(' ')}/.28)`,lift:D?'0 1px 0 rgb(255 255 255/.07) inset,0 14px 30px -10px rgb(0 0 0/.7)':'0 1px 2px rgb(20 20 40/.08),0 14px 28px -12px rgb(20 20 40/.2)',
    neu:D?`6px 6px 14px ${mixHex(t.bg,'#000000',.5)},-6px -6px 14px ${mixHex(t.bg,'#ffffff',.07)}`:`7px 7px 16px ${mixHex(t.bg,'#1a2030',.16)},-7px -7px 16px ${mixHex(t.bg,'#ffffff',.85)}`,
    inset:`inset 0 2px 5px ${mixHex(t.surface,t.text,.2)}`,stack:`4px 4px 0 ${t.surface},4px 4px 0 1.5px ${t.text}`,colour:`5px 5px 0 ${t.s500}`,win:`inset -1.5px -1.5px 0 ${mixHex(t.surface,'#000000',.45)},inset 1.5px 1.5px 0 ${mixHex(t.surface,'#ffffff',.8)}`}[b.shadow]||'none');put('bs',{hard:`3px 3px 0 ${t.text}`,glow:t.sh,lift:t.sh,neu:t.sh,stack:`3px 3px 0 ${t.text}`,colour:`4px 4px 0 ${t.s500}`,win:`inset -2px -2px 0 rgb(0 0 0/.35),inset 2px 2px 0 rgb(255 255 255/.45)`}[b.shadow]||'none');
  put('cb',b.card==='tint'?(D?t.n800:t.n100):b.card==='glass'?(D?'rgb(255 255 255/.07)':'rgb(255 255 255/.62)'):t.surface);
  put('rb',{pill:'99px',square:'0px'}[b.btn]||c+'px');put('rn',b.btn==='pill'?Math.min(26,c+6)+'px':c+'px');put('rc',b.btn==='square'||c<4?c+'px':'99px');put('rt',c<4?c+'px':'99px');put('rf',b.btn==='pill'?'99px':Math.min(22,c+4)+'px');put('ri',Math.min(18,c)+'px');put('rib',c<4?c+'px':'50%');put('ra','50%');put('rsp',c<4?c+'px':'99px');put('rci2',c<4?c+'px':'26px');put('rbb',c<4?c+'px':'20px');put('rbt',Math.min(6,c)+'px');put('rcd',c<4?c+'px':'50%');put('rci',c<4?c+'px':'50%');put('rm',Math.min(28,c)+'px');put('rba',Math.min(8,c)+'px');
  put('hf',b.hfont?`"${b.hfont}",${FONTS[b.hfont]||'sans-serif'}`:'inherit');put('hw',b.hw||700);put('hs',b.hspace||'-.012em');put('hc',b.caps?'uppercase':'none');put('bc',b.caps?'uppercase':'none');put('bts',b.caps?'.04em':'0');put('iw',b.iw||1.9);
  const Y=b.type||{},TY={display:34,title:28,'title-small':24,heading:20,lead:18,body:16,callout:15,small:14,note:13,caption:12};for(const k in TY)put('ty-'+k,(Y[k]||TY[k])+'px');put('mo',{calm:1.6,none:.001}[b.motion]||1);
  extra(t,b,D);const hd=/^(hard|stack|colour)$/.test(b.shadow||'');put('el2',hd?`4px 4px 0 ${t.text}`:`0 6px 20px rgb(0 0 0/${D?.45:.2})`);put('el3',hd?`6px 6px 0 ${t.text}`:`0 10px 36px rgb(0 0 0/${D?.55:.24})`);
  put('pf',b.fill==='gradient'?`linear-gradient(135deg,${t.primary},${ac?toHex(Math.min(ac[0],Math.max(.42,toLch(t.primary)[0]-(t.onp==='#ffffff'?0:-.02))),Math.max(ac[1],.08),ac[2]):toHex(...(([l,x])=>[Math.max(.42,l-.07),Math.max(x,.1),(H+38)%360])(toLch(t.primary)))})`:t.primary);put('bub',t.surface===t.bg?t.n100:t.surface);put('seg',D?t.n600:t.surface);put('star',D?'#f0b93a':'#e09a12')}
/* what makes looks differ in idea, not only in colour: ground, headings, photos, outlines, the form of a card */
const GROUND={dots:(a)=>[`radial-gradient(${a(.16)} 1.2px,transparent 1.4px)`,'18px 18px'],grid:a=>[`linear-gradient(${a(.07)} 1px,transparent 1px),linear-gradient(90deg,${a(.07)} 1px,transparent 1px)`,'24px 24px'],rules:a=>[`linear-gradient(transparent 27px,${a(.1)} 28px)`,'100% 28px'],
  stripes:a=>[`repeating-linear-gradient(45deg,${a(.045)} 0 8px,transparent 8px 18px)`,'auto'],check:a=>[`conic-gradient(${a(.05)} 25%,transparent 0 50%,${a(.05)} 0 75%,transparent 0)`,'36px 36px'],scan:a=>[`repeating-linear-gradient(0deg,${a(.06)} 0 1px,transparent 1px 3px)`,'auto'],
  weave:a=>[`repeating-linear-gradient(0deg,${a(.035)} 0 1px,transparent 1px 4px),repeating-linear-gradient(90deg,${a(.035)} 0 1px,transparent 1px 4px)`,'auto'],
  mesh:(a,p,s)=>[`radial-gradient(90% 46% at 8% 0,${p(.3)},transparent 70%),radial-gradient(80% 42% at 100% 12%,${s(.3)},transparent 70%),radial-gradient(90% 46% at 60% 100%,${p(.16)},transparent 70%)`,'auto'],
  dawn:(a,p,s)=>[`linear-gradient(180deg,${p(.26)} 0,${s(.18)} 34%,transparent 70%)`,'auto'],rays:(a,p)=>[`repeating-conic-gradient(from 0deg at 50% -6%,${p(.09)} 0 9deg,transparent 9deg 18deg)`,'auto'],
  blobs:(a,p,s)=>[`radial-gradient(circle 120px at 92% 9%,${s(.36)} 98%,transparent),radial-gradient(circle 74px at 4% 38%,${p(.2)} 97%,transparent),radial-gradient(circle 150px at 100% 88%,${p(.14)} 98%,transparent)`,'auto'],
  arcs:(a,p)=>[`repeating-radial-gradient(circle at 100% 0,transparent 0 26px,${p(.14)} 26px 28px)`,'auto'],spot:(a,p)=>[`radial-gradient(70% 34% at 50% 0,${p(.34)},transparent 75%)`,'auto'],
  stars:a=>[`radial-gradient(${a(.5)} 1px,transparent 1.4px),radial-gradient(${a(.28)} 1px,transparent 1.3px)`,'83px 83px,47px 61px']};
function extra(t,b,D){const put=(k,v)=>{t[k]=v},A=h=>x=>`rgb(${[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)).join(' ')}/${x})`,g=GROUND[b.ground]&&GROUND[b.ground](A(t.text),A(t.primary),A(t.s500));if(g){put('bgi',g[0]);put('bgz',g[1]);const soft=/mesh|dawn|spot|blobs|rays|arcs/.test(b.ground);put('bgn',soft?'transparent':A(t.bg)(.72));soft?put('nvp','relative'):put('bgb','blur(14px)')}
  if(b.edge)put('bst',b.edge);const c=b.corner||0;if(b.shape)put('rl',{leaf:`${Math.round(c*1.8)}px ${Math.round(c*.25)}px`,drop:`${Math.round(c*1.6)}px ${Math.round(c*1.6)}px ${Math.round(c*1.6)}px 3px`,tab:`${Math.round(c*1.6)}px ${Math.round(c*1.6)}px 0 0`,wonky:`${Math.round(c*1.6)}px ${Math.round(c*.8)}px ${Math.round(c*1.9)}px ${Math.round(c*.7)}px`}[b.shape]);if(b.shape==='leaf')put('rm',t.rl);if(b.shape==='arch')put('rm','160px 160px '+c+'px '+c+'px');
  const F={mono:['grayscale(1) contrast(1.08)'],duo:['grayscale(1) contrast(1.15) brightness(1.08)',t.p600,'color'],sepia:['sepia(.55) saturate(.8) contrast(.95)'],faded:['saturate(.62) contrast(.9) brightness(1.07)'],vivid:['saturate(1.45) contrast(1.06)'],dusk:['saturate(.8) brightness(.8)',A(t.primary)(.3),'soft-light'],pop:['grayscale(1) contrast(1.6) brightness(1.15)',t.s500,'multiply']}[b.photo];if(F){put('pff',F[0]);if(F[1]){put('pfo',F[1]);put('pfm',F[2])}}
  const h=b.head;if(h==='bar'){put('h2b',`linear-gradient(${t.primary},${t.primary}) 0 100%/30px 3px no-repeat`);put('h2p','0 0 8px')}if(h==='marker'){put('h2b',`linear-gradient(transparent 58%,${A(t.s500)(D?.5:.55)} 58% 92%,transparent 92%)`);put('h2p','0 5px');put('h2x','0 1 auto')}if(h==='rule'){put('hdl','""');put('h2x','0 1 auto')}if(h==='small'){put('h2f','13px');put('h2c','uppercase');put('h2s','.09em');put('h2k',t.muted)}
  if(h==='tag'){put('h2b',t.text);put('h2k',t.bg);put('h2p','3px 10px');put('h2x','0 1 auto')}if(h==='italic')put('hst','italic')}
const cssVars=t=>Object.entries(t).map(([k,v])=>`--${k}:${v}`+(/^#[0-9a-f]{6}$/i.test(v)?`;--${k}C:${[1,3,5].map(i=>parseInt(v.slice(i,i+2),16)).join(' ')}`:'')).join(';');

const screenCss=()=>SCREEN_CSS+(typeof KIT_CSS==='string'?KIT_CSS:'')+(typeof EXTRA_CSS==='string'?EXTRA_CSS:'');
const SCREEN_CSS=`
.scr,.scr *{box-sizing:border-box}
.scr{position:absolute;inset:0;display:flex;flex-direction:column;text-align:start;background:var(--bg);color:var(--text);font:400 var(--t3)/1.45 var(--font);-webkit-font-smoothing:antialiased;overflow:hidden}
.scr h1,.scr h2,.scr h3,.scr p{margin:0}.scr>:where(:not(.m)) h1{font-size:var(--t1);line-height:1.15;font-weight:700;letter-spacing:-.01em}.scr>:where(:not(.m)) h2{font-size:var(--t2);line-height:1.25;font-weight:700}.scr>:where(:not(.m)) h3{font-size:var(--t3);font-weight:600}
.scr>:where(:not(.m)) small,.scr .sm{font-size:var(--t4);line-height:1.4;color:var(--muted)}.scr .mu{color:var(--muted)}
.scr>:where(:not(.m)) button{font:inherit;color:inherit;background:none;border:0;padding:0;text-align:left;cursor:pointer}.scr button:focus-visible{outline:3px solid var(--primary);outline-offset:2px}
.scr .ic{width:24px;height:24px;flex:none;display:block}
.scr .main{flex:1;min-height:0;overflow-y:auto;scrollbar-width:none;padding:calc(var(--st) + 12px) 20px 24px;display:flex;flex-direction:column;gap:16px}.scr .main::-webkit-scrollbar{display:none}.scr .main>*{flex:none}
/* screens made by the model: laid out at 390px and scaled to the phone, with a pinned bottom bar */
.scr>.m{position:absolute;inset:0;zoom:var(--zm,1);display:flex;flex-direction:column;overflow-x:hidden;overflow-y:auto;scrollbar-width:none;background:var(--bg);font-family:var(--font)}.scr>.m::-webkit-scrollbar{display:none}
.m .dz-b{flex:1 0 auto;position:relative;width:390px}.m .dz-st{height:var(--st)!important;min-height:0!important;padding:0!important;border:0!important;visibility:hidden}
.m .dz-bar{position:sticky!important;inset:auto 0 0 0!important;width:100%!important;max-width:none!important;margin:0!important;flex:none;z-index:5;padding-bottom:max(12px,var(--sb))!important}.m .dz-nb{background:inherit}
.m [data-go],.m [data-pick],.m [data-toggle]{cursor:pointer}.m [data-toggle]{transition:background-color .15s}
.scr .art{display:block;width:100%}.scr .bleed{margin:calc(var(--st)*-1 - 12px) -20px 0;position:relative}
.scr .bar{padding:12px 20px calc(var(--sb) + 10px);background:var(--bg);border-top:1px solid var(--line);display:flex;gap:14px;align-items:center}
.scr .btn{min-height:52px;padding:12px 20px;border-radius:var(--r);background:var(--primary);color:var(--onp);font-weight:600;text-align:center;flex:1;width:100%;display:flex;align-items:center;justify-content:center;gap:8px}.scr .btn.sec{background:var(--soft);color:var(--onsoft)}.scr .btn.txt{background:none;color:var(--link)}
.scr .rnd{width:44px;height:44px;border-radius:50%;background:var(--surface);display:grid;place-items:center;color:var(--text)}.scr .rnd.on{background:var(--primary);color:var(--onp)}
.scr .top{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:44px}
.scr .in{display:flex;gap:10px;align-items:center;background:var(--surface);border:1px solid var(--line);border-radius:var(--r);padding:0 14px;min-height:50px;color:var(--muted)}.scr .in input{font:inherit;color:var(--text);background:none;border:0;outline:0;width:100%;min-width:0}
.scr .chips{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none;margin-inline:-20px;padding-inline:20px}.scr .chip{flex:none;min-height:44px;padding:8px 16px;border-radius:99px;background:var(--surface);border:1px solid var(--line);font-size:15px;font-weight:600}.scr .chip.on{background:var(--text);color:var(--bg);border-color:var(--text)}
.scr .card{background:var(--surface);border-radius:var(--rl);overflow:hidden;width:100%;display:block}.scr .card .pad{padding:16px;display:grid;gap:4px}
.scr .row{display:flex;gap:14px;align-items:center;width:100%;padding:12px 0;min-height:56px;border-bottom:1px solid var(--line)}.scr .row>span:nth-of-type(1){flex:1;min-width:0;display:grid}.scr .row:last-child{border-bottom:0}
.scr .th{width:72px;height:72px;border-radius:var(--rs);overflow:hidden;flex:none}.scr .th .art{height:100%}
.scr .stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.scr .stats>div{background:var(--soft);color:var(--onsoft);border-radius:var(--rs);padding:12px;display:grid}.scr .stats b{font-size:var(--t2)}.scr .stats small{color:inherit}
.scr .opt{display:flex;gap:14px;align-items:center;width:100%;padding:16px;border-radius:var(--r);background:var(--surface);border:2px solid transparent;min-height:64px}.scr .opt span{flex:1;display:grid}.scr .opt .ic{opacity:0;color:var(--link)}.scr .opt.on{border-color:var(--primary);background:var(--soft);color:var(--onsoft)}.scr .opt.on small{color:inherit}.scr .opt.on .ic{opacity:1;color:inherit}
.scr .days{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.scr .day{border-radius:var(--r);background:var(--surface);padding:12px 4px;text-align:center;display:grid;border:1px solid var(--line)}.scr .day b{font-size:var(--t2)}.scr .day.on{background:var(--primary);color:var(--onp);border-color:var(--primary)}.scr .day.on small{color:inherit}
.scr .tabs{display:grid;grid-template-columns:repeat(3,1fr);padding:8px 12px calc(var(--sb) + 6px);background:var(--surface);border-top:1px solid var(--line)}.scr .tab{display:grid;justify-items:center;gap:2px;font-size:13px;font-weight:600;color:var(--muted);min-height:48px;align-content:center;text-align:center}.scr .tab.on{color:var(--link)}
.scr .sw{width:52px;height:32px;border-radius:16px;background:var(--line);position:relative;flex:none;transition:background .15s}.scr .sw::after{content:"";position:absolute;left:3px;top:3px;width:26px;height:26px;border-radius:50%;background:#fff;transition:left .15s}.scr .sw.on{background:var(--primary)}.scr .sw.on::after{left:23px}
.scr .mid{margin-block:auto;display:grid;gap:12px;justify-items:center;text-align:center}.scr .big{width:88px;height:88px;border-radius:50%;background:var(--soft);color:var(--onsoft);display:grid;place-items:center}.scr .big .ic{width:40px;height:40px}
.scr .sk{background:var(--soft);border-radius:var(--r);opacity:.7}
.hint [data-miss],.hint [data-go],.hint [data-toggle],.hint [data-pick]{outline:2px solid #0d99ff;outline-offset:2px}
.m .dz-load{animation:dl 1.1s ease-in-out infinite alternate}@keyframes dl{to{opacity:.5}}@media(prefers-reduced-motion:reduce){.m .dz-load{animation:none}}
.a-push{animation:ap calc(.26s*var(--mo,1)) ease-out}.x-push{animation:xp calc(.26s*var(--mo,1)) ease-out}.b-push{animation:bp calc(.26s*var(--mo,1)) ease-out}.y-push{animation:yp calc(.26s*var(--mo,1)) ease-out;z-index:2}
.a-rise{animation:ar calc(.28s*var(--mo,1)) ease-out;z-index:2}.x-rise,.b-rise{}.y-rise{animation:yr calc(.26s*var(--mo,1)) ease-in;z-index:2}.a-fade,.b-fade{animation:af calc(.22s*var(--mo,1))}.x-fade,.y-fade{}
@keyframes ap{from{transform:translateX(100%)}}@keyframes xp{to{transform:translateX(-30%)}}@keyframes bp{from{transform:translateX(-30%)}}@keyframes yp{to{transform:translateX(100%)}}@keyframes ar{from{transform:translateY(100%)}}@keyframes yr{to{transform:translateY(100%)}}@keyframes af{from{opacity:0}}
`;

// Runs screens. This same function is copied into every exported file, so it must not use anything outside itself.
function player(box,get,onNav,init){
  let cur=null,id=null,vars={...init},stack=[],lay=[],timers=[],live=true,quietTill=0;
  const calm=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
  // {name} in a text shows a variable. Only while playing: in the editor the text stays as it was written
  const marks=[];function words(root){if(!live)return;const w=document.createTreeWalker(root,4);while(w.nextNode()){const t=w.currentNode;if(/\{[^{}]+\}/.test(t.data)&&t.parentNode.localName!=='style')marks.push([t,t.data])}write()}
  const write=()=>{for(let i=marks.length;i--;){const [t,s]=marks[i];if(!t.isConnected&&!t.fresh){marks.splice(i,1);continue}t.data=s.replace(/\{([^{}]+)\}/g,(m,k)=>{k=Object.keys(vars).find(v=>v.toLowerCase()===k.trim().toLowerCase());return k===undefined?m:vars[k]})}};
  const val=x=>x!==''&&x!=null&&!isNaN(x)?+x:x,ok=x=>{if(!x.ifv)return true;const v=val(vars[x.ifv]),m=/^\s*(>=|<=|!=|>|<|=)?\s*(.*?)\s*$/.exec(String(x.is??'')),w=val(m[2]);return m[1]==='>'?v>w:m[1]==='<'?v<w:m[1]==='>='?v>=w:m[1]==='<='?v<=w:m[1]==='!='?String(v)!==String(w):String(v).toLowerCase()===String(w).toLowerCase()};
  const TF={push:['100%,0','-30%,0'],left:['100%,0',''],right:['-100%,0',''],rise:['0,100%',''],down:['0,-100%',''],fade:['','']};
  function animate(n,old,tr,back,ms,ez){const o={duration:ms||260,easing:ez||'ease-out',fill:'both'},end=()=>{old.remove();n.getAnimations().forEach(a=>a.cancel())};old.style.pointerEvents='none';let a;
    if(tr==='smart'){const L=e=>{const M=new Map();e.querySelectorAll('[data-part]').forEach(x=>{const k=x.dataset.part;M.set(k,M.has(k)?null:x)});return M},A=L(old),B=L(n);a=n.animate([{opacity:0},{opacity:1}],{...o,duration:o.duration*.6});B.forEach((x,k)=>{const y=A.get(k);if(!x||!y)return;const p=y.getBoundingClientRect(),q=x.getBoundingClientRect(),z=q.width&&x.offsetWidth?q.width/x.offsetWidth:1;if(!p.width||!q.width||x.parentElement.closest('[data-part]')&&A.get(x.parentElement.closest('[data-part]').dataset.part))return;const c=getComputedStyle(x),d=getComputedStyle(y);x.animate([{transform:`translate(${(p.left-q.left)/z}px,${(p.top-q.top)/z}px) scale(${p.width/q.width},${p.height/q.height})`,transformOrigin:'0 0',backgroundColor:d.backgroundColor,borderRadius:d.borderRadius},{transform:'none',transformOrigin:'0 0',backgroundColor:c.backgroundColor,borderRadius:c.borderRadius}],{duration:o.duration,easing:o.easing})});setTimeout(end,o.duration+10);return}
    const [i,x]=TF[tr]||TF.push,t=v=>v?`translate(${v})`:'none';if(tr==='fade')n.animate([{opacity:0},{opacity:1}],o);else if(!back){n.animate([{transform:t(i)},{transform:'none'}],o);if(x)old.animate([{transform:'none'},{transform:t(x)}],o)}else{box.append(old);old.animate([{transform:'none'},{transform:t(i)}],o);if(x)n.animate([{transform:t(x)},{transform:'none'}],o)}setTimeout(end,o.duration+10)}
  function clean(){timers.forEach(clearTimeout);timers=[];lay.forEach(l=>l.remove());lay=[]}
  // a pause starts when the screen is shown
  function waits(root){if(!live)return;const at=id;root.querySelectorAll('[data-x]').forEach(e=>{for(const x of list(e))if(x.on==='wait')timers.push(setTimeout(()=>id===at&&run(x),+x.wait||800))})}
  const list=e=>{try{const v=JSON.parse(e.dataset.x);return Array.isArray(v)?v:[]}catch{return []}};
  const part=k=>{for(const r of [lay[lay.length-1],cur])if(r)for(const e of r.querySelectorAll('[data-part]'))if(e.dataset.part===k)return e;return null};
  function run(x){if(!ok(x))return;const to=String(x.to||'').replace(/^@/,'');switch(x.do||'go'){case 'go':return to&&go(to,x.tr,x.ms,x.ease);case 'back':return lay.length?shut():back();case 'over':return over(to,x);case 'swap':{const l=lay.length;if(l)shut(true);return over(to,x)}case 'shut':return shut();
    case 'scroll':{const e=part(x.to);return e&&e.scrollIntoView({behavior:calm()?'auto':'smooth',block:'start'})}case 'url':{const u=/^https?:\/\//i.test(x.to||'')?x.to:x.to?'https://'+x.to:'';if(u&&!/^https?:\/\/\s*(javascript|data):/i.test(u))window.open(u,'_blank','noopener');return}
    case 'set':{if(!x.v)return;const v=String(x.val??''),m=/^([+\-*])\s*(-?[\d.]+)$/.exec(v),n=+vars[x.v]||0;vars[x.v]=m?m[1]==='+'?n+ +m[2]:m[1]==='-'?n- +m[2]:n*m[2]:v;return write()}case 'hide':{const e=part(x.to);if(e)e.style.display=getComputedStyle(e).display==='none'?(e.dataset.dsp||'block'):(e.dataset.dsp=getComputedStyle(e).display,'none')}}}
  // another screen on top of this one: a sheet from below, a box in the middle, or the whole phone
  function over(to,x){const s=get(to);if(!s)return;const w=document.createElement('div'),c=document.createElement('div'),at=x.at||'bottom';w.style.cssText='position:absolute;inset:0;z-index:50;background:rgb(0 0 0/.45);overflow:hidden';c.className='scr';c.innerHTML=s.html;w.append(c);box.append(w);const m=c.querySelector('.m'),b=c.querySelector('.dz-b')||m,H=w.clientHeight,W=w.clientWidth;if(at!=='full'){c.style.setProperty('--st',at==='bottom'?'14px':'6px');const bar=c.querySelector('.dz-bar'),h=Math.min(H*.9,((b?[...b.children].reduce((v,e)=>Math.max(v,e.offsetTop+e.offsetHeight),0)+20:300)+(bar?bar.offsetHeight:0))*(m?W/390:1));c.style.cssText+=`;inset:${at==='bottom'?'auto 0 0 0':`${(H-h)/2}px 20px auto 20px`};height:${h}px;border-radius:${at==='bottom'?'22px 22px 0 0':'22px'};overflow:hidden`}lay.push(w);words(c);
    w.addEventListener('click',e=>{if(e.composedPath()[0]===w){e.stopPropagation();shut()}});if(!calm()&&x.tr!=='none'){const o={duration:+x.ms||240,easing:x.ease||'ease-out'};w.animate([{backgroundColor:'rgb(0 0 0/0)'},{}],o);const t=TF[x.tr||'rise']||TF.rise;x.tr==='fade'?c.animate([{opacity:0},{opacity:1}],o):c.animate([{transform:`translate(${t[0]})`},{transform:'none'}],o)}}
  function shut(now){const w=lay.pop();if(!w)return;if(now||calm())return w.remove();const o={duration:180,easing:'ease-in',fill:'both'};w.firstChild.animate([{},{transform:'translateY(100%)',opacity:.6}],o);w.animate([{},{backgroundColor:'rgb(0 0 0/0)'}],o);setTimeout(()=>w.remove(),180)}
  function show(to,tr,back,ms,ez){const s=get(to);if(!s)return false;clean();const n=document.createElement('div'),old=cur;n.className='scr';n.innerHTML=s.html;
    n.querySelectorAll('[data-get]').forEach(e=>{if(vars[e.dataset.get])e.textContent=vars[e.dataset.get]});
    box.append(n);cur=n;id=to;
    words(n);waits(n);if(old){if(!tr||tr==='none'||calm())old.remove();else if(ms||ez||!/^(push|rise|fade)$/.test(tr))animate(n,old,tr,back,+ms,ez);else{const a=(back?'b-':'a-')+tr,x=(back?'y-':'x-')+tr;n.classList.add(a);old.classList.add(x);old.style.pointerEvents='none';setTimeout(()=>{old.remove();n.classList.remove(a)},270)}}
    if(onNav)onNav(id,stack.length);return true}
  function back(){const p=stack.pop();if(p)show(p[0],p[1],true,p[2],p[3]);return !!p}
  function go(to,tr,ms,ez){if(to==='back')return lay.length?(shut(),true):back();if(to===id||!get(to)){if(lay.length)shut();return false}stack.push([id,tr||'push',ms,ez]);return show(to,tr||'push',false,ms,ez)}
  // screens drawn by the model have no ready-made 'on' look: a choice swaps looks with the chosen one, a switch slides its knob
  function swap(a,b){for(const k of ['class','style']){const x=a.getAttribute(k),y=b.getAttribute(k);y===null?a.removeAttribute(k):a.setAttribute(k,y);x===null?b.removeAttribute(k):b.setAttribute(k,x)}if(a.children.length===b.children.length)[...a.children].forEach((c,i)=>{if(c.tagName===b.children[i].tagName&&!c.closest('svg'))swap(c,b.children[i])})}
  function flick(s){const k=s.firstElementChild,ic=s.querySelector('svg')||(s.matches('svg')?s:null);
    if(k&&!ic&&s.offsetWidth<90){const L=k.offsetLeft,W=s.clientWidth,w=k.offsetWidth,on=L+w/2+(+k.dataset.x||0)<W/2,g=Math.min(L,Math.max(2,W-L-w)),x=on?W-w-g-L:g-L;k.dataset.x=x;k.style.transform=`translateX(${x}px)`;k.style.transition='transform .15s';s.style.backgroundColor=on?'var(--primary)':'var(--line)';s.setAttribute('aria-pressed',on)}
    else if(ic){const on=ic.style.fill!=='currentcolor';ic.style.fill=on?'currentColor':'none';s.setAttribute('aria-pressed',on)}}
  // components know how to show 'chosen', 'on', 'open' and how to count
  function act(e){const a=e.dataset.act,k=e.closest('.k');if(a==='fold'){const x=e.parentNode,on=x.classList.toggle('on');e.setAttribute('aria-expanded',on)}
    else if(a==='plus'||a==='minus'){const b=e.parentNode.querySelector('b'),n=parseInt(b.textContent)||0;b.textContent=Math.max(0,n+(a==='plus'?1:-1))}
    else if(a==='star'){let on=true;for(const x of e.parentNode.children){x.classList.toggle('on',on);if(x===e)on=false}}}
  function tap(t){if(performance.now()<quietTill)return;const xe=live&&t.closest('[data-x]'),xs=xe?list(xe).filter(x=>(x.on||'tap')==='tap'):[];if(xs.length){const at=id;for(const x of xs)if(id===at||!/^(go|back)$/.test(x.do||'go'))run(x);if(!t.closest('[data-toggle],[data-pick],[data-act]'))return}
    const kt=t.closest('.k [data-h],.k [data-act],.k [data-pick],.k [data-toggle]');
    if(kt){if(kt.dataset.act){act(kt);return}
      if(kt.dataset.toggle!==undefined){const on=kt.classList.toggle('on');kt.setAttribute('aria-pressed',on);on?kt.dataset.on='1':delete kt.dataset.on;return}
      if(kt.dataset.pick!==undefined){let g=kt.parentNode;while(g&&!g.matches('.k')&&g.querySelectorAll('[data-pick]').length<2)g=g.parentNode;g.querySelectorAll('[data-pick]').forEach(e=>{const on=e===kt;e.classList.toggle('on',on);e.setAttribute('aria-pressed',on);on?e.dataset.on='1':delete e.dataset.on});if(!kt.dataset.go)return}}
    const p=kt?null:t.closest('[data-pick]'),g=kt?null:t.closest('[data-toggle]'),l=t.closest('[data-go]');
    if(p&&p.closest('.m')){const o=[...p.parentNode.querySelectorAll('[data-pick][data-on]')].find(e=>e!==p);if(o&&!p.hasAttribute('data-on')){swap(o,p);o.removeAttribute('data-on');p.setAttribute('data-on','1')}}
    else if(p){p.parentNode.querySelectorAll(':scope > [data-pick]').forEach(e=>{e.classList.toggle('on',e===p);e.setAttribute('aria-pressed',e===p)});if(p.dataset.set)vars[p.dataset.set]=p.dataset.val||p.textContent.trim()}
    if(g&&g.closest('.m'))flick(g);
    else if(g){const s=g.querySelector('.sw')||g;g.setAttribute('aria-pressed',s.classList.toggle('on'))}
    if(l)go(l.dataset.go,l.dataset.tr);
    if(!p&&!g&&!l&&!t.closest('input,[data-ok]')){cur.classList.add('hint');const c=cur;setTimeout(()=>c.classList.remove('hint'),600)}}
  box.addEventListener('error',e=>{if(e.target.matches?.('.im>img')){const q=e.target.parentNode;q.classList.remove('ld');q.classList.add('er')}},true);box.addEventListener('load',e=>{if(e.target.matches?.('.im>img'))e.target.parentNode.classList.remove('ld')},true);
  box.addEventListener('click',e=>tap(e.composedPath()[0]));
  // swipes and long presses
  let pd=null;box.addEventListener('pointerdown',e=>{if(!live)return;const t=e.composedPath()[0];if(!t.closest)return;pd={x:e.clientX,y:e.clientY,t,h:setTimeout(()=>{if(!pd)return;const q=pd.t.closest('[data-x]'),L=q?list(q).filter(x=>x.on==='hold'):[];if(L.length){quietTill=performance.now()+700;L.forEach(run);pd=null}},480)}},true);
  const done=e=>{if(!pd)return;clearTimeout(pd.h);const dx=e.clientX-pd.x,dy=e.clientY-pd.y,k=Math.max(Math.abs(dx),Math.abs(dy))<36?'':Math.abs(dx)>Math.abs(dy)?dx<0?'left':'right':dy<0?'up':'down';let q=pd.t;pd=null;if(!k)return;while((q=q.closest('[data-x]'))){const L=list(q).filter(x=>x.on===k);if(L.length){quietTill=performance.now()+120;return L.forEach(run)}q=q.parentElement;if(!q)return}};
  box.addEventListener('pointerup',done,true);box.addEventListener('pointercancel',()=>{if(pd)clearTimeout(pd.h);pd=null},true);box.addEventListener('pointermove',e=>{if(pd&&Math.hypot(e.clientX-pd.x,e.clientY-pd.y)>10)clearTimeout(pd.h)},true);
  box.addEventListener('keydown',e=>{const t=e.composedPath()[0];if((e.key==='Enter'||e.key===' ')&&t.getAttribute&&t.getAttribute('role')==='button'){e.preventDefault();tap(t)}});
  return {show,go,back,run,shut,set live(v){live=v},vars(v){vars={...v}},get over(){return lay.length},reset(){vars={...init};stack=[];clean()},get el(){return cur},get id(){return id},get depth(){return stack.length}}}
