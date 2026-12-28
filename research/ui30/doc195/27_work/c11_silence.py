# How far could the futures price have moved in the 5 to 15 seconds in which 08's closed row gives no age? Middle of bid and ask against the last trade the map rests on.
import hdr; from hdr import *
import bisect
W=R+"research/ui30/doc195/09_work/"
q=lambda a,p:round(sorted(a)[min(len(a)-1,int(p*len(a)))],2)
for dd in("23","24"):
    P=[]
    for l in gzip.open(W+f"fut_{dd}.jsonl.gz","rt"):
        r=json.loads(l)
        if r[0]=="p" and 33300<=sec(r[1])<55800: P.append((r[1],float(r[2]),float(r[6]),float(r[8]),float(r[9])))
    P.sort(key=lambda r:r[0]);out={"0-5":[],"5-15":[],"15-60":[]};h=px=None;k=0;n=0
    t=P[0][0]
    while t<P[-1][0]:
        while k<len(P) and P[k][0]<=t:
            if h is None or P[k][2]>=h: h,px=P[k][2],P[k][1]
            b,a=P[k][3],P[k][4];k+=1
        age=t-h;n+=1
        if b>0 and a>=b:
            key="0-5" if age<5 else "5-15" if age<15 else "15-60" if age<60 else None
            if key: out[key].append(max(0,b-px,px-a))      # points by which the last trade now lies outside bid and ask
        t+=.5
    for key,v in out.items(): print(dd,"seconds since the last trade",key,"| looks",len(v),f"{len(v)/n:.1%}","| last trade outside bid and ask by: middle",q(v,.5),"90 %",q(v,.9),"99 %",q(v,.99),"most",round(max(v),1),"| 2.5 points or more",f"{sum(x>=2.5 for x in v)/len(v):.1%}","5 or more",f"{sum(x>=5 for x in v)/len(v):.1%}")
