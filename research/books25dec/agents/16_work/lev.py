import json,os,numpy as np,pickle
J=json.load(open('D:/ApexOptions/data/learning/day_levels.json')); 
for f in sorted(os.listdir('c')):
    d=f[:10]; z=np.load('c/'+f); s=z['sp'][900:22500 if d<'2026-12-07' else 23400]; j=J.get(d)
    if j is None: print(d,'NOT SAVED'); continue
    h,l,c=np.nanmax(s),np.nanmin(s),s[~np.isnan(s)][-1]
    if abs(h-j['hi'])>3 or abs(l-j['lo'])>3 or abs(c-j['close'])>5: print(d,'hi',j['hi'],round(float(h),1),'lo',j['lo'],round(float(l),1),'close',j['close'],round(float(c),1))
L=pickle.load(open('tr.pkl','rb')); prev={}; ds=sorted(J); bad=set(); n=0
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
for t in L:
    if t['book'] not in('spot_dual_lvl','lvl_trail','t28_gap') or not t['lv_ahead'] or not os.path.exists(f"c/{t['day']}.npz"): continue
    n+=1; z=prev.get(t['day']) 
    if z is None: prev={t['day']:dict(np.load(f"c/{t['day']}.npz"))}; z=prev[t['day']]
    i=int(t['t_in']-int(z['base'])); hi,lo=np.nanmax(z['sp'][900:i+1]),np.nanmin(z['sp'][900:i+1]); pd_=[x for x in ds if x<t['day']][-1]
    for v,lab in t['lv_ahead']:
        r={'DAY HIGH':hi,'DAY LOW':lo,'PDH':J[pd_]['hi'],'PDL':J[pd_]['lo'],'PDC':J[pd_]['close']}.get(lab)
        if r is not None and abs(r-v)>5 and i<21600: bad.add((t['day'],lab,v,round(float(r),1),t['book']))
print(n,'trades with levels'); [print(x) for x in sorted(bad)]
