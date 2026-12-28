import sys,json; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/shadow30/agents/06_work']; import tools as L
import numpy as np,pandas as pd; from simx import run; import bench as B
X=pd.read_pickle('D:/ApexOptions/research/loss30/agents/06_work/X.pkl')
O=dict(t28_ts=dict(ts=240),t28_gap_ts=dict(ts=240),t28_mh15=dict(mh=900),t28_tt8=dict(arm=8.,keep=.7),t28_st20=dict(trail=20.),t28_fill=dict(be1=4.5,fl1=.5,be2=8.,fl2=2.,stall=120,slock=.55)); O['t28_fwd']=O['t28_fill']
R=[]
for day,g in X.groupby('day'):
    D=B.day(day); sp=pd.Series(D.spot).ffill().values
    hi=pd.Series(sp).rolling(720,min_periods=600).max().shift(1).values; lo=pd.Series(sp).rolling(720,min_periods=600).min().shift(1).values
    up=np.where(sp>hi)[0]; dn=np.where(sp<lo)[0]
    for r in g.itertuples():
        k=D.ix[B.key(r)]; i=D.sec(r.t_in); d=1 if r.rr=='CE' else -1; w=dict(ix=r.Index)
        w['i']=i; w['z']=D.sec(r.t_out)
        if r.kind!='pb' and np.isfinite(r.lvl):
            a=max(0,i-330); q=(sp[a:i+1]-r.lvl)*d; 
            # last crossing up from inside to beyond before the best point
            b=int(np.argmax(q)); c=np.where(q[:b+1]<=0)[0]; j=a+(int(c[-1])+1 if len(c) else 0)
            w['run']=float(q.max()); w['wait']=i-j; p0=D.ltp[k,j]; p1=D.ltp[k,i]; dl=r.delta if np.isfinite(r.delta) else .5*d
            w['brk']=100*((p1-abs(dl)*(sp[i]-sp[j])*d)/p0-1) if p0>0 and p1>0 else np.nan
            t=dn if d>0 else up; t=t[t<i-0]; w['opp']=(i-t[-1])/60 if len(t) else 999.
        R.append(w)
W=pd.DataFrame(R).set_index('ix'); X=X.join(W); X.to_pickle('D:/ApexOptions/research/loss30/agents/06_work/X.pkl')
d=X[(X.period=='last30')&(X.kind!='pb')].drop_duplicates('trade'); print(d.groupby('kind')[['run','wait','brk','opp']].describe(percentiles=[.2,.5,.8]).round(2).T.to_string())
# fillers in the way of the main pullback
G=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/06_work/J.pkl').reset_index(); G=G[(G.kind=='pb')]
for b,m in (('t28_fill','t28_gap'),('t28_core_fill','t28_core'),('t28_d46_fill','t28_d46')):
    g=G[G.book==m].drop_duplicates(['day','t_in']); f=X[(X.book==b)]; n=0;c=[];h=[]
    for r in g.itertuples():
        q=f[(f.day==r.day)&(f.kind=='fill')&(f.t_in<r.t_in)&(f.t_out>r.t_in)]
        same=f[(f.day==r.day)&(f.kind=='pb')&((f.t_in-r.t_in).abs()<90)&(f.rr==r.rr)]
        if len(q) and not len(same): c.append((r.day,r.cost,q.iloc[0].cost,q.iloc[0].rr==r.rr))
    print(b,'main pullbacks',len(g),'blocked by a filler',len(c),'their mean',np.mean([v[1] for v in c]) if c else None,'days',len({v[0] for v in c}))
