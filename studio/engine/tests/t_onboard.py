"""Onboarding keeps what was already filled in when another choice is clicked."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ui import Page
p = Page(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8787/")
print(p.js("""$('#bNew').click();await w(400);const D=document.querySelector('dialog[open]');const st=()=>({name:$('#oN')?.value,about:$('#oA')?.value,size:$('#oZ')?.value,sizes:$('#oZ')?.options.length,selects:[...D.querySelectorAll('select')].map(s=>s.id+':'+s.options.length+':'+s.value)});
$('#oN').value='Stride';$('#oA').value='Run';if($('#oZ'))$('#oZ').value='9';const a=st();[...D.querySelectorAll('button')].find(b=>b.textContent.trim()==='Dark').click();await w(200);return [a,st()]"""), p.errors); p.close()
