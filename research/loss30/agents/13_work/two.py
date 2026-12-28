import sys
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
import numpy as np,pandas as pd,time
"""Stand-ins, two years of minute bars. A: option up n % in one minute (nearest strike), buy next open, +/-5 %, 5 min. B: Nifty moves 15/20/30 points in a minute, buy that side, +/-8, 10, 15 %, 10 min. Both-touched minute: stop first and target first."""
rng=np.random.default_rng(1); R=[]; t0=time.time(); half=int(sys.argv[1]); 
for d in days[half::2]:
    if d not in EXP: continue
    if time.time()-t0>215: print('cut at',d); break
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); c=sp[:,3]; lo,hi=round(np.nanmin(c)/50)*50,round(np.nanmax(c)/50)*50; O={}
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and strike between ? and ? and ts between ? and ?",(EXP[d],lo,hi,d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((k,r),np.full((NB,4),np.nan))[m]=v
    O={k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}
    def go(o,m,p,H):
        e=o[m+1,0]; h=o[m+1:m+1+H,1]>=e*(1+p/100); l=o[m+1:m+1+H,2]<=e*(1-p/100); a=np.argmax(h) if h.any() else 999; b=np.argmax(l) if l.any() else 999
        if a==b==999: x=100*(o[m+1+H,0]/e-1); return x,x,H
        return (-p if b<=a else p),(p if a<=b else -p),min(a,b)
    for r,s in(('call',1),('put',-1)):
        for n in(4,6,8):
            free=0
            for m in range(5,345):
                if m<free: continue
                o=O.get((float(round(c[m]/50)*50),r))
                if o is None or not o[m+1,0]>5 or not o[m-1,3]>5 or (o[m,3]/o[m-1,3]-1)*100<n: continue
                x,y,q=go(o,m,5,5); R.append((d,'burst',n,5,x-.51,y-.51,EXP[d]==d)); free=m+q+2
        for n in(15,20,30):
            for p in(8,10,15):
                free=0
                for m in range(5,340):
                    if m<free or (c[m]-c[m-1])*s<n: continue
                    o=O.get((float(round(c[m]/50)*50),r))
                    if o is None or not o[m+1,0]>5: continue
                    x,y,q=go(o,m,p,10); R.append((d,'index',n,p,x-.51,y-.51,EXP[d]==d)); free=m+q+2
r=pd.DataFrame(R,columns='day kind n p stopfirst targetfirst exp'.split()); r.to_pickle(f'two{half}.pkl'); print(len(r),r.day.nunique())
