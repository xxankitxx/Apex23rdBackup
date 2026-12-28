"""Charges and prices: the document's convention against the project's own functions (apex.config.slices, summit_entry.fees, truefill.after_costs / _afford)."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1",APEX_PORT="8901")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sys,json,collections,math,re
sys.path.insert(0,"D:/ApexOptions"); sys.dont_write_bytecode=True
from apex import config
from apex.engine import summit_entry, truefill
acc=json.load(open("account.json"))
print("LOT",config.LOT_SIZE,"slice Oct",config.freeze_qty("2026-10-19"),"slice Nov on",config.freeze_qty("2026-11-02"),"true fills from",config.TRUE_FILLS_FROM)
# 1 charges formula equal?
worst=0; badlot=0; more=collections.Counter()
for x in acc:
    d=x["day"]; q=x["qty"]
    if q%config.LOT_SIZE: badlot+=1
    more[(d<"2026-11-02",config.slices(q,d))]+=1
    if x["true"]: continue
    c=summit_entry.fees(q,x["entry"]*q,True,d)+summit_entry.fees(q,x["exit"]*q,False,d)
    worst=max(worst,abs(c-x["fees"]))
print("largest difference between my charges and the project's fees():",worst,"| not whole lots:",badlot,"| slices (before 2 Nov?, slices):",dict(more))
# what one flat slice size would have done
alt=sum((config.slices(x["qty"],"2026-11-02")-config.slices(x["qty"],x["day"]))*20*1.18*2 for x in acc if not x["true"])
print("extra charges if the November slice were used in October too:",round(alt,2))
# 2 bought at the recorded ask, sold at the recorded bid, same units
B={}
for x in acc:
    t=dict(true_fill=x["true"],net_rs=x["net"],fill_entry=float(x["fe"]) if x["fe"] else None,qty=x["qty"],entry_ask=x["ask"],exit_bid=x["bid"])
    p=truefill.after_costs(t,x["day"]); base=(t["fill_entry"] if x["true"] else x["ask"])
    x["tf_pct"]=p; x["tf"]=None if p is None else p*base*x["qty"]/100
print("rows with no quote:",sum(x["tf"] is None for x in acc))
odd=[x for x in acc if x["tf"] is not None and (abs(x["ask"]/x["entry"]-1)>.03 or abs(x["bid"]/x["exit"]-1)>.03)]
print("rows where the quote is >3 % from the booked price:",len(odd))
for x in odd: print("   ",x["day"],x["time_in"],x["key"][-8:],"paid",x["entry"],"bid/ask in",x["bid_in"],x["ask"],"| sold",x["exit"],"bid/ask out",x["bid"],x["ask_out"],"| doc net",round(x["net"]),"at quotes",round(x["tf"]))
def summ(name,key,g):
    v=[x[key] for x in g]; by=collections.OrderedDict()
    for x in g: by.setdefault(x["day"],0); by[x["day"]]+=x[key]
    print(f"{name:44s} n {len(v)} pos {sum(a>0 for a in v)} neg {sum(a<0 for a in v)} sum {sum(v):12.2f} | days up {sum(a>0 for a in by.values())} of {len(by)}")
    return by
inf=("2026-11-02","2026-11-09")
for nm,k in(("A last print, no charges","pnl"),("B last print less charges (document)","net"),("C ask in, bid out, less charges, same units","tf")):
    summ(nm+" ALL",k,acc); summ("   exports only",k,[x for x in acc if x["day"] not in inf])
    for m in("10","11","12"): summ("   month "+m,k,[x for x in acc if x["day"][5:7]==m])
# 3 all-in, whole lots, charges inside the cash, compounding inside the day; Rs 1 lakh each morning
def account(priceset,carry=False,start=100000.,skip=()):
    cap=start; res=collections.OrderedDict(); n=0; zero=0; eq=[]
    cur=None
    for x in acc:
        d=x["day"]
        if d in skip: continue
        if d!=cur:
            cur=d
            if not carry: cap=start
            res.setdefault(d,0.); 
        if x["true"] and priceset!="print": a,b=float(x["fe"]),float(x["fx"])
        elif priceset=="quote": a,b=x["ask"],x["bid"]
        else: a,b=x["entry"],x["exit"]
        if priceset=="print0":
            q=config.all_in_lots(cap,a)*config.LOT_SIZE; f=0.
        else:
            q=truefill._afford(cap,a,d); f=(summit_entry.fees(q,q*a,True,d)+summit_entry.fees(q,q*b,False,d)) if q else 0.
        if not q: zero+=1; continue
        r=(b-a)*q-f; cap+=r; res[d]+=r; n+=1; eq.append(cap)
    return cap,res,n,zero,eq
print()
for nm,ps in(("last print, no charges","print0"),("last print, charges inside the cash","print"),("ask in / bid out, charges inside the cash","quote")):
    cap,res,n,z,eq=account(ps)
    print(f"FRESH Rs 1 lakh each morning, {nm}: trades {n}, unaffordable {z}, sum {sum(res.values()):.2f}, days up {sum(v>0 for v in res.values())} of {len(res)}; 30 sessions 9 Nov-22 Dec: {sum(v for d,v in res.items() if '2026-11-09'<=d<='2026-12-22'):.2f}, up {sum(v>0 for d,v in res.items() if '2026-11-09'<=d<='2026-12-22')}")
    p=1.
    for v in res.values(): p*=1+v/100000.
    print("      the same day results strung together (all-in carried over): Rs 1 lakh ->",round(100000*p,2))
    cap,res2,n2,z2,eq2=account(ps,carry=True)
    print("      true carry-over account with whole lots: Rs 1 lakh ->",round(cap,2),"trades",n2,"could not afford one lot",z2,"lowest",round(min(eq2)),"highest",round(max(eq2)))
json.dump([{k:x[k] for k in("day","time_in","tf","net","pnl")} for x in acc],open("true.json","w"))
