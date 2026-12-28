import pickle,re,sys,numpy as np,pandas as pd,os
T=pickle.load(open('tr.pkl','rb')); hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
rows=[]; C=(None,None)
for t in T:
    if t['ep_type'] not in('SPOT-BREAKOUT','SPOT-RETEST','SPOT-RETEST-FILL') or t['book'] in('t28_fwd',) or not os.path.exists(f"c/{t['day']}.npz"): continue
    if C[0]!=t['day']: C=(t['day'],{k:v for k,v in np.load(f"c/{t['day']}.npz").items()})
    z=C[1]; i=int((t['trigger_t'] or t['t_in'])-int(z['base'])); d=1 if t['rr']=='CE' else -1; w=t['why'] or ''
    m=re.search(r'(?:broke its|came back to the broken) 12-min (high|low) ([\d.]+)',w); 
    if not m: rows.append((t['day'],hm(i),i,t['book'],t['rr'],t['ep_type'],None,None,None,'notext',t['ret_pct'])); continue
    L=float(m.group(2)); sp0=float(re.search(r'spot ([\d.]+)',w).group(1)); sp=z['sp']; H=z['h12'] if d>0 else z['l12']
    side=(m.group(1)=='high')==(d>0)
    if t['ep_type']=='SPOT-BREAKOUT':
        k=np.nanmin(np.abs(H[max(0,i-2):i+3]-L)) if np.isfinite(H[max(0,i-2):i+3]).any() else np.nan; f='ok'
        if not side: f='wrong side'
        elif (sp0-L)*d<=0: f='not beyond'
        elif not k<=1.5: f='level'
    else:
        a=max(900,i-303); rel=(sp[a:i+2]-L)*d; seen=np.where(np.abs(H[a:i+2]-L)<=1.0)[0]; k=np.nanmin(np.abs(H[a:i+2]-L)) if np.isfinite(H[a:i+2]).any() else np.nan
        f='ok'; r0=(sp0-L)*d
        if not side: f='wrong side'
        elif not(-3.001<=r0<=2.001): f='zone'
        elif not k<=1.5: f='level'
        elif np.nanmax(rel)<4: f='no run'
    rows.append((t['day'],hm(i),i,t['book'],t['rr'],t['ep_type'],L,round(float(k),2),round((sp0-L)*d,2),f,t['ret_pct']))
o=pd.DataFrame(rows,columns='day time i book rr ep L k rel flag ret'.split()); o.to_pickle('brk.pkl')
print(o.groupby(['ep','flag']).size().unstack(fill_value=0)); u=o.drop_duplicates(['day','i','rr','ep']); print('distinct',u.groupby(['ep','flag']).size().unstack(fill_value=0))
pd.set_option('display.width',200); print(u[u.flag!='ok'].groupby(['day','ep','flag']).agg(n=('i','size'),first=('time','first'),last=('time','last'),k=('k','max'),ex=('L','first')).to_string())
print('retest: bought below the level (rel<0)',(u[u.ep!='SPOT-BREAKOUT'].rel<0).mean(), u[u.ep!='SPOT-BREAKOUT'].rel.describe())
x=u[u.ep=='SPOT-BREAKOUT'].rel; print('first touch beyond level pts',x.describe(),(x>5).sum()); 
for lo,hi in((0,2),(2,5),(5,99)):
    q=u[(u.ep=='SPOT-BREAKOUT')&(u.rel>lo)&(u.rel<=hi)&(u.book=='spot_ft_prem10')]; print(lo,hi,len(q),q.ret.mean())
