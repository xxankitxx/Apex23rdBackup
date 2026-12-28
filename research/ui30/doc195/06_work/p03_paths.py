"""My own path measures for every row, from the document's wording (section 1). Run: p03_paths.py first last (day numbers)."""
import hdr, sys, time, math, pickle, numpy as np, pandas as pd
A,Z=int(sys.argv[1]),int(sys.argv[2]); t0=time.time();c0=time.process_time()
T=pd.read_pickle('T.pkl.gz'); T['day']=T.day.astype(str); T['key']=T.key.astype(str); T['book']=T.book.astype(str)
days=sorted(T.day.unique())[A:Z]; out=[]
def fee(value,q,day,buy):                                       # the document's words: 1.18 x (20 x slices + 0.0003563 x leg) + 0.00003 buy or 0.0015 sell
    n=-(-q//(3510 if day<'2026-11-02' else 1755)); return 1.18*(20*n+.0003563*value)+value*(.00003 if buy else .0015)
for day in days:
    g=T[T.day==day]
    z=np.load(f'D:/ApexOptions/research/books25dec/px/{day}.npz',allow_pickle=False)
    keys=[str(k) for k in z['keys']]; a=z['a']; age=z['age']; base=int(z['base']); ix={k:i for i,k in enumerate(keys)}
    ok={}
    for r in g.itertuples():
        k=ix.get(r.key); o={'i':r.Index}
        ti=r.t_in; to=r.t_out if r.t_out==r.t_out else ti+r.hold_s
        p=r.paid_per_unit; s=r.sold_per_unit; q=int(r.qty); tf=r.true_fill=='True'
        o['res']=r.net_rs if tf else (s-p)*q-fee(p*q,q,day,True)-fee(s*q,q,day,False); o['basis']='net' if tf else 'proxy'
        if k is None: o['st']='no contract'; out.append(o); continue
        if k not in ok:
            m=np.round(a[k].astype(np.float64),2); b,bq,c,cq=m[:,1],m[:,2],m[:,3],m[:,4]
            with np.errstate(invalid='ignore'): e=(age[k]==0)&(b>0)&(c>=b)&(bq>0)&(cq>0)&(c<=1.05*b)
            ok[k]=(m,np.flatnonzero(e))
        m,E=ok[k]; i=int(math.floor(ti))-base; j=int(math.floor(to))-base
        x=E[(np.searchsorted(E,i,'right')):(np.searchsorted(E,j,'left'))]           # strictly between the two seconds
        o['i0']=i;o['j0']=j; o['inside']=max(0,j-i-1)
        # what docs/192 and 193 used: ask of the buying second, bid of the selling second, 0.30 % charges, best bid of any age
        N=m.shape[0]
        if 0<=i<N and 0<=j<N:
            o['real']=(m[j,1]/m[i,3]-1)*100-.30 if m[i,3]>0 else np.nan
            with np.errstate(all='ignore'): seg=m[i:j+1,1]; o['peak192']=(np.nanmax(seg)/r.entry-1)*100 if np.isfinite(seg).any() else np.nan
        o['align']=(m[i,0]/p-1)*100 if 0<=i<N else np.nan
        if not len(x): o['st']='no second inside' if j<=i+1 else 'no quote'; out.append(o); continue
        o['st']='seen'; b=m[x,1]; net=(b-p)*q-np.array(fee(p*q,q,day,True))-fee(b*q,q,day,False)
        full=m[x,2]>=q; w=x+base+1-ti
        o['share']=len(x)/o['inside']; o['gapmax']=int(max(np.diff(np.concatenate(([i],x,[j])))))-1; o['first_s']=w[0]
        o['first_net']=net[0]; o['best_net']=net.max(); o['low_net']=net.min(); o['hi']=(b.max()/p-1)*100; o['lo']=(b.min()/p-1)*100
        o['nfull']=int(full.sum()); o['best_net_full']=net[full].max() if full.any() else np.nan
        early=w<=60; sz=m[x,4]>=q; y=early&sz; o['ask60']=m[x,3][y].min() if y.any() else np.nan
        out.append(o)
    print(day,len(g),f'cpu {time.process_time()-c0:.0f}s wall {time.time()-t0:.0f}s',flush=True)
pd.DataFrame(out).set_index('i').to_pickle(f'paths_{A:02d}_{Z:02d}.pkl.gz')
