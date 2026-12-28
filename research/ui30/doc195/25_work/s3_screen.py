"""Agent 25, agent 02's main counts redone from the exports, the two ledgers and the quote archive with my own code.
Screen as document 195 describes it; then the price test repaired with the second before."""
import hdr, json, csv, glob, math, sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
P="D:/ApexOptions/data/paper/"; Z="D:/ApexOptions/research/books25dec/px/"
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
def sec(t): h,m,s=map(int,t.split(":")); return (h-9)*3600+m*60+s
T=[]
for p in sorted(glob.glob(P+"trades_20??-??-??.csv")):
    d=p[-14:-4]
    for r in csv.DictReader(open(p,encoding="utf-8-sig",newline="")):
        if r.get("time_in"): T.append(dict(d=d,ti=r["time_in"],to=r["time_out"],hold=float(r["hold_s"]),key=f"NIFTY|OPT|{r['expiry']}|{int(float(r['strike']))}|{r['rr']}",q=int(float(r["qty"])),a=float(r["entry"]),b=float(r["exit"]),gap=r["gap"]=="True",net=float(r["net_rs"]) if r.get("net_rs") else None,fe=float(r["fill_entry"]) if r.get("fill_entry") else None,book=r.get("why","").split("via ")[-1][:20]))
for d,book in (("2026-11-02","c20_9x"),("2026-11-09","conductor")):
    raw=open(P+d+".json","rb").read(); k=raw.find(b'"'+book.encode()+b'": {"name"'); obj,_=json.JSONDecoder().raw_decode(raw[k+len(book)+4:].decode("utf-8"))
    for r in obj["trades"]: T.append(dict(d=d,ti=r["time_in"],to=r["time_out"],hold=float(r["hold_s"]),key=r["key"],q=int(r["qty"]),a=float(r["entry"]),b=float(r["exit"]),gap=bool(r.get("gap")),net=None,fe=None,book=""))
T.sort(key=lambda t:(t["d"],t["ti"]))
import pandas as pd
X=pd.read_pickle("tin.pkl.gz"); X["session"]=X.session.astype(str); X["key"]=X.key.astype(str); X=X.drop_duplicates(["session","time_in","key","t_in","hold_s"])
G={}
for r in X.itertuples(): G.setdefault((r.session,r.time_in,r.key),[]).append((r.t_in,r.hold_s))
import datetime
for t in T:
    c=[c for c in G[(t["d"],t["ti"],t["key"])] if abs(c[1]-t["hold"])<.01] or G[(t["d"],t["ti"],t["key"])]; t["t_in"]=min(c,key=lambda c:abs(c[1]-t["hold"]))[0]
    t["base"]=datetime.datetime.strptime(t["d"]+" 09:00:00 +0530","%Y-%m-%d %H:%M:%S %z").timestamp()
print("purchases with more than one t_in for the same second and contract:",sum(len(set(round(c[0],3) for c in G[(t["d"],t["ti"],t["key"])]))>1 for t in T))
for d in sorted({t["d"] for t in T}):
    z=np.load(Z+d+".npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,z["keys"]))}; A=z["a"].astype(float); age=z["age"]
    for t in (t for t in T if t["d"]==d):
        p=t["fe"] or t["a"]; q=t["q"]; i=int(math.floor(t['t_in']-t['base'])); j=int(math.floor(t['t_in']+t['hold']-t['base'])); L=A[K[t["key"]]]; ag=age[K[t["key"]]]
        t["out"]=t["net"] if t["net"] is not None else (t["b"]-p)*q-fee(q,p*q,1,d)-fee(q,t["b"]*q,0,d)
        l,b,bq,a,aq=L.T; ok=(ag==0)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=b*1.05)
        s=np.arange(i+1,j); s=s[(s<len(ok))]; e=s[ok[s]]; t["n"]=len(e); el=(e+1)-(i+(float(t["hold"])*0 if False else 0))
        # time of a mark = end of its second, measured from the purchase second plus its fraction (unknown here): take whole seconds
        tt=e+1-(t['t_in']-t['base'])
        t["share"]=len(e)/max(1,len(s)); t["gapmax"]=int(np.max(np.diff(np.r_[i,e,j]))-1) if len(e) else 999; t["first"]=tt[0] if len(e) else 999
        near=lambda k: abs(l[k]/t["a"]-1)*100 if 0<=k<len(l) and l[k]>0 else 999
        t["near"]=near(i); t["near_b"]=min(near(i),near(i-1)); t["l_1"]=l[i-1] if i>0 else 0; t["l0"]=l[i]
        base=not t["gap"] and t["share"]>=.8 and t["gapmax"]<=10 and t["first"]<=5
        t["ok"]=base and t["near"]<=1; t["ok2"]=base and t["near_b"]<=1; t["pflag"]=t["near"]>1
        g=(b[e]-p)*q-np.array([fee(q,p*q,1,d)+fee(q,x*q,0,d) for x in b[e]]) if len(e) else np.array([])
        t["first_net"]=g[0] if len(g) else None; t["best"]=g.max() if len(g) else None; t["hi"]=100*(b[e].max()/p-1) if len(e) else None
        t["m60"]=None
        if j-i>=60 and len(e):
            k=e[(tt<=60)&(tt>=57)]
            if len(k) and bq[k[-1]]>=q: t["m60"]=float((b[k[-1]]-p)*q-fee(q,p*q,1,d)-fee(q,b[k[-1]]*q,0,d))
    del A,z,age
json.dump(T,open("acct_screen.json","w"),default=float)
def rep(n,X):
    w=[t for t in X if t["out"]>0]; o=[t for t in X if t["out"]<=0]
    fr=lambda Y: sum(t["first_net"]<0 for t in Y if t["first_net"] is not None)
    neg=[t for t in X if t["m60"] is not None and t["m60"]<0]; pos=[t for t in X if t["m60"] is not None and t["m60"]>=0]
    lo=[t for t in o if t["best"] is not None]
    print(f"{n:22s} trades {len(X)} won {len(w)} lost {len(o)} | first reading red: winners {fr(w)}/{len(w)}, losers {fr(o)}/{len(o)} | sized at one minute red {len(neg)}, lost {sum(t['out']<0 for t in neg)}, sales minus marks {sum(t['out']-t['m60'] for t in neg):,.0f} | sized green {len(pos)}, lost {sum(t['out']<0 for t in pos)} | losers never above cost {sum(t['best']<=0 for t in lo)}, reached +5% {sum(t['hi']>=5 for t in lo)}")
rep("all",T); rep("document's screen",[t for t in T if t["ok"]]); rep("second-before allowed",[t for t in T if t["ok2"]])
F=[t for t in T if t["pflag"]]; print("price flags",len(F),"| last of the second BEFORE equals the price paid to 5 paise",sum(abs(t["l_1"]-t["a"])<.051 for t in F),"| equals the same second",sum(abs(t["l0"]-t["a"])<.051 for t in F))
print("not explained by the second before:",[(t["d"],t["ti"],t["a"],t["l_1"],t["l0"]) for t in F if abs(t["l_1"]-t["a"])>=.051])
for m in ("10","11","12"):
    X=[t for t in T if t["d"][5:7]==m]; print("month",m,"trades",len(X),"price paid equals archive last at -1:",sum(abs(t["l_1"]-t["a"])<.051 for t in X),"at 0:",sum(abs(t["l0"]-t["a"])<.051 for t in X))
