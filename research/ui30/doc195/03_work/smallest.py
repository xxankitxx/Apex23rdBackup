"""How many trades before a counted share may be shown? Whole days are drawn from the 471 earlier sessions until a cell holds n trades (the last day
taken whole); how far is that share from the share over all sessions? And the same with coin-flip odds, exact (the widest case)."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import csv,numpy as np
from math import comb
def cell(v): return 'not red' if v>=0 else '0-2' if v>-2 else '2-5' if v>-5 else '>5'
R=list(csv.DictReader(open('hist_marks.csv'))); rg=np.random.default_rng(9); M=4000; data=[]
for h,cs in((60,('0-2',)),(60,('2-5',)),(60,('>5',)),(120,('0-2','2-5','>5'))):
    d={}
    for r in R:
        if r[f'v{h}']!='' and cell(float(r[f'v{h}'])) in cs: a=d.setdefault(r['day'],[0,0]); a[0]+=1; a[1]+=float(r['net'])>0
    v=np.array(list(d.values()),float); data.append((v,v[:,1].sum()/v[:,0].sum()))
print('n | miss by more than 20 points, % of draws: 60s 0-2 | 60s 2-5 | 60s >5 | 120s red | coin-flip exact | half-width of the 90 % range at even odds')
for n in(5,8,10,12,15,20,25,30,40,50):
    o=[]
    for v,p in data:
        i=rg.integers(0,len(v),(M,n)); c=v[i,0].cumsum(1); w=v[i,1].cumsum(1); k=(c>=n).argmax(1); s=w[np.arange(M),k]/c[np.arange(M),k]; o.append(100*np.mean(abs(s-p)>.2))
    ex=100*sum(comb(n,k)*.5**n for k in range(n+1) if abs(k/n-.5)>.2+1e-9)
    print(f'{n:3d} |',' | '.join(f'{x:5.1f}' for x in o),f'| {ex:5.1f} | {100*1.645*(.25/n)**.5:.0f}',flush=True)
