"""How old was the last traded price behind each account purchase and sale; and what the one 66-hour-old price is worth."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,glob,math
import numpy as np
def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
R=[]
for p in sorted(glob.glob("D:/ApexOptions/data/paper/trades_20??-??-??.csv")+glob.glob("missing_exports/trades_*.csv"),key=lambda p:p[-14:]):
    for r in csv.DictReader(open(p,encoding="utf-8",newline="")): R.append((p[-14:-4],r))
print("rows",len(R))
for c in("trade_age_in","trade_age_out"):
    v=[(float(r[c]),d,r["time_in"],r["time_out"]) for d,r in R if r.get(c) not in(None,"")]
    print(c,"known",len(v),"over 5 s",sum(x[0]>5 for x in v),"over 60 s",sum(x[0]>60 for x in v),"largest",sorted(v,reverse=True)[:4])
print("stale_exit flagged",sum(str(r.get("stale_exit")).lower()=="true" for d,r in R),"gap flagged",sum(str(r.get("gap")).lower()=="true" for d,r in R))
z=np.load("D:/ApexOptions/research/books25dec/px/2026-10-19.npz",allow_pickle=False); k=list(map(str,z["keys"])); a=z["a"]
i=k.index("NIFTY|OPT|2026-10-19|23050|CE"); s=lambda h,m,x:(h-9)*3600+m*60+x
I,O=s(9,44,11),s(9,44,34); q=845; ask,bid=float(a[i,I,3]),float(a[i,O,1]); li,lo=float(a[i,I,0]),float(a[i,O,0]); d="2026-10-19"
print("tape at 09:44:11 ask",ask,"at 09:44:34 bid",bid,"last",li,lo)
print("document basis as booked",round(-fee(q,112.2*q,1,d)-fee(q,112.2*q,0,d),2),"| true tape last prices",round((lo-li)*q-fee(q,li*q,1,d)-fee(q,lo*q,0,d),2),"| true ask and bid",round((bid-ask)*q-fee(q,ask*q,1,d)-fee(q,bid*q,0,d),2),"| money needed",round(ask*q))
