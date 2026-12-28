# two years, minute bars: a 1-minute Nifty move of 15+ points, bought at the next minute's open, 12-point stop and trail on minute closes, 0.51 % costs
import numpy as np,pandas as pd,sys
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
    def sell(m,s,stop):
        b=0.; q=m+1
        while q<369:
            x=(c[q]-c[m])*s; b=max(b,x)
            if x<=(b-12 if b>=12 else -stop): break
            q+=1
        return min(q+1,374)
    m=31; end=330 if e==d else 360
    while m<end:
        mv=c[m]-c[m-1]
        if not abs(mv)>=15: m+=1; continue
        s=1 if mv>0 else -1; at=round(c[m]/50)*50; r='call' if s>0 else 'put'; O=[opt(at-s*50*j,r) for j in(1,0,2,3)]
        if O[0] is None or not O[0][m+1,0]>5: m+=1; continue
        w=c[m-30:m]*s; x=dict(day=d,brk=c[m]*s-w.max()); z=sell(m,s,12); pc=lambda o,t: 100*(o[t,0]/o[m+1,0]-1)-COST if o is not None and o[m+1,0]>5 else np.nan
        x['base']=pc(O[0],z); x['F-1']=pc(O[1],z); x['F1']=pc(O[2],z); x['F2']=pc(O[3],z)
        for t in(6,8,10): x[f'E{t}']=pc(O[0],sell(m,s,t))
        R.append(x); m=z
T=pd.DataFrame(R).replace([np.inf,-np.inf],np.nan); D=sorted(T.day.unique()); H=set(D[:len(D)//2]); print('days',len(D),'trades',len(T))
dy=lambda x,c:x.groupby('day')[c].apply(lambda v:((1+v.dropna()/100).prod()-1)*100).reindex(D).fillna(0)
for nm,g in(('all',T),('half1',T[T.day.isin(H)]),('half2',T[~T.day.isin(H)])):
    print(nm); 
    for c0 in('base','F-1','F1','F2','E6','E8','E10'): v=g[c0].dropna(); print('  ',c0,len(v),'lost %d (%.1f%%) avg %+.2f'%((v<=0).sum(),100*(v<=0).mean(),v.mean()))
    for t in(0,5,10): a=g[g.brk>=t].base; b=g[~(g.brk>=t)].base; print('   C',t,'kept',len(a),'lost %.1f%% %+.2f'%(100*(a<=0).mean(),a.mean()),'| dropped',len(b),'%+.2f'%b.mean())
