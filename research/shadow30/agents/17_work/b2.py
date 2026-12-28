from b1 import *
allr,eng=pickle.load(open('b1.pkl','rb')); era=lambda d: 1e9 if d<'2026-11-27' else 20. if d<'2026-12-01' else 20. if d=='2026-12-01' else 10.
# fidelity: same rules of that day, days where my range = engine's within 1 point / same recorded range
d0=[]
for _,r in R.sort_values('t_in').iterrows():
    if eng[r.day]>1: continue
    m=[a for a in rebuild(r.day,stop=era(r.day)) if a[3] and a[3][-2:]==r.rr]
    if not m: d0.append((r.day,r.rr,r.cost,None)); continue
    a=m[0]; D=B.day(r.day); d0.append((r.day,r.rr,round(r.cost,1),float(a[4]),a[6],int(a[7]+1-D.sec(r.t_in)),a[3][:5]==str(int(r.strike))))
F=pd.DataFrame(d0,columns='day rr rec mine why late same'.split()); print(F.to_string())
g=F[F.mine.notna()]; df=(g.mine-g.rec); print('n',len(g),'within1.5',(df.abs()<=1.5).sum(),'mean diff',df.mean(),'sign flips',((g.mine>0)!=(g.rec>0)).sum(),'rec avg',g.rec.mean(),'mine',g.mine.mean())
g=g[g.day>='2026-12-02']; df=g.mine-g.rec; print('since 2 Dec n',len(g),'within1.5',(df.abs()<=1.5).sum(),df.mean())
# jitter
print('lag sensitivity, right ranges, todays exits, 30 sessions')
for lag in (0,1,2,3,4,5):
    M=[a for d in Q.L30 for a in rebuild(d,lag=lag)]; c=np.array([a[4] for a in M],float); x={a[0]:float(a[4]) for a in M if a[0] in('2026-12-01','2026-12-08','2026-12-10')}
    print(lag,len(c),'lost',(c<=0).sum(),'avg',c.mean().round(2),x)
