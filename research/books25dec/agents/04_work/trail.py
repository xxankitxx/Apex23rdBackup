"""(d) every dc12-family TRAIL/STOP sale: does the recorded best_spot minus recorded index at the trigger reach 12? And the tape's best vs recorded best."""
import sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np
from datetime import datetime,timezone,timedelta
Z=timezone(timedelta(hours=5,minutes=30)); f=lambda t:datetime.fromtimestamp(t,Z).strftime('%H:%M:%S')
rows=[];keys=None
for d in B.days():
    J=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8')); D=B.day(d)
    for b,x in J.items():
        if not b.startswith('spot_dc12_t12') or not isinstance(x,dict): continue
        for t in x.get('trades') or []:
            if not (t.get('reason') or '').startswith(('TRAIL','STOP')) or 'futures' in t['reason']: continue
            if keys is None: keys=[k for k in t if 'spot' in k or 'exit' in k or k in('t_out','trigger_t')]; print(keys)
            tt=t.get('exit_trigger_t') or t['t_out']; i,j=D.sec(t['t_in']),D.sec(tt)
            if not 0<i<j<B.N: continue
            sg=t['dir']; seg=sg*D.spot[i:j+1]; tb=np.nanmax(seg); now=np.nanmin(seg[-3:]); rows.append((tb-now,d,b,f(t['t_in']),f(tt),t['rr'],t.get('spot_in'),t.get('best_spot'),t.get('stop_spot'),t.get('spot_out'),sg*tb,sg*now,f(t['best_spot_t']) if t.get('best_spot_t') else None,t['reason'][:12],i,j))
short=[r for r in rows if r[0]<=9.8]; print(len(rows),'sales;',len(short),'short by 2.2+')
for r in sorted(short,key=lambda r:r[1:4]):
    D=B.day(r[1]); i,j=r[-2:]; print([round(x,1) if isinstance(x,float) else x for x in r[:-2]]); 
    print('    index per second, entry -3..+4:',[round(float(x),1) for x in D.spot[i-3:i+5]],'| sale -6..+3:',[round(float(x),1) for x in D.spot[j-6:j+4]])
print('=====SUMMARY')
S={}
for r in rows:
    k=(r[1],r[3],r[4],r[5]); S.setdefault(k,r)
U=list(S.values()); print('distinct',len(U))
sh=[r for r in U if r[0]<=9.8]; print('distinct short >=2.2 with 3-s look-back',len(sh))
full=[];
for r in sorted(U,key=lambda r:r[0]):
    sg=1 if r[5]=='CE' else -1
    if r[7] is None: full.append(('nobest',r)); continue
    db=sg*r[7]-sg*r[10]          # recorded best beyond the tape's best (points)
    dt=sg*r[11]-(sg*r[8])        # tape's lowest at the trigger above the stop line
    full.append((round(float(db),2),round(float(dt),2),round(float(r[0]),1),r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]))
g=[x for x in full if x[0]!='nobest']; a=np.array([[x[0],x[1]] for x in g]); print('no best recorded',len(full)-len(g))
print('recorded best beyond tape best: median',np.median(a[:,0]),'share>0.05',(a[:,0]>.05).mean(),'p90,p99,max',np.percentile(a[:,0],[90,99,100])); print('tape at trigger still above line: share>0.05',(a[:,1]>.05).mean(),np.percentile(a[:,1],[50,90,99,100]))
print('best-stop always 12?',{round(abs(x[9]-x[10]),2) for x in g})
for x in g[:14]: print(x)
