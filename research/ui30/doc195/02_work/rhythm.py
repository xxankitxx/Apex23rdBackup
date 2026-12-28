import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,pickle,numpy as np
W='research/ui30/doc195/02_work/'; g={'quote packet':[],'new bid/ask':[],'order-book frame':[],'new last price':[]}; same=tot=0; lag=[]
for f in sorted(glob.glob(W+'frames_2026-12-2*_?.pkl')):
    S={}
    for r in pickle.load(open(f,'rb')): S.setdefault(r[0],[]).append(r)
    for k,v in S.items():
        v.sort(key=lambda r:r[1]); q=[r for r in v if r[2]=='q']; d=[r for r in v if r[2]=='d']
        nq=[q[i] for i in range(1,len(q)) if q[i][4:9]!=q[i-1][4:9]]; nl=[q[i] for i in range(1,len(q)) if q[i][3]!=q[i-1][3]]
        for nm,x in (('quote packet',q),('new bid/ask',nq),('order-book frame',d),('new last price',nl)):
            t=np.array([r[1] for r in x]); s=np.diff(t); g[nm]+=s[s<6].tolist()
        tq=np.array([r[1] for r in nq])
        for r in d:
            if len(tq): i=np.argmin(np.abs(tq-r[1])); lag.append(tq[i]-r[1])
            j=[z for z in q if z[1]<=r[1]+.05][-1:]; 
            if j and isinstance(r[4],list) and r[4]: tot+=1; same+=abs(r[4][0][2]-j[0][6])<.005
for k,v in g.items(): print(f'{k:18} every {np.median(v):.2f} s (median), n {len(v)}')
lag=np.abs(np.array(lag)); print('order-book frame arrives within 0.05 s of a new quote:',round(100*np.mean(lag<.05)),'% of',len(lag),'; best ask of the frame equals the quote',round(100*same/tot),'% of',tot)
