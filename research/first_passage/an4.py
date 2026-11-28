import pickle, numpy as np, math, fplab as L
def load(k): return pickle.load(open(f"out/trades_{k}.pkl","rb"))
def split(tr):
    return {"H1":[t for t in tr if t["kind"]=="hist" and t["day"]<"2025-11-01"],"H2":[t for t in tr if t["kind"]=="hist" and "2025-11-01"<=t["day"]<"2026-10-17"],"R":[t for t in tr if t["kind"]=="real"]}
for k in ["B0","P10","SLOW10","SLOW12","A45","A45S10","FAST"]:
    for s,tr in split(load(k)).items():
        m=L.summary(tr); fa=[t for t in tr if t["pb_speed"]>=11]; sl=[t for t in tr if t["pb_speed"]<11]
        print(f"{k:6s} {s:3s} n{m['n']:4d} mean {m['mean']:+.2f} win {m['win']:.1f} losers {m['losers']:3d} bigL {m['big_losers']:3d} sum {m['sum']:7.1f} day_sum {m['day_sum']:7.1f} up/dn {m['days_up']}/{m['days_dn']} worst {m['worst_day']:.0f} | fast n{len(fa)} {np.mean([t['ret'] for t in fa]) if fa else 0:+.2f} slow n{len(sl)} {np.mean([t['ret'] for t in sl]) if sl else 0:+.2f}")
    print()
B=load("B0"); S=split(B)
print("== pb_speed finer (edges fixed on H1 deciles) ==")
v=np.array([t["pb_speed"] for t in S["H1"]]); ed=np.quantile(v,np.linspace(0,1,11)); ed[0]=-1e9; ed[-1]=1e9
for i in range(10):
    row=f"[{ed[i]:7.1f},{ed[i+1]:7.1f})"
    for s,x in S.items():
        sel=[t for t in x if ed[i]<=t["pb_speed"]<ed[i+1]]
        row+=f" | {s} n{len(sel):3d} {np.mean([t['ret'] for t in sel]) if sel else 0:+5.2f} fav30 {np.mean([t['fav30'] for t in sel]) if sel else 0:+5.1f}"
    print(row)
print("== fast vs slow: drift in Nifty points (no exits) ==")
for s,x in S.items():
    for nm,sel in (("fast",[t for t in x if t["pb_speed"]>=11]),("slow",[t for t in x if t["pb_speed"]<11])):
        f=np.array([t["fav30"] for t in sel]); print(s,nm,len(sel)," ".join(f"{m}m {np.mean([t[f'fav{m}'] for t in sel]):+.1f}" for m in (1,5,10,15,30)),"t %.2f"%(f.mean()/f.std()*math.sqrt(len(f))), "tgt-rate %.0f%% stop-rate %.0f%%"%(100*np.mean([t['why']=='TARGET' for t in sel]),100*np.mean([t['why']=='STOP' for t in sel])))
