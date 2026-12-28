from lib import *
s=pd.read_pickle('sig.pkl'); A=pd.read_pickle('A.pkl'); A=A[A.day>='2026-11-12']; rng=np.random.default_rng(9)
def test(a,skip=(),fix=False):
    q=s[(s.acct==a)&~s.day.isin(skip)].copy(); act=A[(A.book==a)&~A.day.isin(skip)].copy()
    if fix:   # the 8 Dec opening-range call at its right-range result (-10.8 %)
        q.loc[(q.day=='2026-12-08')&(q.cost.round(0)==93),'cost']=-10.8; act.loc[(act.day=='2026-12-08')&(act.cost.round(0)==93),'cost']=-10.8
    e=q[q.event=='entry'].drop_duplicates('i'); T=set(e.trade); r=q[(q.event=='rule_block')&~q.trade.isin(T)].drop_duplicates('trade'); p=len(e)/(len(e)+len(r)); ds=sorted(set(act.day)|set(q.day))
    u=q.sort_values('t').drop_duplicates('i'); D={d:list(zip(g.t.values,g.z.values,g.cost.values)) for d,g in u.groupby('day')}; M=[]
    for _ in range(500):
        v=[]
        for d in ds:
            free=-1;m=1.
            for t,z,c in sorted([(t+rng.random()*1.2,z,c) for t,z,c in D.get(d,[])]):
                if t<free or rng.random()>p: continue
                m*=1+c/100; free=z
            v.append((m-1)*100)
        M.append(np.mean(v))
    dv=money(act,ds); return round(dv.mean(),2),round(np.median(M),2),round((np.array(M)<dv.mean()).mean()*100)
for a in ['conductor_av','conductor_cxe','conductor_four','conductor_alpha','conductor_candidate','conductor','conductor_g4','conductor_nd','conductor_f1','conductor_v1']:
    act=A[A.book==a]; dv=money(act,sorted(set(act.day))); b=dv.idxmax(); print(a,'as run',test(a),'| 8 Dec opening range corrected',test(a,fix=True),'| without best day',b,test(a,[b]))
W={}
for d0 in ('2026-11-17','2026-12-07','2026-12-16'):
    ds=[d for d in L.L30 if d>=d0]; X=A.copy(); X.loc[(X.day=='2026-12-08')&(X.cost.round(0)==93)&(X.src=='spot_orb45'),'cost']=-10.8
    st=starts(); r=pd.Series({a:money(g[g.day.isin(ds)],ds).mean() for a,g in X.groupby('book') if st[a]<=d0}); r['PAIR right']=L.acct(['apex_edge','orb_right'],ds)['days'].mean(); r['c20_9y']=L.acct(['c20_9y'],ds)['days'].mean(); print(d0,'8 Dec corrected:',r.sort_values(ascending=False).round(1).head(8).to_dict())
# rank stability: first half order against second half order, 27 days
ds=[d for d in L.L30 if d>='2026-11-17']; st=starts(); M=pd.DataFrame({a:money(g,ds) for a,g in A.groupby('book') if st[a]<='2026-11-17'}); M=np.log1p(M/100)
for nm,x,y in (('first/second half',M.iloc[:13],M.iloc[13:]),('odd/even',M.iloc[::2],M.iloc[1::2])): print(nm,'rank agreement %.2f'%x.mean().rank().corr(y.mean().rank()),'top3 then',x.mean().nlargest(3).index.tolist(),'later ranks',y.mean().rank(ascending=False)[x.mean().nlargest(3).index].astype(int).tolist(),'of',M.shape[1])
C=M.corr().values; ev=np.linalg.eigvalsh(C); print('independent accounts among',M.shape[1],'= %.1f'%(ev.sum()**2/(ev**2).sum()))
# where the money of the four 27-day leaders sits
for a in ('conductor_candidate','conductor_f7','conductor_ts','conductor_f1','conductor_v1','conductor_m'):
    g=A[(A.book==a)&(A.day>='2026-11-17')]; x=g[g.dte==0] if (g.dte==0).any() else g[g.day==g.expiry.astype(str)]; o=g.drop(x.index); print(a,'expiry',len(x),int((x.cost<=0).sum()),round(x.cost.mean(),2),'other',len(o),int((o.cost<=0).sum()),round(o.cost.mean(),2),'| best3 trades sum',round(g.cost.nlargest(3).sum()),'all',round(g.cost.sum()))
t=A.drop_duplicates('trade'); n=A.groupby('trade').book.nunique(); l=A[A.cost<=0]; print('losing rows',len(l),'distinct',l.trade.nunique(),'rows of trades shared by 10+ accounts',int((l.trade.map(n)>=10).sum()),'distinct',l[l.trade.map(n)>=10].trade.nunique())
tk=A[A.reason.astype(str).str.startswith('TAKEOVER')]; print('takeovers',len(tk),'account',round(tk.cost.sum()),'book',round(tk.bcost.sum()),'lost',int((tk.cost<=0).sum()),'book lost',int((tk.bcost<=0).sum()),'distinct',tk.drop_duplicates(['trade']).shape[0])
# 22 Dec: which refusals
z=s[(s.event=='rule_block')&(s.why.str.contains('same side after'))&(s.day>='2026-12-02')].drop_duplicates('trade'); f=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M'); print('same-side rule, distinct',len(z),'lost',int((z.cost<=0).sum()),'avg',round(z.cost.mean(),2),'days',z.day.nunique()); print(z.assign(tm=z.t.map(f)).groupby('day').cost.agg(['size','sum']).round(1).T.to_string())
