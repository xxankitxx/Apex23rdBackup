"""follow-up on idea 4 (written after seeing that the two failed-break books liked large opening gaps over two years): 1 the live trades 2 random and opposite controls 3 index-only check on Nov 2022 to Nov 2024, sessions nobody used"""
from lib24 import *; import sqlite3; from two import load,legs,run,rng90
r0=np.random.default_rng(8); OUT=[]
def ln(v,n=''): v=np.asarray(v,float); return f'{n} trades {len(v)} lost {(v<=0).sum()} avg {v.mean():+.2f}' if len(v) else n+' none'
T=live(); H=pd.read_pickle('two.pkl'); H=H[H.day.isin(X.index)]
for nm,Z in (('2y',H),('live 46',T)):
    for b in ('orbfade','rev_fbreak','fade20','fade_switch','n02_relax','apex_edge','orb_right','random','random_entry','fade12'):
        g=Z[Z.book==b]; k=g.day.map(X.Gk); 
        if len(g): print(nm,b,ln(g[k==0].cost,'small gap'),'|',ln(g[k==1].cost,'large gap'), '| by half (2y) large', [round(x.cost.mean(),2) for x in (g[(k==1)&(g.day<'2025-10-31')],g[(k==1)&(g.day>='2025-10-31')]) if len(x)])
# accounts: pair; pair plus failed-break books every day; only on large-gap days; only on small-gap days
PR=('apex_edge','orb_right'); FB=('orbfade','rev_fbreak')
for nm,Z,ds in (('2y',H,[d for d in sorted(H.day.unique()) if pd.notna(X.at[d,'Gk'])]),('30 days',T,L.L30),('early16',T,L.E16)):
    G=legs(Z[Z.book.isin(PR+FB)]); P=np.array([run(G,PR,d,0) for d in ds]); Q=np.array([run(G,PR+FB,d,0) for d in ds]); g=X.loc[ds].Gk.values==1; A=np.arange(len(ds))%2==0
    for t,w in (('failed-break books added every day',Q),('added on large-gap days',np.where(g,Q,P)),('added on small-gap days',np.where(g,P,Q))):
        z=w-P; s=np.array([np.where(r0.permutation(g if 'small' not in t else ~g),Q-P,0).mean() for _ in range(2000)]); print(f'{nm} {t}: losing days {(P<=0).sum()}->{(w<=0).sum()} of {len(ds)} day {P.mean():+.2f}->{w.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) odd/even {z[A].mean():+.2f}/{z[~A].mean():+.2f} halves {z[:len(z)//2].mean():+.2f}/{z[len(z)//2:].mean():+.2f} w/o best {(z.sum()-z.max())/(len(z)-1):+.2f} changed days {(z!=0).sum()} | same number of days at random as good {100*(s>=z.mean()).mean():.0f}%')
        OUT.extend(('4 G follow-up',t+' '+nm,'pair + orbfade + rev_fbreak',d,round(a,3),round(b,3),int(abs(a-b)>1e-9)) for d,a,b in zip(ds,P,w))
pd.DataFrame(OUT,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('r_gap.csv',index=False)
# index only
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); S={}
for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute'"):
    m=int(ts[11:13])*60+int(ts[14:16])-555
    if 0<=m<375: S.setdefault(ts[:10],np.full((375,4),np.nan))[m]=v
ds=sorted(d for d in S if np.isfinite(S[d][:,3]).sum()>300 and d<'2026-10-17'); gp={}; pc=None; hist=[]; R=[]
for d in ds:
    a=pd.DataFrame(S[d]).ffill().bfill().values; c=a[:,3]; o=a[0,0]
    if pc: 
        g=abs(o/pc-1)*100; k=(g>np.median(hist[-20:])) if len(hist)>=10 else None; hist.append(g)
    else: k=None
    pg=np.sign(o-pc) if pc else 0; pc=c[-1]
    if k is None: continue
    thu=pd.Timestamp(d).dayofweek==(3 if d<'2025-09-01' else 1)
    if thu: continue
    H0,L0=a[:15,1].max(),a[:15,2].min(); w=[m for m in range(15,150) if c[m]>H0 or c[m]<L0]
    if w: m=w[0]; s=-1 if c[m]>H0 else 1; [R.append(('orbfade',d,k,h,(c[min(m+h,374)]-c[m])*s/o*1e4,s*pg)) for h in (30,60)]
    for sg in (1,-1):
        x=c*sg; lv=x[0]; li=0; ep=None; bz=0; sc=o/24000
        for m in range(1,316):
            if ep is None and x[m]>lv and m-li>=20: ep=[lv,m,x[m]]
            elif ep is not None:
                ep[2]=max(ep[2],x[m])
                if m-ep[1]>15 or ep[2]-ep[0]>30*sc: ep=None
                elif x[m]<=ep[0]-3*sc:
                    if ep[2]-ep[0]>=3*sc and m>=45 and m>=bz: [R.append(('rev_fbreak',d,k,h,(c[min(m+h,374)]-c[m])*-sg/o*1e4,-sg*pg)) for h in (30,60)]; bz=m+40
                    ep=None
            if x[m]>lv: lv,li=x[m],m
R=pd.DataFrame(R,columns='book day big hold bp side'.split()); R['per']=np.where(R.day<'2024-11-14','2022-24 (never used)','2024-26')
print('\nIndex only, move in the bought direction, hundredths of a percent (1 = about 2.4 Nifty points)')
for (p,b,h),g in R.groupby(['per','book','hold']):
    u,v=[x.groupby('day').bp.mean() for x in (g[g.big],g[~g.big])]; q=u.values[r0.integers(0,len(u),(4000,len(u)))].mean(1)-v.values[r0.integers(0,len(v),(4000,len(v)))].mean(1); print(p,b,h,'min',ln(g[g.big].bp,'large gap'),'|',ln(g[~g.big].bp,'small gap'),f'| difference {u.mean()-v.mean():+.1f} ({np.percentile(q,5):+.1f} to {np.percentile(q,95):+.1f})')
