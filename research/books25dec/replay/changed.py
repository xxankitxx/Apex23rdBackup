"""Trades that differ between the off and on replays; day results compounded all-in, book prices, before charges."""
import json, math
from compare import load, K
for day in ("2026-12-01","2026-12-10"):
    a,b=load(day,"off"),load(day,"on"); g=l=0; so=sn=0; rows=[]; first={}
    for n in a:
        A={K(t):t for t in a[n]}; Bb={K(t):t for t in b.get(n,[])}
        go=[A[k] for k in A if k not in Bb]; nw=[Bb[k] for k in Bb if k not in A]
        if go or nw: rows.append((n,go,nw))
    R=lambda ts:[t.get("ret_pct") or 0 for t in ts]
    acct=lambda n:n.startswith("conductor")
    for lab,sel in (("signal books",lambda n:not acct(n)),("accounts",acct)):
        G=[x for n,go,_ in rows if sel(n) for x in R(go)]; N=[x for n,_,nw in rows if sel(n) for x in R(nw)]
        print(day,lab,"changed",sum(sel(n) for n,_,_ in rows),"| gone",len(G),"lost",sum(x<0 for x in G),"avg %.2f"%(sum(G)/max(1,len(G))),"| new",len(N),"lost",sum(x<0 for x in N),"avg %.2f"%(sum(N)/max(1,len(N))))
    comp=lambda ts:100*(math.prod(1+(t.get("ret_pct") or 0)/100 for t in ts)-1)
    for n in("apex_edge","spot_orb45","conductor_pl","conductor_pf","conductor_pp","conductor_p4","c20_9y","conductor"):
        print("  ",n,"off %d trades %+.1f%%"%(len(a[n]),comp(a[n])),"on %d trades %+.1f%%"%(len(b[n]),comp(b[n])))
    import collections
    late=[(n,t["time_in"],t["rr"],t["ret_pct"],t["reason"][:40],s) for n,go,nw in rows if not acct(n) for s,ts in(("gone",go),("new",nw)) for t in ts if t["time_in"]>"10:45"]
    print("  changed after 10:45 in signal books:",len(late)); [print("     ",x) for x in late[:30]]
    print("  open at end:",[(n,f) for f,z in(("off",a),("on",b)) for n in z for t in z[n] if t.get("time_out") is None][:5])
