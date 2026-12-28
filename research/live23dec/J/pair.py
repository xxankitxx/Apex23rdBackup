"""Task J step 2. The TEN entry facts were written into ctx.py/here BEFORE any was compared with a result:
tod dte prem iv spread rng fromopen m15 z prevloss. One test each: rank correlation with the ask-to-bid result, p from a
day-by-day bootstrap of that correlation, Holm correction, first half (15 days) and second half (16) signs."""
import json, os, math, random, statistics as st, collections, sys, ctypes
import numpy as np
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","..")))
sys.dont_write_bytecode=True
from apex import config
def fees(q,v,buy): return 1.18*(20*config.slices(q)+v*.0003563)+v*(.00003 if buy else .0015)   # = summit_entry.fees
H=os.path.dirname(os.path.abspath(__file__)); T=json.load(open(os.path.join(H,"trades.json"))); D=json.load(open(os.path.join(H,"days.json"))); DAYS=sorted(D)
SWEEP=0.06      # % a trade lost to buying/selling through more than the best price: measured on the pair's 5 true-fill trades of 23 Dec
rng=np.random.default_rng(23)
for t in T:
    t["ab"]=t["net"] if t["net"] is not None else t.get("tape_net")
    if t["ab"] is None or not math.isfinite(t["ab"]): t["ab"]=t["ret"]-0.2; print("ab fallback",t["day"],t["key"])
    t["ae"]=t["book"]=="apex_edge"
def account(day,pool=("apex_edge","spot_orb45"),src=T):
    e=sorted([t for t in src if t["day"]==day and t["book"] in pool],key=lambda t:(t["a"],pool.index(t["book"])))
    got=[];miss=[];end=-1
    for t in e:
        if t["a"]<end: miss.append((t,got[-1]))
        else: got.append(t); end=t["b"]
    return got,miss
def cash(trs,c0=1e5,cost=True,extra=0.):
    c=c0
    for t in trs:
        px=t["entry"]; r=(t["ab"]-SWEEP-extra) if cost else t["ret"]
        q=config.all_in_lots(c/1.0012,px)*config.LOT_SIZE
        if q<=0: continue
        v=q*px; x=v*(1+r/100)
        c+=x-v-((fees(q,v,True)+fees(q,x,False)) if cost else 0)
    return c
ACC={d:account(d)[0] for d in DAYS}; MISS=[m for d in DAYS for m in account(d)[1]]
A=[t for d in DAYS for t in ACC[d]]
prod=lambda xs:float(np.prod(xs))
dg=lambda d,s=ACC:prod([1+t["ret"]/100 for t in s[d]])          # rule, fully invested
dn=lambda d,s=ACC,extra=0.:cash(s[d],extra=extra)/1e5            # realistic, whole lots, 1 lakh at the open
def show(nm,s,days=DAYS):
    ts=[t for d in days for t in s[d]]; g=[dg(d,s) for d in days]; n=[dn(d,s) for d in days]
    c=1e5
    pk=c;dd=0
    for x in n: c*=x; pk=max(pk,c); dd=min(dd,c/pk-1)
    print(f"{nm}: days {len(days)} | after cost: LOST {sum(x<1-1e-9 for x in n)} won {sum(x>1+1e-9 for x in n)} idle {sum(not s[d] for d in days)} | trades {len(ts)} lost {sum(t['ret']<0 for t in ts)} won {sum(t['ret']>0 for t in ts)} | sum rule {sum(t['ret'] for t in ts):.1f} ask/bid {sum(t['ab'] for t in ts):.1f} | 1L rule {1e5*prod(g):,.0f} real {c:,.0f} maxdd {100*dd:.1f}% | rule-lost days {sum(x<1 for x in g)}")
    return n
print("== account"); n=show("pair",ACC); 
sp=[d for d in DAYS if d>="2026-11-30"]; show("30 Nov on",ACC,sp); show("9-27 Nov",ACC,DAYS[:13]); show("Dec",ACC,[d for d in DAYS if d>="2026-12"])
for b in("apex_edge","spot_orb45"):
    s={d:account(d,(b,))[0] for d in DAYS}; show(b+" alone",s); show(b+" alone from 30 Nov",s,sp)
