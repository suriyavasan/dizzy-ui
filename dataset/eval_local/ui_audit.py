"""DOM audit tool for the agentic critic: measures a rendered 390x844 screen in headless Chrome the way a careful reviewer inspects it
(getBoundingClientRect, computed styles), so the critique rests on facts and not only on what a 9B model can see in a screenshot.
python3 -I ui_audit.py page.html [--platform ios|android]  -> JSON {"issues": [...], "texts": [...], "stats": {...}}
Checks: horizontal overflow, clipped/cut text, overlapping text, small tap targets, tiny text, low contrast, content behind fixed bars,
primary action below the fold, large empty gaps, broken images, blank screen."""
import json, os, re, subprocess, sys, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
JS = r"""
<script>
setTimeout(function(){
 var VW=390, VH=844, out={issues:[],texts:[],stats:{}}, P=(document.documentElement.getAttribute('data-platform')||'ios');
 function vis(e){var s=getComputedStyle(e);if(s.display=='none'||s.visibility=='hidden'||parseFloat(s.opacity)<0.05)return false;var r=e.getBoundingClientRect();return r.width>0&&r.height>0;}
 function desc(e){var t=(e.innerText||e.value||e.getAttribute('aria-label')||e.getAttribute('placeholder')||'').trim().replace(/\s+/g,' ');return '<'+e.tagName.toLowerCase()+'> "'+t.slice(0,40)+'"';}
 function rgb(c){var m=c.match(/[\d.]+/g);return m?m.map(Number):null;}
 function lum(c){var a=c.slice(0,3).map(function(v){v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return 0.2126*a[0]+0.7152*a[1]+0.0722*a[2];}
 function bg(e){var x=e;while(x&&x.nodeType==1){var s=getComputedStyle(x);if(s.backgroundImage&&s.backgroundImage!='none')return null;var c=rgb(s.backgroundColor);if(c&&(c.length<4||c[3]>0.6))return c;x=x.parentElement;}return [255,255,255];}
 function add(kind,sev,msg,e){out.issues.push({kind:kind,severity:sev,problem:msg,element:e?desc(e):''});}
 var all=[].slice.call(document.body.querySelectorAll('*')).filter(vis);
 var sw=document.documentElement.scrollWidth, sh=document.documentElement.scrollHeight;
 out.stats={scrollWidth:sw,scrollHeight:sh,elements:all.length,textChars:(document.body.innerText||'').trim().length};
 if(out.stats.textChars<80) add('blank','major','screen is nearly empty ('+out.stats.textChars+' characters of text): the render failed or content is missing',null);
 if(sw>VW+2) add('overflow_x','major','page is '+sw+'px wide on a 390px screen: content runs off the right edge',null);
 // leaf text elements
 var leaves=all.filter(function(e){return [].slice.call(e.childNodes).some(function(n){return n.nodeType==3&&n.textContent.trim().length>0});});
 var seen=leaves.reduce(function(n,e){var r=e.getBoundingClientRect();return n+(r.top<VH&&r.bottom>0?(e.innerText||e.textContent||'').trim().length:0);},0);
 if(out.stats.textChars>=80&&seen<60) add('blank_first_screen','major','the first screen is nearly empty ('+seen+' characters of text visible): the content was pushed below the screen',null);
 var offright=0;
 leaves.forEach(function(e){var r=e.getBoundingClientRect(),s=getComputedStyle(e),fs=parseFloat(s.fontSize),t=(e.innerText||e.textContent||'').trim();
   if(r.top<VH*1.5) out.texts.push([Math.round(r.top),t.slice(0,50)]);
   if(r.right>VW+2&&r.left<VW&&offright<3){offright++;add('clipped_right','major','text extends past the right edge (right='+Math.round(r.right)+'px)',e);}
   if(fs<10&&t.length>1) add('tiny_text','minor','font size '+fs+'px is too small to read (min 10px)',e);
   if((e.scrollWidth>e.clientWidth+2&&s.overflow!='visible')||(e.scrollHeight>e.clientHeight+4&&s.overflow!='visible'&&s.overflowY!='auto'&&s.overflowY!='scroll'))
     add('text_cut','major','text is cut off inside its box ('+e.scrollWidth+'x'+e.scrollHeight+' content in '+e.clientWidth+'x'+e.clientHeight+')',e);
   var fg=rgb(s.color),b=bg(e); if(fg&&b&&t.length>1&&r.top<VH){var L1=lum(fg),L2=lum(b),cr=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05),big=fs>=18||(fs>=14&&parseInt(s.fontWeight)>=700);
     if(cr<(big?2.9:4.35)) add('low_contrast',cr<2.5?'major':'minor','contrast '+cr.toFixed(2)+':1 is below '+(big?'3':'4.5')+':1',e);}
 });
 // overlapping text (different leaves, not nested)
 var n=0; for(var i=0;i<leaves.length&&n<4;i++)for(var j=i+1;j<leaves.length&&n<4;j++){var a=leaves[i],b2=leaves[j];if(a.contains(b2)||b2.contains(a))continue;
   var A=a.getBoundingClientRect(),B=b2.getBoundingClientRect(),ix=Math.min(A.right,B.right)-Math.max(A.left,B.left),iy=Math.min(A.bottom,B.bottom)-Math.max(A.top,B.top);
   if(ix>4&&iy>4&&ix*iy>0.25*Math.min(A.width*A.height,B.width*B.height)){n++;add('overlap','major','text overlaps other text '+desc(b2)+' ('+Math.round(ix)+'x'+Math.round(iy)+'px)',a);}}
 // tap targets
 var minT=P=='android'?48:44, small=0;
 all.filter(function(e){return e.matches('button,a,input,select,textarea,[role=button],[onclick]');}).forEach(function(e){var r=e.getBoundingClientRect();
   if((r.height<minT-12||r.width<minT-16)&&small<4&&r.top<VH){small++;add('small_target','minor','tap target is '+Math.round(r.width)+'x'+Math.round(r.height)+'px (aim for '+minT+'px)',e);}});
 // fixed / sticky bars covering content, primary action placement
 var fixed=all.filter(function(e){var p=getComputedStyle(e).position;return p=='fixed'||p=='sticky'||p=='absolute'&&e.getBoundingClientRect().bottom>=VH-2;});
 var bottomBar=fixed.filter(function(e){var r=e.getBoundingClientRect();return r.bottom>=VH-2&&r.height<200&&r.width>300;})[0];
 if(bottomBar){var top=bottomBar.getBoundingClientRect().top,hid=leaves.filter(function(e){var r=e.getBoundingClientRect();return !bottomBar.contains(e)&&r.top>top&&r.top<VH&&!fixed.some(function(f){return f.contains(e)})});
   if(hid.length) add('under_bar','major','content is hidden behind the bottom bar: '+desc(hid[0]),bottomBar);}
 var btns=all.filter(function(e){return e.matches('button,a,[role=button]')&&(e.innerText||'').trim().length>1;});
 var prim=btns.map(function(e){var s=getComputedStyle(e),c=rgb(s.backgroundColor),r=e.getBoundingClientRect();return {e:e,r:r,filled:c&&(c.length<4||c[3]>0.6)&&!(c[0]>235&&c[1]>235&&c[2]>235),area:r.width*r.height};})
   .filter(function(x){return x.filled&&x.r.width>150;}).sort(function(a,b){return b.area-a.area;})[0];
 out.stats.primary=prim?{text:(prim.e.innerText||'').trim().slice(0,30),top:Math.round(prim.r.top)}:null;
 if(prim&&prim.r.top>VH) add('cta_below_fold','major','the main button '+desc(prim.e)+' starts at y='+Math.round(prim.r.top)+'px, below the 844px screen',prim.e);
 // empty vertical gaps inside the viewport
 var ys=leaves.concat(all.filter(function(e){return e.matches('img,svg,button,input')})).map(function(e){var r=e.getBoundingClientRect();return [r.top,r.bottom];}).filter(function(y){return y[0]<VH}).sort(function(a,b){return a[0]-b[0];});
 var end=0,gap=0,gy=0; ys.forEach(function(y){if(y[0]-end>gap){gap=y[0]-end;gy=end;}end=Math.max(end,y[1]);});
 if(gap>170) add('empty_gap','minor','empty vertical gap of '+Math.round(gap)+'px starting at y='+Math.round(gy)+'px',null);
 [].slice.call(document.images).forEach(function(im){if(im.complete&&im.naturalWidth==0)add('broken_image','minor','image failed to load',im);});
 // non-text content (charts, maps, illustrations, avatars, cards) so the checklist can see graphics too
 var gr=[]; all.forEach(function(e){var r=e.getBoundingClientRect(),t=e.tagName.toLowerCase(),s=getComputedStyle(e);if(r.top>VH*1.5)return;
   if(t=='svg'&&!(e.parentElement&&e.parentElement.closest('svg'))&&(r.width*r.height>=1600))gr.push([Math.round(r.top),'[graphic] svg '+Math.round(r.width)+'x'+Math.round(r.height)]);
   else if(t=='img'||t=='canvas')gr.push([Math.round(r.top),'[graphic] '+t+' '+Math.round(r.width)+'x'+Math.round(r.height)]);
   else if(s.backgroundImage&&s.backgroundImage!='none'&&r.width*r.height>=6000)gr.push([Math.round(r.top),'[graphic] gradient/image block '+Math.round(r.width)+'x'+Math.round(r.height)]);
   else{var kids=[].slice.call(e.children).filter(function(k){return vis(k)&&!(k.innerText||'').trim()&&k.getBoundingClientRect().width<60;});
     if(kids.length>=5&&!(e.innerText||'').trim())gr.push([Math.round(r.top),'[graphic] chart-like group of '+kids.length+' bars/blocks '+Math.round(r.width)+'x'+Math.round(r.height)]);}});
 out.texts=out.texts.concat(gr.slice(0,25));
 out.texts.sort(function(a,b){return a[0]-b[0];});
 document.documentElement.setAttribute('data-audit',JSON.stringify(out));try{parent.document.documentElement.setAttribute('data-audit',JSON.stringify(out));}catch(e){}
},2500);
</script>"""

