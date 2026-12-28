"""Agent 25: the one-minute figures on all 334 trades and on the document's screen, with the same rule as the text (last quote showing the whole
order within 3 s before one minute, trades still open), my own code on my own extract; and which trades carry them."""
import hdr, pickle, math, sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
T,W=pickle.load(open("win.pkl","rb"))
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
P=[]
for n,i,j,s,A,G in W:
    t=T[n]; p=t["fe"] or t["a"]; q=t["q"]; d=t["d"]; L=np.round(A.astype(float),2); sec=s+np.arange(len(L)); l,b,bq,a,aq=L.T
    ok=(G==0)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=b*1.05)&(sec>i)&(sec<j)
    tt=sec+1-(t["t_in"]-t["base"]); buyfee=fee(q,p*q,1,d); net=lambda x: (x-p)*q-buyfee-fee(q,x*q,0,d)
    r=dict(d=d,ti=t["ti"],out=t["out"],hold=t["hold"],ok=t["ok"],ok2=t["ok2"],q=q,p=p)
    for h in (15,30,60,120,300):
        m=ok&(bq>=q)&(tt<=h+1e-9)&(tt>=h-3); r[h]=net(b[np.where(m)[0][-1]]) if t["hold"]>=h and m.any() else None
    P.append(r)
def line(nm,X,h=60):
    R=[x for x in X if x[h] is not None and x[h]<0]; G=[x for x in X if x[h] is not None and x[h]>=0]
    dif=sorted(((x["out"]-x[h],x["d"],x["ti"]) for x in R),reverse=True); s=sum(v for v,_,_ in dif)
    print(f"{nm:20s} at {h:3d} s: red {len(R)}, of these lost {sum(x['out']<0 for x in R)} ({100*sum(x['out']<0 for x in R)/max(1,len(R)):.0f} %), sales minus marks {s:+,.0f}; green {len(G)}, lost {sum(x['out']<0 for x in G)}")
    print("     largest:",[(d,t,round(v)) for v,d,t in dif[:3]],"| without the top one",round(s-dif[0][0]),"without the top two",round(s-dif[0][0]-dif[1][0]),"| smallest:",[(d,t,round(v)) for v,d,t in dif[-2:]])
    days=sorted({x["d"] for x in R}); D={x:[v for v,d2,_ in dif if d2==x] for x in days}; rng=np.random.default_rng(25); b=[sum(sum(D[k]) for k in rng.choice(days,len(days))) for _ in range(5000)]
    print(f"     days redrawn 95 %: {np.quantile(b,.025):+,.0f} to {np.quantile(b,.975):+,.0f}")
for h in (60,): line("all 334",P,h); line("document's screen",[x for x in P if x["ok"]],h); line("second-before",[x for x in P if x["ok2"]],h)
line("all 334",P,30); line("all 334",P,120)
print("screen counts",sum(x["ok"] for x in P),sum(x["ok2"] for x in P))
