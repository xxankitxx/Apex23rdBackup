"""Rebuild the 45-min window each second with own code; compare every pullback entry (distinct by day+origin+ext+dir+trigger)."""
import sys,pickle,re,numpy as np,pandas as pd
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
from numpy.lib.stride_tricks import sliding_window_view as W
S0=900 # 09:15:00
def rebuild(day,sp=None):
    sp=B.day(day).spot.astype(float).copy() if sp is None else sp
    n=len(sp); x=sp.copy(); x[:S0]=np.nan
    hi=np.full(n,np.nan);lo=hi.copy();th=np.full(n,-1);tl=th.copy();pbx=hi.copy()
    for i in range(S0+1,min(n,22800)):
        a=max(S0,i-2700); w=x[a:i+1]
        if np.isnan(w).any():
            if np.isnan(w).all(): continue
        h=np.nanargmax(w); l=np.nanargmin(w); hi[i]=w[h]; lo[i]=w[l]; th[i]=a+h; tl[i]=a+l   # earliest max / min
        e=max(h,l); pbx[i]=np.nanmin(w[e:]) if h>l else np.nanmax(w[e:])
    d=np.where(th>tl,1,np.where(tl>th,-1,0)); return dict(sp=x,hi=hi,lo=lo,th=th,tl=tl,d=d,pbx=pbx,rng=hi-lo,ext=np.where(d>0,hi,lo),org=np.where(d>0,lo,hi),et=np.maximum(th,tl))
def f_(r,i): 
    f=(r['ext'][i]-r['sp'][i])*r['d'][i]/r['rng'][i]; fm=(r['ext'][i]-r['pbx'][i])*r['d'][i]/r['rng'][i]; return f,fm
def met(r,i):
    if r['d'][i]==0 or not r['rng'][i]>=60: return False
    f,fm=f_(r,i); return i-r['et'][i]>=30 and fm<=.80 and .5<=f<=.78
if __name__=='__main__':
    T=[t for t in pickle.load(open('tr.pkl','rb')) if t['pb'] and t['ep_type']=='SPOT-PULLBACK' and t['book']!='t28_fwd']
    print('pullback rows',len(T),'days',len({t['day'] for t in T}))
    out=[];R={}
    for t in T:
        if t['day'] not in B.days(): continue
        if t['day'] not in R: R={t['day']:rebuild(t['day'])} ; base=B.day(t['day']).base
        r=R[t['day']]; tt=t['trigger_t'] or t['t_in']; i=int(tt-base); p=t['pb']; d=1 if t['rr']=='CE' else -1
        cand=[j for j in range(i-3,i+4) if met(r,j) and r['d'][j]==d]
        k=min(range(i-3,i+4),key=lambda j:abs(r['org'][j]-p['origin'])+abs(r['ext'][j]-p['ext_px']) if r['d'][j]==p['d'] else 1e9)
        # how long before was the condition first met for this same extreme
        j=i
        while j>S0 and not (r['et'][j]>i): 
            if r['et'][j]!=r['et'][i] or r['d'][j]!=r['d'][i]: break
            j-=1
        first=next((q for q in range(j+1,i+4) if met(r,q)),None)
        f,fm=f_(r,i)
        out.append(dict(day=t['day'],book=t['book'],rr=t['rr'],strike=t['strike'],trig=i,wait=round(t['t_in']-tt,1),dirok=p['d']==d,ok=bool(cand),org=p['origin'],ext=p['ext_px'],rng=p['rng'],f=p['f'],r_org=r['org'][k],r_ext=r['ext'][k],r_d=int(r['d'][i]),r_f=round(f,3),r_fm=round(fm,3),d_org=p['origin']-r['org'][k],d_ext=p['ext_px']-r['ext'][k],late=None if first is None else i-first,spot_in=t['spot_in'],r_sp=r['sp'][i],ret=t['ret_pct']))
    o=pd.DataFrame(out); o.to_pickle('pb.pkl'); hm=lambda s:f"{9+s//3600:02d}:{s%3600//60:02d}:{s%60:02d}"
    o['time']=o.trig.map(hm)
    u=o.drop_duplicates(['day','rr','trig','org','ext']); print('distinct signals',len(u),'rebuild agrees',u.ok.sum(),'dir wrong',(~u.dirok).sum())
    print('stored vs rebuilt origin >1pt',(u.d_org.abs()>1).sum(),'ext >1',(u.d_ext.abs()>1).sum()); print(u[['d_org','d_ext']].abs().describe().T)
    print('late',u.late.describe(), (u.late>5).sum())
    pd.set_option('display.width',250); pd.set_option('display.max_columns',40); pd.set_option('display.max_rows',300)
    c='day time rr org ext rng f r_org r_ext r_d r_f r_fm d_org d_ext late ok ret'.split()
    bad=u[(~u.ok)|(u.d_org.abs()>1)|(u.d_ext.abs()>1)|(u.late>5)|u.late.isna()]; print(bad.groupby(['day','time','rr']).first().reset_index()[c].round(2).to_string())
