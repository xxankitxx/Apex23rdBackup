import pickle, json, re, math, numpy as np, fplab as L
FL=L.FL
def load(k): return pickle.load(open(f"out/trades_{k}.pkl","rb"))
def reg(t): return "R" if t["kind"]=="real" else ("H1" if t["day"]<"2025-11-01" else ("H2" if t["day"]<"2026-10-17" else None))
print("== paired by day: policy minus baseline, day % (all-in, fresh capital) ==")
B=L.day_sum([t for t in load("B0")]); 
for k in ["P10","SLOW10","SLOW12","FAST","V075","T15","F15"]:
    tr=load(k); D=L.day_sum(tr); kinds={t["day"]:reg(t) for t in load("B0")+tr}
    for s in ("H1","H2","R"):
        days=[d for d in set(B)|set(D) if kinds.get(d)==s and not (s!="R" and False)]
        # a day can be both hist and real only in the overlap, which reg() already sends to None for hist
        diff=np.array([D.get(d,0.0)-B.get(d,0.0) for d in days])
        print(f"{k:7s} {s}: days {len(days):3d} mean diff {diff.mean():+.2f} %/day  t {diff.mean()/diff.std()*math.sqrt(len(diff)):+.2f}  better {int((diff>0).sum())} worse {int((diff<0).sum())}")
print()
print("== the ACTUAL apex_edge trades (real fills), fixed entries: speed class and a +10 % booking for slow pullbacks ==")
A=json.load(open(r"D:\ApexOptions\research\audits\doc115_results\audit.json"))
rows=[]
for t in A["source_trades"]:
    if t["book"]!="apex_edge": continue
    m=re.search(r"(\d+)-pt impulse ([\d.]+) -> ([\d.]+) pulled back (\d+) % to ([\d.]+)", t["why"] or "")
    if not m: continue
    D=FL.load_day(t["day"])
    if D is None: continue
    i=int(round(t["tin"]-D["t_open"])); sp=FL._ffill0(D["sis"][:,2].astype(float))
    if np.isfinite(sp).mean()<0.8: sp=FL._ffill0(np.asarray(D["fwd"],float))
    rng,org,ext,pct,at=float(m.group(1)),float(m.group(2)),float(m.group(3)),float(m.group(4)),float(m.group(5))
    d=1 if ext>org else -1
    seg=sp[max(0,i-2700):i+1]
    seg=seg-(seg[-1]-at)                       # the recorded series can sit a few points off spot: pin it to the signal's spot
    x=seg if d<0 else -seg                     # the impulse extreme is the 45-min window's own extreme
    j=len(x)-1-int(np.nanargmin(x[::-1]))
    age=len(seg)-1-j; speed=abs(ext-at)/max(age,1)*60
    k=int(np.argmin(np.abs(D["K"]-float(t["key"].split("|")[3])))); c=0 if t["side"]=="CE" else 1
    io=int(round(t["tout"]-D["t_open"])); bid=D["opt"][i+1:io+1,k,c,0].astype(float)
    r=100*(bid/t["entry"]-1)
    hit=np.flatnonzero(r>=10.0)
    alt=t["ret"]
    if len(hit) and hit[0]+1<len(bid) and np.isfinite(bid[hit[0]+1]): alt=100*(bid[hit[0]+1]/t["entry"]-1)   # sold at the bid one second later
    rows.append(dict(day=t["day"],time=t["time"],side=t["side"],rng=rng,age=age,speed=speed,ret=t["ret"],peak=t.get("bid_peak"),alt=alt,reason=t["reason"].split(" (")[0],fast=speed>=11))
for s_,sel in (("fast",[r for r in rows if r["fast"]]),("slow",[r for r in rows if not r["fast"]])):
    a=np.array([r["ret"] for r in sel]); b=np.array([r["alt"] for r in sel])
    print(f"{s_}: n {len(sel)}  actual mean {a.mean():+.2f} %  winners {int((a>0).sum())} losers {int((a<0).sum())}  TARGET {sum(r['reason']=='TARGET' for r in sel)} STOP {sum(r['reason']=='STOP' for r in sel)} TIME {sum(r['reason']=='TIME' for r in sel)} | with +10 % booking: mean {b.mean():+.2f} winners {int((b>0).sum())} losers {int((b<0).sum())}")
a=np.array([r["ret"] for r in rows]); mix=np.array([r["ret"] if r["fast"] else r["alt"] for r in rows])
print(f"all {len(rows)}: actual sum {a.sum():+.1f} losers {int((a<0).sum())} | fast keep +20, slow book +10: sum {mix.sum():+.1f} losers {int((mix<0).sum())}")
h1=[r for r in rows if r["day"]<"2026-11-13"]; h2=[r for r in rows if r["day"]>="2026-11-13"]
for nm,x in (("to 12 Nov",h1),("13-27 Nov",h2)):
    a=np.array([r["ret"] for r in x]); mix=np.array([r["ret"] if r["fast"] else r["alt"] for r in x]); f=[r for r in x if r["fast"]]; s=[r for r in x if not r["fast"]]
    print(f"  {nm}: n {len(x)} actual {a.sum():+.1f} (losers {int((a<0).sum())}) -> {mix.sum():+.1f} (losers {int((mix<0).sum())}); fast n{len(f)} mean {np.mean([r['ret'] for r in f]) if f else 0:+.2f}, slow n{len(s)} mean {np.mean([r['ret'] for r in s]):+.2f}")
print("27 Nov:")
for r in rows:
    if r["day"]=="2026-11-27": print("  ",r["time"],r["side"],"impulse",r["rng"],"age %ds"%r["age"],"speed %.1f pts/min"%r["speed"],"FAST" if r["fast"] else "slow","actual %+.1f"%r["ret"],"peak bid %+.1f"%r["peak"],"-> %+.1f"%r["alt"])
pickle.dump(rows,open("out/actual_rows.pkl","wb"))
