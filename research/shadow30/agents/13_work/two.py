"""Two years of real minute bars. Stand-in for the momentum books (s01_ctl_cash, s01_ctl_sfut, p02_ctl_mom): Nifty moves X points inside one minute,
buy the at-the-money option of that side at the next minute's open, sell 5/15/30 min later (or at -15 %). One at a time. Also with the 5/15/30-min trend filter.
Coin = the same minutes, side chosen at random."""
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
import numpy as np,pandas as pd,sys
rng=np.random.default_rng(1); R=[]
for d in days:
    if d not in EXP: continue
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); c=sp[:,3]; mv=np.r_[0,np.diff(c)]; hit=[m for m in range(5,340) if abs(mv[m])>=15]
    if not hit: continue
    C={}
    def opt(k,r):
        if (k,r) not in C:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(k),r,d+" 09:15",d+" 15:30"))); C[(k,r)]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        return C[(k,r)]
    for th in(15,20,30):
        for H in(5,15,30):
            for co in(0,1):
                free=-1
                for m in hit:
                    if abs(mv[m])<th or m<free or m+1+H>=370: continue
                    s=1 if mv[m]>0 else -1
                    if co: s=int(rng.choice([1,-1]))
                    o=opt(round(c[m]/50)*50,'call' if s>0 else 'put')
                    if o is None or not o[m+1,0]>5: continue
                    e=o[m+1,0]; L=o[m+1:m+1+H,2]; q=np.flatnonzero(L<=e*.85); x=-15. if len(q) else 100*(o[m+1+H,0]/e-1); free=m+1+H
                    R.append((d,th,H,co,x-.51,*[(c[m]-c[m-t])*s if m>=t else np.nan for t in(5,15,30)],EXP[d]==d))
r=pd.DataFrame(R,columns='day th H coin net tr5 tr15 tr30 exp'.split()); r.to_pickle('two.pkl')
def line(v):
    g=v.groupby('day').net.agg(['sum','size']); s,n=g['sum'].values,g['size'].values; m=[(lambda i:s[i].sum()/n[i].sum())(rng.integers(0,len(s),len(s))) for _ in range(1500)]; h=len(s)//2
    return '%5d trades %3d days net %+.2f (%+.2f to %+.2f) before costs %+.2f | halves %+.2f %+.2f'%(len(v),len(s),v.net.mean(),*np.percentile(m,[5,95]),v.net.mean()+.51,s[:h].sum()/n[:h].sum(),s[h:].sum()/n[h:].sum())
for (th,H,co),v in r.groupby(['th','H','coin']):
    print(th,H,'COIN ' if co else 'burst',line(v))
for H in(5,15,30):
    v=r[(r.th==20)&(r.H==H)&(r.coin==0)]
    for t in(5,15,30): print('20 pt, hold',H,'trend',t,'with',line(v[v[f'tr{t}']>0]) if t>5 else '', '| against',line(v[v[f'tr{t}']<=0]) if (v[f'tr{t}']<=0).sum()>30 else 'few')
print('expiry',r[(r.coin==0)].groupby(['th','H','exp']).net.agg(['size','mean']).round(2).unstack().to_string())
