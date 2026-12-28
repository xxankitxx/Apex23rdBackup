# Option and index last prices per second -> plain binary for node. Read-only on the archive.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,json,sys,pickle
for d in sys.argv[1:]:
    z=np.load(f'D:/ApexOptions/research/books25dec/px/{d}.npz',allow_pickle=True); keys=[str(k) for k in z['keys']]; a=z['a']; age=z['age']
    out=np.stack([np.stack([a[i,:,0],age[i].astype('f4')]) for i in range(len(keys))]).astype('<f4'); out.tofile(f'px_{d}.f32')
    json.dump({'base':int(z['base']),'n':a.shape[1],'keys':['|'.join(k.split('|')[3:5]) if '|OPT|' in k else k for k in keys]},open(f'px_{d}.json','w'))
    R=pickle.load(open(f'sr_{d}.pkl','rb')); sp=a[keys.index('NIFTY|SPOT'),:,0]; base=int(z['base'])
    ok=n=0
    for r in R:
        if r[3] is None and not r[7]:
            i=int(r[0])-base; 
            if 0<=i<a.shape[1] and sp[i]>0: n+=1; ok+= r[5]==round(float(sp[i])/50)*50
    print(d,out.shape,'index zero seconds',int((sp[900:23400]<=0).sum()),'flat strike equals rounded index',ok,'/',n,'age>5 share per key',[(k.split('|')[-2][-5:]+k[-2:],round(float((age[i,900:23400]>5).mean()),3)) for i,k in enumerate(keys)])
