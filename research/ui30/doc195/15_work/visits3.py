"""All prices of an option-day are computed in one block; verify4.py recalculates random rows plainly from the raw quotes (2,400 prices, 0 different).
One row per level visit (and per made-up level), with what the level did and what its ordinary prices did.
Usage: visits3.py <set 1|2> <first day index> <last day index>. Rules as fixed in 15.md before any outcome."""
from rebuild import *
import pickle
OFF=np.array([-4,-3.5,-3,-2.5,-2,-1.5,1.5,2,2.5,3,3.5,4]); NL,NCH=2,1            # made-up levels per side: 2 to learn the mix, 1 to check
BIT={'day':1,'swing':2,'opening':4,'prior':8}
tick=lambda z:np.round(np.round(z/TICK)*TICK,2)
def grid(o,secs):
    """per start: quotes of the next 181 seconds, where the first hole over 5 s begins, whether 90 s are covered, running low and high"""
    t=np.asarray(secs)[:,None]+np.arange(1,182); inside=t<N; t=np.minimum(t,N-1); us=o['ok'][t]&inside; off=np.arange(1,182)[None,:]
    lastu=np.maximum.accumulate(np.where(us,off,0),1); prev=np.c_[np.zeros(len(t),int),lastu[:,:-1]]; hole=us&(off-prev>5)
    stop=np.where(hole.any(1),off[0][hole.argmax(1)],999); us&=off<stop[:,None]; lastu=np.where(us,off,0).max(1); g=dict(us=us,full=lastu>=90)
    mid=o['mid'][t]; g['lo']=np.minimum.accumulate(np.where(us,mid,1e9),1)[:,:90]; g['hi']=np.maximum.accumulate(np.where(us,mid,-1e9),1)[:,:90]; g['mid']=mid; g['b']=o['b'][t]; g['a']=o['a'][t]; return g
def judge_all(o,secs,W,j,z,sg):
    """every price of an option-day in one go; the same columns as before"""
    n=len(z); R=np.zeros((n,11)); R[:,8:10]=np.nan; R[:,10]=-1; g=grid(o,secs); w=W[j]; up=sg>0
    full=g['full'][j]; R[full,0]=1; R[full,10]=0
    hit=np.empty((n,90),bool); hit[up]=g['lo'][j[up]]<=(z+w)[up][:,None]+1e-7; hit[~up]=g['hi'][j[~up]]>=(z-w)[~up][:,None]-1e-7
    k=np.flatnonzero(hit.any(1)); del_=hit[k].argmax(1)                         # position 0 = one second after the start
    if not len(k): return R
    jk=j[k]; c=np.asarray(secs)[jk]+1+del_; R[k,0]=1; R[k,1]=1; R[k,8]=sg[k]*(g['mid'][jk,del_]-z[k])/w[k]; R[k,9]=del_+1; R[k,10]=-1
    for a in range(0,len(k),4096):
        q=slice(a,a+4096); kk=k[q]; jj=jk[q]; ix=del_[q][:,None]+np.arange(91); inn=ix<181; ix=np.minimum(ix,180); inn&=g['us'][jj[:,None],ix]; bb=g['b'][jj[:,None],ix]; aa=g['a'][jj[:,None],ix]
        zk=z[kk][:,None]; u=up[kk][:,None]; w2=2*w[kk][:,None]-1e-9
        back=(np.where(u,bb-zk,zk-aa)>=w2)&inn; thru=(np.where(u,zk-aa,bb-zk)>=w2)&inn; dec=back|thru; has=dec.any(1); di=dec.argmax(1); held=back[np.arange(len(kk)),di]&has
        last=np.where(inn,np.arange(91),0).max(1); und=~has&(last>=86); R[kk,2]=has; R[kk,3]=held; R[kk,10]=np.where(has,np.where(held,1,2),np.where(und,3,-1))
    nx=o['nx'][np.minimum(c+1,N-1)]; en=np.minimum(nx,N-1); okn=nx<=c+3
    for H_,q in ((300,4),(600,6)):
        e=c+H_; gg=okn&(e<N); e=np.minimum(e,N-1); p=o['pv'][e]; gg&=(p>=e-3); p=np.maximum(p,0)
        r=np.where(sg[k]>0,100*(o['b'][p]/o['a'][en]-1),100*(1-o['a'][p]/o['b'][en]))
        R[k,q]=gg; R[k,q+1]=np.where(gg,np.clip(r,-30,30),0)
    return R
