import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,glob,json,time
t0=time.time()
P='D:/ApexOptions/research/books25dec/px/'
days=sorted(os.path.basename(f)[:-4] for f in glob.glob(P+'*.npz'))
out={'days':{}}
i24=days.index('2026-12-24')
for d in days[i24-21:i24+1]:
    z=np.load(P+d+'.npz',allow_pickle=True)
    keys=[str(k) for k in z['keys']];a=z['a'];base=float(z['base'])
    s=a[keys.index('NIFTY|SPOT'),:,0]
    # one price a minute, 09:15 to 15:30: the last value of the minute
    m=[]
    for k in range(15,391):
        i=k*60-1+0
        m.append(round(float(s[i]),2) if i<len(s) and s[i]>0 else None)
    v=[abs(b-c) for b,c in zip(m[1:],m[:-1]) if b and c]
    out['days'][d]={'usual':round(float(np.mean(v)),3),'n':len(v)}
    if d in('2026-12-23','2026-12-24'):
        out['days'][d]['minute']=m;out['days'][d]['keys']=keys;out['days'][d]['base']=base
        print(d,a.shape,a.dtype,base,[k for k in keys][:40])
    del a
ds=list(out['days'])
for d in('2026-12-23','2026-12-24'):
    j=ds.index(d);prev=ds[max(0,j-20):j];out['days'][d]['usual20']=round(float(np.mean([out['days'][x]['usual'] for x in prev])),3);out['days'][d]['from']=[prev[0],prev[-1],len(prev)]
    print(d,'usual minute of the 20 sessions before',out['days'][d]['usual20'],out['days'][d]['from'],'own day',out['days'][d]['usual'])
json.dump(out,open('minutes.json','w'))
print('sec',round(time.time()-t0,1))
