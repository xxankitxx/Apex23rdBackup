"""Agent 26: one-second quotes around every account trade and every trade of the two live books. a2_paths.py FROM TO"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pickle,gzip,glob,json,sys,time
t0=time.time(); lo,hi=sys.argv[1:3]
A=json.load(open('acct_match.json'))
def acct(d):
    if d=='2026-11-02': return 'c20_9x'
    b=A.get(d) or []
    if d=='2026-11-09': return 'conductor'
    return 'conductor' if 'conductor' in b else 'RAW' if 'RAW' in b else 'edge_gate_trail' if b else None
L=[]
for f in sorted(glob.glob('led_*.pkl.gz')): L+=[r for r in pickle.load(gzip.open(f)) if lo<=r['day']<=hi]
want=[]
for r in L:
    a=r['book']==acct(r['day']); p=r['book'] in ('apex_edge','spot_orb45')
    if a or p: r['acct']=a; r['pair']=p; want.append(r)
print(len(want),'trades',sum(r['acct'] for r in want),sum(r['pair'] for r in want),round(time.time()-t0,1),flush=True)
out=[]
for d in sorted({r['day'] for r in want}):
    with np.load(f'D:/ApexOptions/research/books25dec/px/{d}.npz',allow_pickle=False) as z:
        K=[str(k) for k in z['keys']]; P=z['a']; G=z['age']; base=int(z['base'])
    ix={k:i for i,k in enumerate(K)}; sp=ix.get('NIFTY|SPOT')
    for r in want:
        if r['day']!=d: continue
        ti=r['t_in']; to=r.get('t_out') or ti+r['hold_s']; r['to_']=to; r['toclock']='stored' if r.get('t_out') else 'hold'
        i=int(ti//1)-base; j=int(to//1)-base; s0=max(0,i-700); s1=min(P.shape[1],j+140); k=ix.get(r['key'])
        r['base']=base; r['s0']=s0; r['found']=k is not None
        r['q']=np.column_stack([P[k,s0:s1],G[k,s0:s1]]).astype(np.float32) if k is not None else None
        r['spot']=P[sp,s0:s1,0].astype(np.float32) if sp is not None else None
        r['spotage']=G[sp,s0:s1].astype(np.float32) if sp is not None else None
        out.append(r)
    del P,G; print(d,round(time.time()-t0,1),flush=True)
pickle.dump(out,gzip.open(f'pth_{lo}.pkl.gz','wb',compresslevel=3)); print(len(out),round(time.time()-t0,1))
