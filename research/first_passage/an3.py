import pickle, numpy as np, math, fplab as L
def load(k): return pickle.load(open(f"out/trades_{k}.pkl","rb"))
def split(tr):
    return {"H1":[t for t in tr if t["kind"]=="hist" and t["day"]<"2025-11-01"],"H2":[t for t in tr if t["kind"]=="hist" and "2025-11-01"<=t["day"]<"2026-10-17"],"R":[t for t in tr if t["kind"]=="real"]}
print("== turn-confirmation entries vs baseline ==")
for k in ["B0","C5","C10","C15"]:
    for s,tr in split(load(k)).items():
        m=L.summary(tr); print(f"{k:4s} {s:3s} n{m['n']:4d} mean {m['mean']:+.2f} win {m['win']:.1f} losers {m['losers']} bigL {m['big_losers']} day_sum {m['day_sum']:.1f} up/dn {m['days_up']}/{m['days_dn']} T/S/t {m['tgt']}/{m['stp']}/{m['tim']}")
print("== probability check for +10 / +20 / +30 % targets (first-passage, no fitted number) ==")
for k,tg in [("P10",10.0),("B0",20.0),("P30",30.0)]:
    for s,tr in split(load(k)).items():
        p=[L.fp_of(t,tg,10.0)["p_tgt"] for t in tr]; y=[t["why"]=="TARGET" for t in tr]
        b=np.mean((np.array(p)-np.array(y))**2); base=np.mean(y); b0=np.mean((base-np.array(y))**2)
        print(f"+{tg:.0f}% {s}: n {len(tr)} predicted {100*np.mean(p):.1f}%  actual {100*np.mean(y):.1f}%  Brier {b:.4f} (constant actual-rate {b0:.4f})")
B=load("B0"); S=split(B)
print("== drift profile: mean favourable Nifty points after entry (no exits), per split ==")
for s,x in S.items():
    print(s, " ".join(f"{m}m {np.mean([t[f'fav{m}'] for t in x]):+.1f}" for m in (1,2,5,10,15,20,30)), "| t-stat 30m %.2f"%(np.mean([t['fav30'] for t in x])/np.std([t['fav30'] for t in x])*math.sqrt(len(x))))
print("== after a trade has shown +10 % on the bid: where does it finish? ==")
for s,x in S.items():
    a=[t for t in x if t["peak"]>=10]; print(s,"n",len(a),"mean final %+.2f"%np.mean([t["ret"] for t in a]),"finished >=+10: %d, 0..10: %d, <0: %d, at stop: %d"%(sum(t["ret"]>=10 for t in a),sum(0<=t["ret"]<10 for t in a),sum(t["ret"]<0 for t in a),sum(t["why"]=="STOP" for t in a)))
for t in B:
    t["z_imp"]=t["rng"]/(1.596*t["sig_iv"]*math.sqrt(45)); t["favz"]=t["fav30"]/(t["sig"]*math.sqrt(30))
def bins(name):
    v1=np.array([t[name] for t in S["H1"] if t[name]==t[name]]); edges=np.quantile(v1,(0,.2,.4,.6,.8,1)); edges[0]=-1e9; edges[-1]=1e9
    print(f"-- {name}")
    for i in range(5):
        row=f"  [{edges[i]:9.2f},{edges[i+1]:9.2f})"
        for s,x in S.items():
            sel=[t for t in x if edges[i]<=t[name]<edges[i+1]]
            row+=f" | {s} n{len(sel):3d} {np.mean([t['ret'] for t in sel]) if sel else 0:+5.2f} w{100*np.mean([t['ret']>0 for t in sel]) if sel else 0:3.0f}"
        print(row)
for f in ("day_z","imp_age","pb_speed","turn60","mom5","vol_ratio","er30","nth","prev_ret"): bins(f)
