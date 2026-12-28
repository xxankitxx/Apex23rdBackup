import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",APEX_PORT="8901")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,csv,collections,sys
sys.path.insert(0,"D:/ApexOptions"); sys.dont_write_bytecode=True
from apex import config
from apex.engine import summit_entry, truefill
acc=json.load(open("account.json")); tr=json.load(open("true.json"))
src={}
with open("all_trades.csv",encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["book"]=="conductor": src[(r["day"],r["row"])]=r["src"]
C=collections.Counter(); S=collections.defaultdict(float); G=collections.defaultdict(float); bye=collections.OrderedDict()
for x,t in zip(acc,tr):
    s=src.get((x["day"],x["row"]),x["book"]) if x["book"]=="conductor" else x["book"]
    x["src"]=s; x["tf"]=t["tf"]; C[s]+=1; S[s]+=x["net"]; G[s]+=t["tf"]
    bye.setdefault((x["day"]),[]).append(s)
for k,n in C.most_common(): print(f"{k:18s} {n:4d} doc {S[k]:12.2f} ask/bid {G[k]:12.2f}")
pair=[x for x in acc if x["src"] in("apex_edge","spot_orb45")]
print("trades that came from today's two books:",len(pair),"won",sum(x["tf"]>0 for x in pair),"sum doc",round(sum(x["net"] for x in pair),2),"ask/bid",round(sum(x["tf"] for x in pair),2),"first",pair[0]["day"])
print("pool seen by conductor day:"); last=None
for d,s in bye.items():
    print(d,dict(collections.Counter(s)))
json.dump(acc,open("account2.json","w"))
# calibration on the 8 trades with real order-book fills
print("\ncalibration: 23-24 Dec, the project's own fills against recorded ask / bid")
a=b=0
for x in acc:
    if not x["true"]: continue
    q=x["qty"]; e=(x["bid"]-x["ask"])*q-summit_entry.fees(q,q*x["ask"],True,x["day"])-summit_entry.fees(q,q*x["bid"],False,x["day"])
    lp=(x["exit"]-x["entry"])*q-summit_entry.fees(q,q*x["entry"],True,x["day"])-summit_entry.fees(q,q*x["exit"],False,x["day"])
    a+=e;b+=lp
    print(x["day"],x["time_in"],"qty",q,"fill",x["fe"],x["fx"],"recorded ask",x["ask"],"bid",x["bid"],"last print",x["entry"],x["exit"],"| net booked",round(x["net"],2),"ask/bid way",round(e,2),"last-print way",round(lp,2))
print("sum booked",round(sum(x["net"] for x in acc if x["true"]),2),"ask/bid way",round(a,2),"last print way",round(b,2))
# day signs
D=collections.OrderedDict()
for x in acc: D.setdefault(x["day"],[0,0,0]); D[x["day"]][0]+=x["pnl"]; D[x["day"]][1]+=x["net"]; D[x["day"]][2]+=x["tf"]
print("sign changes doc -> ask/bid",[(d,[round(v) for v in w]) for d,w in D.items() if (w[1]>0)!=(w[2]>0)])
s30=[(d,w) for d,w in D.items() if "2026-11-09"<=d<="2026-12-22"]
for i,n in enumerate(("no charges","document","ask/bid")): print("30 sessions",n,"up",sum(w[i]>0 for _,w in s30),"of",len(s30),"sum",round(sum(w[i] for _,w in s30),2),"trades",sum(1 for x in acc if "2026-11-09"<=x["day"]<="2026-12-22"))
e14=[(d,w) for d,w in D.items() if d<"2026-11-09"]
for i,n in enumerate(("no charges","document","ask/bid")): print("first 14 sessions",n,"up",sum(w[i]>0 for _,w in e14),"of",len(e14),"sum",round(sum(w[i] for _,w in e14),2))
print("first 14 sessions trades",sum(1 for x in acc if x["day"]<"2026-11-09"),"won",sum(1 for x in acc if x["day"]<"2026-11-09" and x["net"]>0))
# carry over account at ask/bid, when does it stop being able to buy a lot
for ps in("quote","print"):
    cap=100000.;first=None;log=collections.OrderedDict()
    for x in acc:
        if x["true"]: A,B=float(x["fe"]),float(x["fx"])
        elif ps=="quote": A,B=x["ask"],x["bid"]
        else: A,B=x["entry"],x["exit"]
        q=truefill._afford(cap,A,x["day"])
        if not q:
            if not first: first=(x["day"],x["time_in"],round(cap),A)
            continue
        cap+=(B-A)*q-summit_entry.fees(q,q*A,True,x["day"])-summit_entry.fees(q,q*B,False,x["day"]); log[x["day"]]=round(cap)
    print("carry over",ps,"ends",round(cap,2),"first time one lot could not be bought",first,{d:v for d,v in log.items() if d in("2026-10-23","2026-10-30","2026-11-06","2026-11-17","2026-11-23","2026-11-30","2026-12-08","2026-12-24")})
# test of the fresh-each-morning function on the two true-fill days
for d in("2026-12-23","2026-12-24"):
    cap=100000.
    for x in acc:
        if x["day"]!=d: continue
        A,B=float(x["fe"]),float(x["fx"]); q=truefill._afford(cap,A,d); assert q==x["qty"],(q,x["qty"]); cap+=(B-A)*q-summit_entry.fees(q,q*A,True,d)-summit_entry.fees(q,q*B,False,d)
    print("rebuilt",d,round(cap,2),"booked",round(100000+D[d][1],2))
