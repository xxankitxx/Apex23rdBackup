"""Is the ready extract of the futures packets (agent 09) the same as the tape? Reads the raw tape for at most 40 seconds."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import gzip,json,sys,time
dd,tape=sys.argv[1:3]; t0=time.time(); tok='4.1!58875'
ex=[json.loads(l) for l in gzip.open(f'data/fut_{dd}.jsonl.gz','rt')]
have={(round(r[1],6),float(r[2]),float(r[6]),float(r[5])) for r in ex}
n=hit=0; first=last=None; lines=0
with gzip.open(f'D:/ApexOptions/data/ticks/{tape}.jsonl.gz','rt',encoding='utf-8') as f:
    for l in f:
        lines+=1
        if not lines%20000 and time.time()-t0>40: break
        if l[6]!='p' or tok not in l[:70]: continue
        r=json.loads(l); d=r['d']
        if len(d)!=23: continue
        n+=1; k=(round(r['t']/1e9,6),float(d[2]),float(d[21]),float(d[14])); hit+=k in have
        first=first or k[0]; last=k[0]
sel=[r for r in ex if first<=r[1]<=last]
T=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
print(dd,'tape lines read',lines,'| futures packets in the tape',n,'from',T(first),'to',T(last),'| same in the extract',hit,'| extract rows in that window',len(sel),'| extract total',len(ex),T(ex[0][1]),T(ex[-1][1]),round(time.time()-t0,1),'s')
