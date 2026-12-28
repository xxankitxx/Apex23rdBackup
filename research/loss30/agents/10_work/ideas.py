import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, numpy as np, pandas as pd, functools
W='D:/ApexOptions/research/loss30/agents/10_work/'; F=pd.read_pickle(W+'ev.pkl'); RNG=np.random.default_rng(10)
L30,E16=list(L.L30),list(L.E16); BK={'S4':'m1.5_s0.4','S5':'m2.0_s0.5','NV':'m2.0_s0.5_novol','FO':'futures_only','RE':'random_entry'}
@functools.lru_cache(None)
def tape(d):
    with np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz') as z:
        f=pd.Series(z['fmid']).ffill(limit=10).values; w=pd.Series(z['fwd']).ffill(limit=10).values
        return dict(K=[int(k) for k in z['K']],f=f,w=w,o=z['opt'],t0=int(z['t_open']))
def play(D,k,c,s,i,stop=12.,f0=None,tv=None,limit=None):
    """buy at the ask (or at `limit`) at second i, futures stop/12-point trail, sold at the bid one second after"""
    if k not in D['K'] or i>=22000: return None
    q=D['o'][:,D['K'].index(k),c]; f=D['f']; e=q[i,1] if limit is None else limit; f0=f[i] if f0 is None else f0
    if not(e>0 and np.isfinite(f0)): return None
    last=min(22200,len(f)-2); x=(f[i+1:last]-f0)*s; ok=np.isfinite(x); b=np.maximum(np.maximum.accumulate(np.where(ok,x,-1e9)),0.)
    h=np.flatnonzero(ok&(x<=np.where(b>=12,b-12,-stop))); j=i+1+h[0] if len(h) else last
    if tv is not None and max(tv,i+1)<j: j=max(tv,i+1)
    m=j+1
    while m<len(f)-1 and not q[m,0]>0: m+=1
    p=(q[m,0]/e-1)*100-.3
    return (p,m) if p>-97 else None
def dl(x,ds):
    if not len(x): return pd.Series(0.,index=ds)
    k=pd.Categorical(x.day,categories=ds).codes; ok=k>=0; return pd.Series((np.exp(np.bincount(k[ok],np.log1p(x.cost.values[ok]/100),len(ds)))-1)*100,index=ds)
RULES=[];OUT=[]
def add(idea,st,bk,old,new,chg,filt=False,note=''):
    r=dict(idea=idea,set=st,book=bk)
    for p,ds in(('',L30),('e_',E16)):
        o,n=old[old.day.isin(ds)],new[new.day.isin(ds)]; a,b=dl(o,ds),dl(n,ds); z=(b-a).values; c=chg[chg.isin(ds)]; k=c.value_counts()
        for d in ds: RULES.append((idea,st,bk,d,round(a[d],3),round(b[d],3),int(k.get(d,0))))
        r.update({p+'n0':len(o),p+'lost0':int((o.cost<=0).sum()),p+'avg0':o.cost.mean(),p+'n1':len(n),p+'lost1':int((n.cost<=0).sum()),p+'avg1':n.cost.mean() if len(n) else np.nan,p+'chg':len(c),p+'gain':z.mean()})
        if not p:
            m=z[RNG.integers(0,len(z),(2000,len(z)))].mean(1); r.update(cd=c.nunique(),odd=z[::2].mean(),even=z[1::2].mean(),lo=np.percentile(m,5),hi=np.percentile(m,95),wobest=(z.sum()-z.max())/(len(z)-1),ld0=int((a[a.index.isin(o.day)]<=0).sum()),ld1=int((b[b.index.isin(n.day)]<=0).sum()))
        if filt:
            dr=o[~o.index.isin(n.index)]; r[p+'cutL']=int((dr.cost<=0).sum()); r[p+'cutW']=int((dr.cost>0).sum()); r[p+'dropavg']=dr.cost.mean() if len(dr) else np.nan
            if len(dr) and not p:
                g=[(dl(o.iloc[RNG.permutation(len(o))[len(dr):]],ds)-a).mean() for _ in range(200)]; r['beats_rand']=np.mean(z.mean()>np.array(g))
    r['note']=note; OUT.append(r)
