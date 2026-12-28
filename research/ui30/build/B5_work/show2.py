import json,sys
sys.stdout.reconfigure(encoding="utf8")
for f in sys.argv[1:]:
    t=open(f,encoding="utf8").read(); i=t.find("during the watch")
    if i<0: print("=====",f,"NO RESULT\n",t[-500:]); continue
    d,_=json.JSONDecoder().raw_decode(t[t.index("{",i):]); print("=====",f)
    print({k:v for k,v in d.items() if k not in("counts","log","clears")}); print("  clears",d["clears"])
    for k,v in d["counts"].items(): print("   ",v,"x",k)
    for e in d["log"]:
        if "session" in e[1] and "LABEL" not in e[2]: print("      ",e)
