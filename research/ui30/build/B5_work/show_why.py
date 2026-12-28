import json,sys
sys.stdout.reconfigure(encoding="utf8")
for f in sys.argv[1:]:
    t=open(f,encoding="utf8").read(); i=t.find("during the watch"); d,_=json.JSONDecoder().raw_decode(t[t.index("{",i):])
    print("=====",f); print("publications",d["publications"],"without packet",d["without_packet"],"replies received",d.get("got"))
    print("why:",d["why"]); print("failed fetches:",d["fails"][:14])
    n=0
    for w in d["whylog"]:
        if w[1]=="identity" and n<5:
            a,b=json.loads(w[3][0]),json.loads(w[3][1]); n+=1
            print("  identity differs at",w[0],"packet age",w[2],[(k,x,y) for k,(x,y) in enumerate(zip(a,b)) if x!=y])
    run,prev=[],None
    for w in d["whylog"]:
        if w[1]!=prev: run.append([w[0],w[1],w[2]]); prev=w[1]
    print("  runs:",run[:40])