def group(d):
    """Keep at most 2 findings per kind (majors first) and note how many more there were, so the critic gets a short, readable list."""
    by, out = {}, []
    for i in sorted(d["issues"], key=lambda i: i["severity"] != "major"): by.setdefault(i["kind"], []).append(i)
    for k, l in by.items():
        out += l[:2]
        if len(l) > 2: out[-1] = {**out[-1], "problem": out[-1]["problem"] + f" (and {len(l) - 2} more like this)"}
    d["issues"] = sorted(out, key=lambda i: i["severity"] != "major"); return d

def audit(html, platform="ios"):
    h = re.sub(r"<html", lambda m: f'<html data-platform="{platform}"', html, count=1, flags=re.I)
    h = re.sub(r"</body>", lambda m: JS + "</body>", h, count=1, flags=re.I) if re.search(r"</body>", h, re.I) else h + JS
    import html as H   # headless Chrome lays out at >= 500px, so the page runs inside a 390x844 iframe like a phone viewport
    wrap = '<!DOCTYPE html><html><body style="margin:0"><iframe width="390" height="844" style="border:0" srcdoc="' + H.escape(h, quote=True) + '"></iframe></body></html>'
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8"); tmp.write(wrap); tmp.close()
    try:
        r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=390,844", "--virtual-time-budget=8000", "--dump-dom", "file://" + tmp.name],
                           capture_output=True, text=True, timeout=90)
        m = re.search(r'data-audit="([^"]*)"', r.stdout)
        if not m: return {"issues": [{"kind": "audit_failed", "severity": "major", "problem": "the page did not finish rendering (script error or truncated HTML)", "element": ""}], "texts": [], "stats": {}}
        d = json.loads(H.unescape(m.group(1))); return group(d)
    finally: os.unlink(tmp.name)

if __name__ == "__main__":
    p = sys.argv[1]; plat = sys.argv[sys.argv.index("--platform") + 1] if "--platform" in sys.argv else ("android" if "android" in p else "ios")
    a = audit(open(p).read(), plat); print(json.dumps({"stats": a["stats"], "issues": a["issues"], "texts": a["texts"][:12]}, indent=1, ensure_ascii=False))