print("traded costs: rule-ask/bid mean",np.mean([t["ret"]-t["ab"] for t in A]),"fees %",np.mean([100*(fees(q:=config.all_in_lots(1e5,t['entry'])*65,q*t['entry'],True)+fees(q,q*t['entry']*(1+t['ret']/100),False))/(q*t['entry']) for t in A]),"spread mean/median",np.nanmean([t.get('spread',np.nan) for t in A]),np.nanmedian([t.get('spread',np.nan) for t in A]))
print("== day table"); 
for d,x in sorted(zip(DAYS,n),key=lambda z:z[1]): print(d,f"{100*(x-1):+.1f}%  rule {100*(dg(d)-1):+.1f}%",[("P" if t['ae'] else "O")+("C" if t['side']>0 else "U")+f"{t['ret']:+.1f}" for t in ACC[d]])
o=sorted(n)[::-1]
for k in(1,2,3,5): print("without best",k,f"{1e5*prod(o[k:]):,.0f}","worst",k,"removed",f"{1e5*prod(o[:-k]):,.0f}")
so=sorted(sp,key=lambda d:-dn(d))
for k in(0,1,2,3,5): print("30 Nov on, without best",k,f"{1e5*prod([dn(d) for d in so[k:]]):,.0f}")
r=sorted(A,key=lambda t:-t["ret"])
print("top trades",[(t["day"][5:],t["ret"]) for t in r[:6]],"bottom",[(t["day"][5:],t["ret"]) for t in r[-6:]])
for k in(1,2,3,5): print("sum without best",k,"trades",sum(t["ret"] for t in r[k:]), "1L real", f"{1e5*prod([cash([t for t in ACC[d] if t not in r[:k]])/1e5 for d in DAYS]):,.0f}")
print("== breakdown of account trades")
def grp(nm,f,ts):
    g=collections.defaultdict(list)
    for t in ts: g[f(t)].append(t)
    print(nm," ; ".join(f"{k}: {len(v)}t lost {sum(t['ret']<0 for t in v)} sum {sum(t['ret'] for t in v):+.0f}" for k,v in sorted(g.items(),key=lambda z:str(z[0]))))
ex=lambda t:t["reason"].split(" ")[0]
P=[t for t in T if t["ae"]]
for nm,ts in(("ACC",A),("P nov",[t for t in P if t["day"]<"2026-12"]),("P dec",[t for t in P if t["day"]>="2026-12"]),("O nov",[t for t in T if not t["ae"] and t["day"]<"2026-12"]),("O dec",[t for t in T if not t["ae"] and t["day"]>="2026-12"])):
    print("--",nm,len(ts),"lost",sum(t["ret"]<0 for t in ts),"mean",np.mean([t["ret"] for t in ts]))
    grp("exit",ex,ts); grp("side",lambda t:"CE" if t["side"]>0 else "PE",ts); grp("dte",lambda t:t["dte"],ts); grp("hour",lambda t:("a<10" if t["a"]<2700 else "b10-12" if t["a"]<9900 else "c12+"),ts); grp("prem",lambda t:"<150" if t["entry"]<150 else "150-200" if t["entry"]<200 else "200+",ts)
    print("medians",{k:round(float(np.nanmedian([t.get(k,np.nan) for t in ts])),3) for k in("prem","iv","spread","rng","fromopen","m15","tod")})
for nm,ds in(("nov",DAYS[:14]),("dec",DAYS[14:])): print(nm,{k:round(float(np.mean([D[d][k] for d in ds])),2) for k in("rng","iv","eff","path")},"median",{k:round(float(np.median([D[d][k] for d in ds])),2) for k in("rng","iv","eff","path")})
print("== is December luck? apex_edge own trades")
pd_={d:[t["ret"] for t in P if t["day"]==d] for d in DAYS}; nov=DAYS[:14]; dec=DAYS[14:]
for lab,dc in(("to 22 Dec",dec[:-1]),("to 23 Dec",dec)):
    def st_(a,b):
        x=[r for d in a for r in pd_[d]];y=[r for d in b for r in pd_[d]]
        return (np.mean(np.array(x)>0)-np.mean(np.array(y)>0),np.mean(x)-np.mean(y)) if x and y else (0,0)
    ob=st_(nov,dc); al=nov+dc; N=20000; c=np.zeros(4)
    for _ in range(N):
        p=[al[i] for i in rng.permutation(len(al))]; s=st_(p[:14],p[14:])
        c+=[s[0]>=ob[0]-1e-12,abs(s[0])>=abs(ob[0])-1e-12,s[1]>=ob[1]-1e-12,abs(s[1])>=abs(ob[1])-1e-12]
    b=np.zeros(4);B=[]
    for _ in range(N):
        s=st_([al[i] for i in rng.integers(0,len(al),14)],[al[i] for i in rng.integers(0,len(al),len(dc))])
        b+=[s[0]>=ob[0],abs(s[0])>=abs(ob[0]),s[1]>=ob[1],abs(s[1])>=abs(ob[1])]
        B.append(st_([nov[i] for i in rng.integers(0,14,14)],[dc[i] for i in rng.integers(0,len(dc),len(dc))]))
    B=np.array(B)
    print(lab,"nov n",sum(len(pd_[d]) for d in nov),"won",sum(r>0 for d in nov for r in pd_[d]),"dec n",sum(len(pd_[d]) for d in dc),"won",sum(r>0 for d in dc for r in pd_[d]),"gap win,mean",ob,"permute one/two-sided win, mean",c/N,"bootstrap",b/N,"95% of gap",np.percentile(B,[2.5,97.5],axis=0).round(2).tolist())
