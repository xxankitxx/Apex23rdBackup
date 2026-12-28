"""Compare with the project's published figures: live_account_trades.csv, docs/187 trade log, docs/193 conductor row, REPORT.md 31,781."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,csv,collections,statistics as st
acc=json.load(open("account2.json"))
L=list(csv.DictReader(open("D:/ApexOptions/research/live23dec/live_account_trades.csv",encoding="utf-8")))
a=[x for x in acc if "2026-11-09"<=x["day"]<="2026-12-22"]
print("published rows",len(L),"mine",len(a),"days",len({r['day'] for r in L}))
print("same day, times, contract, prices, result, source book:",sum((r["day"],r["time_in"],r["time_out"],r["key"],float(r["entry"]),float(r["exit"]),round(float(r["pnl_rs"]),2),r["book"])==(x["day"],x["time_in"],x["time_out"],x["key"],x["entry"],x["exit"],round(x["pnl"],2),x["src"]) for r,x in zip(L,a)))
print("won/lost at rule prices",sum(x["pnl"]>0 for x in a),sum(x["pnl"]<0 for x in a),"after charges",sum(x["net"]>0 for x in a),sum(x["net"]<0 for x in a),"at ask/bid",sum(x["tf"]>0 for x in a),sum(x["tf"]<0 for x in a))
D=collections.OrderedDict()
for x in a: D.setdefault(x["day"],[0,0,0]); D[x["day"]][0]+=x["pnl"]; D[x["day"]][1]+=x["net"]; D[x["day"]][2]+=x["tf"]
for i,n in enumerate(("rule prices, no charges","document","ask/bid + charges")):
    p=100000.
    for w in D.values(): p*=1+w[i]/100000.
    print(n,"losing days",sum(w[i]<0 for w in D.values()),"of",len(D),"sum",round(sum(w[i] for w in D.values()),2),"1 lakh strung day after day",round(p))
b=[x for x in acc if x["day"]>="2026-11-12"]; r=[100*x["tf"]/(x["qty"]*(float(x["fe"]) if x["true"] else x["ask"])) for x in b]
print("docs/193 window 12 Nov-24 Dec: days",len({x['day'] for x in b}),"trades",len(b),"lost",sum(x["tf"]<0 for x in b),"average % a trade",round(st.mean(r),3))
D=collections.OrderedDict()
for x in b: D[x["day"]]=D.get(x["day"],0)+x["tf"]
print("   losing days",sum(v<0 for v in D.values()),"of",len(D),"sum",round(sum(D.values()),2))
# 17 sessions 30 Nov to 22 Dec: 11 losing (docs/187)
c=[x for x in acc if "2026-11-30"<=x["day"]<="2026-12-22"]; D=collections.OrderedDict()
for x in c: D[x["day"]]=D.get(x["day"],0)+x["pnl"]
print("30 Nov-22 Dec: losing",sum(v<0 for v in D.values()),"of",len(D))
# all 46 days, losing first
D=collections.OrderedDict()
for x in acc: D.setdefault(x["day"],[0,0,0]); D[x["day"]][0]+=x["pnl"]; D[x["day"]][1]+=x["net"]; D[x["day"]][2]+=x["tf"]
for i,n in enumerate(("rule prices, no charges","document","ask/bid + charges")):
    p=100000.
    for w in D.values(): p*=1+w[i]/100000.
    print("46 days",n,"losing",sum(w[i]<0 for w in D.values()),"trades lost",sum((x["pnl"],x["net"],x["tf"])[i]<0 for x in acc),"strung",round(p))
# the sum without 29 Oct's adopted trade; other-book alternatives on 9 Nov
x=[x for x in acc if x["day"]=="2026-10-29"]; print("29 Oct:",[(y["time_in"],round(y["pnl"],2),round(y["net"],2),round(y["tf"],2),y["qty"]) for y in x])
g=json.load(open("D:/ApexOptions/data/paper/2026-10-29.json"))["t28_cheap"]["trades"]; print("t28_cheap that day:",[(t["time_in"],t["qty"],t["pnl_rs"],t["entry_ask"],t["exit_bid"]) for t in g])
