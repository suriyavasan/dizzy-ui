/* The design system as data: the scales, what every component is for, which parts a kind of screen is made of,
   and KIT.hold, the check that every answer of the agent goes through before it is drawn. The page, the editor and the engine all read this file. */
Object.assign(KIT,(()=>{
const K=KIT,W=K.words;
// name, size, weight (h: the weight of headings), line height, use
const TYPE=[['display',34,'h',1.1,'One huge number, or the line on a welcome screen'],['title',28,'h',1.15,'Title of a main screen'],['title-small',24,'h',1.2,'Title of a detail screen, key figures'],['heading',20,'h',1.25,'Name of a section'],['lead',18,'h',1.3,'Title of a card, a total'],['body',16,400,1.4,'Rows, buttons, fields and paragraphs'],['callout',15,400,1.4,'Second line that has to be read'],['small',14,400,1.35,'Second line of a row, help under a field'],['note',13,600,1.3,'Badges, times, labels of a chart'],['caption',12,600,1.25,'Tab names. Nothing is smaller']];
const SPACE=[[2,'Between a title and its second line'],[4,'Icon and its number'],[6,'Inside a badge'],[8,'Between chips, icon and text in a button'],[10,'Inside a small box'],[12,'Between an icon and its row, between cards'],[14,'Top and bottom of a row'],[16,'Inside a card, between fields'],[20,'Sides of the screen'],[24,'Between two sections'],[32,'Around an empty state']];
const ICON=[[16,'In a badge or next to small text'],[20,'In a button'],[22,'In a row or a header'],[24,'In the tab bar'],[30,'In a tile'],[40,'In an empty state']];
const TIME=[['quick',120,'A press, a colour change'],['normal',150,'A switch, a chosen chip'],['screen',260,'One screen to the next'],['sheet',280,'A sheet that rises']];
const FADE=[['disabled',.42,'Something that cannot be used now'],['shade',.42,'Behind a sheet or a dialog'],['loading',.5,'The page before its content arrives']];
const LAYER=[['Page','The background'],['Cards and rows','What a person reads'],['Bars','Header and tab bar. Content scrolls under them'],['Floating','Round button, menu, tooltip'],['Sheet and dialog','With a shade behind them. Only one at a time'],['Short message','On top of everything, gone after a moment']];
const LAY=[['Screen',"390 × 844. It also fits 360 and 430"],['Sides','sp'],['Between sections','sg'],['Inside a card','ip'],['Row height','rh'],['Button height','bh'],['Field height','fh'],['Smallest thing to tap','44px'],['Between two things to tap','8px'],['Top, for the clock','54px'],['Bottom, for the home line','26px'],['Columns','4, with 16px between them']];
// what to do with a component, and what not. Shown in the design system and followed by hand and by the agent
const RULE={'nav-bar':['Up to 2 icons on the right. A back arrow on every screen that is opened from another','Two titles that say the same'],'tab-bar':['3 to 5 tabs with one word each. Only on the main screens','A tab bar on checkout, forms or details'],tabs:['2 to 5 views of the same thing','Tabs that open other screens'],'steps-bar':['Flows with 3 to 6 steps'],fab:['One per screen, for the one thing people add','Together with a button bar'],
'button':['Starts with a verb, 1 to 3 words. One main button per screen','Two main buttons next to each other'],'button-row':['The likelier answer on the right'],'button-bar':['The main action of forms, checkout, booking and details. Shows the price when one is paid','Above a tab bar'],'quick-actions':['3 to 8 shortcuts, one word each'],'social-login':['At most 3 accounts, below the main way in'],'slide-confirm':['Only for what cannot be taken back'],'action-sheet':['Up to 5 choices. The dangerous one last'],
field:['A label above that stays. The hint is only an example','A hint in place of a label'],form:['2 to 6 fields, in the order people know them. Errors say how to fix it','Asking for what the app does not need'],'search-bar':['Directly under the header'],'code-input':['4 to 6 digits, with a way to send the code again'],'choice-list':['2 to 6 choices, one already chosen'],'switch-list':['Works at once, without a save button'],chips:['1 or 2 words each. Scrolls sideways'],calendar:['A dot shows days with something on them'],'time-slots':['Taken times are left out'],keypad:['With an amount or a code above it'],
heading:['Under 5 words'],text:['Up to 3 short sentences'],hero:['First thing on the page. Text only on the calm part of the picture'],carousel:['3 to 8 cards, the last one cut off at the side','For things that must all be seen'],card:['One important thing. Whole card opens it'],grid:['4 to 8 things with pictures of the same shape'],list:['3 to 7 rows, then See all. Icon or picture in every row or in none','More than two lines in a row'],stats:['2 to 4 numbers with their unit'],'stat-card':['The one number that matters most. A change says compared with what'],'profile-header':['Name, one line and up to 3 numbers'],badges:['Up to 5, 1 or 2 words each'],accordion:['Questions as people would ask them'],table:['2 to 4 columns, numbers to the right'],timeline:['Newest first, with a time'],tracker:['3 to 5 steps, the current one marked'],review:['Name, stars, date and real words'],banner:['One per screen, can be closed'],
'price-summary':['Every cost on its own line. The total is the sum'],'cart-list':['Price of the row and how many'],product:['Picture first, then name, price and rating'],plans:['2 or 3 plans, one marked. The price says per month or per year'],balance:['Currency and two decimals'],'bank-card':['Only the last 4 digits','The whole card number'],ticket:['The code large enough to scan'],
chat:['Sent on the right, received on the left'],notifications:['Newest first, unread marked'],contact:['Name and why they matter here'],map:['A list or a sheet next to it for people who do not use the map'],player:['Large picture, one main button in the middle'],
'bar-chart':['4 to 12 bars, one highlighted. The headline says what it shows'],'line-chart':['One line, with the last value written out'],donut:['Up to 5 parts, each with its name and number'],'progress-ring':['One goal with done and total'],progress:['Done and total as numbers, not only a bar'],
onboarding:['3 pages at most, always with Skip'],empty:['Says what will be here and has one button'],success:['Says what happened and what comes next'],permission:['The reason first, then the question. Not now is always possible'],alert:['What happened and what to do'],toast:['Under 6 words, with Undo where it helps'],dialog:['Only for questions that must be answered. The button names the action','OK and Cancel'],sheet:['One task. Can be pulled down'],loading:['Only for waits over a second'],skeleton:['The shape of what comes'],offline:['Shows what still works']};
const ruleOf=c=>RULE[c]||[];
// kind of screen, words that point to it, what it is usually made of, what to leave out
const PATTERNS=[
["Welcome", "welcome|splash|start screen", "logo or onboarding, button, link", ""],
["Onboarding", "onboard|intro|get started", "onboarding, button-bar(button, button2)", ""],
["Log in", "log ?in|sign ?in", "logo or heading, form, link, button, divider, social-login", "no tab bar"],
["Sign up", "sign ?up|register|create account|join", "nav-bar, heading, form, choice-list(check), button-bar, link", ""],
["Verify a code", "verif|code|otp|confirm (your )?(phone|email)", "nav-bar, heading, code-input, link, button-bar, keypad", ""],
["Success", "success|placed|booked|confirmed|confirmation|done|complete|sent|thank", "success, details(card) or ticket, tracker, button-bar(button, button2)", "no list of other products"],
["Receipt", "receipt|invoice", "nav-bar, success or stat-card, details, price-summary, code, button-bar", ""],
["Checkout", "checkout|payment|pay\\b", "nav-bar, list(card), choice-list(cards), promo-code, price-summary, button-bar(price)", ""],
["Cart", "cart|basket|bag\\b", "nav-bar, cart-list, promo-code, price-summary, button-bar(price)", ""],
["Track an order", "track|order status|delivery status|on the way", "nav-bar, map(route), status, tracker, contact, details", ""],
["Notifications", "notification|alerts?\\b", "nav-bar, tabs, notifications", ""],
["Messages", "messages|inbox|chats\\b", "nav-bar, search-bar, stories, list (people, text is the last message, value is the time)", ""],
["Chat", "chat|conversation|support", "nav-bar, contact, chat, chat-input", "nothing else"],
["Call", "call\\b", "call", ""],
["Settings", "setting|preferences", "nav-bar, profile-header(side), list(card), switch-list(card), list(card)", ""],
["Edit profile", "edit profile|personal (info|details)", "nav-bar, photo-picker, form, button-bar", ""],
["Profile", "profile|account\\b|\\bme\\b", "nav-bar, profile-header, stats, list(card), switch-list or achievements", ""],
["Search", "search|explore|discover|browse", "nav-bar, search-bar(filter), chips, category-grid, carousel, grid or list(large)", ""],
["Map", "map|nearby|near me", "map(full), sheet or list(separate)", ""],
["Filters", "filter|sort", "nav-bar, chips(wrap), range, choice-list(check), switch-list, button-bar", ""],
["Calendar", "calendar|schedule|agenda|timetable", "nav-bar, date-strip or calendar, agenda, fab", ""],
["Booking", "book|reserve|appointment|pick a (time|date)|choose (a )?(time|date|slot)", "nav-bar, contact or card(side), calendar or date-strip, time-slots, choice-list, button-bar(price)", ""],
["Choose seats", "seat", "nav-bar, card, seat-map(cinema or plane), price-summary, button-bar", ""],
["Ticket", "ticket|boarding|pass\\b", "nav-bar, ticket, details, button-row", ""],
["Product", "product|item detail", "nav-bar(overlay), product(full), color-picker, size-picker, accordion, review, button-bar(price)", ""],
["Recipe", "recipe", "nav-bar(overlay), hero(cover), badges, checklist (ingredients), steps, button-bar", ""],
["Workout", "workout|exercise|session|training", "nav-bar, hero(card) or card(cover), stats, exercise-list, progress-ring, button-bar", ""],
["Lesson", "lesson|quiz|question|practice|flash", "nav-bar, steps-bar, quiz or flash-card, progress, button-bar", ""],
["Course", "course|learn", "nav-bar, video, stats, exercise-list, review, button-bar", ""],
["Timer", "timer|focus|breath|meditat", "nav-bar, timer or player, track-list", ""],
["Player", "player|now playing|listen", "nav-bar, player, button-row", ""],
["Playlist", "playlist|album|library", "nav-bar, hero(card), track-list, mini-player", ""],
["Send money", "transfer|send money|send\\b", "nav-bar, contact, amount, list or choice-list(cards), keypad, button-bar", ""],
["Wallet", "wallet|balance|account|bank|cards?\\b", "nav-bar, balance or bank-card, quick-actions, split-bar or line-chart, list (payments)", ""],
["Budget", "budget|spending|expense", "nav-bar, donut or bar-chart, progress(card), list", ""],
["Add something", "add|new|create|log\\b", "nav-bar, form, choice-list or chips, upload or photo-picker, button-bar", ""],
["Progress", "stat|progress|insight|report|analytic|history|activity", "nav-bar, tabs(segment), bar-chart or line-chart, stats, progress or list", ""],
["Plans", "plan|premium|subscri|upgrade|paywall|pricing", "nav-bar, hero, feature-list, plans, button-bar", ""],
["Reviews", "review|rate|feedback", "nav-bar, star-input, chips(wrap), field(area), photo-picker, button-bar", ""],
["Event", "event", "hero(cover), details(icons), avatars, map, text, button-bar", ""],
["Article", "article|story|news", "nav-bar, article(full), quote, article(row)", ""],
["Feed", "feed|community|social", "nav-bar, stories, post, post", ""],
["Saved", "saved|favou?rite|wish", "nav-bar, chips, grid", ""],
["Details", "detail|about|walker|doctor|coach|trainer|listing|property|place|trail|hotel|restaurant", "nav-bar(overlay) with hero(cover) or profile-header, badges or stats, text, info-tiles or details, review, map, button-bar(price)", ""],
["Home", "home|today|dashboard|overview|main", "nav-bar(profile or large), one lead card (card cover, stat-card brand, balance, progress-ring or hero card), quick-actions or stats, carousel, list, tab-bar", ""]];
const pattern=(name,about='')=>{for(const t of [name,about])for(const p of PATTERNS)if(new RegExp('\\b(?:'+p[1]+')','i').test(t||''))return p;return null};

/* ---- fields of a component, from its line in the list */
const fieldsOf=c=>{const f=K.D[c].f,o=[];let d=0,cur='';for(const ch of f){if(ch===','&&!d){o.push(cur);cur='';continue}if(/[[({]/.test(ch))d++;if(/[\])}]/.test(ch))d--;cur+=ch}if(cur)o.push(cur);return o.map(s=>s.trim()).filter(Boolean)};
const every=c=>W(K.D[c].f.replace(/\(([^()[\]{}]*)\)/g,' '));   // also the fields of its items
const used=p=>{const o=new Set(),go=x=>{for(const k in x)if(k[0]!=='_'&&!/^(c|v|q|src|on)$/.test(k)&&x[k]!=null&&x[k]!==''){o.add(k);if(Array.isArray(x[k]))x[k].forEach(y=>y&&typeof y==='object'&&go(y))}};go(p);return [...o]};
const names=c=>fieldsOf(c).flatMap(s=>s.replace(/[[({].*/,'').split(' or ')).map(s=>s.trim());

/* ---- the check */
const MONEY=/(?:([$€£¥₹₩])\s?(\d[\d.,]*\d|\d))|(?:(\d[\d.,]*\d|\d)\s?([€£¥₹₩$])(?![\d]))/g;
const money=(s,V)=>s.replace(MONEY,(m,a,n1,n2,b,at)=>{const n=n1||n2,cu=V.cur;if(!cu)return m;return V.after?`${n} ${cu}`:`${cu}${n}`});
const cash=s=>[...String(s??'').matchAll(MONEY)].map(m=>m[0]),val=s=>K.num(String(s).replace(/[^\d.,-]/g,'')),flat=s=>W(s).join(' ');
const clock=s=>s.replace(/\b(1[0-2]|0?\d):([0-5]\d)\s?([ap])\.?m\.?(?![a-z])/gi,(m,h,q,x)=>`${String(+h%12+(/p/i.test(x)?12:0)).padStart(2,'0')}:${q}`).replace(/\b(1[0-2]|0?[1-9])\s?([ap])\.?m\.?(?![a-z])/gi,(m,h,x)=>`${String(+h%12+(/p/i.test(x)?12:0)).padStart(2,'0')}:00`);
const re=w=>new RegExp(`(?<![\\p{L}\\p{N}])${w.trim().replace(/[.*+?^${}()|[\]\\]/g,'\\$&')}(?![\\p{L}\\p{N}])`,'giu');
/* one text in the voice of this app. `say` collects what was changed */
function words(s,ds,say=()=>{}){if(typeof s!=='string'||!s)return s;const V=ds.voice||{},s0=s;
  for(const [bad,good] of ds.words||[])if(bad&&bad.trim())s=s.replace(re(bad),m=>{say(good?`“${m}” is now “${good}”`:`“${m}” was taken out`);return good?(/^\p{Lu}/u.test(m)?good[0].toUpperCase()+good.slice(1):good):''});
  if(V.cur){const n=money(s,V);if(n!==s){say(`prices are in ${V.cur}`);s=n}}
  if(V.clock==='24'){const n=clock(s);if(n!==s){say('times use 24 hours');s=n}}
  if(V.excl==='no'&&/!/.test(s)){s=s.replace(/\s*!+/g,(m,i,all)=>i+m.length<all.length?'.':'');say('no exclamation marks')}
  return s===s0?s:s.replace(/ {2,}/g,' ').replace(/ +([.,!?])/g,'$1').trim()}
const FILL=/lorem ipsum|dolor sit amet|^(?:placeholder|sample text|your text here|text here|title here|insert .{2,20} here|undefined|null|n\/a)$/i;
const SKIP=new Set(['c','v','icon','kind','to','tr','src','q','state','st','id','code']);
/* what may stand in for a component that is switched off: the closest one of the same group */
function instead(c,p,off){const has=used(p);let b=null,s=.49;for(const x of K.order){const d=K.D[x];if(x===c||off.has(x)||d.hidden||K.zone(x)!==K.zone(c))continue;const N=every(x),same=has.filter(k=>N.includes(k)).length/Math.max(1,has.length),v=same+(d.g===K.D[c].g?.35:0)-Math.abs(N.length-every(c).length)*.02;if(same>=.6&&v>s){s=v;b=x}}return b}
const HEX=/#[0-9a-f]{6}\b/gi,TINT=/#[0-9a-f]{3,8}\b|\b(red|orange|yellow|gold|green|teal|blue|navy|purple|violet|pink|brown|black|white|gr[ae]y|colou?r)\b/i;
/* L: components as the model wrote them. o: {old: what stood there before, facts, ask, tokens}. -> {L, notes}
   Only what is new is checked. What the person made, and what the person asks for in words, always wins. */
function hold(L,o={}){const B=K.CTX.brand||{},ds=B.ds||{},off=new Set(ds.off||[]),notes=[],note=s=>{if(!notes.includes(s))notes.push(s)},ask=o.ask||'',old=new Set((o.old||[]).map(x=>JSON.stringify(x))),vars=new Set((B.vars||[]).filter(v=>v.k==='text').map(v=>v.n));
  const facts=(o.facts||[]).map(f=>{const m=cash(f),n=/^([^:,]{3,60})[:,]/.exec(String(f));return n&&m.length===1?[flat(n[1]),m[0]]:null}).filter(Boolean);
  const token=h=>{const T=o.tokens||{};let b=null,s=99;for(const k of ['primary','s500','s300','ok','warn','bad','text','muted','soft','surface','bg']){const v=T[k];if(!/^#[0-9a-f]{6}$/i.test(v||''))continue;const d=[1,3,5].reduce((a,i)=>a+Math.abs(parseInt(v.slice(i,i+2),16)-parseInt(h.slice(i,i+2),16)),0)/7.65;if(d<s){s=d;b=k}}return b};
  const walk=(x,top)=>{if(Array.isArray(x))return x.map(y=>walk(y)).filter(y=>y!=null&&(typeof y!=='object'||Object.keys(y).length));if(!x||typeof x!=='object')return x;if(x.c&&!top)return one(x);const r={};
    for(const k in x){let v=x[k];if(k==='_s'){if(!TINT.test(ask)&&o.tokens){v=Object.fromEntries(Object.entries(v).map(([a,css])=>[a,String(css).replace(HEX,h=>{if(Object.values(o.tokens).includes(h.toLowerCase()))return h;const t=token(h);if(!t)return h;note(`the colour ${h} is not in the system, so the closest one was used`);return `var(--${t})`})]))}r[k]=v;continue}
      if(k[0]==='_'){r[k]=v;continue}
      if(k==='icon'&&typeof v==='string'&&v){if(!K.icons.name(v)&&Object.keys(K.icons.sets).length){const g=W(x.title).map(w=>K.icons.name(w)&&w).find(Boolean);note(`there is no icon “${v}”`);if(!g){if(x.title||x.text)continue;v='sparkles'}else v=g}r[k]=v;continue}
      if(typeof v==='string'&&!SKIP.has(k)){if(FILL.test(v.trim())){note('filler text was taken out');continue}v=v.replace(/\{\{?([\w -]+)\}?\}/g,(m,n)=>vars.has(n)?m:(note('an unfilled gap was taken out'),''));v=words(v,ds,note);if(v==='')continue}
      else if(typeof v==='object')v=walk(v);r[k]=v}
    if(facts.length&&r.title&&(typeof r.value==='string'||typeof r.value==='number')&&!(+r.qty>1)){const f=facts.find(f=>f[0]===flat(r.title)),m=cash(r.value);if(f&&m.length===1&&Math.abs(val(m[0]))!==val(f[1])&&!ask.includes(String(Math.abs(val(m[0]))))){const sign=/^\s*[-−+]/.exec(String(r.value));r.value=(sign?sign[0].trim():'')+String(r.value).replace(/^\s*[-−+]/,'').replace(m[0],words(f[1],{voice:ds.voice}));note(`the price of “${r.title}” comes from your facts`)}}
    return r};
  const one=x=>{const raw=typeof x==='string'?x:x.c||x.component||x.name||'',k=K.near(raw),said=W(raw).join('-');let p=K.props(x);const bare=!Object.keys(p).some(q=>q!=='c'&&q!=='v'&&q[0]!=='_');
    if(!k){if(bare){note(`“${raw}” is not in the library and had no content, so it was left out`);return null}note(`“${raw}” is not in the library, so “${K.D[p.c].title}” is used`)}
    if(off.has(p.c)){const n=instead(p.c,p,off);if(!n){note(`“${K.D[p.c].title}” is switched off, so it was left out`);return null}note(`“${K.D[p.c].title}” is switched off, so “${K.D[n].title}” is used`);p=K.props({...p,c:n,v:undefined})}
    return walk(p,true)};
  const out=L.map(x=>old.has(JSON.stringify(x))?x:one(x)).filter(Boolean);return {L:out,notes}}
return {TYPE,SPACE,ICON,TIME,FADE,LAYER,LAY,RULE,ruleOf,PATTERNS,pattern,fieldsOf,hold,fixWords:words,cash}})());
