"""Two questions fixed before any result (23 Dec night), same 471 sessions of real option minute bars.
1 COIN TOSS: buy the at-the-money call AND the put (each its own trade) every 5 minutes 09:45 to 14:30 with the Pullback's own exits
  (+20 %, -10 %, 30 minutes). Mean after 0.51 % = what an entry with no information earns. Compare M's Pullback, same bracket.
2 COLLECT DECAY, risk limited: sell the at-the-money call and put, buy the call and put W points away, all four at the entry minute's
  open, close at 15:00. W 200 or 300, entry 09:45 or 11:00, sold every day, no stop: 4 rules. One lot of 65. Costs in rupees: half
  spread 0.07 % on a buy and 0.15 % on a sale of each leg's price, Rs 20 brokerage an order plus 18 % tax, 0.15 % tax on sales,
  0.0356 % exchange fees with 18 % tax, 0.003 % stamp on buys. Choice on the first half, judged on the second."""
import numpy as np,collections
src=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
rng=np.random.default_rng(5); coin={'stop first':[], 'target first':[]}; fly=collections.defaultdict(dict); LOT=65
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full((NB,4),np.nan))[m]=v
    O={k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}
    res={'stop first':[], 'target first':[]}
    for m in range(30,316,5):
        k=round(sp[m-1,3]/50)*50
        for r in ('call','put'):
            o=O.get((float(k),r))
            if o is None or not o[m,0]>5: continue
            e=o[m,0]; H,L=o[m:m+30,1]>=e*1.2,o[m:m+30,2]<=e*.9
            h=np.argmax(H) if H.any() else 99; l=np.argmax(L) if L.any() else 99
            for nm in res:
                if h==l==99: x=100*(o[m+29,3]/e-1)
                else: x=20. if (h<l or (h==l and nm!='stop first')) else -10.
                res[nm].append(x-.51)
    for nm in res: coin[nm].append((sum(res[nm]),len(res[nm]),sum(x<0 for x in res[nm])))
    for m in (30,105):
        k=float(round(sp[m-1,3]/50)*50)
        for W in (200,300):
            legs=[(k,'call',-1),(k,'put',-1),(k+W,'call',1),(k-W,'put',1)]
            if any((a,b) not in O or not np.isfinite(O[(a,b)][m,0]) for a,b,_ in legs): continue
            g=c=cr=0
            for a,b,s in legs:
                i,x=O[(a,b)][m,0],O[(a,b)][345,0]; g+=s*(x-i)*LOT; buy,sell=(i,x) if s>0 else (x,i); cr-=s*i
                c+=LOT*(buy*.0007+sell*.0015+sell*.0015+(buy+sell)*.000356*1.18+buy*.00003)+2*20*1.18
            fly[(m,W)][d]=(g-c,g,(W-cr)*LOT,EXP[d]==d)
for nm,v in coin.items():
    s,n,l=np.array(v).T; i=rng.integers(0,len(s),(4000,len(s))); q=s[i].sum(1)/n[i].sum(1)
    print("coin toss,",nm,"trades",int(n.sum()),"lost %.0f %%"%(100*l.sum()/n.sum()),"mean %+.2f (%+.2f to %+.2f)"%(s.sum()/n.sum(),*np.percentile(q,[2.5,97.5])))
D=sorted(d for d in days if d in fly[(30,200)]); half=days[len(days)//2]
def show(r,ds):
    v=np.array([fly[r][d][0] for d in ds if d in fly[r]]); g=np.array([fly[r][d][1] for d in ds if d in fly[r]]); i=rng.integers(0,len(v),(4000,len(v))); q=v[i].mean(1)
    return "days %d losing %d | mean Rs %+.0f (%+.0f to %+.0f), before costs %+.0f | sum %+.0f | worst day %+.0f, without best five %+.0f"%(len(v),(v<0).sum(),v.mean(),*np.percentile(q,[2.5,97.5]),g.mean(),v.sum(),v.min(),v.sum()-np.sort(v)[-5:].sum())
A=[d for d in days if d<half]; B=[d for d in days if d>=half]
for r in fly: print("first half",r,show(r,A))
best=max(fly,key=lambda r:np.mean([fly[r][d][0] for d in A if d in fly[r]])); print("CHOSEN",best)
print("second half",show(best,B)); print("record only:"); [print("second half",r,show(r,B)) for r in fly]
for nm,z in (("expiry days",True),("other days",False)): print("chosen,",nm,show(best,[d for d in days if d in fly[best] and fly[best][d][3]==z]))
