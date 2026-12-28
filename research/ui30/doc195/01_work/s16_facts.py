"""Compare the 177 conductor trades one by one with the per-trade table behind docs/193 (research/loss30/facts.pkl)."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,glob,math,pandas as pd
def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
F=pd.read_pickle("D:/ApexOptions/research/loss30/facts.pkl"); print(len(F),list(F.columns)[:40])
C=F[(F.book=="conductor")&(F.period=="last30")]; print("conductor rows",len(C),"lost",int((C.cost<=0).sum()),"average",round(C.cost.mean(),3))
f=float; mine={}
for p in sorted(glob.glob("D:/ApexOptions/data/paper/trades_20??-??-??.csv")):
    d=p[-14:-4]
    if "2026-11-12"<=d<="2026-12-24":
        for r in csv.DictReader(open(p,encoding="utf-8",newline="")):
            q=int(f(r["qty"])); a,b=f(r["entry_ask"]),f(r["exit_bid"]); mine[(d,r["time_in"])]=(100*((b-a)*q-fee(q,a*q,1,d)-fee(q,b*q,0,d))/(a*q),a,b,q)
n=0
for r in C.to_dict("records"):
    t=pd.Timestamp(r["t_in"],unit="s")+pd.Timedelta(hours=5,minutes=30); k=(r["day"],t.strftime("%H:%M:%S"))
    if k not in mine: print("no match",k,round(r["cost"],2)); continue
    n+=1; m=mine[k]
    if (r["cost"]<=0)!=(m[0]<=0) or abs(r["cost"]-m[0])>1.0: print("differs",k,"docs/193",round(r["cost"],2),"ask",r.get("ask"),"exit bid",r.get("bid_out",r.get("bid")),"| mine",round(m[0],2),"ask",m[1],"bid",m[2],"units",m[3])
print("matched",n)
