"""The live account's past record, straight from the files the engine wrote on each day. Losing counts first. Read only; about five seconds.
  py -3.13 research/ui30/doc195/01_work/account_record.py
Sources: data/paper/trades_<day>.csv (44 days), the two rebuilt exports beside this file (2 and 9 November), data/paper/events_<day>.jsonl
(names the account each day and prints every sale with the capital after it). Charges: apex/config.py slices and apex/engine/summit_entry.py fees, copied below."""
import csv,glob,json,math,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); P="D:/ApexOptions/data/paper/"


def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)


def load():
    T=[]
    for p in sorted(glob.glob(P+"trades_20??-??-??.csv")+glob.glob(HERE+"/missing_exports/trades_*.csv"),key=lambda p:p[-14:]):
        d=p[-14:-4]
        if any(t["day"]==d and t["src"]!=p for t in T): continue            # an export written later wins over the rebuilt one, never both
        rows=list(csv.DictReader(open(p,encoding="utf-8",newline="")))
        ev=[json.loads(l) for l in open(P+f"events_{d}.jsonl",encoding="utf-8")] if rows else []
        sales=[(j["t"],int(re.search(r"capital \D*([\d,]+)",j["x"]).group(1).replace(",",""))) for j in ev if j["k"]=="EXIT"]
        assert [s[0] for s in sales]==[r["time_out"] for r in rows],d
        assert all(abs(s[1]-float(r["capital_after"]))<=1.01 for s,r in zip(sales,rows)),d
        for r in rows:
            q=int(float(r["qty"])); f=float; real=bool(r.get("net_rs")); a,b,ask,bid=f(r["entry"]),f(r["exit"]),f(r["entry_ask"]),f(r["exit_bid"])
            T.append(dict(day=d,src=p,rule=f(r["pnl_rs"]),doc=f(r["net_rs"]) if real else (b-a)*q-fee(q,a*q,1,d)-fee(q,b*q,0,d),
                          offer=f(r["net_rs"]) if real else (bid-ask)*q-fee(q,ask*q,1,d)-fee(q,bid*q,0,d),
                          buy=f(r["fill_entry"]) if real else ask,sell=f(r["fill_exit"]) if real else bid))
    return T


def carry(T):
    """Rs 1 lakh carried from day to day: whole lots, bought at the offer, sold at the bid, charges paid from the cash."""
    c=100000.; missed=0
    for t in T:
        q=int(c//(t["buy"]*65))*65
        while q and q*t["buy"]+fee(q,q*t["buy"],1,t["day"])>c: q-=65
        if not q: missed+=1; continue
        c+=(t["sell"]-t["buy"])*q-fee(q,q*t["buy"],1,t["day"])-fee(q,q*t["sell"],0,t["day"])
    return c,missed


def days(T,k):
    D={}
    for t in T: D[t["day"]]=D.get(t["day"],0.)+t[k]
    return D


if __name__=="__main__":
    T=load(); full=days(T,"offer"); best=max(full,key=full.get)
    print(f"{len(T)} trades on {len(full)} days, {min(full)} to {max(full)}. Every sale time and closing capital agrees with the engine's own event log.")
    print(f"{'price basis':46s}{'days lost':>12s}{'trades lost':>14s}{'sum, Rs':>14s}{'without '+best:>20s}")
    for k,n in(("rule","last traded price, no charges"),("doc","last traded price less charges (document 195)"),("offer","price on offer, charges off")):
        D=days(T,k); s=sum(D.values()); print(f"{n:46s}{sum(v<0 for v in D.values()):6d} of {len(D)}{sum(t[k]<0 for t in T):7d} of {len(T)}{s:14,.0f}{s-D[best]:20,.0f}")
    c,m=carry(T); print(f"Rs 1 lakh carried from day to day instead of started again each morning: Rs {c:,.0f} ({m} trades it could no longer afford)")
    L=[t for t in T if "2026-11-09"<=t["day"]<="2026-12-22"]; D=days(L,"rule"); print(f"The project's published stretch, 9 Nov to 22 Dec, last traded price, no charges: {sum(v<0 for v in D.values())} of {len(D)} days lost, {len(L)} trades")
