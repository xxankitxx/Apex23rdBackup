import json,sys,collections
sys.stdout.reconfigure(encoding="utf8")
for f in sys.argv[1:]:
    t=open(f,encoding="utf8").read(); i=t.find("during the watch"); d,_=json.JSONDecoder().raw_decode(t[t.index("{",i):]); r=d.get("refused") or []
    print("=====",f,"publications",d["publications"],"without",d["without_snapshot"],"replies",len(r)); print(dict(collections.Counter(x[1] for x in r)))
    a=sorted(x[2] for x in r if x[1]=="ahead of the page"); print(" ahead of the page by s:",a)
    print(" answer time ms:",sorted(x[3] for x in r)); print(" first:",r[:8])
