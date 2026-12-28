import os,sys,json; os.environ['APEX_PORT']='9770'; sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
import pandas as pd
from apex.engine import conductor as C
d=pd.read_csv('tr.csv',low_memory=False)
for b in sorted(C.filler_rules()):
    rows=C.bench_rows(b); h={}
    for r in d[d.book==b].itertuples(): h.setdefault((r.day,round(float(r.ret),3)),[]).append(r.p_hon)
    miss=0; new=[]
    for x in rows:
        q=h.get((x[0],x[2])); 
        if q: new.append((x[0],x[1],q[0]))
        else: miss+=1; new.append((x[0],x[1],x[2]-.5))
    for e in(False,True):
        a=C.bench_verdict(b,'9999',e,rows)[0]; c,t=C.bench_verdict(b,'9999',e,new)
        print(b,'expiry' if e else 'normal',a,'->',c,'CHANGED '+t if a!=c else '',f'approx rows {miss}/{len(rows)}')
