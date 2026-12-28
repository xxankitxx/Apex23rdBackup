# agent 13: restarts that the saved rows themselves show (watch shorter than the time that passed), and the refused prices.
import hdr; from hdr import *
import pickle,bisect
from collections import Counter
W=R+"research/ui30/doc195/09_work/"; tot=Counter(); BOTH=Counter()
for dd in("23","24"):
    P=[]
    for l in gzip.open(W+f"fut_{dd}.jsonl.gz","rt"):
        r=json.loads(l)
        if r[0]=="p": P.append((r[1],float(r[2]),float(r[6])))
    P.sort(key=lambda r:r[0]);h=None;hp=None;LT=[];NT=[];cnt=Counter();same=0
    for t,px,s in P:
        a=33300<=sec(t)<55800; cnt["all"]+=1; cnt["9:15-15:30"]+=a
        if h is not None and s<h-2 and int(s//86400)==int(h//86400): cnt["refused"]+=1;cnt["refused 9:15-15:30"]+=a
        else:
            if h is not None and s<h and int(s//86400)==int(h//86400): LT.append(t); cnt["kept late"]+=a; same+=(px==hp)*a
            elif h is not None and s>h and s-h>5 and a: NT.append((h,s,t))
            h,hp=s,px
    E=[r for r in pickle.load(open(f"ev{dd}.pkl","rb"))]
    prev=None;c=Counter();ex=Counter();near=Counter();tested=Counter()
    for r in E:
        at,wk,seq,rec,g,ar,tr,hal,con,det,v=r[:11]
        if hal: prev=None;continue
        if v is None or v.get("fut") is None: continue
        w=v["watch_s"];gp=v["gaps"]
        if prev is not None and at-prev[0]<8 and wk==prev[3]:
            if prev[1]+(at-prev[0])-w>2.5:
                k="kept" if gp>prev[2] else "erased"; c[k,"held" if tr else "flat"]+=1
                lo,hi=prev[0]-.6,at+.05
                i=bisect.bisect_left(LT,lo);late=i<len(LT) and LT[i]<=hi
                silent=any(a+5<hi and b_t>lo for a,b,b_t in NT if a<hi and b_t>lo-1)
                near[k,"late" if late else "-","silence" if silent else "-"]+=1
                if prev[4]: tested[k]+=1
        prev=(at,w,gp,wk,bool(v.get("sup_level") or v.get("res_level")))
    print(dd,"packets",dict(cnt),"| kept late prices equal to the price held",same)
    print("   visible restarts",sum(c.values()),dict(c)); print("   beside them",dict(near)); print("   a tested level stood just before",dict(tested))
    BOTH.update({k[0]:n for k,n in c.items()})
    for k,n in c.items(): tot[k[0]]+=n
print("both days",sum(tot.values()),dict(tot))
