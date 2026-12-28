from lib8 import *
import re
rng=np.random.default_rng(3); T=Q.t30(); rows=[]; days=sorted(T[T.book=='thr_hw'].day.unique())
def out(idea,s,b,old,new,chg):
    a=Q.daily(old); c=Q.daily(new) if len(new) else pd.Series(dtype=float)
    for d in Q.L30: rows.append((idea,s,b,d,round(a.get(d,0),3),round(c.get(d,0),3),int(chg.get(d,0))))
def line(n,o,w):
    z=Q.judge(o,w); print('%-22s day gain %+.2f %s odd %+.2f even %+.2f b/w %d/%d w/o best %+.2f | trades %d>%d lost %d>%d avg %+.2f>%+.2f'%(n,z['day_gain'],tuple(map(float,z['range90'])),z['odd'],z['even'],z['days_better'],z['days_worse'],z['gain_without_best_day'],len(o),len(w),(o.cost<=0).sum(),(w.cost<=0).sum(),o.cost.mean(),w.cost.mean()))
    return z['day_gain']
for b in('thr_sis','thr_hw'):
    X=T[T.book==b].sort_values('t_in').copy(); print('\n##',b,Q.card(X),'before costs',round(X.ret.mean(),2)); print(X.why.iloc[1])
    v=X.why.str.extractall(r'([+-]\d+(?:\.\d+)?)')[0].astype(float).unstack(); X['pw']=v[[0,1]].abs().min(axis=1).values if b=='thr_sis' else v[0].abs().values
    print('strength',X.pw.describe().round(1).to_dict()); print(X.groupby(pd.cut(X.pw,[0,9.5,11.5,15.5,999])).cost.agg(['size','mean']).round(2).T)
    print('per day before costs',X.groupby('day').ret.sum().round(1).to_dict())
    def rnddrop(k): 
        r=[]
        for _ in range(300):
            w=X.drop(X.sample(k,random_state=int(rng.integers(1e9))).index); a=Q.daily(X); c=Q.daily(w).reindex(a.index).fillna(0); r.append((c-a).mean())
        return np.percentile(r,[5,50,95]).round(2)
    for th in(10,12,16):
        w=X[X.pw>=th]; g=line('2 strength>=%d'%th,X,w); dr=X[X.pw<th]; print('    dropped',len(dr),'winners lost',(dr.cost>0).sum(),'random drop gives',rnddrop(len(dr))); out('2 thr stronger',th,b,X,w,dr.groupby('day').size().to_dict())
    for m in(30,60):
        keep=[]
        for (d,s),g in X.groupby(['day','rr']):
            l=-1e9
            for t in g.itertuples():
                if t.t_in-l>=m*60: keep.append(t.Index); l=t.t_in
        w=X.loc[sorted(keep)]; line('4 first only %d min'%m,X,w); dr=X.drop(w.index); print('    dropped',len(dr),'winners lost',(dr.cost>0).sum(),'random drop gives',rnddrop(len(dr))); out('4 thr first only',m,b,X,w,dr.groupby('day').size().to_dict())
    O=[];N=[];R=[]
    for d,g in X.groupby('day'):
        D=B.day(d)
        for t in g.itertuples():
            k=D.ix[B.key(t)]; s=D.sec(t.t_in); ce=t.rr=='CE'; itm=(D.spot[s]-t.strike)*(1 if ce else -1); iv=t.iv_in if t.iv_in==t.iv_in else 12
            x=ex(prep(D,k,s,D.ask[k,s],ce,False,t.strike,iv,t.dte)); O.append((d,t.t_in,x[0],x[3],t.cost))
            f=find(D,s,not ce,itm,t.expiry)
            if f: x=ex(prep(D,f[1],s,D.ask[f[1],s],not ce,False,f[2],iv,t.dte)); N.append((d,t.t_in,x[0],x[3]))
            for _ in range(4):
                q=int(rng.integers(960,20400)); cc=bool(rng.integers(0,2)); f=find(D,q,cc,itm,t.expiry)
                if f:
                    p=prep(D,f[1],q,D.ask[f[1],q],cc,False,f[2],iv,t.dte)
                    if p: x=ex(p); R.append((d,q,x[0],x[3]))
    O=pd.DataFrame(O,columns=['day','t_in','cost','peak_bid','real']); N,R=(pd.DataFrame(z,columns=['day','t_in','cost','peak_bid']) for z in(N,R))
    line('3 other side',O,N); print('   sim own %+.2f real %+.2f | other side %+.2f | random times and sides %+.2f lost %.0f%% (%d)'%(O.cost.mean(),O.real.mean(),N.cost.mean(),R.cost.mean(),100*(R.cost<=0).mean(),len(R)),'by day own',O.groupby('day').cost.mean().round(1).tolist(),'other',N.groupby('day').cost.mean().round(1).tolist(),'random',R.groupby('day').cost.mean().round(1).tolist()); out('3 thr other side','opposite',b,O,N,N.groupby('day').size().to_dict())
pickle.dump(rows,open('rows_thr.pkl','wb'))
