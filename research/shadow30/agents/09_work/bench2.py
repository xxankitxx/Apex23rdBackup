"""The same ideas on two years of real minute bars (days before 17 Oct 2026)."""
from lib import *
import pickle,glob
sp=spots(); bd=bands(sp); ds=sorted(os.path.basename(f)[:10] for f in glob.glob(C09+'/20*.npz')); al=sorted(sp); R={}; add=lambda n,r:R.setdefault(n,[]).extend(r); RC=[]; rng=np.random.default_rng(4); used=[]
def iv_sig(S,N):
    """ITM call and put against their own session average price, and the future: +1, -1, 0 at each minute close; fires once the reading has held N closes"""
    n=375; vw={}; f=S.fut; w=np.cumsum(np.nan_to_num(f[:,1])); fv=np.cumsum(np.nan_to_num(f[:,0]*f[:,1]))/np.where(w>0,w,np.nan); out=[]; run=0; st=0; fired=False
    def V(k):
        if k not in vw:
            o=S.O[S.o[k]]; v=np.nan_to_num(o[:,4]); t=np.nan_to_num(o[:,1:4].mean(1)); q=np.cumsum(v); vw[k]=np.cumsum(t*v)/np.where(q>0,q,np.nan)
        return vw[k]
    for b in range(1,345):
        F=S.fwd(b); c=(int(np.floor(F/50)*50-100),'c'); p=(int(np.ceil(F/50)*50+100),'p')
        if c not in S.o or p not in S.o or not f[b,1]>0: continue
        a,e=S.c[S.o[c],b],S.c[S.o[p],b]; va,ve=V(c)[b],V(p)[b]
        if not (a==a and e==e and va==va and ve==ve): continue
        fc=f[b,0]; s=1 if a>va and e<ve and fc>fv[b] else -1 if a<va and e>ve and fc<fv[b] else 0
        if s!=st: st,run,fired=s,1,False
        else: run+=1
        if s and run>=N and not fired: fired=True; out.append((b,s,None))
    return out
for d in ds:
    S=Mins(d)
    if not S.ok or d not in sp: continue
    used.append(d); z=S.dte0; lv=sp[al[al.index(d)-1]][1:]; s0=sq_sig(S); X=sqx(z); m=M['sq'][z]
    add('sq base',seq(S,s0,X,m)); add('sq edge-5',seq(S,s0,X,m,lvl=lambda sg,x:(x[1]-5) if sg>0 else (x[0]+5))); add('sq middle',seq(S,s0,X,m,lvl=lambda sg,x:(x[0]+x[1])/2)); add('sq far edge',seq(S,s0,X,m,lvl=lambda sg,x:x[0] if sg>0 else x[1]))
    add('sq box .8',seq(S,sq_sig(S,C=.8),X,m)); add('sq 10-min box',seq(S,sq_sig(S,W=600),X,m)); add('sq day .10%',seq(S,sq_sig(S,M0=.001),X,m))
    rv=dict(cool=300,cap=6); r0=rv_sig(S); add('rv base',[] if z else seq(S,r0,RVX,46,**rv)); add('rv expiry too',seq(S,r0,RVX,46,**rv)); add('rv 10 min old',[] if z else seq(S,rv_sig(S,600),RVX,46,**rv)); add('rv yesterday too',[] if z else seq(S,sorted(rv_sig(S,1200,lv),key=lambda x:x[0]),RVX,46,**rv))
    add('nb base',nb_run(S,bd.get(d))); [add(f'nb again {k}',nb_run(S,bd.get(d),k)) for k in (5,15,30)]
    if not z: add('ch base',seq(S,ch_sig(S),LADN,44)); [add(f'ch rent {k}',seq(S,ch_sig(S,k),LADN,44)) for k in (1.25,1.5,2.0)]
    if z:
        for N in (1,2,3,5): add(f'iv hold {N}',seq(S,iv_sig(S,N),LADX,47))
    for tag,XX,mm in(('sq',X,m),('rv',RVX,46),('nb',LADN,46),('iv',LADX,47)):
        if tag=='iv' and not z: continue
        for i in rng.integers(45,315,6):
            sg=int(rng.choice([-1,1])); k=S.pick(int(i),sg,mm); r=k and S.trade(int(i),sg,k,XX)
            if r: RC.append((tag,d,int(i)*60,sg,k[0],r[0],r[1],r[2]))
pickle.dump((R,RC,used),open('bench2.pkl','wb')); print(len(used),used[0],used[-1],{k:len(v) for k,v in R.items()},len(RC))
