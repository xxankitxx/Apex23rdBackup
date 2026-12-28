"""Task J step 1: every LIVE trade of apex_edge / spot_orb45, 9 Nov..23 Dec, with what was known at the trigger second.
Read-only on data/. Writes J/trades.json and J/days.json. No outcome is used to choose anything here."""
import json, os, ctypes, math, collections
import numpy as np
try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
except Exception: pass
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.abspath(os.path.join(H,"..","..",".."))
sec=lambda s:int(s[:2])*3600+int(s[3:5])*60+int(s[6:8])
rows=collections.defaultdict(list); alld=set()
for l in open(os.path.join(R,"data","learning","days.jsonl"),encoding="utf-8"):
    d=json.loads(l)
    if d["day"]<"2026-11-09": continue
    alld.add(d["day"])
    if d["book"] in ("apex_edge","spot_orb45"):
        for t in d["trades"]: rows[d["day"]].append((d["book"],t))
out=[]; days={}; chk=[]
from datetime import date
for day in sorted(alld):
    z=np.load(os.path.join(R,"data","research","fastlab",day+".npz"))
    exp=str(z["expiry"]); K=list(z["K"]); f=z["fwd"]; o=z["opt"]; n=len(f)
    ok=np.isfinite(f)&(f>0); idx=np.where(ok)[0]
    ff=f.copy(); last=np.nan
    ff=ff[np.maximum.accumulate(np.where(ok,np.arange(n),0))]
    dte=(date.fromisoformat(exp)-date.fromisoformat(day)).days
    def iv(i):
        F=ff[i]; j=int(np.argmin([abs(k-F) for k in K])); q=o[i,j]
        s=float(q.mean(axis=1).sum()); T=max((dte*86400+(6.25*3600-i))/(365*86400),1e-6)
        return 100*s/F/(0.7979*math.sqrt(T))
    g=ff[60:22380]
    days[day]=dict(expiry=exp,dte=dte,open=float(g[0]),close=float(g[-1]),rng=100*float((np.nanmax(g)-np.nanmin(g))/g[0]),net=100*float(g[-1]/g[0]-1),
      iv=float(np.nanmedian([iv(i) for i in range(900,21000,600)])), path=100*float(np.nansum(np.abs(np.diff(g[::300])))/g[0]))
    days[day]["eff"]=abs(days[day]["net"])/days[day]["path"]
    for book,t in rows[day]:
        _,_,e,k,rr=t["key"].split("|"); side=1 if rr=="CE" else -1
        a,b=sec(t["time_in"])-33300,sec(t["time_out"])-33300
        r=dict(day=day,book=book,ti=t["time_in"],to=t["time_out"],a=a,b=b,key=t["key"],side=side,entry=t["entry"],exit=t["exit"],ret=t["ret_pct"],net=t.get("net_pct"),reason=t["reason"],dte=dte)
        if e==exp and float(k) in [float(x) for x in K]:
            j=[float(x) for x in K].index(float(k)); s=0 if side==1 else 1
            q=o[:,j,s]
            i0=max(a-2,0)                                   # the second before the fill: the trigger
            bid,ask=map(float,q[i0]); mid=(bid+ask)/2
            r.update(spread=100*(ask-bid)/mid,prem=mid,iv=iv(i0),ask_in=float(q[a][1]),bid_out=float(q[min(b,n-1)][0]))
            r["tape_net"]=100*(r["bid_out"]/r["ask_in"]-1)
            p=ff[60:i0+1] if i0>60 else ff[:i0+1]
            r.update(tod=a/60,rng=100*float((p.max()-p.min())/p[0]),fromopen=side*100*float(ff[i0]/p[0]-1),m15=side*100*float(ff[i0]/ff[max(i0-900,0)]-1),
                     z=side*float(t["signal"].get("z") or 0))
            r["path"]=[float(x) for x in np.round(q[a:b+1:1].mean(axis=1),2)] if book=="spot_orb45" else None
            r["pbid"]=[float(x) for x in np.round(q[a:b+1:1][:,0],2)] if book=="spot_orb45" else None
        else: print("NO TAPE",day,t["key"],exp)
        out.append(r)
json.dump(out,open(os.path.join(H,"trades.json"),"w")); json.dump(days,open(os.path.join(H,"days.json"),"w"),indent=1)
d=[r["tape_net"]-r["net"] for r in out if r.get("tape_net") is not None and r["net"] is not None]
print(len(alld),"days",len(out),"trades; tape ask/bid minus recorded ask/bid return: n",len(d),"median",np.median(d),"abs median",np.median(np.abs(d)),"p90",np.percentile(np.abs(d),90),"mean",np.mean(d))
print("nan:",sum(any(isinstance(v,float) and math.isnan(v) for v in r.values()) for r in out))
