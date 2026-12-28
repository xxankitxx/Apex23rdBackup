from lib import *
A,B=load(); S=starts(); A=A[A.day>='2026-11-12']; rng=np.random.default_rng(5)
W=[('A 17 Nov','2026-11-17'),('B 23 Nov','2026-11-23'),('C 7 Dec','2026-12-07'),('D 14 Dec','2026-12-14'),('E 16 Dec','2026-12-16'),('F 18 Dec','2026-12-18'),('G 21 Dec','2026-12-21'),('H 24 Dec','2026-12-24')]
ones=['apex_edge','orb_right','spot_orb45','c20_9y','ts_c20_9y','noise_brk','edge_bracket_only','lvl_trail','random_entry']
allb=sorted(B.book.unique()); out=[]
DV={a:money(g,L.L30) for a,g in A.groupby('book')}; N={a:g for a,g in A.groupby('book')}
def rs(pool,ds): return L.acct(pool,ds)
for w,d0 in W:
    ds=[d for d in L.L30 if d>=d0]; act=[b for b in allb if len({d for d in ds if L.legs(b,d)})>=max(1,len(ds)*.3)]
    P={}
    for k in (1,2,3,4,5):
        n=len(act) if k==1 else 300
        P[k]=np.array([rs([b] if k==1 else list(rng.choice(act,k,False)),ds)['days'].mean() for b in (act if k==1 else range(n))])
    R=[]
    for a in DV:
        if S[a]>d0: continue
        v=DV[a][ds]; g=N[a]; g=g[g.day.isin(ds)]; R.append((a,len(g),int((g.cost<=0).sum()),int((v[sorted(set(g.day))]<=0).sum()),round(g.cost.mean(),2),round(v.mean(),2),round((v.sum()-v.max())/max(1,len(v)-1),2),round(np.prod(1+v/100),2)))
    for n_,p in [('PAIR right ranges',['apex_edge','orb_right']),('PAIR as recorded',['apex_edge','spot_orb45'])]+[('one: '+b,[b]) for b in ones]:
        r=rs(p,ds); c=np.array([t['cost'] for t in r['trades']]); v=r['days']
        if len(c): R.append((n_,len(c),int((c<=0).sum()),int(sum(v[d]<=0 for d in {t['day'] for t in r['trades']})),round(c.mean(),2),round(v.mean(),2),round((v.sum()-v.max())/max(1,len(v)-1),2),round(np.prod(1+v/100),2)))
    R=pd.DataFrame(R,columns='who trades lost losing_days avg day nobest grow'.split()).sort_values('day',ascending=False)
    for k in (1,2,5): R[f'beats_r{k}']=[round((P[k]<x).mean()*100) for x in R.day]
    R.insert(0,'win',w); out.append(R); print('\n###',w,len(ds),'days; books',len(act),'middle of random pools by size',{k:round(np.median(p),1) for k,p in P.items()},'top5%',{k:round(np.percentile(p,95),1) for k,p in P.items()}); print(R.to_string(index=False))
pd.concat(out).to_csv('windows.csv',index=False)