def starts(o,secs):
    """the rule of lib15.start for many seconds at once"""
    secs=np.asarray(secs); t=secs[:,None]+np.arange(-60,0); us=o['ok'][t]; ps=np.arange(-60,0)[None,:]; n=us.sum(1); any_=n>0; first=us.argmax(1)-60; last=np.where(us,ps,-999).max(1)
    good=any_&(n>=25)&(-last<=3)&(first<=-50); past=o['pv'][t-5]; inw=us&(past>=(secs-60)[:,None])&(t-past<=7); good&=inw.sum(1)>=10
    mv=np.where(inw,np.abs(o['mid'][t]-o['mid'][np.maximum(past,0)]),np.nan); out=[None]*len(secs); g=np.flatnonzero(good)
    if not len(g): return out
    md=np.nanmedian(mv[g],axis=1); jl=secs[g]+last[g]; m=o['mid'][jl]; sp=o['a'][jl]-o['b'][jl]; w=np.maximum(np.maximum(.10,sp),md); v=(m-o['mid'][secs[g]+first[g]])/w
    for i,q in enumerate(g): out[q]=(float(m[i]),float(w[i]),float(sp[i]),float(v[i]))
    return out
class Start:
    __slots__='sec m w v lv px lo hi item'.split()
def option(o,S,which,rng,pool,out,meta):
    """S = starts of one option-day; makes the rows"""
    n=len(S); M=np.array([s.m for s in S]); W=np.array([s.w for s in S]); V=np.array([s.v for s in S]); K=max(len(s.lv) for s in S); LVS=np.full((n,K),1e9)
    for i,s in enumerate(S): LVS[i,:len(s.lv)]=s.lv
    LO=np.array([-1 if s.lo is None else s.lo for s in S]); HI=np.array([1e9 if s.hi is None else s.hi for s in S])
    def ordinary(j,z):                                                          # j start index (…), z price (…)
        return (np.abs(z[...,None]-LVS[j]).min(-1)>=CLEAR*W[j]-1e-9)&(z>.5)&np.where(z<M[j],z>LO[j],z<HI[j])
    nf=NL+NCH; r_=pool[rng.integers(len(pool),size=(n,2,nf))]; SG=np.array([1,-1])[None,:,None]; fz=tick(M[:,None,None]-SG*r_*W[:,None,None]); fd=SG*(M[:,None,None]-fz)/W[:,None,None]
    fo=(fd>=1.5)&ordinary(np.broadcast_to(np.arange(n)[:,None,None],fz.shape),fz)
    I=[]                                                                        # start, side, price, distance, kinds, names, real/learn/check, age
    for j,s in enumerate(S):
        for sg,z,ks,nn,ag in s.item: I.append((j,sg,z,sg*(s.m-z)/s.w,ks,nn,0,ag))
        for q,sg in enumerate((1,-1)):
            for f in range(nf):
                if fo[j,q,f]: I.append((j,sg,fz[j,q,f],fd[j,q,f],0,0,1 if f<NL else 2,-1))
    if not I: return
    I=np.array(I,float); j=I[:,0].astype(int); sg=I[:,1]; z=I[:,2]; d=I[:,3]; typ=I[:,6]; m=len(I); row=np.arange(m)
    dk=d[:,None]+OFF; zz=tick(M[j][:,None]-sg[:,None]*dk*W[j][:,None]); dk=sg[:,None]*(M[j][:,None]-zz)/W[j][:,None]
    ok=(dk>=1.5-1e-9)&ordinary(np.broadcast_to(j[:,None],zz.shape),zz)&(np.abs(zz-z[:,None])>=CLEAR*W[j][:,None]-1e-9); used=(ok*(1<<np.arange(12))).sum(1)
    E=[np.c_[j,z,sg,row,np.zeros(m)]]; r,q=np.nonzero(ok); E.append(np.c_[j[r],zz[r,q],sg[r],r,np.where(OFF[q]<0,1,2)])
    mir=tick(2*M[j]-z); g=(typ!=1)&ordinary(j,mir); E.append(np.c_[j[g],mir[g],-sg[g],row[g],np.full(g.sum(),5)])
    if n>1:                                                                     # other moments, same side, same distance, no level there
        t=np.flatnonzero(typ!=1); ZC=tick(M[None,:]-sg[t][:,None]*d[t][:,None]*W[None,:]); J=np.broadcast_to(np.arange(n)[None,:],ZC.shape); good=np.zeros(ZC.shape,bool)
        for a in range(0,len(t),128): good[a:a+128]=ordinary(J[a:a+128],ZC[a:a+128])
        good&=(sg[t][:,None]*(M[None,:]-ZC)/W[None,:]>=1.5-1e-9); good[np.arange(len(t)),j[t]]=False
        # the plain rule asked only the bound on the price's own side of the market: identical, since the price is always on that side
        if which==2:
            dv=np.abs(V[None,:]-V[j[t]][:,None]); good&=dv<=2; dv=np.where(good,dv,np.inf); o4=np.argsort(dv,axis=1,kind='stable')[:,:4]; gg=np.take_along_axis(good,o4,1); a,b=np.nonzero(gg); c=o4[a,b]
        else: a,c=np.nonzero(good)
        E.append(np.c_[c,ZC[a,c],sg[t][a],t[a],np.full(len(a),6)])
    E=np.concatenate(E); ej=E[:,0].astype(int)
    R=judge_all(o,[s.sec for s in S],W,ej,E[:,1],E[:,2])
    er=E[:,3].astype(int); eg=E[:,4].astype(int); X=np.zeros((m,7,8)); cnt=np.zeros((m,7))
    np.add.at(X,(er,eg),R[:,:8]); np.add.at(cnt,(er,eg),1); L=np.full((m,3),np.nan); k=eg==0; L[er[k]]=R[k][:,8:11]
    q=((eg==1)|(eg==2))&(np.abs(E[:,1]-z[er])>=3*W[ej]-1e-9); np.add.at(X,(er[q],eg[q]+2),R[q][:,:8]); np.add.at(cnt,(er[q],eg[q]+2),1)
    with np.errstate(invalid='ignore'): X=X/cnt[:,:,None]
    sec=np.array([s.sec for s in S]); mt=np.broadcast_to(np.array(meta,float),(m,4))
    out['meta'].append(np.c_[mt,sec[j],sg,d,I[:,4],I[:,5],typ,W[j],V[j],z,I[:,7],used]); out['X'].append(X.astype(np.float32)); out['n'].append(cnt.astype(np.int16)); out['L'].append(L.astype(np.float32))
