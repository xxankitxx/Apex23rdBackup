"""Pullback exit (+20/-10/30 min, 15:00) and generic +12/-10/300 s on each strike, live expiry & other days"""
import numpy as np,pandas as pd; pd.set_option('display.width',200)
d=pd.read_pickle('r3.pkl'); R='D:/ApexOptions/data/research/fastlab/'; out=[]; rng=np.random.default_rng(1)
sel=d[d.books.map(lambda b:'apex_edge' in b)|d.fams.map(lambda f:'pullback' in f or 'random' in f or 'council' in f or 'breakout' in f)]
def leave(o,i,tp,sl,h,end):
    a=o[i+1,1]; 
    if not a>0: return np.nan
    j1=min(i+1+h,end); m=np.nanmean(o[i+1:j1+1],1); 
    if len(m)<2: return np.nan
    e=np.nanmean(o[i+1]); z=np.flatnonzero((m>=a*(1+tp/100))|(m<=a*(1-sl/100))); j=(i+1+z[0]) if len(z) else j1
    return (o[min(j+1,len(o)-1),0]/a-1)*100-.3
for day,g in sel.groupby('day'):
    z=np.load(R+day+'.npz'); O=z['opt']; K=list(z['K']); t0=int(z['t_open']); done=set()
    for r in g.itertuples():
        i=int(r.t_in)-t0+1; q=(r.K,r.rr,i)
        fs=set(r.fams)|({'apex_edge'} if 'apex_edge' in r.books else set())
        c=0 if r.rr=='CE' else 1; sg=1-2*c; w=dict(day=day,exp=r.exp,fams=fs,odd=r.odd,rec=r.r0,d1=r[r._fields.index('d0')] if 0 else r.d0)
        for s in(-2,-1,0,1,2):
            k=r.K-50*sg*s
            if k in K:
                o=O[:,K.index(k),c].astype(float); w[f'A{s}']=leave(o,i,20,10,1800,20699); w[f'G{s}']=leave(o,i,12,10,300,20699); w[f'dd{s}']=d.at[r.Index,f'd{s}']
        out.append(w)
x=pd.DataFrame(out); x.to_pickle('own.pkl')
for v in 'AG':
    use=x['dd-1']>=.52; x[v+'x']=np.where(use&x.exp,x[v+'-1'],x[v+'0'])
def show(f,m,cols):
    y=x[x.fams.map(lambda s:f in s)&m]
    for c in cols:
        b=c[0]+'0'; q=y[y[c].notna()&y[b].notna()]; z=q[c]-q[b]; G=pd.DataFrame(dict(a=q.day,z=z)).groupby('a').z.agg(['sum','size']).to_numpy(); s=G[rng.integers(0,len(G),(3000,len(G)))].sum(1); s=s[:,0]/s[:,1]
        print(f'{f:10} {c:4} n {len(q):5} days {len(G):3} base {q[b].mean():+.2f} new {q[c].mean():+.2f} chg {z.mean():+.2f} ({np.percentile(s,2.5):+.2f} {np.percentile(s,97.5):+.2f}) lost {(q[b]<=0).sum()}->{(q[c]<=0).sum()} odd {z[q.odd==1].mean():+.2f} even {z[q.odd==0].mean():+.2f} rec {q.rec.mean():+.2f}')
for f in('apex_edge','pullback','breakout','council','random'):
    print('-- expiry'); show(f,x.exp,['A-2','A-1','Ax','A1','A2','G-1','Gx','G1']); print('-- other'); show(f,~x.exp,['A-1','A1'])
