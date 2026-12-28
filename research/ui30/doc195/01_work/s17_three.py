import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,pandas as pd
F=pd.read_pickle("D:/ApexOptions/research/loss30/facts.pkl"); C=F[(F.book=="conductor")&(F.period=="last30")].copy(); del F
C["t"]=(pd.to_datetime(C.t_in,unit="s")+pd.Timedelta(hours=5,minutes=30)).dt.strftime("%H:%M:%S")
L={(d,r["time_in"]):r for d in("2026-12-15","2026-12-22") for r in csv.DictReader(open(f"D:/ApexOptions/data/paper/trades_{d}.csv",encoding="utf-8",newline=""))}
for k in(("2026-12-15","12:41:30"),("2026-12-15","13:43:05"),("2026-12-22","14:20:09")):
    r=C[(C.day==k[0])&(C.t==k[1])].iloc[0]; g=L[k]
    print(k,{c:round(float(r[c]),3) for c in("entry","ask","bid","exit","ret","spread_pct","cost")},"| ledger last in/out",g["entry"],g["exit"],"exit bid",g["exit_bid"],"ret",g["ret_pct"])
d=(C.ret-C.spread_pct-.30-C.cost).abs(); print("cost = ret - spread - 0.30: largest gap",round(d.max(),4)); e=(C.ret-C.spread_pct-C.cost); print("ret - spread - cost: min",round(e.min(),3),"max",round(e.max(),3))
C[["day","t","entry","ask","exit","ret","spread_pct","cost"]].to_csv("docs193_conductor_177.csv",index=False)
