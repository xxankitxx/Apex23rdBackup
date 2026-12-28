import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
W='research/ui30/doc195/02_work/'; H=10
L=pd.read_pickle(W+'all.pkl.gz'); Z=np.load(W+'windows.npz'); wi=Z['win_in']
S=pd.read_pickle(W+'acct2.pkl')
key=L.day+'|'+L.key+'|'+L.t_in.round(3).astype(str)
D=L[~key.duplicated()&(L.status!='no archive')&(L.status!='no contract')]
acct=set(key.loc[S.index]); D=D[~key.loc[D.index].isin(acct)]
print('distinct purchases',key.nunique(),'of which account',len(acct),'pool for the draw',len(D))
R=D.sample(2000,random_state=195)
def table(X,name):
    w=wi[X.index]; rec={'last':X.entry.values,'bid':X.entry_bid.astype(float).values,'ask':X.entry_ask.astype(float).values}
    print(f'\n== {name}: {len(X)} purchases'); rows=[]
    for m,ii in [('all',np.arange(len(X)))]+[(m,np.flatnonzero(X.day.str[5:7].values==m)) for m in ('10','11','12')]:
        for c,(p,k) in enumerate((('last',0),('bid',1),('ask',2))):
            v=rec[p][ii]; o=[]
            for s in range(-3,4):
                a=np.round(w[ii,H+s,k].astype(float),2); g=np.abs(a-v); ok=np.isfinite(g); o.append((100*np.mean(g[ok]<.005),100*np.median(g[ok]/v[ok]),100*np.mean(g[ok]/v[ok]>.01)))
            b=max(range(7),key=lambda q:(round(o[q][0],2),-o[q][1]))-3
            rows.append([m,p,int(np.isfinite(v).sum()),b]+[f'{x[0]:.0f}' for x in o]+[f'{x[2]:.1f}' for x in o])
    print(pd.DataFrame(rows,columns=['month','price','n','best']+[f'same{s:+d}' for s in range(-3,4)]+[f'>1%{s:+d}' for s in range(-3,4)]).to_string(index=False))
table(S,'the 334 account trades'); table(R,'2,000 others')
# inside the fill second: where in the second does the engine buy, and does that explain which bucket matches?
for nm,X in (('account',S),('others',R)):
    f=X.t_in%1; w=wi[X.index]; v=X.entry.values
    same0=np.abs(np.round(w[:,H,0].astype(float),2)-v)<.005; same1=np.abs(np.round(w[:,H-1,0].astype(float),2)-v)<.005
    print('\n',nm,'part of the second at which it bought: quartiles',np.round(np.quantile(f,[.1,.25,.5,.75,.9]),3))
    for lo,hi in ((0,.1),(.1,.3),(.3,.6),(.6,1)):
        q=((f>=lo)&(f<hi)).values
        if q.sum(): print(f'  {lo:.1f}-{hi:.1f} s into the second: n {q.sum():5d}  same as end of the second before {100*same1[q].mean():3.0f} %  same as end of this second {100*same0[q].mean():3.0f} %  either {100*(same0|same1)[q].mean():3.0f} %')
R.index.to_series().to_csv(W+'sample2000.csv',index=False)
