"""PLAN.txt says: previous session's levels as the engine had them. e2_levels.py had put in the archive's own values, which contain the closing
auction jumps of 15:20 to 15:30. Put the engine's in, and check them against the distances saved with the trades."""
from core import *
import json
dl=json.load(open('D:/ApexOptions/data/learning/day_levels.json')); ds=sorted(dl); bad=0; n=0; ex=[]
for r in T:
    p=[d for d in ds if d<r['day']][-1]; e=dl[p]; r['pd']=e; r['pd_day']=p; s=r['sp']; d=r['d']
    L={'day extreme':r['hi'] if d>0 else r['lo'],'prev high':e['hi'],'prev low':e['lo'],'prev close':e['close']}
    r['ahead']={k:(v-s)*d for k,v in L.items()}; pos={k:v for k,v in r['ahead'].items() if v>0}; r['nroom']=min(pos.values()) if pos else None; r['nlev']=min(pos,key=pos.get) if pos else None
    for k,q in (('w_to_pdh','prev high'),('w_to_pdl','prev low'),('w_to_pdc','prev close'),('w_dist_hi' if d>0 else 'w_dist_lo','day extreme')):
        if r[k] is not None:
            n+=1; df=abs(r[k]-r['ahead'][q]) 
            if df>6: bad+=1; ex.append((r['day'],r['time_in'],r['book'],q,round(r[k],1),round(r['ahead'][q],1)))
print('distances saved with the trades that I could compare',n,'more than 6 points apart',bad); print(ex[:25])
pickle.dump(T,open(W+'trades2.pkl','wb'))
