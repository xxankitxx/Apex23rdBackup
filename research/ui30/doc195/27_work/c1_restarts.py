# agents 09 and 13: my own count of the futures chart's restarts, simple rules, repair off. Packets: agent 09's extract (checked against the raw tape in c2).
# publications: every saved row, plus ONE unsaved look half way to the next saved row when they are 0.7 to 1.6 s apart.
import hdr; from hdr import *
import pickle,bisect
from collections import Counter
W=R+"research/ui30/doc195/09_work/"
for dd in("23","24"):
    P=[]
    for l in gzip.open(W+f"fut_{dd}.jsonl.gz","rt"):
        r=json.loads(l)
        if r[0]=="p": P.append((r[1],float(r[2]),float(r[6])))
    P.sort(key=lambda r:r[0]); T=[p[0] for p in P]
    # the feed's own rule: a price stamped more than 2 s before the one held is refused, the quote is still new
    H=[];h=None;hp=None;ref=0;eq=0;n=0;op=None
    for t,px,s in P:
        same=h is not None and dt.datetime.fromtimestamp(s,IST).date()==dt.datetime.fromtimestamp(h,IST).date()
        if same and s<h-2:
            if sec(t)>=33300: ref+=1
        else:
            h,hp=s,px
        if sec(t)>=33300: n+=1
        H.append((h,hp))
    E=pickle.load(open(f"ev{dd}.pkl","rb")); pubs=[]
    for i,r in enumerate(E):
        pubs.append((r[0],r,r))
        if i+1<len(E):
            d=E[i+1][0]-r[0]
            if .7<d<1.6 and E[i+1][1]==r[1]: pubs.append((min(r[0]+d/2,math.floor(r[0])+.99),None,r))
    c=Counter();lost=Counter();ch=None;since=0;gaps=0;hold=None;lastp=None;worker=None;good=bad=0;soft=None;rowc=Counter();watch=[]
    for t,row,near in pubs:
        if near[1]!=worker:
            if worker is not None and ch is not None: c["observer again"]+=1
            worker=near[1]; ch=None; hold=None; lastp=None
        halted=near[7]
        if halted: hold=hold or "paused"; lastp=t; continue
        if lastp is not None and t-lastp>4.5: hold=hold or "no publication"
        lastp=t
        j=bisect.bisect_right(T,t+.004)-1
        st,px=H[j]; qa=t-T[j]; ta=t-st
        ok=-.0045<=qa<=5 and 0<=ta<=5 and sec(st)>=33300
        if ok:
            now=int(st)
            if ch is None: ch=now;since=now;gaps=0;hold=None;c["first"]+=1
            elif now<ch: c["late"]+=1;lost["late"]+=ch-since;ch=now;since=now;gaps=0;hold=None
            elif hold or now-ch>5: c[hold or "no trade"]+=1;lost[hold or "no trade"]+=ch-since;ch=now;since=now;gaps+=1;hold=None
            else: ch=now
        else: hold=hold or ("quote" if not -.0045<=qa<=5 else "stamp ahead" if ta<0 else "no trade")
        if row is not None and row[10] is not None:
            v=row[10]; g=v.get("fut") is not None
            if g and ok and v["watch_s"]==ch-since: good+=1
            elif not g and not ok: good+=1
            else: bad+=1
    tot=sum(v for k,v in c.items() if k!="first")
    print(dd,"packets from 09:15",n,"refused as over 2 s old",ref,"| publications",len(pubs),"| restarts",tot,dict(c),"| watch lost",sum(lost.values()),dict(lost),"| rows whose watch or missing price I reproduce",good,"of",good+bad)
