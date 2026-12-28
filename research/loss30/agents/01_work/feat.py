import numpy as np
def feat(sp,i,P=None,delta=None,prem=None):
    """sp = Nifty seconds from 09:15:00, i = signal second, P = option seconds same clock"""
    a=max(0,i-2700); w=sp[a:i+1]; th=a+int(np.nanargmax(w)); tl=a+int(np.nanargmin(w)); hi,lo=sp[th],sp[tl]; d=1 if th>tl else -1
    e,o=(th,tl) if d>0 else (tl,th); R=hi-lo; x=sp[i]; f=(sp[e]-x)*d/R; imp=max((e-o)/60,1/60); pul=max((i-e)/60,1/60)
    m=sp[o:e+1][::60]; m=np.r_[m,sp[e]]; path=np.abs(np.diff(m)).sum()
    dayx=np.nanmax(sp[:i+1]) if d>0 else np.nanmin(sp[:i+1])
    r=dict(d=d,R=R,f=f,imp=imp,pul=pul,ratio=f*imp/pul,eff=R/max(path,R),dayext=bool(abs(dayx-sp[e])<.5),
      fall60=d*(x-sp[max(0,i-60)]),fall300=d*(x-sp[max(0,i-300)]),ext=int(e),org=int(o))
    b=sp[max(0,i-1800):i+1][::60]; r['sig']=float(np.sqrt(np.mean(np.diff(b)**2))) if len(b)>5 else np.nan
    # did Nifty bounce at all in the last 20 s
    r['turn']=d*(x-(np.nanmin(sp[max(e,i-300):i+1]) if d>0 else np.nanmax(sp[max(e,i-300):i+1])))
    q=np.flatnonzero((sp[o:e+1]-x)*d<=0); r['dear_lvl']=np.nan
    if P is not None and len(q):
        c=o+int(q[-1]); p0=P[c]; p1=P[i]
        if p0>0 and p1>0: r['dear_lvl']=(p1/p0-1)*100; r['lvl_min']=(i-c)/60
        pe=np.nanmax(P[o:e+61]) if e+61<=len(P) else np.nan
        r['off_top']=(p1/pe-1)*100
    if delta and prem: r['stop_ratio']=.1*prem/abs(delta)/max((1-f)*R,1)
    return r
def leg(sp,ext,d,i):
    """how many separate extensions of the day's extreme in this direction (each at least 60 pts from its prior opposite point, separated by a 50 % give-back) up to ext"""
    n=0; s=sp[:ext+1][::15]; lo=s[0]; hi=s[0]; s=(s-s[0])*d; o=0.;e=0.;n=1
    for x in s:
        if x>e: e=x
        elif e-o>=60 and (e-x)>=.5*(e-o): n+=1; o=x; e=x
        elif x<o: o=x;e=x
    return n
