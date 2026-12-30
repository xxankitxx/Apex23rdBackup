"""Two earlier years (471 sessions): does the pair's next trade today depend on its earlier results today? Saved trades, no replay."""
import json, numpy as np
J=[j for j in map(json.loads,open("D:/ApexOptions/research/live23dec/M/out2/hist.jsonl",encoding="utf-8")) if j["day"]<"2026-10-17" and "skip" not in j]
FEE=.51; print(len(J),"sessions",J[0]["day"],J[-1]["day"])
W={}
def put(k,x): W.setdefault(k,[]).append(x)
R={n:{} for n in ("no rule","stop after a win","stop after a loss","rest below 75 % after 2+","rest below 50 % after 2+")}
for j in J:
    q=sorted((t["i"],n,b,t["o"],t["ret"]-FEE) for n,b in enumerate(("apex_edge","spot_orb45")) for t in j.get(b+":path") or [])
    for b in ("apex_edge","spot_orb45"):
        v=sorted((a,o,x) for a,_,c,o,x in q if c==b)
        for (_,_,x),(_,_,y) in zip(v,v[1:]): put((b,"after a win" if x>0 else "after a loss"),y)
    for nm in R:
        free=-1; r=[]; h={}; 
        for a,_,b,o,x in q:
            if a<=free: continue
            g=[y for z,y in h.get(b,()) if z<=a]
            if nm=="stop after a win" and r and r[-1]>0 or nm=="stop after a loss" and r and r[-1]<=0: break
            k=.75 if "75" in nm else .5
            rest="rest" in nm and len(g)>=2 and sum(y>0 for y in g)/len(g)<k
            h.setdefault(b,[]).append((o,x))
            if rest: continue
            r.append(x); free=o
        if r: R[nm][j["day"]]=r
for k,v in sorted(W.items()): print(k,"won",sum(x>0 for x in v),"/",len(v),f"{100*np.mean([x>0 for x in v]):.0f} % avg {np.mean(v):+.2f} %")
for nm,d in R.items():
    a=np.concatenate(list(d.values())); D=np.array([np.prod([1+x/100 for x in v])-1 for v in d.values()])
    print(f"{nm:26} lost {(a<=0).sum()}/{len(a)} {100*(a<=0).mean():.0f} % | days lost {(D<0).sum()}/{len(D)} | Rs lakh {D.sum():+.2f} | worst {100*D.min():+.0f} %")
