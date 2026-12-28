import json,pickle,numpy as np
from apex_path import W
T=json.load(open(W+"trades.json")); r=np.array([t["ret_pct"] for t in T]); w,l=r[r>0],r[r<=0]
print("all live",len(r),"lost",len(l),"avg win",w.mean(),"avg loss",l.mean(),"sum",r.sum(),"breakeven win share",-l.mean()/(w.mean()-l.mean()),"days",len({t["day"] for t in T}))
for t in sorted(T,key=lambda t:t["ret_pct"]): print(t["day"][5:],t["time_in"][:5],t["rr"],t["regime"],"ret %.1f best %.1f at %ds held %ds %s fut move for trade %.0f"%(t["ret_pct"],100*(t["peak_bid"]/t["entry"]-1),t["peak_t"]-t["t_in"],t["hold_s"],t["reason"][8:],(t["fut_out"]-t["fut_in"])*(1 if t["rr"]=="CE" else -1)))
for k in ("CE","PE"): x=[t["ret_pct"] for t in T if t["rr"]==k]; print(k,len(x),"lost",sum(v<=0 for v in x),"sum",round(sum(x),1))
for a,b in (("09:15","09:45"),("09:45","11:00"),("11:00","13:00"),("13:00","15:31")): x=[t["ret_pct"] for t in T if a<=t["time_in"][:5]<b]; print(a,len(x),"lost",sum(v<=0 for v in x),"sum",round(sum(x),1))
for k in sorted({t["regime"] for t in T}): x=[t["ret_pct"] for t in T if t["regime"]==k]; print(k,len(x),"lost",sum(v<=0 for v in x),"sum",round(sum(x),1))
bad=[t["ret_pct"] for t in T if t["day"] in("2026-12-09","2026-12-23")]; ok=[t["ret_pct"] for t in T if t["day"] not in("2026-12-09","2026-12-23")]
for n,x in (("6 wrong-open",bad),("other 20",ok)): print(n,len(x),"lost",sum(v<=0 for v in x),"sum",round(sum(x),1))
R=pickle.load(open(W+"sec.pkl","rb")); L=[x for v in R.values() if v for x in v["live"]]
b=np.array([x["BASE"]["ret"] for x in L]); real=np.array([x["real"] for x in L]); print("walker vs recorded: n",len(L),"max gap",np.abs(b-real).max(),"median",np.median(np.abs(b-real)))
for n in ("BASE","E1","E2","E3","E4"):
    x=np.array([y[n]["ret"] for y in L]); print(n,"lost",(x<=0).sum(),"sum %.1f"%x.sum(),"losers->winners",((b<=0)&(x>0)).sum(),"winners->losers",((b>0)&(x<=0)).sum(),"base winners' change %.1f"%(x-b)[b>0].sum(),"base losers' change %.1f"%(x-b)[b<=0].sum(),[round(float(v),1) for v in x])
