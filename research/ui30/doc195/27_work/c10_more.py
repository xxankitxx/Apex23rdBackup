# small checks. 09: restarts while a trade was held; rows with a fresh quote and trade but no price. 13: size of the file per restart. Longest spell without a trade while quotes went on.
import hdr; from hdr import *
import pickle,bisect
W=R+"research/ui30/doc195/09_work/"
for dd in("23","24"):
    P=[]
    for l in gzip.open(W+f"fut_{dd}.jsonl.gz","rt"):
        r=json.loads(l)
        if r[0]=="p":P.append((r[1],float(r[2]),float(r[6])))
    P.sort(key=lambda r:r[0]);T=[p[0] for p in P];H=[];h=None;hp=None;first=None;sp=[];st0=None
    for t,px,s in P:
        if h is None or int(s//86400)!=int(h//86400) or s>=h-2:
            if h is None or s!=h: first=t
            h,hp=s,px
        H.append(h)
        if 33300<=sec(t)<55800: sp.append((t-h,hms(t)))
    E=pickle.load(open(f"ev{dd}.pkl","rb"));fresh=0;none=[]
    for r in E:
        if r[7] or r[10] is None: continue
        t=r[0];j=bisect.bisect_right(T,t)-1;qa=t-T[j];ta=t-H[j]
        if 0<=qa<=4.9 and .02<=ta<=4.9 and sec(H[j])>=33300:
            fresh+=1
            if r[10].get("fut") is None: none.append((hms(t),round(1e3*(T[j+1]-t),2)))
    ev=json.load(open(W+f"restarts_{dd}.json"))["events"]
    held=[(E[i][0],E[i+1][0]) for i in range(len(E)-1) if E[i][6] and E[i+1][6] and E[i+1][0]-E[i][0]<3];hs=[a for a,b in held]
    inh=0
    for e in ev[1:]:
        k=bisect.bisect_right(hs,e[0])-1
        inh+=k>=0 and held[k][0]<=e[0]<=held[k][1]
    secs=sum(b-a for a,b in held)
    print(dd,"rows with a fresh quote and trade",fresh,"| of them without a price",none,"| held seconds",round(secs),"restarts in them",inh,"one every",round(secs/max(1,inh),1),"s | longest age of the last trade when a quote came",max(sp),"| over 15 s",sum(a>15 for a,_ in sp),"over 30 s",sum(a>30 for a,_ in sp),"of",len(sp))
