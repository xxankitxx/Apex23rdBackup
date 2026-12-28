"""Agent 03: one small file of second-by-second quotes for the account's 334 trades and all trades of the two live books.
Usage: paths.py FROM TO. Reads ledger_all.csv (mine), px/<day>.npz. Nothing else."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,json,sys,time,numpy as np
t0=time.time(); R='D:/ApexOptions/'; H=R+'research/ui30/doc195/03_work/'; lo,hi=sys.argv[1:3]
A=json.load(open(H+'acct_books.json')); acct={d:('conductor' if 'conductor' in v['books'] else 'RAW' if 'RAW' in v['books'] else 'c20_9x' if 'c20_9x' in v['books'] else v['books'][0]) for d,v in A.items()}
acct.update({'2026-11-02':'c20_9x','2026-11-09':'conductor'})                      # the two days without an export: checked separately
LIVE=('apex_edge','spot_orb45'); rows=[]
for r in csv.DictReader(open(H+'ledger_all.csv',encoding='utf-8')):
    if not lo<=r['day']<=hi: continue
    isa=acct.get(r['day'])==r['book']
    if isa or r['book'] in LIVE: r['acct']=int(isa); rows.append(r)
print(len(rows),'rows',f'{time.time()-t0:.0f}s',flush=True)
meta=[];Q=[];off=[0]
for d in sorted({r['day'] for r in rows}):
    with np.load(R+f'research/books25dec/px/{d}.npz',allow_pickle=False) as z: K=[str(k) for k in z['keys']]; P=z['a']; G=z['age']; b=int(z['base'])
    ix={k:i for i,k in enumerate(K)}
    for r in (x for x in rows if x['day']==d):
        ti=float(r['t_in']); to=float(r['t_out']) if r['t_out'] else ti+float(r['hold_s']); k=ix.get(r['key'])
        s0=max(0,int(ti)-b-65); s1=min(24600,int(to)-b+66)
        m={x:r[x] for x in ('day','book','row','key','rr','strike','expiry','qty','t_in','t_out','time_in','time_out','hold_s','entry','exit','true_fill','fill_entry','fill_exit','fees_rs','net_rs','pnl_rs','entry_bid','entry_ask','exit_bid','exit_ask','trigger_ltp','gap','stale_exit','reason','acct','src')}
        m.update(base=b,s0=s0,found=k is not None); meta.append(m)
        q=np.column_stack([P[k,s0:s1],G[k,s0:s1]]) if k is not None else np.zeros((0,6),np.float32); Q.append(q.astype(np.float32)); off.append(off[-1]+len(q))
    del P,G; print(d,f'{time.time()-t0:.0f}s',flush=True)
np.savez_compressed(H+f'paths_{lo}.npz',q=np.concatenate(Q),off=np.array(off),meta=np.array(json.dumps(meta)))
print('done',len(meta),off[-1],f'{time.time()-t0:.0f}s')
