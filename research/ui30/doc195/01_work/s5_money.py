"""The account, chosen by the engine's own event log (which names the champion each day), then the document's convention, my own arithmetic."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,json,collections,re,math
CH={"2026-10-19":"m2.0_s0.5","2026-10-21":"spot_dc12_t12","2026-10-22":"spot_dual","2026-10-23":"spot_dual_lvl","2026-10-26":"spot_dual_lvl","2026-10-27":"spot_dual_lvl",
    "2026-10-28":"lvl_trail_re","2026-10-29":"t28_gap","2026-10-30":"c20_9x","2026-11-02":"c20_9x","2026-11-03":"c20_9x","2026-11-04":"c20_9x","2026-11-05":"c20_9x","2026-11-06":"c20_9x"}
rows=collections.OrderedDict()
others=collections.defaultdict(dict)
with open("all_trades.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f):
        want=CH.get(r["day"],"conductor")
        if r["book"]==want: rows.setdefault(r["day"],[]).append(r)
        if r["day"] in("2026-11-02","2026-11-09","2026-10-29"): others[r["day"]].setdefault(r["book"],[]).append(r)
def slices(q,day): return math.ceil(q/(3510 if day<"2026-11-02" else 1755))
def fee(q,v,buy,day): return 1.18*(20*slices(q,day)+v*.0003563)+v*(.00003 if buy else .0015)
F=float
acc=[]
for d,tr in rows.items():
    for t in tr:
        q=int(F(t["qty"])); a,b=F(t["entry"]),F(t["exit"]); g=(b-a)*q
        true=t["true_fill"]=="True"
        c=fee(q,a*q,True,d)+fee(q,b*q,False,d)
        n=F(t["net_rs"]) if true else g-c
        acc.append(dict(day=d,book=t["book"],row=t["row"],time_in=t["time_in"],time_out=t["time_out"],key=t["key"],qty=q,entry=a,exit=b,gross=g,pnl=F(t["pnl_rs"]),fees=F(t["fees_rs"]) if true else c,net=n,true=true,
             ask=F(t["entry_ask"]),bid=F(t["exit_bid"]),bid_in=F(t["entry_bid"]),ask_out=F(t["exit_ask"]),fe=t["fill_entry"],fx=t["fill_exit"],cap=F(t["capital_after"]),t_in=F(t["t_in"]),hold=F(t["hold_s"]),gap=t["gap"],reason=t["reason"]))
json.dump(acc,open("account.json","w"))
print("trades",len(acc),"days",len(rows))
print("max gap gross vs recorded pnl",max(abs(x["gross"]-x["pnl"]) for x in acc))
def show(name,g):
    print(f"{name:28s} n {len(g):4d}  pos {sum(x['net']>0 for x in g):4d} neg {sum(x['net']<0 for x in g):4d} zero {sum(x['net']==0 for x in g)}  sum {sum(x['net'] for x in g):12.2f}  recorded {sum(x['pnl'] for x in g):12.2f} charges {sum(x['fees'] for x in g):10.2f}")
inf=("2026-11-02","2026-11-09")
show("exported only",[x for x in acc if x["day"] not in inf]); show("2 and 9 Nov",[x for x in acc if x["day"] in inf]); show("all",acc)
for m in ("10","11","12"): show("month "+m,[x for x in acc if x["day"][5:7]==m])
for d in inf: show(d,[x for x in acc if x["day"]==d])
by=collections.OrderedDict()
for x in acc: by.setdefault(x["day"],[]).append(x)
dn={d:sum(x["net"] for x in v) for d,v in by.items()}; dg={d:sum(x["pnl"] for x in v) for d,v in by.items()}
print("positive days net",sum(v>0 for v in dn.values()),"of",len(dn),"| exports",sum(v>0 for d,v in dn.items() if d not in inf),"of",len(dn)-2)
print("positive days gross",sum(v>0 for v in dg.values()),"negative",sum(v<0 for v in dg.values()))
print("turned negative by charges:",[(x["day"],x["time_in"],round(x["pnl"],2),round(x["net"],2)) for x in acc if x["pnl"]>=0 and x["net"]<0])
print("days that change sign by charges",[(d,round(dg[d],2),round(dn[d],2)) for d in dn if (dg[d]>0)!=(dn[d]>0)])
for d in dn: print(d,by[d][0]["book"],len(by[d]),round(dg[d],2),round(dn[d],2))
json.dump(dict(net=dn,gross=dg),open("days.json","w"))
print()
sig=lambda tr:[(t["time_in"],t["time_out"],t["key"],t["entry"],t["exit"],t["qty"],t["pnl_rs"]) for t in tr]
for d,ref in(("2026-11-02","c20_9x"),("2026-11-09","conductor"),("2026-10-29","t28_gap")):
    R=others[d][ref]; print("==",d,"reference",ref,len(R),"trades",round(sum(F(t["pnl_rs"]) for t in R),2))
    for b,tr in others[d].items():
        same=sig(tr)==sig(R)
        ids=[round(F(t["t_in"])) for t in tr]; rid=[round(F(t["t_in"])) for t in R]
        sh=len(set(ids)&set(rid)); shk=len(set((round(F(t["t_in"])),t["key"]) for t in tr)&set((round(F(t["t_in"])),t["key"]) for t in R))
        if same or ids==rid or sh>=max(2,len(rid)*0.5): print(f"   {b:22s} n {len(tr):3d} shared entry seconds {sh} of {len(rid)}, same contract too {shk}; identical {same}; pnl {sum(F(t['pnl_rs']) for t in tr):12.2f}")
