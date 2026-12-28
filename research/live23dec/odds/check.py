"""23 Dec: does the card's "historical net win" estimate (apex/engine/summit_odds.py, made from the OLD account's paper
replay) fit the PAIR's own trades? Read only: K/paths, K/trades.csv, summit_odds.json. The model's own days include
these up to 18 Dec, so this is a generous test."""
import csv, glob, json, os, sys
from datetime import datetime, timezone, timedelta
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.dirname(R)))
from apex.engine import summit_odds as O
IST=timezone(timedelta(hours=5,minutes=30)); tab=O.load(); W=tab.get("weights") or tab["model"]["weights"]
row={(r["day"],r["book"],r["time_in"]):r for r in csv.DictReader(open(R+"/K/trades.csv"))}
obs=[]
for p in sorted(glob.glob(R+"/K/paths/*.npz")):
    z=np.load(p); m=json.loads(str(z["meta"])); q=z["q"]
    t_in=m["t_in"]; d=datetime.fromtimestamp(t_in,IST); k=(d.strftime("%Y-%m-%d"),m.get("book"),d.strftime("%H:%M:%S"))
    r=row.get(k)
    if not r: continue
    t_out=m.get("t_out"); won=float(r["net_ret"])>0; ask=float(r["ask"]); exp=r["key"].split("|")[0]==r["day"]
    q=q[np.isfinite(q[:,2])&(q[:,2]>0)]
    for h in range(60,1801,60):
        if t_out is None or t_in+h>=t_out: break
        i=np.searchsorted(q[:,0],t_in+h,"right")-1
        g=100*(q[i,2]/ask-1); obs.append((k,m["book"],100*O.predict(W,m["book"],h,g,exp),won,g))
print("trades",len({o[0] for o in obs}),"readings",len(obs))
def table(ob,name):
    print("\n"+name+"\nsaid        trades  days  mean said  happened (each trade counts once per band)")
    for lo,hi in ((0,20),(20,40),(40,60),(60,80),(80,90),(90,101)):
        b={}
        for k,_,p,w,g in ob:
            if lo<=p<hi: b.setdefault(k,[]).append((p,w))
        if b: print(f"{lo:>3}-{min(hi,100):<3} %   {len(b):>5} {len({k[0] for k in b}):>5}   {np.mean([np.mean([x[0] for x in v]) for v in b.values()]):6.1f}   {100*np.mean([v[0][1] for v in b.values()]):6.1f}")
    e={}
    for k,_,p,w,g in ob: e.setdefault(k,[]).append(((p/100-w)**2,w))
    base=np.mean([v[0][1] for v in e.values()])
    print("Brier per trade: estimate %.3f, always saying %.0f %%: %.3f"%(np.mean([np.mean([x[0] for x in v]) for v in e.values()]),100*base,base*(1-base)))
table(obs,"BOTH BOOKS")
for b in ("apex_edge","spot_orb45"): table([o for o in obs if o[1]==b],b)
table([o for o in obs if o[0][0]>tab["last"]],"days after the model's last day only")
