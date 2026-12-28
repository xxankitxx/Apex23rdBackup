"""(d) cost of early-looking trail sales: sold on a print the one-second tape does not hold. If the tape's own best and line had been used, when and at what bid would it have sold?"""
import sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
from datetime import datetime,timezone,timedelta
Z=timezone(timedelta(hours=5,minutes=30)); f=lambda t:datetime.fromtimestamp(t,Z).strftime('%H:%M:%S'); U={}
for d in B.days():
    J=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8')); D=B.day(d)
    for b,x in J.items():
        if not b.startswith('spot_dc12_t12') or not isinstance(x,dict): continue
        for t in x.get('trades') or []:
            if t.get('reason') not in('TRAIL','STOP'): continue
            i,j,o=D.sec(t['t_in']),D.sec(t.get('exit_trigger_t') or t['t_out']),D.sec(t['t_out']); k=D.ix.get(t['key']); sg=t['dir']
            if k is None or not 0<i<j<B.N-700: continue
            s=sg*D.spot; near=s[max(i,j-2):j+3].min()-sg*t['stop_spot']; bt=s[i-1:j+1].max(); q=j
            while q<min(i+5400,22900) and max(bt,s[j:q+1].max())-s[q]<12: q+=1
            be=sg*t['best_spot']-bt
            U.setdefault((d,t['key'],int(t['t_in'])//5,int(t['t_out'])//5),(near,be,d,b,f(t['t_in']),f(t['t_out']),t['rr'],q-j,(D.bid[k,min(q+1,B.N-1)]/D.bid[k,o]-1)*100,t['ret_pct'] if 'ret_pct' in t else None))
L=list(U.values()); a=np.array([[r[0],r[1],r[7],r[8]] for r in L],float); print('distinct sales',len(L),'days',len({r[2] for r in L}))
print('index within 2 s of the sale: at or past the line',(a[:,0]<=0.05).mean().round(3),'| 0-1 short',((a[:,0]>.05)&(a[:,0]<=1)).sum(),'| 1-2',((a[:,0]>1)&(a[:,0]<=2)).sum(),'| 2+',(a[:,0]>2).sum())
sh=a[:,0]>1; print('short by >1: later sale would be',np.nanmean(a[sh,3]).round(2),'% (median',np.nanmedian(a[sh,3]).round(2),'), median wait s',np.median(a[sh,2]),'n',sh.sum())
al=a[:,2]>=5; print('sale 5 s or more earlier than the tape rule:',al.sum(),'mean change if later',np.nanmean(a[al,3]).round(2),'better',(a[al,3]>0).sum())
for r in sorted(L,key=lambda r:-r[0])[:16]: print([round(float(x),2) if isinstance(x,(float,np.floating)) else x for x in r])
