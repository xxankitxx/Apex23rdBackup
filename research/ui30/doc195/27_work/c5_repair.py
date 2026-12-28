# agents 09/10/13: restarts left with the repair on, my own few lines (not the page's code), on agent 09's list of looks.
import hdr; from hdr import *
import bisect
from collections import Counter
W=R+"research/ui30/doc195/09_work/"
for dd in("23","24"):
    PB=json.load(gzip.open(W+f"pubs_{dd}.json.gz","rt"))
    if dd=="23": print("a look:",PB[0],PB[1000])
    P=[]
    for l in gzip.open(W+f"fut_{dd}.jsonl.gz","rt"):
        r=json.loads(l)
        if r[0]=="p": P.append((r[1],float(r[2]),float(r[6])))
    P.sort(key=lambda r:r[0]);T=[p[0] for p in P];H=[];h=None
    for t,px,s in P:
        if h is None or int(s//86400)!=int(h//86400) or s>=h-2: h=s
        H.append(h)
    for name,A,clock in(("repair on",0,0),("repair on + patch A",1,0),("repair on, today's pause rule",0,1),("repair on + patch A, today's pause rule",1,1)):
        ch=None;hold=None;heard=None;soft=None;c=Counter();since=0;watch=0;long=0;n=0;last=None;usable=0
        for x in PB:
            t,race,halted,guard,key=x[1],x[2],x[3],x[4],tuple(x[5]) if x[5] else None
            if halted and not(clock and not guard):
                hold=hold or("guard" if guard else "index ahead"); heard=None if heard is None else heard; last=t; continue
            if last is not None and t-last>4.5: hold=hold or "no look"
            last=t
            j=race if race is not None else bisect.bisect_right(T,t+1e-9)-1
            if j<0: continue
            qa=t-T[j];st=H[j]
            mid=race is not None
            quoted=(A if mid else 0<=qa<=5)
            if ch is not None:
                if not quoted: hold=hold or("mid-step quote" if mid else "quote silent")
            ta=t-st
            ok=quoted and (0<=ta<=5 or -2<=ta<0) and sec(st)>=33300
            if not ok: continue
            now=int(t)-max(0,int(t)-int(st)); usable+=1
            if ch is None: ch=now;since=now;hold=None;soft=key;c["first"]+=1
            elif now<ch and soft==key: pass
            elif hold or key!=soft: c[hold or "stream"]+=1;ch=max(ch,now);since=now;hold=None;soft=key
            else: ch=max(ch,now)
            n+=1;long+=ch-since>=30
        print(dd,name,"restarts",sum(v for k,v in c.items() if k!="first"),dict(c),"| looks with a price",usable,"of",len(PB),"| watch of 30 s or more",f"{long/n:.1%}")
