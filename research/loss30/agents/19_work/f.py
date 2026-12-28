# readings and firing seconds for every distinct trade that was 5 % up; also for random purchases (Pullback and Leader exits)
from c import *
import datetime as dt,pickle
SET=[(1,3),(1,6),(1,10),(2,1),(2,2),(2,4),(3,0),(3,1),(3,2),(4,.5),(4,.25),(4,0),(5,3),(5,5),(5,8),(6,1),(6,2),(6,3)]
FN='tod dte0 held gain peak sp10 sp30 sp60 iv0 iv60 opp0 opp60 nb nif0 nif30 nif60 nif300 nif1800 basis hw60 bank vol imb spread prem daypos rv_iv'.split()
def lagd(x,L): r=np.full(N,np.nan); r[L:]=x[L:]-x[:-L]; return r
def prep(D):
    F=D.fs; ks=D.K.astype(float); y,m,e=map(int,D.exp.split('-')); te=calendar.timegm((y,m,e,15,30,0))-19800; D.T=np.maximum(te-(D.base+np.arange(N)),60)/(365*86400.)
    mid=.5*(D.opt[...,0]+D.opt[...,1]); st=mid[:,:,0]+mid[:,:,1]; f=np.where(np.isfinite(F),F,np.nanmedian(F)); j=np.clip(np.searchsorted(ks,f)-1,0,len(ks)-2); r=np.arange(N); u=np.clip((f-ks[j])/(ks[j+1]-ks[j]),0,1)
    s=st[r,j]*(1-u)+st[r,j+1]*u; D.iv=pd.Series(ff((s/(.7979*f*np.sqrt(D.T))).astype(float))).rolling(10,min_periods=3).mean().values
    lh=np.log(np.column_stack([ff(D.hw[:,c].astype(float)) for c in range(D.hw.shape[1])])); w=np.where(np.isfinite(lh),D.w,0); lh0=np.nan_to_num(lh)
    D.lhw=(lh0*w).sum(1)/w.sum(1); b=np.isin(D.g,['bank']); D.lbk=(lh0*w)[:,b].sum(1)/np.maximum(w[:,b].sum(1),1e-9)
    v=np.diff(ff(D.fvol.astype(float)),prepend=np.nan); cv=np.cumsum(np.nan_to_num(np.clip(v,0,None))); D.vol=np.full(N,np.nan); D.vol[30:]=(cv[30:]-cv[:-30])/30/np.maximum(cv[30:]/np.arange(30,N),1e-9)
    D.imb=pd.Series(ff((D.fbq-D.faq)/(D.fbq+D.faq))).rolling(10,min_periods=3).mean().values
    D.s={L:lagd(D.spot,L) for L in(30,60,300,1800)}; D.hw60=lagd(D.lhw,60)*D.spot; D.basis=pd.Series(D.fut-D.spot).rolling(5,min_periods=1).mean().values
    D.dhi=np.fmax.accumulate(D.spot); D.dlo=np.fmin.accumulate(D.spot); D.rv=np.sqrt(pd.Series(np.diff(D.fs,prepend=np.nan)**2).rolling(300,min_periods=100).sum().values/300*365*86400/3.84)/np.nanmedian(D.spot); D.sm={}
def sm(D,k,rr):
    if (k,rr) not in D.sm:
        b,a=q(D,k,rr),q(D,k,rr,1); D.sm[(k,rr)]=None if b is None else pd.Series(.5*(a+b)).rolling(5,min_periods=1).mean().values
    return D.sm[(k,rr)]
