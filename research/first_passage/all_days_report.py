import json, numpy as np
J=json.load(open("out/all_days.json")); A,B=J["out"]["A"],J["out"]["B"]; live=J["live"]; cover=J["cover"]
def stats(R, days=None):
    days=sorted(R) if days is None else days
    tr=[t for d in days for t in R[d]["trades"]]; pct=[R[d]["ret_day_pct"] for d in days]
    return dict(days=len(days),n=len(tr),w=sum(t["pnl_rs"]>0 for t in tr),l=sum(t["pnl_rs"]<0 for t in tr),s=sum(pct),up=sum(p>0 for p in pct),dn=sum(p<0 for p in pct),fl=sum(p==0 for p in pct),best=max(pct),worst=min(pct),mean=np.mean(pct),med=np.median(pct))
for nm,R in (("A",A),("B",B)):
    print(nm,stats(R))
    for lab,ds in (("23 Oct-12 Nov",[d for d in R if d<"2026-11-13"]),("13-27 Nov",[d for d in R if d>="2026-11-13"])): print("  ",lab,stats(R,ds))
    for src in ("spot_orb45","apex_edge"):
        tr=[t for d in R for t in R[d]["trades"] if t["src"]==src]; r=[100*(t["exit"]/t["entry"]-1) for t in tr]
        print("  ",src,"n",len(tr),"wins",sum(x>0 for x in r),"losses",sum(x<0 for x in r),"mean %.2f"%np.mean(r),"sum %.1f"%sum(r),"worst %.1f best %.1f"%(min(r),max(r)), "Rs %.0f"%sum(t["pnl_rs"] for t in tr))
    r=[100*(t["exit"]/t["entry"]-1) for d in R for t in R[d]["trades"]]
    print("   all trades mean %.2f median %.2f; >=+20: %d, +10..20: %d, 0..10: %d, -8..0: %d, <=-8: %d"%(np.mean(r),np.median(r),sum(x>=19.5 for x in r),sum(10<=x<19.5 for x in r),sum(0<x<10 for x in r),sum(-8<x<=0 for x in r),sum(x<=-8 for x in r)))
print("blocks:")
for d in sorted(A):
    for e in A[d]["log"]:
        if e["event"]=="rule_block": print("  ",d,e["book"],e["why"][:110])
# markdown tables
L=[]
L.append("| Day | Books recorded | Trades | Won | Lost | Day % (A) | Day % (B) | Account end (A) Rs | What the live account did that day |"); L.append("|---|---|---:|---:|---:|---:|---:|---:|---|")
for d in sorted(A):
    a,b=A[d],B[d]; lv=live.get(d); ex=" (expiry)" if any(t.get("key","").split("|")[2]==d for t in a["trades"]) else ""
    L.append(f"| {d}{ex} | {' + '.join(x.replace('spot_orb45','ORB').replace('apex_edge','pullback') for x in cover[d])} | {a['n']} | {a['wins']} | {a['losses']} | {a['ret_day_pct']:+.1f} | {b['ret_day_pct']:+.1f} | {a['capital_end']:,.0f} | " + (f"{100*(lv['cap']/100000-1):+.1f} % in {lv['n']} trades ({', '.join(lv['src'])})" if lv else "no account yet") + " |")
open("out/all_days_table.md","w",encoding="utf-8").write("\n".join(L))
T=["| Day | In → out | Book | Option | Paid → sold | Result % | Lots | Rs | Account after | Exit |","|---|---|---|---|---|---:|---:|---:|---:|---|"]
for d in sorted(A):
    for t in A[d]["trades"]:
        T.append(f"| {d} | {t['time_in']} → {t['time_out']} | {'ORB' if t['src']=='spot_orb45' else 'pullback'} | {float(t['strike']):.0f} {t['rr']} | {t['entry']:.2f} → {t['exit']:.2f} | {100*(t['exit']/t['entry']-1):+.1f} | {t['lots']} | {t['pnl_rs']:+,.0f} | {t['capital_after']:,.0f} | {str(t['reason']).split(' (')[0][:34]} |")
open("out/all_days_trades.md","w",encoding="utf-8").write("\n".join(T))
print(len(L)-2,"days",len(T)-2,"trades")
