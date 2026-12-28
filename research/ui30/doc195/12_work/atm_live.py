# the page's own ATM (flat rows: contract = the at-the-money strike) against Nifty's price rounded and the forward rounded
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,numpy as np
R='D:/ApexOptions/'
for dd in ('23','24'):
    z=np.load(R+f'research/books25dec/px/2026-12-{dd}.npz'); keys=list(map(str,z['keys'])); a=z['a']; age=z['age']; base=float(z['base'])
    spot=a[keys.index('NIFTY|SPOT'),:,0].astype(float); w='2026-12-29'
    ks={}
    for j,k in enumerate(keys):
        p=k.split('|')
        if len(p)==5 and p[2]==w: ks.setdefault(int(p[3]),{})[p[4]]=j
    P=np.array(sorted(k for k,v in ks.items() if len(v)==2))
    def mid(j):
        m=(a[j,:,1].astype(float)+a[j,:,3])/2; m[age[j]>10]=np.nan; return m
    fw=np.array([k+mid(ks[k]['CE'])-mid(ks[k]['PE']) for k in P])
    n=ag=af=0; dist={}; miss=[]
    for l in gzip.open(f'../09_work/ev_{dd}.jsonl.gz','rt'):
        r=json.loads(l)
        if r[10] is not None or r[8] or not r[11] or not r[11][0]: continue     # flat, not halted
        t=int(r[1]-base)-1
        if t<960 or t>23000: continue
        S=spot[t]; o=np.argsort(np.where(np.isfinite(fw[:,t]),np.abs(P-S),1e9))[:2]; F=np.nanmean(fw[o,t])
        k=r[11][0]; n+=1; ag+=k==round(S/50)*50; af+=k==round(F/50)*50; dist[k-round(S/50)*50]=dist.get(k-round(S/50)*50,0)+1
        if k!=round(F/50)*50: miss.append(F-k)
    print(dd,'flat rows',n,'page ATM = Nifty rounded %.1f%%'%(100*ag/n),'= forward rounded %.1f%%'%(100*af/n),'page minus Nifty rounded',dist,'basis',np.nanmedian(np.nanmean(fw,0)-spot),
          'misses: distance of forward from the page ATM',np.round(np.percentile(np.abs(miss),[50,90,100]),1) if miss else '')
