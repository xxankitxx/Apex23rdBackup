# Next contact held, by how often the level had held before on that side (same 46 days and visits as strength_read.py). Whole days redrawn 2,000 times, seed 195.
# Cuts chosen before looking: 0, 1, 2, 3 or 4, 5 or more. Descriptive; five groups looked at.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,sys,numpy as np
V=[]; [V.extend(json.load(open(f))['visits']) for f in sorted(glob.glob(f'{sys.argv[1]}/v_real_*.json'))]
V=[v for v in V if v[10] in ('held','break','timeout')]; day=np.array([v[0] for v in V]); k=np.array([v[4] for v in V]); y=np.array([v[10]=='held' for v in V],float); bad=np.array([v[5] for v in V])
rng=np.random.default_rng(195); D=rng.multinomial(46,np.ones(46)/46,size=2000)
def sh(m): a=np.bincount(day[m],y[m],46); n=np.bincount(day[m],minlength=46); b=100*(D@a)/np.maximum(D@n,1); return 100*a.sum()/n.sum(),np.percentile(b,[2.5,97.5]).round(1),int(m.sum()),b
base=sh(k==0)
for nm,m in (('never held',k==0),('held once',k==1),('held twice',k==2),('3 or 4 times',(k==3)|(k==4)),('5 or more',k>=5)):
    r=sh(m); print(f'{nm:13s} contacts {r[2]:5d}  held again {r[0]:.1f} % {r[1]}  against never held {r[0]-base[0]:+.1f} {np.percentile(r[3]-base[3],[2.5,97.5]).round(1)}')
for nm,m in (('never broken',bad==0),('broken once',bad==1),('broken twice or more',bad>=2)): r=sh(m); print(f'{nm:20s} contacts {r[2]:5d}  held {r[0]:.1f} % {r[1]}')
print('contacts at levels held before',int((k>0).sum()),'all',len(V),'days',len(set(day)))
