import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,re
def walk(o,p=''):
    if isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,p+'.'+k)
    elif isinstance(o,list):
        if o and isinstance(o[0],dict): yield from walk(o[0],p+'[]')
        else: yield p,o[:3]
    else: yield p,o
n=0
with open('D:/ApexOptions/data/evidence/2026-12-24.jsonl',encoding='utf-8') as f:
    for i,l in enumerate(f):
        if i<4000: continue
        r=json.loads(l); K=[(k,v) for k,v in walk(r) if re.search(r'net|bid|ask|sell|exit|deph|depth|hurdle|cost|fee|full|walk|reach|need|room|level|resist|support|open',k,re.I)]
        if i==4000: print(len(l),list(r)[:60])
        if i%2500==0 or i==4000:
            print(i,r.get('t') or r.get('time'),len(K)); [print('  ',k,str(v)[:80]) for k,v in K[:70]] if n==1 else None; n+=1
        if n>2: break