print("== overlap")
print("missed because holding:",[(m["day"][5:],"P" if m["ae"] else "O",m["ti"],round(m["ret"],1),"held","P" if h["ae"] else "O",round(h["ret"],1),"same side" if m["side"]==h["side"] else "OPPOSITE") for m,h in MISS])
ov=[(a,b) for a in P for b in T if not b["ae"] and a["day"]==b["day"] and a["a"]<b["b"] and b["a"]<a["b"]]
print("overlaps",len(ov),"same side",sum(a["side"]==b["side"] for a,b in ov),"both lost",sum(a["ret"]<0 and b["ret"]<0 for a,b in ov),"both won",sum(a["ret"]>0 and b["ret"]>0 for a,b in ov))
bk={b:{d:100*(prod([1+t["ret"]/100 for t in T if t["day"]==d and t["book"]==b])-1) for d in DAYS if any(t["day"]==d and t["book"]==b for t in T)} for b in("apex_edge","spot_orb45")}
both=[d for d in DAYS if d in bk["apex_edge"] and d in bk["spot_orb45"]]; x=[bk["apex_edge"][d] for d in both];y=[bk["spot_orb45"][d] for d in both]
rk=lambda v:np.argsort(np.argsort(v)).astype(float)
print("days both traded",len(both),"both lost",sum(a<0 and b<0 for a,b in zip(x,y)),"P lost O won",sum(a<0<b for a,b in zip(x,y)),"P won O lost",sum(b<0<a for a,b in zip(x,y)),"both won",sum(a>0 and b>0 for a,b in zip(x,y)),"corr",np.corrcoef(x,y)[0,1],"rank",np.corrcoef(rk(x),rk(y))[0,1],"only P",len(bk["apex_edge"])-len(both),"only O",len(bk["spot_orb45"])-len(both),"neither",[d for d in DAYS if d not in bk["apex_edge"] and d not in bk["spot_orb45"]])
fs=[(p0["side"],o0["side"]) for d in both for p0 in[[t for t in T if t["day"]==d and t["ae"]][0]] for o0 in[[t for t in T if t["day"]==d and not t["ae"]][0]]]
print("first trades same side",sum(a==b for a,b in fs),"of",len(fs)); print("O trades within 15 min of a P trade entry same side",sum(any(p["day"]==o_["day"] and abs(p["a"]-o_["a"])<=900 and p["side"]==o_["side"] for p in P) for o_ in T if not o_["ae"]),"of",sum(not t["ae"] for t in T))
print("== Opening range with today's -10 % stop on its older trades")
T2=[]
for t in T:
    u=dict(t)
    if not t["ae"] and t["day"]<"2026-12-02" and t.get("path"):
        lim=.9*t["entry"]
        for i,p in enumerate(t["path"][1:],1):
            if p<=lim and i<t["b"]-t["a"]:
                u["ret"]=100*(p/t["entry"]-1); u["ab"]=100*(t["pbid"][i]/t["ask_in"]-1); u["b"]=t["a"]+i; print(t["day"],t["ti"],"was",t["ret"],"becomes",round(u["ret"],1)); break
    T2.append(u)
