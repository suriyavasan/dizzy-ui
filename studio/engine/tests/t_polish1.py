import os,sys; E=os.path.join(os.path.dirname(os.path.abspath(__file__)),".."); sys.path.insert(0,E); import browser as B
C=B.Compiler(); b={"primary":"#1e6b52","font":"Figtree","corner":16,"size":1,"dark":False,"over":{}}
for f in sys.argv[1:]:
    r=C.compile(open(f).read(),b,"t"); a=C.audit(r["html"],b); print(os.path.basename(f),r["polish"],a["issues"])
C.b.close()
