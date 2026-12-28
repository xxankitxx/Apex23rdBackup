"""Folds the event pickles into one small table (UP: up.npz, opposite test: opp.npz) and removes them."""
from hdr import *
import pickle
def tab(rows,up):
    c=collections.defaultdict(list)
    for x in rows:
        for f in ('day','exp','i','key','traded','level','px','ark','ask','spread','mv','mv5','nA','nB','nC','spot'): c[f].append(x[f])
        c['names'].append('+'.join(x['names']))
        for f in ('res','mid','A','AG','B','C'):
            for h in range(3): c[f+str(h)].append(x[f][h])
        if up:
            for f in ('sp180','sp600','doc','over','stay','at60','back_s'): c[f].append(x[f])
            L=x['L']
            for f in ('ask','spread','mv','mv5','nA','nB','nC'): c['L'+f].append(np.nan if L is None else L[f])
            for f in ('res','mid','A','AG','B','C'):
                for h in range(3): c['L'+f+str(h)].append(np.nan if L is None else L[f][h])
    return {k:(np.array(v,np.float32) if isinstance(v[0],(float,np.floating)) and k not in('level','px') else np.array(v)) for k,v in c.items()}
T=[];O=[];bs=[]
P=sorted(glob.glob(W+'ev_*.pkl'))
for p in P: a,b,c=pickle.load(open(p,'rb')); T+=a; O+=b; bs+=c
np.savez_compressed(W+'up.npz',**tab(T,1)); np.savez_compressed(W+'opp.npz',**tab(O,0))
np.savez_compressed(W+'base.npz',day=np.array([x[0] for x in bs]),key=np.array([x[1] for x in bs]),exp=np.array([x[2] for x in bs]),v=np.array([x[3:] for x in bs],np.float32))
print(len(T),len(O),len(bs)); z=np.load(W+'up.npz'); assert len(z['day'])==len(T)
for p in P: os.remove(p)
print('main set',int(z['sp180'].sum()),'doc rows found',int(z['doc'].sum()))
