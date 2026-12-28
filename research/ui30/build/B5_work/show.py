import json,sys,re
sys.stdout.reconfigure(encoding="utf8")
for f in sys.argv[1:]:
    t=open(f,encoding="utf8").read(); i=t.find("during the watch")
    if i<0: print(f,"NO RESULT\n",t[-600:]); continue
    j=t.index("{",i); d,_=json.JSONDecoder().raw_decode(t[j:])
    print("=====",f); print({k:v for k,v in d.items() if k not in("counts","log","clears","missing")})
    for k,v in d["counts"].items(): print("  ",k,v)
    print("  clears:",d["clears"][:8]); print("  publications with no packet:",d["missing"][:14])
    print("  first events:"); [print("     ",e) for e in d["log"][:16]]
    e=t.find("page errors"); 
    if e>=0: print("  ",t[e:e+400])
