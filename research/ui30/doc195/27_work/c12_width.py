# 08 says: "the engine never sends a swing under 5, so the width is never under 2.5; exactly 2.5 in 81 % of seconds". From the saved rows' own swing (every look, both days).
import hdr; from hdr import *
SP="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/ag27/"
alln=low=five=0
for dd in("23","24"):
    D=json.load(gzip.open(SP+f"looks_{dd}.json.gz","rt"));S=[r[13] for r in D if isinstance(r[13],(int,float))]
    w=[min(6,max(1.5,s/2)) for s in S];alln+=len(S);low+=sum(s<5 for s in S);five+=sum(x==2.5 for x in w)
    print(dd,"looks",len(D),"with a swing",len(S),"smallest",min(S),"largest",round(max(S),2),"| width exactly 2.5:",f"{sum(x==2.5 for x in w)/len(w):.1%}","| no swing sent (width 3):",len(D)-len(S))
print("both days: under 5:",low,"| exactly 2.5:",f"{five/alln:.1%}")