T={k:F[F.book==b].sort_values(['day','t_in']) for k,b in BK.items()}
def main():
    for k,x in T.items():
        for st in(3,5,7): n=x[~(x.over60>=st)]; add('A overpaid',st,k,x,n,x[x.over60>=st].day,True)
        for st in(4,6,8): m=(x.f15-x.fw15)>=st; add('B futures alone',st,k,x,x[~m],x[m].day,True)
        for st in(0,5,10): m=x.brk30>=st; add('C real break',st,k,x,x[m],x[~m].day,True)
        base=[];V={('D',s):[] for s in(1,2,3)}|{('E',s):[] for s in(6,8,10)}|{('F',s):[] for s in(-1,1,2)}
        for r in x.itertuples():
            D=tape(r.day); i=int(r.t_in)-D['t0']; c=0 if r.rr=='CE' else 1; s=int(r.dir); K=int(r.strike); tv=int(r.t_out)-D['t0']-1 if 'VOID' in str(r.reason) else None
            b=play(D,K,c,s,i,12.,r.fut_in,tv)
            if b is None: continue
            row=lambda p:dict(ix=r.Index,day=r.day,t_in=r.t_in,cost=p[0],j=p[1]); base.append(row(b))
            for st in(6,8,10): V['E',st].append(row(play(D,K,c,s,i,st,r.fut_in,tv)))
            for st in(-1,1,2):
                p=play(D,K-s*50*st,c,s,i,12.,r.fut_in,tv); V['F',st].append(row(p) if p else row(b))
            q=D['o'][:,D['K'].index(K),c]
            for st in(1,2,3):
                lim=q[i,1]*(1-st/100); h=np.flatnonzero(q[i+1:i+61,1]<=lim)
                if len(h):
                    # the position's own stop is still counted from the first futures price, exits only after the fill
                    p=play(D,K,c,s,i+1+h[0],12.,None,tv,limit=lim)
                    if p: V['D',st].append(row(p))
        mk=lambda l:pd.DataFrame(l,columns=['ix','day','t_in','cost','j']).set_index('ix'); B=mk(base)
        print(k,'recorded',round(x.cost.mean(),2),'rebuilt',round(B.cost.mean(),2),'corr',round(np.corrcoef(B.cost,x.cost.loc[B.index])[0,1],3),len(x),len(B))
        for (i,st),l in V.items():
            N=mk(l); nm=dict(D='D cheaper order',E='E smaller first stop',F='F other strike')[i]
            if i=='D':
                u=B.loc[~B.index.isin(N.index)]; f=B.loc[N.index]; add(nm,st,k,B,N,B.day,False,f'missed {len(u)}: they made {u.cost.mean():.2f}; filled {len(f)}: at once {f.cost.mean():.2f}, cheaper {N.cost.mean():.2f}; missed winners>10%: {(u.cost>10).sum()} of {(B.cost>10).sum()}')
            else:
                o=B.loc[N.index]; ch=(o.cost-N.cost).abs()>.01; add(nm,st,k,B,N,o[ch].day,False,f'losers to winners {((o.cost<=0)&(N.cost>0)).sum()}, winners to losers {((o.cost>0)&(N.cost<=0)).sum()}')
    # G: other side
    x=T['FO']; g=[]
    for r in x.itertuples():
        D=tape(r.day); i=int(r.t_in)-D['t0']; s=-int(r.dir); sp=D['w'][i]; c=0 if s>0 else 1
        if not np.isfinite(sp): continue
        p=play(D,int(round(sp/50)*50)-s*50,c,s,i)
        if p: g.append(dict(day=r.day,t_in=r.t_in,cost=p[0],gap=r.f15-r.fw15))
    G=pd.DataFrame(g); E0=G.iloc[:0]
    for st in(-99,4,6,8): n=G[G.gap>=st]; add('G fade book' if st>0 else 'G control: other side of every push',st,'new',E0,n,n.day)
    # H: earlier push
    for st in(8,10,12,15,'rand10'):
        l=[]
        for d in L30+E16:
            D=tape(d); f,w=D['f'],D['w']; n=len(f); a=np.full(n,np.nan); a[15:]=f[15:]-f[:-15]; t=np.full(n,np.nan); t[1800:]=f[1800:]-f[:-1800]; free=1800
            if st=='rand10': todo=[(x['i'],x['s']) for x in H10 if x['day']==d]; todo=sorted((int(RNG.integers(1800,21600)),s) for _,s in todo); 
            else: todo=[(int(i),int(np.sign(a[i]))) for i in np.flatnonzero((np.abs(a)>=st)&(t*np.sign(a)>=20)) if 1800<=i<21600]
            for i,s in todo:
                if i<free or not np.isfinite(w[i]): continue
                p=play(D,int(round(w[i]/50)*50)-s*50,0 if s>0 else 1,s,i+1)
                if p: l.append(dict(day=d,t_in=D['t0']+i,cost=p[0],i=i,s=s)); free=p[1]+60
        n=pd.DataFrame(l); 
        if st==10: globals()['H10']=l
        add('H earlier book',st,'new',n.iloc[:0],n,n.day)
    pd.DataFrame(RULES,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(W+'rules.csv',index=False)
    O=pd.DataFrame(OUT); O.to_csv(W+'ideas_out.csv',index=False); pd.set_option('display.width',330); pd.set_option('display.max_columns',60); pd.set_option('display.max_rows',300)
    print(O.drop(columns='note').round(2).to_string()); print(O[O.note!=''][['idea','set','book','note']].to_string(max_colwidth=170))
if __name__=='__main__': main()
