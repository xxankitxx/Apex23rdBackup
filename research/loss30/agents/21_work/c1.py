from lib21 import *
import itertools, pickle
def build(G,books,days):
    P=[(b,) for b in books]+list(itertools.permutations(books,2)); nb=len(days); A=np.zeros((4,len(P),nb))
    T=np.zeros((len(books),nb),int)
    for i,b in enumerate(books):
        for j,d in enumerate(days): T[i,j]=len(G.get((b,d),()))
    for i,p in enumerate(P):
        for j,d in enumerate(days):
            if len(p)==2 and not T[books.index(p[1]),j]:
                A[:,i,j]=A[:,books.index(p[0]),j]; continue
            o=dayres(p,G,d); c=[x[0] for x in o]
            A[:,i,j]=comp(o),len(c),sum(x<=0 for x in c),sum(c)
    ix={b:i for i,b in enumerate(books)}
    I=np.array([[ix[p[0]],ix[p[-1]]] for p in P]); start=np.array([np.flatnonzero(T[i])[0] if T[i].any() else 9999 for i in range(len(books))])
    return P,A,T,I,start
def score(A,sel,T,I,start,MINT=15,MIND=8):
    """scores of every pool using only the days in sel (bool mask)"""
    D,N,Lo,S=[a[:,sel] for a in A]; ok=(T[:,sel].sum(1)>=MINT)&((T[:,sel]>0).sum(1)>=MIND); el=ok[I].all(1)
    dn=np.flatnonzero(sel); act=(dn[None,:]>=start[I].min(1)[:,None]); na=np.maximum(act.sum(1),1); nt=np.maximum(N.sum(1),1); tr=N>0
    c1=S.sum(1)/nt; c2=-((D<=0)&tr).sum(1)/np.maximum(tr.sum(1),1)+c1*1e-6; top=-np.sort(-D,axis=1)[:,:3].sum(1); c3=(D.sum(1)-top)/np.maximum(na-3,1)
    m=D.sum(1)/na; sd=np.sqrt(np.maximum((np.where(act,D-m[:,None],0)**2).sum(1)/np.maximum(na-1,1),1e-6)); c4=m/sd*np.sqrt(na); c5=D.sum(1)
    R=np.stack([c1,c2,c3,c4,c5]); R[:,~el]=-1e9; return R,el
NM=['C1 average trade','C2 losing days','C3 without best 3','C4 steadiness','C5 total money']
def walk(A,T,I,start,first,size,step,want,mask=None):
    nb=A.shape[2]; k=I[:,0]==I[:,1]; k=k if size==1 else ~k
    if mask is not None: k=k&mask
    ch=[]; cur=None
    for j in range(first,nb):
        if cur is None or (j-first)%step==0:
            s=np.zeros(nb,bool); s[:j]=1; R,el=score(A,s,T,I,start); q=np.where(k,R[want],-1e9); cur=int(q.argmax())
        ch.append(cur)
    return np.array(ch)
def rnd(A,T,I,start,first,size,step,n=2000,seed=0,mask=None):
    nb=A.shape[2]; r=np.random.default_rng(seed); k=I[:,0]==I[:,1]; k=k if size==1 else ~k
    if mask is not None: k=k&mask
    out=np.zeros((4,n,nb-first))
    for j in range(first,nb):
        if (j-first)%step==0:
            s=np.zeros(nb,bool); s[:j]=1; el=score(A,s,T,I,start)[1]; pool=np.flatnonzero(el&k); c=pool[r.integers(0,len(pool),n)]
        out[:,:,j-first]=A[:,c,j]
    return out
def take(A,ch,first): j=np.arange(first,first+len(ch)); return [a[ch,j] for a in A]
def full(X,rn):
    s=stats(*X); l=((rn[0]<=0)&(rn[1]>0)).sum(1); m=rn[0].mean(1); s['random_day']=round(np.median(m),2); s['random_losing_days']=int(np.median(l)); s['luck_day']=round(float((m>=s['avg_day']-1e-9).mean()),3); s['luck_losing']=round(float((l<=s['losing_days']).mean()),3)
    s['luck_grow']=round(float((np.prod(1+rn[0]/100,axis=1)>=s['growing']).mean()),3); return s
