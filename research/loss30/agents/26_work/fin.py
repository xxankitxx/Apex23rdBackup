from lib import *; import pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
pair=L.acct(['apex_edge','orb_right'],DAYS)['days'].round(2)
def cuts(s,p):
    c=np.full(len(DAYS),np.inf)
    for d in np.unique(di[np.isfinite(s)]):
        k=(di<d)&np.isfinite(s)&~re
        if k.any(): c[d]=np.percentile(s[k],p)
    return c
rows=[]
def add(f,p):
    s=pickle.load(open(f's_{f}.pkl','rb'))[0]; c=cuts(s,p); ds=[d for d in np.unique(di[np.isfinite(s)]) if np.isfinite(c[d])]; D,T=account(s,c,ds); rows.extend((f,f'top{100-p}%few','model account',DAYS[d],pair[DAYS[d]],round(D.iloc[k],2),int((di[T]==d).sum())) for k,d in enumerate(ds)); return D,T
for f in ('WIN_WIDE_LR','SIZE_WIDE_LR','STRAIGHT_WIDE_LR','SIZE_BOOK_LR','WIN_WIDE_GB','SIZE_WIDE_GB','STRAIGHT_WIDE_GB'):
    D,T=add(f,98)
    if f=='STRAIGHT_WIDE_GB': print(f,line(D,T))
for f in ('SAME_WIDE_LR','SAME_NARROW_LR','SAME_LEAVEOUT_LR','SAME_WIDE_GB'):
    for p in (95,96,97,98,99): add(f,p)
R=pd.read_csv('rules.csv'); print('settings',R.groupby(['idea','setting']).ngroups,'rows',len(R),'dups',R.duplicated(['idea','setting','day']).sum())
g=R[R.book=='model account'].groupby(['idea','setting']).new_day_pct.mean(); print('model accounts',len(g),'above zero a day',(g>0).sum(),'average',g.mean().round(1)); G=R[R.book=='model account'].assign(z=R.new_day_pct-R.old_day_pct).groupby(['idea','setting']).z.mean(); print('better than pair',(G>0).sum(),G[G>0].round(1).to_dict())
for d,tm,k,rr in (('2026-12-22','14:36:36',25450,'PE'),('2026-12-22','13:20:19',25350,'PE'),('2026-12-08','14:21:06',26000,'PE'),('2026-12-22','13:51:42',25350,'CE'),('2026-11-30','14:36:47',26000,'PE'),('2026-12-15','13:40:33',25950,'CE'),('2026-12-15','14:25:31',25900,'CE'),('2026-12-15','14:00:12',25950,'CE')):
    D=L.B.day(d); h,m,s=map(int,tm.split(':')); a=h*3600+m*60+s-32400; r=M[(M.day==d)&(M.strike==k)&(M.rr==rr)].expiry.iloc[0]; i=D.ix[f'NIFTY|OPT|{r}|{k}|{rr}']; f=lambda A:[round(float(A[a+j]),1) for j in(-300,-60,-30,-10,0,10,30,60,180,600)]
    print(d,tm,k,rr,'last',f(D.ltp[i]),'bid',f(D.bid[i])[4:],'ask',round(float(D.ask[i,a]),1),'nifty',f(D.spot))
