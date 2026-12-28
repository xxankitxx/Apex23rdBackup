"""follow-up 3: after a wide yesterday, breakout books worse and failed-break books better? two years, 46 live days, and index only 2022-24. And orbfade on the index 2022-24."""
from lib24 import *; import sqlite3; from two import rng90
r0=np.random.default_rng(10); T=live(); H=pd.read_pickle('two.pkl'); H=H[H.day.isin(X.index)]; OUT=[]
def diff(Z,bs,f,nm):
    g=Z[Z.book.isin(bs)].copy(); g['k']=g.day.map(X[f+'k']); g=g.dropna(subset=['k']); d=g.groupby(['day','k']).cost.agg(['sum','size']).reset_index(); u,v=d[d.k==1],d[d.k==0]
    if len(u)<4 or len(v)<4: return
    def b(x): i=r0.integers(0,len(x),(3000,len(x))); return x['sum'].values[i].sum(1)/x['size'].values[i].sum(1)
    q=b(u)-b(v); gg=lambda k:g[g.k==k].cost
    print(f"{nm} {'+'.join(bs)[:60]}: after wide lost {(gg(1)<=0).sum()}/{len(gg(1))} {gg(1).mean():+.2f} | after quiet lost {(gg(0)<=0).sum()}/{len(gg(0))} {gg(0).mean():+.2f} | difference {gg(1).mean()-gg(0).mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}) days {len(u)}/{len(v)}")
BR=['ch_break','sq_expand','noise_brk','spot_dc12_t12_first','adv_expand']; FA=['orbfade','rev_fbreak','fade20']
hd=sorted(H.day.unique()); h1,h2=H[H.day<hd[len(hd)//2]],H[H.day>=hd[len(hd)//2]]; T3,Te=T[T.day.isin(L.L30)],T[T.day.isin(L.E16)]
for nm,Z in (('2y first half',h1),('2y second half',h2),('30 days',T3),('early16',Te)):
    for bs in [[b] for b in BR]+[BR,FA,['random'],['random_entry'],['apex_edge'],['orb_right']]: diff(Z,bs,'Y',nm)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); S={}
for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute'"):
    m=int(ts[11:13])*60+int(ts[14:16])-555
    if 0<=m<375: S.setdefault(ts[:10],np.full((375,4),np.nan))[m]=v
ds=sorted(d for d in S if np.isfinite(S[d][:,3]).sum()>300 and d<'2026-10-17'); hist=[]; R=[]; pr=None
for d in ds:
    a=pd.DataFrame(S[d]).ffill().bfill().values; c=a[:,3]; o=a[0,0]; k=None if pr is None or len(hist)<10 else pr>np.median(hist[-20:])
    if pr is not None: hist.append(pr)
    pr=(a[:,1].max()-a[:,2].min())/o
    if k is None: continue
    last={1:-99,-1:-99}
    for m in range(16,330):
        s=1 if c[m]>a[m-10:m,1].max() else -1 if c[m]<a[m-10:m,2].min() else 0
        if s and m-last[s]>=30: last[s]=m; R.append(('10-minute break',d,k,(c[m+30]-c[m])*s/o*1e4)); 
    H0,L0=a[:15,1].max(),a[:15,2].min(); w=[m for m in range(15,150) if c[m]>H0 or c[m]<L0]
    if w and pd.Timestamp(d).dayofweek!=(3 if d<'2025-09-01' else 1):
        m=w[0]; s=-1 if c[m]>H0 else 1; mid=(H0+L0)/2; e=next((q for q in range(m+1,345) if (c[q]-mid)*s>=0 or (c[q]-c[m])*s<=-.0007*o),345); R.append(('orbfade 60 min',d,k,(c[m+60]-c[m])*s/o*1e4)); R.append(('orbfade to the middle, 17-point stop',d,k,(c[e]-c[m])*s/o*1e4))
R=pd.DataFrame(R,columns='sig day k bp'.split()); R['per']=np.where(R.day<'2024-11-14','2022-24','2024-26')
print('\nindex only, hundredths of a percent (1 = 2.4 points)')
for (p,s),g in R.groupby(['per','sig']):
    b=lambda x:x.groupby('day').bp.mean().values; u,v,w=b(g[g.k]),b(g[~g.k]),b(g); q=u[r0.integers(0,len(u),(3000,len(u)))].mean(1)-v[r0.integers(0,len(v),(3000,len(v)))].mean(1); print(p,s,f'n {len(g)} wrong way {(g.bp<=0).sum()} all days {g.bp.mean():+.2f} ({rng90(w)}) after wide {g[g.k].bp.mean():+.2f} after quiet {g[~g.k].bp.mean():+.2f} difference {u.mean()-v.mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f})')
