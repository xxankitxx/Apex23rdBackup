"""Agent 25, check of agent 01: what the account's 334 trades make at prices actually quoted, read from the quote ARCHIVE (not from the prices the engine noted)."""
import hdr, json, csv, glob, math, collections, sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
P="D:/ApexOptions/data/paper/"; Z="D:/ApexOptions/research/books25dec/px/"
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
def sec(t): h,m,s=map(int,t.split(":")); return (h-9)*3600+m*60+s
T=[]
for p in sorted(glob.glob(P+"trades_20??-??-??.csv")):
    d=p[-14:-4]
    for r in csv.DictReader(open(p,encoding="utf-8-sig",newline="")):
        if not r.get("time_in"): continue
        T.append(dict(d=d,ti=r["time_in"],to=r["time_out"],hold=float(r["hold_s"]),key=f"NIFTY|OPT|{r['expiry']}|{int(float(r['strike']))}|{r['rr']}",q=int(float(r["qty"])),a=float(r["entry"]),b=float(r["exit"]),ask=float(r["entry_ask"] or "nan"),bid=float(r["exit_bid"] or "nan"),fe=r.get("fill_entry") or "",fx=r.get("fill_exit") or ""))
for d,book in (("2026-11-02","c20_9x"),("2026-11-09","conductor")):
    raw=open(P+d+".json","rb").read(); k=raw.find(b'"'+book.encode()+b'": {"name"'); obj,_=json.JSONDecoder().raw_decode(raw[k+len(book)+4:].decode("utf-8"))
    for r in obj["trades"]: T.append(dict(d=d,ti=r["time_in"],to=r["time_out"],hold=float(r["hold_s"]),key=r["key"],q=int(r["qty"]),a=float(r["entry"]),b=float(r["exit"]),ask=float(r.get("entry_ask") or "nan"),bid=float(r.get("exit_bid") or "nan"),fe="",fx=""))
T.sort(key=lambda t:(t["d"],t["ti"])); print("trades",len(T),"days",len({t["d"] for t in T}))
miss=0
for d in sorted({t["d"] for t in T}):
    z=np.load(Z+d+".npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,z["keys"]))}; A=z["a"]
    for t in [t for t in T if t["d"]==d]:
        k=K.get(t["key"])
        if k is None: miss+=1; continue
        i,j=sec(t["ti"]),sec(t["to"]); n=A.shape[1]
        def at(s,c): return float(A[k,s,c]) if 0<=s<n and np.isfinite(A[k,s,c]) and A[k,s,c]>0 else float("nan")
        t["ask0"],t["ask1"],t["askp"]=at(i,3),at(i+1,3),at(i-1,3); t["bid0"],t["bid1"],t["bidp"]=at(j,1),at(j+1,1),at(j-1,1)
    del A,z
print("contract not in the archive",miss)
def net(t,a,b): q=t["q"]; return (b-a)*q-fee(q,a*q,1,t["d"])-fee(q,b*q,0,t["d"])
def out(n,f):
    v=[(t["d"],f(t)) for t in T]; ok=[(d,x) for d,x in v if x==x]; D=collections.OrderedDict(); [D.__setitem__(d,D.get(d,0)+x) for d,x in ok]
    s=sum(D.values()); prod=1.
    for x in D.values(): prod*=max(0,1+x/1e5)
    xs=np.array(list(D.values())); rng=np.random.default_rng(25); bs=np.array([rng.choice(xs,len(xs)).sum() for _ in range(10000)])
    print(f"{n:42s} priced {len(ok)} lost {sum(x<0 for _,x in ok)} days lost {sum(x<0 for x in D.values())} of {len(D)} sum {s:12,.0f} without 17 Nov {s-D.get('2026-11-17',0):12,.0f} carried {1e5*prod:8,.0f} | redraw days 95% {np.quantile(bs,.025)/1e5:+.2f} to {np.quantile(bs,.975)/1e5:+.2f} lakh | mean day {xs.mean():,.0f} sd {xs.std(ddof=1):,.0f} 1.96 se {1.96*xs.std(ddof=1)/math.sqrt(len(xs)):,.0f}")
    return D
rec=lambda t: float(t["fe"]) and 0 if False else 0
out("recorded ask in, recorded bid out",lambda t: net(t,float(t["fe"]) if t["fe"] else t["ask"],float(t["fx"]) if t["fx"] else t["bid"]))
out("archive: ask end of buy second, bid of sale second",lambda t: net(t,t["ask0"],t["bid0"]))
out("archive: one second later both",lambda t: net(t,t["ask1"],t["bid1"]))
out("archive: one second earlier both",lambda t: net(t,t["askp"],t["bidp"]))
D=out("last price (document basis, older trades)",lambda t: net(t,t["a"],t["b"]))
d=[abs(t["ask"]-t["ask0"]) for t in T if t["ask0"]==t["ask0"] and t["ask"]==t["ask"]]; print("recorded ask within 5 paise of the archive's ask of the same second:",sum(x<.051 for x in d),"of",len(d))
json.dump(T,open("acct_trades.json","w"))
