"""Last three checks: the name that never traded, the strict 29 October figure, the one trade whose ledger ask differs from the tape."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,json,math,glob,re
P="D:/ApexOptions/data/paper/"
def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
# 1 names: seen in any day file against names with at least one closed trade
import collections
names=set(); traded=collections.Counter()
for r in csv.DictReader(open("books.csv",encoding="utf-8")):
    names.add(r["book"]); n=[v for k,v in r.items() if k in("n","trades","closed")]; traded[r["book"]]+=int(float(n[0])) if n else 0
print("names",len(names),"never traded",[n for n in names if not traded[n]])
# 2 29 October, only what the account of the moment bought itself
d="2026-10-29"
def book(day,b):
    raw=open(P+f"{day}.json","rb").read(); k=raw.find(b'"'+b.encode()+b'": {"name"'); o,_=json.JSONDecoder().raw_decode(raw[k+len(b)+4:].decode("utf-8")); return o["trades"]
for b in("t28_cheap","t28_gap"):
    for t in book(d,b):
        q=t["qty"]; net=(t["exit"]-t["entry"])*q-fee(q,t["entry"]*q,1,d)-fee(q,t["exit"]*q,0,d); off=(t["exit_bid"]-t["entry_ask"])*q-fee(q,t["entry_ask"]*q,1,d)-fee(q,t["exit_bid"]*q,0,d)
        print(d,b,t["time_in"],t["time_out"],q,"gross",round(t["pnl_rs"],2),"document basis",round(net,2),"offered basis",round(off,2))
# 3 19 October 09:44:11
for t in book("2026-10-19","m2.0_s0.5"):
    if t["time_in"].startswith("09:44"):
        print({k:t.get(k) for k in("time_in","time_out","strike","rr","qty","entry","exit","entry_bid","entry_ask","exit_bid","exit_ask","trade_age_in","pnl_rs","fut_in","spot_in")})
