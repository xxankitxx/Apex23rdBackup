"""Task J step 3: follow-up checks (scan of split dates, mix-standardised gap, stop-rebuild validity, cost model against true fills, daily-restart outlook)."""
import io,contextlib,os,re,json,collections
import numpy as np
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"pair.py"),encoding="utf-8").read()
src=src.split('print("== is December luck?')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src,os.path.abspath(__file__),"exec"))
nov=DAYS[:14]; dec=DAYS[14:]
pd_={d:[t["ret"] for t in P if t["day"]==d] for d in DAYS}
def scan(order,k):
    w=np.array([sum(r>0 for r in pd_[d]) for d in order]);n=np.array([len(pd_[d]) for d in order]);s=np.array([sum(pd_[d]) for d in order]);W,N,S=w.sum(),n.sum(),s.sum();b=[0,0]
    cw,cn,cs=np.cumsum(w),np.cumsum(n),np.cumsum(s)
    for i in range(k,len(order)-k):
        a,c=cn[i],N-cn[i]
        if a<10 or c<10: continue
        p=W/N; z=abs(cw[i]/a-(W-cw[i])/c)/np.sqrt(p*(1-p)*(1/a+1/c)); y=abs(cs[i]/a-(S-cs[i])/c)/np.sqrt(1/a+1/c)
        b=[max(b[0],z),max(b[1],y)]
    return np.array(b)
o=scan(DAYS,4); c=np.zeros(2)
for _ in range(5000): c+=scan([DAYS[i] for i in rng.permutation(31)],4)>=o-1e-12
print("any split date: chance of a gap this strong somewhere: win, mean",c/5000)
for nm,f in(("premium",lambda t:"<150" if t["entry"]<150 else "150-200" if t["entry"]<200 else "200+"),("expiry",lambda t:min(t["dte"],1) if t["dte"]<=1 else 4),("time",lambda t:0 if t["a"]<2700 else 1 if t["a"]<9900 else 2),("side",lambda t:t["side"]),("range so far",lambda t:t["rng"]>0.67),("iv",lambda t:t["iv"]>15.7)):
    N=[t for t in P if t["day"] in nov];Dd=[t for t in P if t["day"] in dec]; g=collections.Counter(map(f,Dd)); tot=use=0
    for k,m in g.items():
        x=[t["ret"]>0 for t in N if f(t)==k]
        if x: tot+=m*np.mean(x); use+=m
    print(f"{nm}: November's win rate at December's mix {100*tot/use:.0f}% (Nov 67, Dec 45), covers {use}/{len(Dd)}")
def stopat(t):
    lim=.9*t["entry"]
    for i,p in enumerate(t["path"][1:],1):
        if p<=lim: return i
print("validity of the stop rebuild on trades where the real 10 % stop was on (2 Dec on):")
for t in T:
    if not t["ae"] and t["day"]>="2026-12-02":
        i=stopat(t); print(t["day"][5:],t["ret"],"really stopped" if t["reason"].startswith("STOP") else "not stopped","| rebuild:",f"stop after {i}s of {t['b']-t['a']}s" if i else "no stop")
print("12-01/older winners: lowest mid %",[(t["day"][5:],t["ret"],round(100*(min(t["path"])/t["entry"]-1),1)) for t in T if not t["ae"] and t["day"]<"2026-12-02"])
act={"09:33:48":21.09,"09:55:37":-9.83,"10:47:55":.79,"10:22:22":-9.41,"14:16:55":7.14}
print("cost model against true fills:",[(t["ti"],"rule",round(t["ret"],2),"model",round(100*(cash([t])/1e5-1),2),"real",act[t["ti"]]) for t in T if t["day"]=="2026-12-23" and t["ti"] in act])
print("mean cost per trade vs rule, model %",np.mean([t["ret"]-t["ab"]+SWEEP for t in A])+.296, "Rs/day real mean",np.mean([1e5*(x-1) for x in n]),"median day %",100*(np.median(n)-1))
def daily(days):
    a=np.array([1e5*(dn(d)-1) for d in days]); x=a[rng.integers(0,len(a),(10000,20))]; s=x.sum(1); cu=np.cumsum(x,1); pk=np.maximum.accumulate(np.concatenate([np.zeros((10000,1)),cu],1),1)[:,1:]; m=(cu-pk).min(1)
    return "below 0",(s<0).mean(),"p5/50/95",np.percentile(s,[5,50,95]).round(),"dd mid/bad5",np.percentile(m,[50,5]).round()
for nm,ds in(("all",DAYS),("30 Nov on",sp),("30 Nov on no 8 Dec",[d for d in sp if d!="2026-12-08"])): print("restart at 1 lakh daily",nm,*daily(ds))
R_=collections.defaultdict(list)
for l in open("data/learning/days.jsonl",encoding="utf-8"):
    d=json.loads(l)
    if d["book"]=="apex_edge": 
        k="Oct" if d["day"]<"2026-11" else "2-6 Nov" if d["day"]<"2026-11-09" else d["day"][:7]
        R_[k]+=[(d["day"],t["ret_pct"],bool(d.get("backfilled"))) for t in d["trades"]]
print({k:(len(v),"lost",sum(x[1]<0 for x in v),"mean",round(np.mean([x[1] for x in v]),2),"backfilled",sum(x[2] for x in v)) for k,v in R_.items()})
print("losing streak of trades/days"); s=m=0
for t in A: s=s+1 if t["ret"]<0 else 0; m=max(m,s)
print("trades",m)
