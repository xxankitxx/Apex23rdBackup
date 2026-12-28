"""two conductors by kind of day. usage two.py live|hist|cross"""
from lib24 import *
MODE=sys.argv[1] if len(sys.argv)>1 else ''; r0=np.random.default_rng(24); NS=int(sys.argv[2]) if len(sys.argv)>2 else 400
def load(which):
    if which=='hist': T=pd.read_pickle('two.pkl'); T=T[~T.book.isin(['random','ctl_ft_random_side','ft_40_20','spot_ft_prem10'])]; ds=sorted(T.day.unique()); ds=[d for d in ds if d in X.index and pd.notna(X.at[d,'Yk'])]
    else: T=live(); T=T[~T.book.map(isacct)&~T.book.isin(['spot_orb45','random_entry','futures_only','premium_momentum'])]; ds=list(L.ALL)
    return T,ds
def legs(T): 
    G={}
    for b,d,a,z,c in zip(T.book,T.day,T.a,T.z,np.log1p(np.clip(T.cost,-99,None)/100)): G.setdefault((b,d),[]).append((a,z,c))
    return G
def run(G,pool,d,t0):
    S=sorted((a,n,z,c) for n,b in enumerate(pool) for a,z,c in G.get((b,d),()) if a>=t0); f=-1; s=0.
    for a,n,z,c in S:
        if a>=f: s+=c; f=z
    return (np.exp(s)-1)*100
def matrix(G,C,ds,t0): return np.array([[run(G,c,d,t0) for d in ds] for c in C])
def choose(M,k,H,kinds,pairi,mode):
    """returns (one, dict kind->candidate) chosen on mask H"""
    one=M[:,H].mean(1).argmax(); w={}
    for q in kinds:
        m=H&(k==q); w[q]=(M[:,m].mean(1).argmax() if m.sum()>=3 else (one if mode!='c' else pairi))
    if mode=='c':
        g={q:M[w[q]][H&(k==q)].sum()-M[pairi][H&(k==q)].sum() for q in kinds}; b=max(g,key=g.get); w={q:(w[q] if q==b and g[b]>0 else pairi) for q in kinds}; one=pairi
    return one,w
def oos(M,k,A,kinds,pairi,mode):
    """choose on A judge on the rest and the reverse; returns old,new arrays, choices"""
    o=np.zeros(M.shape[1]); n=o.copy(); ch=[]
    for H in (A,~A):
        one,w=choose(M,k,H,kinds,pairi,mode); J=~H; o[J]=M[one][J]; n[J]=np.choose(0,[sum(M[w[q]]*(k==q) for q in kinds)])[J]; ch.append((one,w))
    return o,n,ch
def shuf(M,k,A,kinds,pairi,mode,n):
    g=[]
    for _ in range(n):
        q=k.copy()
        for H in (A,~A): q[H]=r0.permutation(k[H])
        a,b,_=oos(M,q,A,kinds,pairi,mode); g.append((b-a).mean())
    return np.array(g)