def prep(o):
    ok=o['ok']; i=np.arange(N); o['pv']=np.maximum.accumulate(np.where(ok,i,-1)); o['nx']=np.minimum.accumulate(np.where(ok,i,N+99)[::-1])[::-1]
def kinds(names,sec):
    ks=0
    for n in names:
        k=kind(n)
        if k=='opening' and sec<1800: ks|=16
        else: ks|=BIT[k]
    return ks
def run(which,a,b,folder='out'):
    P=pickle.load(open(H+'priors.pkl','rb')); pool=np.load(H+'pool.npy'); out=dict(meta=[],X=[],n=[],L=[]); t0=time.time(); keyname=[]
    for di in range(a,min(b,len(DAYS))):
        day=DAYS[di]; rs=rows(day)
        if which==1 and not rs: continue
        d=Day(day); rng=np.random.default_rng([195,which,di]); G={}
        if which==1:
            for r in spaced(rs): G.setdefault(r[0],[]).append(r)
        else: G={k:None for k in d.keys if '|OPT|' in k}
        PR={k:{q:min(v) for q,v in P.get((day,k),{}).items()} for k in G}; known={k:len(v) for k,v in PR.items()}
        if which==2 and di:                                                     # yesterday's own prices where the engine left no record
            z=np.load(PX+DAYS[di-1]+'.npz',allow_pickle=False); ks=[str(k) for k in z['keys']]; need=[k for k in G if known[k]<3 and k in ks]
            if need:
                A=z['a']; AG=z['age']
                for k in need:
                    LL=Lev(A[ks.index(k)][:,0],AG[ks.index(k)])
                    if LL.ok:
                        for q,v in (('hi',LL.hi[-1]),('lo',LL.lo[-1]),('close',LL.x[-1])): PR[k].setdefault(q,round(float(v),2))
                del A,AG
        for key,l in G.items():
            o=d.opt(key)
            if o is None: continue
            prep(o); S=[]; exp=int(key.split('|')[2]==day)
            if which==1: it=((int(math.floor(r[1]))-d.base,r) for r in l)
            else:
                i=d.ix[key]; LV_=Lev(d.a[i][:,0],d.age[i],PR[key])
                if not LV_.ok: continue
                it=((q,None) for q in range(1200,22500+1,180))
            it=list(it); ready=starts(o,[q for q,_ in it])
            for (sec,r),st in zip(it,ready):
                if st is None: continue
                s=Start(); s.sec=sec; s.m,s.w,sp,s.v=st; s.lo=s.hi=None
                if which==1:
                    px,sup,res=r[4],r[5],r[6]
                    if abs(s.m/px-1)>.03: continue
                    al=[x[0] for x in sup+res]+[px]
                    if len(sup)>=4: s.lo=sup[3][0]
                    if len(res)>=4: s.hi=res[3][0]
                else:
                    lvls,px=LV_.at(sec-1)
                    if px is None: continue
                    al=[float(x[0]) for x in lvls]+[px]
                    sup=sorted(((round(float(v),2),n) for v,n,_ in lvls if v<px*.999),reverse=True); res=sorted((round(float(v),2),n) for v,n,_ in lvls if v>px*1.001)
                s.lv=np.array(al,float); s.px=px; s.item=[]
                for sg,LX in ((1,sup),(-1,res)):
                    if not LX: continue
                    z=LX[0][0]
                    if sg*(s.m-z)/s.w<1.5: continue
                    nm=[x[1] for x in LX if abs(x[0]-z)<.001]; ag=-1 if which==1 else sec-min(int(x[2]) for x in lvls if abs(round(float(x[0]),2)-z)<.001 and x[1] in nm); s.item.append((sg,z,kinds(nm,sec),len(set(nm)),ag))
                S.append(s)
            if S:
                keyname.append(key); option(o,S,which,rng,pool,out,(di,len(keyname)-1,exp,(known[key] if which==2 else -1)))
            del d.c[key]
        print(day,f'{time.time()-t0:.0f}s',end=' ',flush=True); del d
    if out['meta']:
        np.savez_compressed(H+f'{folder}/v{which}_{a:02d}.npz',meta=np.concatenate(out['meta']),X=np.concatenate(out['X']),n=np.concatenate(out['n']),L=np.concatenate(out['L']),keys=np.array(keyname))
    print(f'\nset {which} days {a}-{b}: rows',sum(map(len,out['meta'])),f'{time.time()-t0:.0f}s')
if __name__=='__main__':
    f=sys.argv[4] if len(sys.argv)>4 else 'out'; os.makedirs(H+f,exist_ok=True); run(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),f)
