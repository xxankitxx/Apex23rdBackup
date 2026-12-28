import collections,sys
R="D:/ApexOptions/research/ui30/break/K2/work/"
for j in sys.argv[1:]:
    c=collections.Counter(); old=collections.Counter(); last={}
    for l in open(R+f"all_{j}.txt",encoding="utf-8"):
        p=l.rstrip("\n").split(None,2)
        if len(p)<2: continue
        try: t=float(p[0])
        except ValueError: continue
        k=p[1]; v=p[2] if len(p)>2 else ""; c[k]+=1
        a=(" old" in v, "waiting" in v, v=="")
        if last.get(k) is not None and last[k]!=a: old[k]+=1
        last[k]=a
    print(j,"changes in 148 s:",dict(c.most_common(50))); print("   on/off of an age, 'waiting' or empty:",dict(old))
