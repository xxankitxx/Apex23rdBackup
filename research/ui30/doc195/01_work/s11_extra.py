import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,csv,collections,statistics as st
acc=json.load(open("account2.json")); arch=json.load(open("arch.json"))
print("archive rows that differ:",[ (g["day"],g["time_in"],g.get("in_rec"),g.get("in_arch"),g.get("out_rec"),g.get("out_arch")) for g in arch if g.get("in_diff",0)>.051 or g.get("out_diff",0)>.051])
print("turned negative at ask/bid from >=0 before costs:",sum(x["pnl"]>=0 and x["tf"]<0 for x in acc),"turned positive from <0:",sum(x["pnl"]<0 and x["tf"]>0 for x in acc))
old=[x for x in acc if not x["true"]]
df=[x["tf"]-x["net"] for x in old]; print("older 326: ask/bid less document, sum",round(sum(df),2),"mean",round(st.mean(df),2),"median",round(st.median(df),2),"worse",sum(d<0 for d in df),"better",sum(d>0 for d in df),"same",sum(d==0 for d in df))
print("  as % of money paid: buying",round(100*sum((x["ask"]-x["entry"])*x["qty"] for x in old)/sum(x["entry"]*x["qty"] for x in old),3),"selling",round(100*sum((x["exit"]-x["bid"])*x["qty"] for x in old)/sum(x["entry"]*x["qty"] for x in old),3),"charges",round(100*sum(x["fees"] for x in old)/sum(x["entry"]*x["qty"] for x in old),3), "average purchase",round(sum(x["entry"]*x["qty"] for x in old)/len(old)))
print("  largest five:",sorted([(round(x["tf"]-x["net"]),x["day"],x["time_in"]) for x in old])[:5])
D=collections.OrderedDict()
for x in acc: D.setdefault(x["day"],[0,0,0]); D[x["day"]][0]+=x["pnl"]; D[x["day"]][1]+=x["net"]; D[x["day"]][2]+=x["tf"]
for i,n in enumerate(("no charges","document","ask/bid")):
    v=[w[i] for w in D.values()]; s=st.stdev(v); print(n,"mean day",round(st.mean(v)),"sd",round(s),"standard error",round(s/len(v)**.5),"mean needed for 95 % two-sided, 80 % power",round(2.8*s/len(v)**.5),"losing days",sum(a<0 for a in v))
# by weekday kind: trades per winner / biggest trades
srt=sorted(acc,key=lambda x:-x["tf"]); print("biggest trades",[(x["day"],x["time_in"],round(x["tf"]),x["src"]) for x in srt[:5]],"sum of best 5",round(sum(x["tf"] for x in srt[:5])))
# share of closes after 14:43:27 on other days
late=collections.Counter(); tot=collections.Counter()
with open("all_trades.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f): tot[r["day"]]+=1; late[r["day"]]+=r["time_out"]>"14:43:27"
nov=[d for d in tot if "2026-11-11"<=d<="2026-11-20"]; print("9 Nov last close in file",late["2026-11-09"],"| other days 11-20 Nov: share after 14:43:27",round(sum(late[d] for d in nov)/sum(tot[d] for d in nov),3),"expiry days",{d:round(late[d]/tot[d],3) for d in("2026-11-03","2026-11-17","2026-11-23","2026-12-01")})