ACC2={d:account(d,src=T2)[0] for d in DAYS}; n2=show("pair, today's stop throughout",ACC2)
print("days",[ (d[5:],round(100*(a-1),1),round(100*(b-1),1)) for d,a,b in zip(DAYS,n,n2) if abs(a-b)>1e-6])
print("== next 20 sessions")
def fut(days,S,extra=0.,nested=False,N=10000,carry=True):
    end=[];dd=[];lose=[]
    F={d:np.array([dn(d,S,extra)]) for d in days}; arr=np.array([dn(d,S,extra) for d in days])
    I=rng.integers(0,len(arr),(N,len(arr))) if nested else None
    J=rng.integers(0,len(arr),(N,20)); x=arr[np.take_along_axis(I,J,1)] if nested else arr[J]
    c=np.cumprod(x,1); pk=np.maximum.accumulate(np.concatenate([np.ones((N,1)),c],1),1)[:,1:]; m=(c/pk-1).min(1); e=c[:,-1]
    return dict(below=round(float((e<1).mean()),3),half=round(float((e<.5).mean()),3),p=[round(1e5*float(v)) for v in np.percentile(e,[5,25,50,75,95])],dd_mid=round(100*float(np.median(m)),1),dd_bad5=round(100*float(np.percentile(m,5)),1),dd_bad25=round(100*float(np.percentile(m,25)),1),everbelow80=round(float((c.min(1)<.8).mean()),3),lossdays=round(float((x<1-1e-9).sum(1).mean()),1),ld90=[int(v) for v in np.percentile((x<1-1e-9).sum(1),[5,95])])
no8=[d for d in DAYS if d!="2026-12-08"]; b2=sorted(DAYS,key=lambda d:-dn(d))[:2]
for nm,ds,S,ex_,nest in(("all 31",DAYS,ACC,0,False),("all 31 nested",DAYS,ACC,0,True),("30 Nov on (18)",sp,ACC,0,False),("30 Nov on nested",sp,ACC,0,True),("30 Nov on without 8 Dec",[d for d in sp if d!="2026-12-08"],ACC,0,False),("30 Nov on without 8 Dec nested",[d for d in sp if d!="2026-12-08"],ACC,0,True),("all without best 2",[d for d in DAYS if d not in b2],ACC,0,False),("all, today's stop",DAYS,ACC2,0,False),("all, today's stop nested",DAYS,ACC2,0,True),("all, extra 0.5 cost",DAYS,ACC,.5,False),("30Nov, extra .5",sp,ACC,.5,False)): print(nm,fut(ds,S,ex_,nest))
print("== facts")
seen=collections.defaultdict(int)
for d in DAYS:
    prev=0
    for t in ACC[d]: t["prevloss"]=prev; prev=1 if t["ret"]<0 else 0
F=["tod","dte","prem","iv","spread","rng","fromopen","m15","z","prevloss"]
def avgr(v):
    v=np.asarray(v,float); u,inv,c=np.unique(v,return_inverse=True,return_counts=True); cs=np.cumsum(c); return (cs-(c-1)/2.)[inv]
def rho(a,b): 
    a,b=avgr(a),avgr(b); return np.corrcoef(a,b)[0,1] if a.std()>0 and b.std()>0 else 0.
h1=set(DAYS[:15]); res=[]
for f in F:
    X=[t for t in A if t.get(f) is not None and math.isfinite(t[f])]; v=np.array([t[f] for t in X],float); y=np.array([t["ab"] for t in X]); r0=rho(v,y)
    # day-clustered bootstrap of the rank correlation -> z -> p
    byd=collections.defaultdict(list)
    for i,t in enumerate(X): byd[t["day"]].append(i)
    ks=list(byd); bs=[]
    for _ in range(2000):
        i=np.concatenate([byd[ks[j]] for j in rng.integers(0,len(ks),len(ks))]); bs.append(rho(v[i],y[i]))
    se=np.std(bs); p=math.erfc(abs(r0/se)/math.sqrt(2)); a=np.array([t["day"] in h1 for t in X]); md=np.median(v); lo=v<=md if f!="prevloss" else v==0
    res.append((p,f,len(X),r0,rho(v[a],y[a]),rho(v[~a],y[~a]),md,(int((y[lo]<0).sum()),int(lo.sum()),y[lo].mean()),(int((y[~lo]<0).sum()),int((~lo).sum()),y[~lo].mean())))
res.sort(); run=0
for i,x in enumerate(res):
    run=max(run,min(1,x[0]*(len(F)-i))); print(f"{x[1]:9s} n{x[2]} rho {x[3]:+.2f} p {x[0]:.3f} Holm {run:.2f} halves {x[4]:+.2f}/{x[5]:+.2f} median {x[6]:.2f} low half lost {x[7][0]}/{x[7][1]} mean {x[7][2]:+.1f} high half lost {x[8][0]}/{x[8][1]} mean {x[8][2]:+.1f}")