def rng90(z): m=z[r0.integers(0,len(z),(4000,len(z)))].mean(1); return f'{np.percentile(m,5):+.2f} to {np.percentile(m,95):+.2f}'
ID=dict(E='1',T='2',Y='3',G='4',R15='5',R45='5',V='6',W45='7'); OUT=[]
def one_set(which,T,ds,half,tag):
    G=legs(T); B=T[T.day.isin(ds)].groupby('book').day.nunique(); need=10 if which=='live' else 100
    if which=='live':
        Gs=pickle.load(open('groups.pkl','rb')); B=B[[g[0] for g in Gs if B.get(g[0],0)>=need]]
    bs=list(B[B>=need].index); S=[(b,) for b in bs]; top=bs
    if which=='live': top=sorted(bs,key=lambda b:-T[(T.book==b)&T.day.isin(ds)].cost.mean())[:0] or bs
    PR=('apex_edge','orb_right'); C2=[(a,b) for a in top for b in top if a!=b and (which=='hist' or len(G)<9e9)]
    if which=='live': few=[b for b in bs if (T.book==b).sum()/T[T.book==b].day.nunique()<16]; C2=[(a,b) for a in few for b in bs if a!=b]
    print(tag,len(bs),'books',bs,len(C2),'accounts of two'); MM={}
    for t0 in sorted(set(KNOWN.values())):
        if t0==60: t0=0
        MM[t0]=(matrix(G,S+[PR],ds,t0),matrix(G,C2+[PR],ds,t0))
    A=np.array(half)
    for f in FACTS:
        k=X.loc[ds][f+'k'].values.astype(float); ok=np.isfinite(k); kinds=sorted(set(k[ok])); t0=0 if KNOWN[f]<=60 else KNOWN[f]
        for mode in 'abc':
            M=MM[t0][1 if mode=='b' else 0][:,ok]; C=(C2 if mode=='b' else S)+[PR]; o,n,ch=oos(M,k[ok],A[ok],kinds,len(C)-1,mode); z=n-o; s=shuf(M,k[ok],A[ok],kinds,len(C)-1,mode,NS if mode!='b' or which=='hist' else min(NS,200)); a=A[ok]
            nm=lambda i:'>'.join(C[i]); 
            print(f"{tag} {f:4s}{mode} days {len(z)} losing {int((o<0).sum())}->{int((n<0).sum())} old {o.mean():+.2f} new {n.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) judged A/B {z[~a].mean():+.2f}/{z[a].mean():+.2f} w/o best {(z.sum()-z.max())/(len(z)-1):+.2f}, w/o 5 {(z.sum()-np.sort(z)[-5:].sum())/(len(z)-5):+.2f} shuffled labels {s.mean():+.2f}, as good {100*(s>=z.mean()).mean():.0f}% | "+' || '.join(f"one {nm(c[0])}; "+', '.join(f'{int(q)}:{nm(v)}' for q,v in c[1].items()) for c in ch),flush=True)
            dd=[d for d,x in zip(ds,ok) if x]; OUT.extend((ID[f]+' '+f,{'a':'single book','b':'two books','c':'keep pair, change one kind'}[mode]+' '+tag,'by kind',d,round(x,3),round(y,3),int(abs(x-y)>1e-9)) for d,x,y in zip(dd,o,n))
    # fixed, no choice
    P=PR; Lb='leader' if which=='hist' else 'c20_9y'; E=X.loc[ds].E.values==1; M0=lambda p,t=0:np.array([run(G,p,d,t) for d in ds]); pr=M0(P); W=X.loc[ds].W45k.values==1
    fixes=[('1 E','Leader on expiry, pair otherwise',pr,np.where(E,M0((Lb,)),pr)),('1 E','pair on expiry too but Leader first',pr,np.where(E,M0((Lb,)+P),pr)),('1 E','no trade on expiry',pr,np.where(E,0,pr)),('7 W45','one-way: Opening range, two-way: false break (from 10:00)',M0(('orb_right','rev_fbreak'),2700),np.where(W,M0(('orb_right',),2700),M0(('rev_fbreak',),2700)))]
    for i,n,o,w in fixes:
        z=w-o; print(tag,'FIXED',n,f'days {len(z)} losing {(o<0).sum()}->{(w<0).sum()} old {o.mean():+.2f} new {w.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) A/B {z[A].mean():+.2f}/{z[~A].mean():+.2f} w/o best {(z.sum()-z.max())/(len(z)-1):+.2f}'); OUT.extend((i,n+' '+tag,'fixed',d,round(x,3),round(y,3),int(abs(x-y)>1e-9)) for d,x,y in zip(ds,o,w))
def cross():
    """chosen on one period, judged on a later or earlier one"""
    T,_=load('live'); H,hd=load('hist'); H=H.replace({'book':{'leader':'c20_9y','t28_gap_normal':'t28_gap'}}); sh=[b for b in sorted(H.book.unique()) if (T[T.book==b].day.nunique()>=5)]; al=list(hd)+list(L.ALL); Z=pd.concat([H[H.book.isin(sh)],T[T.book.isin(sh)]]); Gs=pickle.load(open('groups.pkl','rb')); nE=T[T.day.isin(L.E16)].groupby('book').day.nunique(); bE=[g[0] for g in Gs if nE.get(g[0],0)>=6]
    for tag,T0,bs,ds,tr in (('chosen on 30 days, judged on early16',T,bE,list(L.ALL),set(L.L30)),('chosen on 2 years, judged on 46 live days',Z,sh,al,set(hd))):
        G=legs(T0[T0.book.isin(bs)]); C1=[(b,) for b in bs]+[('apex_edge','orb_right')]; C2=[(a,b) for a in bs for b in bs if a!=b]; print(tag,bs)
        for t0,fs in ((0,'E T Y G V'),(900,'R15'),(2700,'R45 W45')):
            for mode in 'abc':
                C=C2 if mode=='b' else C1; M=matrix(G,C,ds,t0)
                for f in fs.split():
                    k=X.loc[ds][f+'k'].values.astype(float); ok=np.isfinite(k); tq=np.array([d in tr for d in ds]); H0=tq&ok; J=~tq&ok; kinds=sorted(set(k[ok])); pi=C.index(('apex_edge','orb_right'))
                    def go(q): one,w=choose(M,q,H0,kinds,pi,mode); return M[one][J],sum(M[w[x]]*(q==x) for x in kinds)[J],one,w
                    o,n,one,w=go(k); z=n-o; s=[]
                    for _ in range(300):
                        q=k.copy(); q[H0]=r0.permutation(k[H0]); q[J]=r0.permutation(k[J]); a,b,_,_=go(q); s.append((b-a).mean())
                    nm=lambda i:'>'.join(C[i]); print(f'{f:4s}{mode} days {len(z)} losing {(o<0).sum()}->{(n<0).sum()} old {o.mean():+.2f} new {n.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) w/o best {(z.sum()-z.max())/(len(z)-1):+.2f} as good by chance {100*np.mean(np.array(s)>=z.mean()):.0f}% | one {nm(one)}; '+', '.join(f'{int(a)}:{nm(b)}' for a,b in w.items()),flush=True)
                    OUT.extend((ID[f]+' '+f,{'a':'single book','b':'two books','c':'keep pair, change one kind'}[mode]+' '+tag,'by kind',d,round(x,3),round(y,3),int(abs(x-y)>1e-9)) for d,x,y in zip(np.array(ds)[J],o,n))
