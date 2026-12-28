import sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
hm=lambda i:f"{9+i//3600:02d}:{i%3600//60:02d}:{i%60:02d}"
for d in B.days():
    if d<'2026-10-23': continue
    j=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf-8')); tr=j['spot_orb45']['trades']; del j
    if not tr: continue
    X=B.day(d); s=X.spot
    o=tr[0].get('orb') or {}
    seg=s[900:3600]; hi,lo=np.nanmax(seg),np.nanmin(seg); th,tl=int(np.nanargmax(seg)),int(np.nanargmin(seg))
    dh,dl=o.get('or_hi',np.nan)-hi,o.get('or_lo',np.nan)-lo
    print(d,'engine',round(o.get('or_lo',0),1),round(o.get('or_hi',0),1),'| tape',round(float(lo),1),hm(900+tl),round(float(hi),1),hm(900+th),'| engine-tape lo %+.1f hi %+.1f'%(dl,dh),'<<<' if max(abs(dh),abs(dl))>1.5 else '',[(t['rr'],round(t['ret_pct'],1)) for t in tr])