def one(D,k,rr,i,z,ask,cost):
    k=int(k); b=q(D,k,rr)
    if b is None or not 5<=i<N-100 or z<=i+1: return None
    z=min(z,N-3); net=100*(b/ask-1); h=np.flatnonzero(net[i+1:z]>=5)
    if not len(h): return None
    t=i+1+h[0]; I=np.arange(t,z)           # every second from the first +5 % to the second before the sale
    if len(I)<1: return None
    sg=1 if rr=='CE' else -1; o=sm(D,k,'PE' if rr=='CE' else 'CE'); m=sm(D,k,rr); n1,n2=sm(D,k-50,rr),sm(D,k+50,rr); pk=np.maximum.accumulate(net[i+1:z])[h[0]:]
    iv0=100*(D.iv[I]/D.iv[i]-1); op60=100*(o[I]/o[np.maximum(I-60,0)]-1); nif=sg*(D.spot[I]-D.spot[i]); nif60=sg*D.s[60][I]; hw=sg*D.hw60[I]; bk=sg*(D.lbk[I]-D.lbk[i])*D.spot[I]; vol=D.vol[I]
    nb=100*(m[I]/m[i]-.5*(n1[I]/n1[i]+n2[I]/n2[i])) if n1 is not None and n2 is not None else np.full(len(I),np.nan)
    nw=net[I]>=pk-1e-9; nx=net[I+1]-FEE; C={}; near=(net[I]+100)>=(pk+100)*.98
    for a,x in SET:
        c={1:lambda:iv0>=x,2:lambda:near&(op60>=x),3:lambda:(nif60>=2)&(hw<=-x),4:lambda:(nif>=5)&(bk<x*nif),5:lambda:nw&(vol>=x),6:lambda:nb>=x}[a](); j=first(c); C[(a,x)]=j if j<10**9 else -1
    S=[]
    for w in(0,30,60,120):
        if w>=len(I): break
        s=I[w]; g=net[s]; L=lambda x:net[s]-net[max(s-x,i)]
        S.append((w,nx[w],[s/60,D.dte0,s-i,g,pk[w],L(10),L(30),L(60),iv0[w],100*(D.iv[s]/D.iv[max(s-60,0)]-1),100*(o[s]/o[i]-1),op60[w],nb[w],nif[w],sg*D.s[30][s],nif60[w],sg*D.s[300][s],sg*D.s[1800][s],sg*(D.basis[s]-D.basis[i]),hw[w]-nif60[w],bk[w]-nif[w],vol[w],sg*D.imb[s],100*(q(D,k,rr,1)[s]/b[s]-1),b[s],sg*(2*(D.spot[s]-D.dlo[s])/max(D.dhi[s]-D.dlo[s],1)-1),D.rv[s]/D.iv[s]]))
    pp=b[i:z+1]/ask*100-100
    return dict(cost=cost,touch=t-i,v0=nx[0],n=len(I),fire=C,snap=S,nx=nx[::2].astype('f4') if len(nx)<14400 else nx[:14400:2].astype('f4'),nif_end=sg*(D.spot[z]-D.spot[i]),nif_top=sg*(D.spot[i+int(np.nanargmax(pp))]-D.spot[i]),iv_end=100*(D.iv[z]/D.iv[i]-1),top=i+int(np.nanargmax(pp)))
if __name__=='__main__':
    R=rows(); bk=R.groupby('trade').book.agg(lambda v:'|'.join(sorted(set(v)))); U=R[R.peak_bid>=5].drop_duplicates('trade'); rng=np.random.default_rng(5); O=[]; days=L.ALL[int(sys.argv[1])::4]
    for d in days:
        D=day(d,True); prep(D); V=U[(U.day==d)&(U.expiry==D.exp)]
        for r in V.itertuples():
            x=one(D,r.strike,r.rr,r.a,r.z,r.ask,r.cost)
            if x: x.update(day=d,src='real',trade=r.trade,books=bk[r.trade],rr=r.rr,strike=r.strike,a=r.a,z=r.z,how=r.how,reason=r.reason,dte0=D.dte0,peak=r.peak_bid); O.append(x)
        for x_ in('B20','LDR','T12'):
            for _ in range(130):
                t=int(rng.integers(300,18500)); rr='CE' if rng.random()<.5 else 'PE'; k=int(round(D.spot[t]/50)*50)-(50 if rr=='CE' else -50); s=sim(D,k,rr,t,x_)
                if s and s[1]>=5:
                    x=one(D,k,rr,t,t+s[2]+1,q(D,k,rr,1)[t],s[0])
                    if x: x.update(day=d,src='rnd'+x_,trade=-1,books='',rr=rr,strike=k,a=t,z=t+s[2]+1,how='WON' if s[0]>0 else 'UP',reason='',dte0=D.dte0,peak=s[1]); O.append(x)
    pickle.dump(O,open(W+f'f{sys.argv[1]}.pkl','wb')); print(len(O),sum(x['src']=='real' for x in O))