def trend(which):
    """idea 8: the book by the state at each purchase"""
    T,ds=load(which); ds=ds if which=='hist' else list(L.L30); T=tag(T[T.day.isin(ds)].copy()); Gs=pickle.load(open('groups.pkl','rb')); n=T.groupby('book').day.nunique(); bs=[b for b in n.index if n[b]>=(100 if which=='hist' else 10) and (which=='hist' or b in {g[0] for g in Gs})]; T=T[T.book.isin(bs)]; A=np.array([i%2==0 for i in range(len(ds))])
    for nm,st in (('one-way 0.5',T.eff>=.5),('one-way 0.7',T.eff>=.7),('wide for the hour',T.rs>=1)):
        def go(st):
            S={q:legs(T[st==q]) for q in (False,True)}; G=legs(T); M={q:matrix(S[q],[(b,) for b in bs],ds,0) for q in S}; M1=matrix(G,[(b,) for b in bs],ds,0); o=np.zeros(len(ds)); w=o.copy(); ch=[]
            for H in (A,~A):
                one=M1[:,H].mean(1).argmax(); q0,q1=(M[q][:,H].mean(1).argmax() for q in (False,True)); GG={}
                for j in np.flatnonzero(~H):
                    d=ds[j]; o[j]=M1[one,j]; GG[('x',d)]=S[False].get((bs[q0],d),[])+S[True].get((bs[q1],d),[]); w[j]=run(GG,('x',),d,0)
                ch.append((bs[one],bs[q0],bs[q1]))
            return o,w,ch
        o,w,ch=go(st); z=w-o; s=[]
        for _ in range(12 if which=='live' else 6): s.append((lambda r:(r[1]-r[0]).mean())(go(pd.Series(r0.permutation(st.values),index=st.index))))
        print(which,'STATE',nm,f'days {len(z)} losing {(o<0).sum()}->{(w<0).sum()} old {o.mean():+.2f} new {w.mean():+.2f} gain {z.mean():+.2f} ({rng90(z)}) A/B {z[A].mean():+.2f}/{z[~A].mean():+.2f} w/o best {(z.sum()-z.max())/(len(z)-1):+.2f} random states {np.round(s,1).tolist()} one,not,yes {ch}',flush=True); OUT.extend(('8 U',nm+' '+which,'by state',d,round(x,3),round(y,3),int(abs(x-y)>1e-9)) for d,x,y in zip(ds,o,w))
if __name__=='__main__':
    if MODE=='cross': cross()
    if MODE=='ulive': trend('live')
    if MODE=='uhist': trend('hist')
    T,ds=load('hist' if MODE.startswith('hist') else 'live')
    if MODE=='live': d30=L.L30; one_set('live',T,d30,[i%2==0 for i in range(30)],'30 days odd/even')
    if MODE=='hist': one_set('hist',T,ds,[i%2==0 for i in range(len(ds))],'2y odd/even')
    if MODE=='hist2': one_set('hist',T,ds,[i<len(ds)//2 for i in range(len(ds))],'2y halves')
    pd.DataFrame(OUT,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv(f'r_{MODE}.csv',index=False)
