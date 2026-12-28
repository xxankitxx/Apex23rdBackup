import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
import numpy as np,pandas as pd,bench as B
u=pd.read_pickle('m.pkl')
for day in B.days()[-12:]+B.days()[3:6]:
    D=B.day(day); top=u[u.day==day].key.value_counts().index[:4]; o=[]
    for key in top:
        k=D.ix.get(key)
        if k is None: continue
        s=slice(1200,21600); L,b,a=D.ltp[k,s],D.bid[k,s],D.ask[k,s]
        cb=((np.diff(b)!=0)|(np.diff(a)!=0)); cl=np.diff(L)!=0
        p=cb[1:][cb[:-1]].mean(); q=cb[2:][cb[:-2]].mean()
        o.append((cl.mean(),cb.mean(),p,q))
    print(day,'share of seconds price changed, quote changed, quote changed again next second, two seconds later',np.round(np.mean(o,0),2))
x=u[(u.true==True)&u.fin.notna()].drop_duplicates(['day','key','t_in','t_out']); R=[]
for r in x.itertuples():
    D=B.day(r.day); k=D.ix.get(r.key)
    if k is None: continue
    i,j=D.sec(r.t_in),D.sec(r.t_out); R.append([100*(D.ask[k,i+n]/r.fin-1) for n in(1,2,3)]+[100*(D.bid[k,j+n]/r.fout-1) for n in(1,2,3)]+[100*(r.entry/r.fin-1),100*(r.ex/r.fout-1)])
R=pd.DataFrame(R,columns=['ask+1','ask+2','ask+3','bid+1','bid+2','bid+3','print_in','print_out']); print(R.agg(['count','mean','median','sem']).round(3).to_string()); print(R.corr().round(2)[['print_in','print_out']].to_string())
