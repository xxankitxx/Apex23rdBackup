import sys,glob,os; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
W='D:/ApexOptions/research/loss30/agents/15_work/'
def load():
    F=L.facts().copy(); F['key']='NIFTY|OPT|'+F.expiry.astype(str)+'|'+F.strike.astype(int).astype(str)+'|'+F.rr; F['q']=F.t_in.round(2)
    acc=F.book.str.startswith(('conductor','trial')); A=F[acc].copy(); B=F[~acc].copy()
    r=pd.read_pickle('D:/ApexOptions/research/shadow30/agents/15_work/raw.pkl')[['day','book','t_in','src','trig']]; r['q']=r.t_in.round(2); r=r.drop(columns='t_in').drop_duplicates(['day','book','q'])
    A=A.merge(r,on=['day','book','q'],how='left'); return A.reset_index(drop=True),B.sort_values('t_in').reset_index(drop=True)
def index(B): return {k:v for k,v in B.groupby(['day','book','key'])}
def find(G,d,b,k,t,lo=-1.5,hi=15):
    v=G.get((d,b,k))
    if v is None: return None
    w=v[(v.t_in>=t+lo)&(v.t_in<=t+hi)]
    return w.index[0] if len(w) else None
def starts():
    D={}
    for f in glob.glob('D:/ApexOptions/data/paper/conductor*_20*.jsonl')+glob.glob('D:/ApexOptions/data/paper/trial*_20*.jsonl'):
        n=os.path.basename(f)[:-6]; a,d=n[:-11],n[-10:]
        if d in L.ALL: D[a]=min(D.get(a,'9'),d)
    return D
def money(x,ds): return x.sort_values('t_in').groupby('day').cost.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
