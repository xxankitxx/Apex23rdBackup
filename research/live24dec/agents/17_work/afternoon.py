"""Agent 17, question fixed before the run: two earlier years, by entry time (morning to 12:15 | 12:16-14:44): are the pair's own afternoon
entries better than a coin toss at the same hours (at-the-money call and put every 5 minutes, +20/-10/30 min, 0.51 % cost)? One look, two bands."""
import os,sys,numpy as np,csv,collections
os.chdir(r'D:/ApexOptions/research/live23dec/N')
src=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
rng=np.random.default_rng(17); C=collections.defaultdict(list)
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full((NB,4),np.nan))[m]=v
    O={k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}; b={0:[],1:[]}
    for m in range(30,316,5):
        k=round(sp[m-1,3]/50)*50
        for r in ('call','put'):
            o=O.get((float(k),r))
            if o is None or not o[m,0]>5: continue
            e=o[m,0]; H,L=o[m:m+30,1]>=e*1.2,o[m:m+30,2]<=e*.9; h=np.argmax(H) if H.any() else 99; l=np.argmax(L) if L.any() else 99
            b[int(m>=181)].append((100*(o[m+29,3]/e-1) if h==l==99 else 20. if h<l else -10.)-.51)
    for q in b: C[q].append(b[q])
def boot(L):
    s=np.array([sum(x) for x in L]); n=np.array([len(x) for x in L]); i=rng.integers(0,len(s),(4000,len(s))); q=s[i].sum(1)/np.maximum(n[i].sum(1),1); return s.sum()/n.sum(),*np.percentile(q,[2.5,97.5])
P=collections.defaultdict(lambda:collections.defaultdict(list))
for r in csv.DictReader(open('../M/trades_hist.csv')):
    P[(r['mode'],r['book'],int(r['time_in']>='12:16'))][r['day']].append(float(r['net_ret']))
for q,nm in ((0,'to 12:15'),(1,'12:16 on')):
    v=[x for y in C[q] for x in y]; print('coin toss',nm,'trades',len(v),'lost',sum(x<0 for x in v),'mean %+.2f (%+.2f to %+.2f)'%boot(C[q]))
for k in sorted(P):
    L=list(P[k].values()); v=[x for y in L for x in y]; print(k[0],k[1],('to 12:15','12:16 on')[k[2]],'trades',len(v),'days',len(L),'lost',sum(x<0 for x in v),'mean %+.2f (%+.2f to %+.2f)'%boot(L))
