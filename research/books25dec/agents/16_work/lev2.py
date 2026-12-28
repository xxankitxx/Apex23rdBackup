import json,os,sys,numpy as np,pickle; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
J=json.load(open('D:/ApexOptions/data/learning/day_levels.json')); ds=sorted(J); bad={}
for d in B.days():
    if d not in J: continue
    D=B.day(d); e=22500 if d<'2026-12-07' else 23400; s=D.spot[900:e+1]; full=D.spot[900:24600]; age=D.age[D.ix[B.SPOT]][900:24600]
    h,l=float(np.nanmax(s)),float(np.nanmin(s))
    if J[d]['hi']-h>5: i=int(np.nanargmax(full)); bad[(d,'PDH')]=(J[d]['hi'],h); print(d,'high saved',J[d]['hi'],'true',round(h,1),'tape reaches',round(float(np.nanmax(full)),1),'at',hm(900+i),'first >true+5 at',hm(900+int(np.argmax(full>h+5))) if (full>h+5).any() else None)
    if l-J[d]['lo']>5: i=int(np.nanargmin(full)); bad[(d,'PDL')]=(J[d]['lo'],l); print(d,'low saved',J[d]['lo'],'true',round(l,1),'tape reaches',round(float(np.nanmin(full)),1),'at',hm(900+i))
import csv
raw=[]
for p in sorted(os.listdir('D:/ApexOptions/data/paper')):
    if len(p)==15 and p.endswith('.json') and p[:4]=='2026' and p[:10]>'2026-10-26':
        for k,v in json.load(open('D:/ApexOptions/data/paper/'+p,encoding='utf-8')).items():
            if k in('spot_orb45','spot_dual_lvl','lvl_trail','t28_gap','spot_orb45_r003') and isinstance(v,dict):
                for t in v.get('trades') or []:
                    pr=[x for x in ds if x<p[:10]][-1]; d=1 if t['rr']=='CE' else -1; lv=t.get('lv_ahead') or []
                    for lab in('PDH','PDL'):
                        if (pr,lab) not in bad: continue
                        w,tr=bad[(pr,lab)]; 
                        g=15 if 'orb' in k else 5; lst=[x for x,_ in lv if (x-t['spot_in'])*d>=g]
                        first=lst[0] if lst else None; fix=sorted([x for x in lst if abs(x-w)>.1]+([tr] if (tr-t['spot_in'])*d>=g else []),key=lambda x:(x-t['spot_in'])*d); nf=fix[0] if fix else None
                        used=lab in t['reason']; 
                        if first!=nf or used: raw.append((p[:10],t['time_in'],k,t['rr'],lab,'nifty',t['spot_in'],'first level',first,'should be',nf and round(nf,1),t['ret_pct'],t['reason'][:60]))
for r in raw: print(r)
print(len(raw))
