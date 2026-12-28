import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import json,sys
p='D:/ApexOptions/data/evidence/2026-12-24.jsonl'
n=0
with open(p,'rb') as f:
    for line in f:
        n+=1
        if n<9000: continue
        j=json.loads(line)
        def show(o,ind=0,depth=3):
            if isinstance(o,dict):
                for k,v in o.items():
                    if isinstance(v,(dict,list)) and depth>0:
                        print(' '*ind+k+':',type(v).__name__,len(v)); 
                        show(v,ind+2,depth-1)
                    else: print(' '*ind+k+':',str(v)[:110])
            elif isinstance(o,list):
                for v in o[:2]:
                    if isinstance(v,(dict,list)): show(v,ind+2,depth-1)
                    else: print(' '*ind+'-',str(v)[:110])
        show(j,0,2)
        break
