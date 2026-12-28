"""Write apex/engine/summit_odds_pair.json: the pair's own counted outcomes per band of the old estimate (docs/187 G).
A trade counts once in every band it stood in at a whole minute from 1 to 30. Range: days resampled, 5 % to 95 %."""
import io, contextlib, json, os, sys, csv
import numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); ROOT=os.path.dirname(os.path.dirname(os.path.dirname(H)))
with contextlib.redirect_stdout(io.StringIO()):
    from check import obs, R
rng=np.random.default_rng(24)
def share(tr):                                         # tr: {trade key: won}
    days=sorted({k[0] for k in tr}); by=[[v for k,v in tr.items() if k[0]==d] for d in days]
    s=np.array([sum(x) for x in by]); n=np.array([len(x) for x in by]); i=rng.integers(0,len(days),(4000,len(days)))
    q=100*s[i].sum(1)/n[i].sum(1)
    return dict(n=len(tr),won=int(sum(tr.values())),days=len(days),happened=round(100*s.sum()/n.sum(),1),low=round(float(np.percentile(q,5)),1),high=round(float(np.percentile(q,95)),1))
bands=[]
for lo in range(0,100,20):
    tr={k:bool(w) for k,_,p,w,_ in obs if min(4,int(round(p,1)/20))==lo//20}
    bands.append(dict(lo=lo,hi=lo+20,**share(tr)))
rows=[r for r in csv.DictReader(open(R+"/K/trades.csv"))]
books={b:dict(n=sum(r["book"]==b for r in rows),won=sum(r["book"]==b and float(r["net_ret"])>0 for r in rows)) for b in ("apex_edge","spot_orb45")}
# the same books on the 471 sessions before they were picked, rebuilt from real option minute bars (M/TWO_YEARS.md, middle row)
old=[r for r in csv.DictReader(open(R+"/M/trades_hist2.csv")) if r["mode"]=="path" and r["day"]<="2026-10-16"]
for b in books: books[b]["earlier"]=dict(n=sum(r["book"]==b for r in old),won=sum(r["book"]==b and float(r["net_ret"])>0 for r in old),first=min(r["day"] for r in old),last=max(r["day"] for r in old))
out=dict(version=1,first=min(r["day"] for r in rows),last=max(r["day"] for r in rows),trades=len(rows),days=len({r["day"] for r in rows}),books=books,bands=bands)
json.dump(out,open(os.path.join(ROOT,"apex","engine","summit_odds_pair.json"),"w",encoding="utf-8",newline="\n"),indent=1); print(json.dumps(out))
