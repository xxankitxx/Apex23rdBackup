# rough two-year stand-in for idea 1: 1-minute Nifty move >=15 points, bought next minute's open, ATM, 12-point stop / 12-point trail on minute closes, cost 0.51
import numpy as np,pandas as pd
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
R=[]
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); c=sp[:,3]; e=EXP[d]; C={}
    def opt(k,r):
        if (k,r) not in C:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(e,float(k),r,d+" 09:15",d+" 15:30"))); C[k,r]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        return C[k,r]
    m=30; end=330 if e==d else 360
    while m<end:
        mv=c[m]-c[m-1]
        if not abs(mv)>=15: m+=1; continue
        s=1 if mv>0 else -1; tr=(c[m]-c[m-30])*s; o=opt(round(c[m]/50)*50,'call' if s>0 else 'put')
        if o is None or not o[m+1,0]>5: m+=1; continue
        b=0.; q=m+1
        while q<min(369,372):
            x=(c[q]-c[m])*s; b=max(b,x)
            if x<=(b-12 if b>=12 else -12): break
            q+=1
        R.append((d,m,s,tr,100*(o[min(q+1,374),0]/o[m+1,0]-1)-COST)); m=q+1
T=pd.DataFrame(R,columns='day m s trd cost'.split()); T.to_csv('two.csv',index=False); D=sorted(T.day.unique()); H=set(D[:len(D)//2]); rng=np.random.default_rng(1)
print('days',len(D),'trades',len(T))
def st(x): return 'n %5d lost %4.1f%% avg %+.2f no best20 %+.2f'%(len(x),100*(x.cost<=0).mean(),x.cost.mean(),(x.cost.sum()-x.cost.nlargest(20).sum())/(len(x)-20))
for nm,g in (('all',T),('half 1',T[T.day.isin(H)]),('half 2',T[~T.day.isin(H)]),('move>=20',None)):
    if g is None: continue
    print(nm,st(g)); 
    for th in (0,20,40): 
        k=g[g.trd>=th]; z=g[g.trd<th]; dd=[]
        for _ in range(500):
            q=rng.integers(0,len(g),len(g)); gg=g.iloc[q] if 0 else None; break
        print(f'   with >={th}: ',st(k),'| dropped',st(z))
