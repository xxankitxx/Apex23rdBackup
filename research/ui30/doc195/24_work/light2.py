import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes,csv,time
_k=ctypes.windll.kernel32; _k.GetCurrentProcess.restype=ctypes.c_void_p; _k.SetPriorityClass.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
_k.SetPriorityClass(_k.GetCurrentProcess(),0x4000)
import numpy as np
t0=time.time()
def rd(p): return list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
G=rd('docs/195G_ACCOUNT_FILLS_25DEC.csv');L=rd('docs/195L_SIZE_CHECKPOINTS_25DEC.csv')
same=sum((a['session'],a['key'],a['time_in'])==(b['session'],b['key'],b['time_in']) for a,b in zip(G,L))
money=sum(abs(float(a['outcome_rs'])-float(b['outcome_rs']))<.02 for a,b in zip(G,L))
print('195G and 195L in the same order',same,'of',len(G),'same money',money)
f=lambda x: float(x) if x not in('',None) else None
rel=[(a,b) for a,b in zip(G,L) if b['reliable_subset'] in('1','True','true')]
print('reliable',len(rel))
neg=[(a,b) for a,b in rel if f(b['net_60']) is not None and f(b['net_60'])<0]
pos=[(a,b) for a,b in rel if f(b['net_60']) is not None and f(b['net_60'])>=0]
S=lambda q:sum(f(b['residual_60']) for a,b in q)
print('negative at 60 s',len(neg),'lost',sum(f(b['outcome_rs'])<=0 for a,b in neg),'sum after minus mark',round(S(neg)),'| not negative',len(pos),round(S(pos)))
# residual = outcome minus mark
print('residual is outcome less mark in',sum(abs(f(b['outcome_rs'])-f(b['net_60'])-f(b['residual_60']))<.02 for a,b in neg+pos),'of',len(neg+pos))
K=[r for r in rd('docs/195K_AT_CONTACT_25DEC.csv') if r['session']>='2026-12-01']
d=np.array([float(r['distance']) for r in K]);s=np.array([float(r['spread']) for r in K]);h=np.array([1. if r['outcome'].lower().startswith('h') else 0. for r in K])
print('outcomes',sorted({r['outcome'] for r in K}),'December contacts',len(K),'held',int(h.sum()))
p=np.clip(.5+d/(4+s),0,1);print('geometry score',round(float(((h-p)**2).mean()),5))
for c in('location','plus_queue','expanded'):
    q=np.array([float(r[c]) for r in K]);print(c,round(float(((h-q)**2).mean()),5))
print('central contacts',int((abs(d)<.5).sum()),'held',int(h[abs(d)<.5].sum()))
txt=open('docs/195N_CALCULATIONS_25DEC.md',encoding='utf-8').read()
print('5000 draws in code','5000' in txt,'seed 195','195)' in txt)
print('seconds',round(time.time()-t0,1))
