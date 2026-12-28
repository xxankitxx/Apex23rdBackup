import env,json,numpy as np,bench as B
L=json.load(open('D:/ApexOptions/data/learning/day_levels.json'))
for d in B.days():
    if d<'2026-12-07': continue
    D=B.day(d); s=D.spot[900:900+22500]; s=s[s>0]; a=D.spot[900+22500:]; a=a[a>0]
    v=L[d]; print(d,'saved hi/lo',v['hi'],v['lo'],'| to 15:30',round(float(s.max()),2),round(float(s.min()),2),'| after',round(float(a.max()),2) if len(a) else None,round(float(a.min()),2) if len(a) else None,'<-- differs' if abs(v['hi']-s.max())>.5 or abs(v['lo']-s.min())>.5 else '')
