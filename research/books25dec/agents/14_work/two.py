import sqlite3,numpy as np,pandas as pd,pickle
src=open('D:/ApexOptions/research/live23dec/N/orb_grid.py',encoding='utf-8').read().split('RULES=')[0]; exec(src)
rng=np.random.default_rng(7); out=[]
def walk(sp,O,x,kind,day):
    m=13; last=None; n=0
    while m<330:
        c=sp[m,3]
        if kind=='brk':
            hi,lo=np.nanmax(sp[m-12:m,1]),np.nanmin(sp[m-12:m,2]); s=1 if c>hi else -1 if c<lo else 0
            if s==0 or (last and last[0]==s and (c-last[1])*s<=0): m+=1; continue
        else:
            if rng.random()>1/8: m+=1; continue
            s=1 if rng.random()<.5 else -1
        o=O.get((round(c/50)*50.,'call' if s>0 else 'put'))
        if o is None or not o[m+1,0]>5: m+=1; continue
        e=o[m+1,0]; best=c; q=m+1; px=None
        while q<344:
            if x=='A':
                best=max(best,sp[q,3]) if s>0 else min(best,sp[q,3])
                if (best-sp[q,3])*s>=12: px=o[q+1,0]; break
            else:
                best=max(best,sp[q,3]) if s>0 else min(best,sp[q,3])
                if o[q,2]<=e*.9: px=e*.9; break
                if o[q,1]>=e*1.1: px=e*1.1; break
            q+=1
        if px is None: px=o[344,3]
        out.append((day,kind,x,m+1,q+1,s,100*(px/e-1)-COST)); last=(s,best); m=q+1
for d in days:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); O={}
    lo,hi=np.nanmin(sp[:,2])-60,np.nanmax(sp[:,1])+60
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        if not lo<k<hi: continue
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: O.setdefault((float(k),r),np.full((NB,4),np.nan))[m]=v
    O={k:ff(a) for k,a in O.items() if np.isfinite(a[:,3]).sum()>200}
    for kind in('brk','coin'):
        for x in 'AB': walk(sp,O,x,kind,d)
T=pd.DataFrame(out,columns='day kind x i j s r'.split()); T.to_pickle('two.pkl')
R_=[('R1',n) for n in(5,15,30,60)]+[('R2',k) for k in(1,2,3,5,10)]+[('R4',n) for n in(5,15,30)]+[('R5',l) for l in(2,3,5)]
for (kind,x),t in T.groupby(['kind','x']):
    D=sorted(t.day.unique()); mid=D[len(D)//2]; print('\n',kind,x,'trades',len(t),'days',len(D),'per day %.1f'%(len(t)/len(D)),'average after 0.51: %+.2f, before %+.2f'%(t.r.mean(),t.r.mean()+COST))
    no=t.groupby('day').cumcount()+1; print('  by number of the day:',' '.join(f"{a}-{b} {t.r[(no>=a)&(no<=b)].mean():+.2f}({((no>=a)&(no<=b)).sum()})" for a,b in((1,1),(2,2),(3,3),(4,5),(6,10),(11,99))))
    for k,p in R_:
        keep=[]
        for d,g in t.groupby('day',sort=False):
            ls={};cnt=run=0
            for i,j,s,r in zip(g.i,g.j,g.s,g.r):
                ok={'R1':i-ls.get(s,-999)>p,'R4':i-ls.get(-s,-999)>p,'R2':cnt<p,'R5':run<p}[k]; keep.append(ok)
                if ok:
                    cnt+=1
                    if r<=0: ls[s]=j; run+=1
                    else: run=0
        m=np.array(keep); f=t.r.values; ds=t.day.values; h=ds<mid
        c=pd.DataFrame(dict(d=ds,a=f*m,b=m*1.,c=f,n=1.)).groupby('d').sum().values; q=c[rng.integers(0,len(c),(1500,len(c)))].sum(1); lo,hi=np.percentile(q[:,0]/q[:,1]-q[:,2]/q[:,3],[2.5,97.5])
        print(f"  {k} {p:3} refused {(~m).sum():5} (won {(f[~m]>0).sum()}, lost {(f[~m]<=0).sum()}) refused avg {f[~m].mean():+.2f} kept {f[m].mean():+.2f} change {f[m].mean()-f.mean():+.2f} [{lo:+.2f},{hi:+.2f}] halves {f[m&h].mean()-f[h].mean():+.2f} {f[m&~h].mean()-f[~h].mean():+.2f}")
