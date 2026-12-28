# Page's own six-row score run over the tapes against the score the real observer recorded in the same second.
import json,sys,glob,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
m=json.load(open('marks_2026-12-24.json',encoding='utf-8'));secs=m['secs']
from datetime import datetime,timezone,timedelta
hm=lambda t:datetime.fromtimestamp(t,timezone(timedelta(hours=5.5))).strftime('%H:%M:%S')
idx={}
for r in secs:idx.setdefault(int(r[0]),[]).append(r)
print('observer row example',secs[0])
for f in sorted(glob.glob('six_*.json')):
    rows=json.load(open(f));n=d=0;dn=[];dc=[];ds=[];worst=[]
    for r in rows:
        if not r['held']:continue
        c=[x for x in idx.get(int(r['t']),[]) if abs(x[0]-r['t'])<1.01 and x[1]==r['held']]
        if not c:continue
        o=min(c,key=lambda x:abs(x[0]-r['t']));a=r['six'][0];n+=1
        net,cov,score=o[4][0],o[4][1],o[4][2]
        dn.append(abs((a['net'] or 0)-(net or 0)));dc.append(abs((a['coverage'] or 0)-(cov or 0)))
        ev=lambda n,c:n/c if c and c>=25 else None
        e1,e2=ev(a['net'],a['coverage']),ev(net,cov)
        ds.append(abs(e1-e2) if e1 is not None and e2 is not None else None)
        worst.append((dn[-1],hm(r['t']),round(a['net'],1),round(net,1),round(a['coverage'],1),round(cov,1),a['score'] and round(a['score'],1),score and round(score,1)))
    if not n:continue
    v=[x for x in ds if x is not None]
    print(f,n,'held seconds in both; net differs by middle %.2f worst %.2f; coverage middle %.2f worst %.2f; reading (-1..1) middle %.3f worst %.3f, silent on one side only %d'%(st.median(dn),max(dn),st.median(dc),max(dc),st.median(v) if v else -1,max(v) if v else -1,sum(x is None for x in ds)))
    for w in sorted(worst,reverse=True)[:4]:print('   ',w)
