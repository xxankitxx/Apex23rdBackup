"""docs/193 says the conductor lost 109 of 177 trades (12 Nov to 24 Dec). I count 110. Which trade, and on which basis?"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,glob,math,statistics as st
def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
R=[]
for p in sorted(glob.glob("D:/ApexOptions/data/paper/trades_20??-??-??.csv")+glob.glob("missing_exports/trades_*.csv"),key=lambda p:p[-14:]):
    d=p[-14:-4]
    if not "2026-11-12"<=d<="2026-12-24": continue
    for r in csv.DictReader(open(p,encoding="utf-8",newline="")): R.append((d,r))
f=float; out={}
for name,fn in {
 "rule prices, no charges":lambda d,r,q:((f(r["exit"])-f(r["entry"]))*q,f(r["entry"])*q),
 "last price less charges, all rows":lambda d,r,q:((f(r["exit"])-f(r["entry"]))*q-fee(q,f(r["entry"])*q,1,d)-fee(q,f(r["exit"])*q,0,d),f(r["entry"])*q),
 "ask and bid, no charges, all rows":lambda d,r,q:((f(r["exit_bid"])-f(r["entry_ask"]))*q,f(r["entry_ask"])*q),
 "ask and bid less charges, all rows":lambda d,r,q:((f(r["exit_bid"])-f(r["entry_ask"]))*q-fee(q,f(r["entry_ask"])*q,1,d)-fee(q,f(r["exit_bid"])*q,0,d),f(r["entry_ask"])*q),
 "real fills where booked, else ask and bid":lambda d,r,q:((f(r["net_rs"]),f(r["fill_entry"])*q) if r.get("net_rs") else ((f(r["exit_bid"])-f(r["entry_ask"]))*q-fee(q,f(r["entry_ask"])*q,1,d)-fee(q,f(r["exit_bid"])*q,0,d),f(r["entry_ask"])*q))}.items():
    v=[(fn(d,r,int(f(r["qty"]))),d,r["time_in"]) for d,r in R]; out[name]=v
    print(f"{name:44s} trades {len(v)} lost {sum(x[0][0]<0 for x in v)} zero {sum(x[0][0]==0 for x in v)} average {st.mean(100*x[0][0]/x[0][1] for x in v):+.3f} %")
v=out["ask and bid less charges, all rows"]; w=out["real fills where booked, else ask and bid"]
print("differ in sign:",[(a[1],a[2],round(a[0][0],2),round(b[0][0],2)) for a,b in zip(v,w) if (a[0][0]<0)!=(b[0][0]<0)])
print("closest to zero:",sorted(((abs(x[0][0]),x[1],x[2],round(x[0][0],2)) for x in v))[:5])
print("--- flat 0.30 % as docs/193 uses")
flat=[(100*((f(r["exit_bid"])-f(r["entry_ask"]))/f(r["entry_ask"]))-.30,d,r["time_in"]) for d,r in R]
print("lost",sum(x[0]<=0 for x in flat),"of",len(flat),"average",round(st.mean(x[0] for x in flat),3))
item=[100*x[0][0]/x[0][1] for x in v]; print("differ from itemised:",[(b[1],b[2],round(a,3),round(b[0],3)) for a,b in zip(item,flat) if (a<=0)!=(b[0]<=0)])
