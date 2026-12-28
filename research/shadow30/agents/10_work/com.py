import sys,os; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q, bench as B, pandas as pd, numpy as np, functools, datetime as dt
W='D:/ApexOptions/research/shadow30/agents/10_work/'
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
S4,S5,S6,NV,TR,FO,D20='m2.0_s0.4','m2.0_s0.5','m2.0_s0.6','m2.0_s0.5_novol','m2.0_s0.5_trend','futures_only','m2.0_s0.5_d20'
BLOCK=("WARMING","UNCERTAIN","RANGE","COMPRESSION","EXHAUSTION")
import pickle
def build():
    T=pd.concat([Q.t30(),Q.early()]); T=T[T.book.isin(pd.read_pickle(W+'raw.pkl').book.unique())]; C={}
    for d,g in T.groupby('day'):
        with np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz') as z: K=[int(k) for k in z['K']]; f=z['fmid']; o=z['opt']; t0=int(z['t_open'])
        q={(int(k),c):o[:,K.index(int(k)),c].copy() for k,c in {(k,0 if r=='CE' else 1) for k,r in zip(g.strike,g.rr)} if int(k) in K}
        f=pd.Series(f).ffill(limit=10).values; t=np.full(len(f),np.nan); t[1800:]=f[1800:]-f[:-1800]; C[d]=dict(t_open=t0,f=f,q=q,tr30=t)
    pickle.dump(C,open(W+'cache.pkl','wb'),5)
@functools.lru_cache(1)
def _all(): return pickle.load(open(W+'cache.pkl','rb'))
def day(d): return _all()[d]
def raw():
    R=pd.read_pickle(W+'raw.pkl'); T=pd.concat([Q.t30(),Q.early()])
    T=T[T.book.isin(R.book.unique())]
    R['m']=(R.t_in*1000).round(); T=T.assign(m=(T.t_in*1000).round())
    M=T.merge(R.drop(columns=['reason','regime','ep_type','why','t_in','t_out']),on=['day','book','m'],how='left',suffixes=('','_r')).rename(columns={'dir':'d'})
    M['per']=np.where(M.day.isin(Q.L30),'L30','E16')
    assert M.d.notna().all() and len(M)==len(T)
    # trend at the trigger: recorded, else from the futures tape
    v=[]
    for r in M.itertuples():
        x=r.T_trend30 if pd.notna(r.T_trend30) else r.I_trend30
        if pd.isna(x):
            D=day(r.day); i=int((r.trigger_t if pd.notna(r.trigger_t) else r.t_in)-D['t_open']); x=D['tr30'][i]*r.d if 0<=i<len(D['f']) else np.nan
        v.append(x)
    M['trd']=np.array(v)   # recorded value is already in the trade's direction (paper.py:452)
    for c in ('S','S_novol','regime','regime_dir','z','r15'): M['q_'+c]=M['T_'+c].where(M['T_'+c].notna(),M['I_'+c])
    return M
if __name__=='__main__':
    if not os.path.exists(W+'cache.pkl'): build()
    M=raw(); M.to_pickle(W+'M.pkl'); print(M.groupby(['book','per']).agg(n=('cost','size'),avg=('cost','mean'),trd=('trd','count'),S=('q_S','count')))
