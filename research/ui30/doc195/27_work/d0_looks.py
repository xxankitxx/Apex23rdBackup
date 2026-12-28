# looks for d1_day.mjs: agent 09's look times, the future as my own copy of the feed's rule holds it, the trade held then, the 15-second swing as recorded.
import hdr; from hdr import *
import bisect,pickle
W=R+"research/ui30/doc195/09_work/";SP=sys.argv[1]
for dd in("23","24"):
    PB=json.load(gzip.open(W+f"pubs_{dd}.json.gz","rt"));P=[]
    for l in gzip.open(W+f"fut_{dd}.jsonl.gz","rt"):
        r=json.loads(l)
        if r[0]=="p":P.append(r[1:9])
    P.sort(key=lambda r:r[0]);T=[p[0] for p in P];H=[];h=None;q=0
    for t,px,hi,lo,ttq,s,prev,*_ in P:
        s=float(s)
        if h is None or int(s//86400)!=int(h[0]//86400) or s>=h[0]-2:h=(s,px,hi,lo,prev)
        q=max(q,ttq) if sec(t)>=33300 else ttq
        H.append(h+(q,))
    E=pickle.load(open(f"ev{dd}.pkl","rb"));ET=[r[0] for r in E];G=[(r[0],r[10]["sigma15"]) for r in E if r[10] and r[10].get("sigma15")];GT=[g[0] for g in G];out=[]
    for x in PB:
        t,race,halted,guard,key=x[1],x[2],x[3],x[4],x[5]
        j=race if race is not None else bisect.bisect_right(T,t+1e-9)-1
        i=max(0,bisect.bisect_right(ET,t+.01)-1);g=bisect.bisect_right(GT,t+.01)-1;s,px,hi,lo,prev,q=H[j]
        out.append([round(t,4),round(T[j],4),1 if race is not None else 0,int(bool(halted)),int(bool(guard)),key,s,px,hi,lo,prev,q,(E[i][8][1] if E[i][6] and E[i][8] else None),G[g][1] if g>=0 else None,E[i][1]])
    json.dump(out,gzip.open(f"{SP}/looks_{dd}.json.gz","wt"));print(dd,len(out),out[2000])
