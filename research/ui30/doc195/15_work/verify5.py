"""The comparison arithmetic once more, written plainly (loops over rows, no shared code), and: how often does luck give 20 of 120 'alone' findings?"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,glob,csv,random,statistics
H='D:/ApexOptions/research/ui30/doc195/15_work/'
T={(r['set'],r['control'],r['kind'],r['measure']):r for r in csv.DictReader(open(H+'comparisons.csv',encoding='utf-8'))}
def plain(which,grp,bit,num,den,scale):
    D={}                                                                        # day -> side -> four sums
    for f in glob.glob(H+f'out/v{which}_*.npz'):
        z=np.load(f,allow_pickle=False); M=z['meta']; X=z['X']; n=z['n']
        for i in np.flatnonzero((M[:,9]==0)&(n[:,grp]>0)):
            if bit and not int(M[i,7])&bit: continue
            s=D.setdefault(int(M[i,0]),{1:[0.,0.,0.,0.],-1:[0.,0.,0.,0.]})[int(M[i,5])]; l,c=X[i,0],X[i,grp]
            s[0]+=scale*float(l[num]); s[1]+=float(l[den]); s[2]+=scale*float(c[num]); s[3]+=float(c[den])
    return D
def diff(D,days):
    out=[]
    for sd in (1,-1):
        t=[sum(D[d][sd][k] for d in days if d in D) for k in range(4)]; out.append(t[0]/t[1]-t[2]/t[3])
    return sum(out)/2
for (w,c,k,m),(grp,bit,num,den,sc) in {('2','B','swing','held of decided'):(5,2,3,2,100),('2','C','day high/low','reached in 90 s'):(6,1,1,0,100),('1','C','all','after 10 min'):(6,None,7,6,1),('1','B','previous day','held of decided'):(5,8,3,2,100)}.items():
    D=plain(w,grp,bit,num,den,sc); d=diff(D,sorted(D)); random.seed(1); draws=[]
    for _ in range(1500):
        try: draws.append(diff(D,[random.randrange(46) for _ in range(46)]))
        except ZeroDivisionError: pass
    r=T[(w,c,k,m)]; print(w,c,k,m,'| plain',round(d,3),'se',round(statistics.pstdev(draws),3),'| table',r['difference'],'se',r['se'])
from compare import *
F=total()['F'].done(); z=np.nan_to_num((F.D-F.d)/F.se).reshape(B_,-1); t=np.abs(F.d/F.se).reshape(-1); hits=(np.abs(z)>=1.96).sum(1); mine=int((t>=1.96).sum()); print('beyond 1.96 alone:',mine,'of 120; under luck alone: average',round(hits.mean(),1),', as many or more in',round(100*(hits>=mine).mean(),1),'% of redrawn sets')
for s,a in (('set 1',slice(0,15)),('set 2',slice(15,30))):
    q=(np.abs(F.d/F.se)[a]>=1.96); print(s,'reached/held/5/10 min beyond 1.96:',q.sum(0).tolist())
zz=np.nan_to_num((F.D-F.d)/F.se); r=np.abs(F.d/F.se)
for m,(nm,*_ ) in enumerate(ME): h=(np.abs(zz[:,:,m])>=1.96).sum(1); print(nm,int((r[:,m]>=1.96).sum()),'of 30; luck gives as many in',round(100*(h>=(r[:,m]>=1.96).sum()).mean(),1),'%')
