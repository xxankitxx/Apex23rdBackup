"""The 120 comparisons fixed in 15.md, whole days drawn again 10,000 times, one yardstick for all of them; then the checks.
Steps (each a short process): curve <set> | sums <set> <first file> <last file> | result"""
from lib15 import *
import pickle
OFF=np.array([-4,-3.5,-3,-2.5,-2,-1.5,1.5,2,2.5,3,3.5,4]); B_=10000
ME=[('reached in 90 s',1,0,100),('held of decided',3,2,100),('after 5 min',5,4,1),('after 10 min',7,6,1)]      # numerator, denominator, scale
KI=[('all',None),('day high/low',1),('swing',2),('opening after 09:30',4),('previous day',8)]
def names(which): return sorted(glob.glob(H+f'out/v{which}_*.npz'))
def curve(which):
    """share of ordinary prices reached, by distance; made-up levels of the learning kind only"""
    D=[];Y=[]
    for f in names(which): z=np.load(f,allow_pickle=False); m=z['meta']; X=z['X'][:,0,:2]; k=(m[:,9]==1)&(X[:,0]==1); D.append(m[k,6]); Y.append(X[k,1])
    d=np.concatenate(D); y=np.concatenate(Y).astype(float); o=np.argsort(d); d,y=d[o],y[o]; q=np.array_split(np.arange(len(d)),max(20,min(60,len(d)//400)))
    xs=np.array([np.log(d[i]).mean() for i in q]); ys=np.minimum.accumulate(np.array([y[i].mean() for i in q])); np.save(H+f'curve{which}.npy',np.array([xs,ys]))       # further away is never likelier
    print('set',which,'made-up levels to learn from',len(d),'reached at 1.5,2,3,5,10,20 widths',np.round(np.interp(np.log([1.5,2,3,5,10,20]),xs,ys),3))
def mix(M,p,used=0b111111111111):
    d=M[:,6][:,None]+OFF; P=p(d); u=((M[:,14].astype(int)[:,None]&used)>>np.arange(12))&1; ni=u[:,:6].sum(1); no=u[:,6:].sum(1)
    with np.errstate(invalid='ignore',divide='ignore'):
        pi=(P[:,:6]*u[:,:6]).sum(1)/ni; po=(P[:,6:]*u[:,6:]).sum(1)/no; m=(p(M[:,6])-po)/(pi-po)
    return np.where((pi-po)>1e-6,np.clip(m,0,1),.5)
def control(M,X,n,c,p):
    """expected numbers of an ordinary price for every row, and where they exist"""
    if c=='A': u=mix(M,p); ok=(n[:,1]>0)&(n[:,2]>0); return np.nan_to_num(X[:,1])*u[:,None]+np.nan_to_num(X[:,2])*(1-u)[:,None],ok
    if c=='A far': u=mix(M,p,0b111000000111); ok=(n[:,3]>0)&(n[:,4]>0); return np.nan_to_num(X[:,3])*u[:,None]+np.nan_to_num(X[:,4])*(1-u)[:,None],ok
    g={'A nearer only':1,'A further only':2,'B':5,'C':6}[c]; return np.nan_to_num(X[:,g]),n[:,g]>0
def sums(M,X,Cn,keep):
    """side x day x measure x (level num, level den, control num, control den)"""
    S=np.zeros((2,46,4,4)); L=np.nan_to_num(X[:,0]); day=M[:,0].astype(int)
    for s,sg in enumerate((1,-1)):
        k=keep&(M[:,5]==sg)
        for m,(nm,a,b,sc) in enumerate(ME):
            for q,v in enumerate((L[k,a]*sc,L[k,b],Cn[k,a]*sc,Cn[k,b])): S[s,:,m,q]=np.bincount(day[k],v,46)
    return S
def collect(which,a,b):
    t0=time.time(); xs,ys=np.load(H+f'curve{which}.npy'); p=lambda v:np.interp(np.log(np.maximum(v,.5)),xs,ys); acc={}
    def add(fam,name,S,N): q=acc.setdefault((fam,name),[0,0]); q[0]=q[0]+S; q[1]+=N
    for f in names(which)[a:b]:
        z=np.load(f,allow_pickle=False); M,X,n=z['meta'],z['X'].astype(float),z['n']; real=M[:,9]==0; fake=M[:,9]==2; ks=M[:,7].astype(int)
        for c in 'ABC':
            Cn,ok=control(M,X,n,c,p)
            for k,bit in KI: keep=real&ok&((ks&bit)>0 if bit else True); add('F',(which,c,k),sums(M,X,Cn,keep),int(keep.sum()))
            add('K',(which,c,'made-up'),sums(M,X,Cn,fake&ok),int((fake&ok).sum()))
            for k,sel in (('5 minutes old or more',M[:,13]>=300),('two or more names',M[:,8]>=2),('expiry day',M[:,2]==1),('other days',M[:,2]==0)):
                if which==1 and k.startswith('5'): continue
                keep=real&ok&sel; add('E',(which,c,k),sums(M,X,Cn,keep),int(keep.sum()))
        for c in ('A nearer only','A further only','A far'):
            Cn,ok=control(M,X,n,c,p)
            for nm,sel in (('all',real),('made-up',fake)): add('Q',(which,c,nm),sums(M,X,Cn,sel&ok),int((sel&ok).sum()))
        del z,M,X,n
    pickle.dump(acc,open(H+f'sums/s{which}_{a:02d}.pkl','wb')); print('set',which,'files',a,b,f'{time.time()-t0:.0f}s')
def delta(T):
    """T[..., side, measure, 4] -> level, control, difference, sides weighing the same"""
    with np.errstate(invalid='ignore',divide='ignore'): l=T[...,0]/T[...,1]; c=T[...,2]/T[...,3]
    return np.nanmean(l,-2),np.nanmean(c,-2),np.nanmean(l-c,-2)
class Fam:
    def __init__(s): s.name=[]; s.S=[]
    def add(s,name,S,N): s.name.append((name,N)); s.S.append(S)
    def done(s,seed=195):
        A=np.array(s.S); W=np.random.default_rng(seed).multinomial(46,np.ones(46)/46,B_).astype(float); l,c,d=delta(A.sum(2)); K=len(A)
        D=np.empty((B_,K,4))
        for i in range(K): D[:,i]=delta((W@A[i].transpose(1,0,2,3).reshape(46,-1)).reshape(B_,2,4,4))[2]
        s.D=D; s.l,s.c,s.d=l,c,d; s.se=np.nanstd(D,0); z=np.nan_to_num((D-d)/s.se); mx=np.abs(z).reshape(B_,-1).max(1); s.crit=np.quantile(mx,.95)
        s.lo,s.hi=np.nanquantile(D,[.025,.975],axis=0); t=np.abs(d/s.se); s.padj=(mx[:,None,None]>=t).mean(0); s.p=(np.abs(z)>=t).mean(0)
        s.e=delta(A[:,:,:28].sum(2))[2]; s.f=delta(A[:,:,28:].sum(2))[2]; s.days=(A[:,:,:,0,1].sum(1)>0).sum(1)       # days to 30 Nov, December
        return s
def table(F,file=None,mode='w'):
    out=[]
    for i,(nm,N) in enumerate(F.name):
        for m,(q,a,b,sc) in enumerate(ME):
            out.append([*nm,q,N,int(F.S[i][:,:,m,1].sum()),*[round(float(v),3) for v in (F.l[i,m],F.c[i,m],F.d[i,m],F.lo[i,m],F.hi[i,m],F.se[i,m],F.d[i,m]-F.crit*F.se[i,m],F.d[i,m]+F.crit*F.se[i,m],F.p[i,m],F.padj[i,m],F.e[i,m],F.f[i,m],2.8*F.se[i,m],(F.crit+.84)*F.se[i,m])]])
    if file:
        with open(file,mode,newline='',encoding='utf-8') as h:
            w=csv.writer(h); w.writerow('set control kind measure levels counted level ordinary difference low95 high95 se low_corrected high_corrected p p_corrected to_30_nov december smallest_single smallest_corrected'.split()); w.writerows(out)
    return out
def show(rows):
    print(f"{'set':>3} {'ctl':<14} {'kind':<21} {'measure':<15} {'levels':>7} {'count':>6} {'level':>6} {'ordin':>6} {'diff':>6} {'95% range':>15} {'p':>5} {'p corr':>6} {'toNov':>6} {'Dec':>6} {'small1':>6} {'smallC':>6}")
    for r in rows: print(f"{r[0]:>3} {r[1]:<14} {r[2]:<21} {r[3]:<15} {r[4]:>7} {r[5]:>6} {r[6]:6.2f} {r[7]:6.2f} {r[8]:6.2f} [{r[9]:6.2f},{r[10]:6.2f}] {r[14]:5.3f} {r[15]:6.3f} {r[16]:6.2f} {r[17]:6.2f} {r[18]:6.2f} {r[19]:6.2f}")
def total():
    acc={}
    for f in sorted(glob.glob(H+'sums/s*.pkl')):
        for k,(S,N) in pickle.load(open(f,'rb')).items(): q=acc.setdefault(k,[0,0]); q[0]=q[0]+S; q[1]+=N
    fam={q:Fam() for q in 'FKQE'}
    for (f,name),(S,N) in acc.items(): fam[f].add(name,S,N)
    return fam
if __name__=='__main__':
    os.makedirs(H+'sums',exist_ok=True)
    if sys.argv[1]=='curve': curve(int(sys.argv[2]))
    elif sys.argv[1]=='sums': collect(*map(int,sys.argv[2:5]))
    else:
        t0=time.time(); fam=total()
        for q,title,file in (('F','THE 120','comparisons.csv'),('K','CHECK made-up levels (must be zero)','check_madeup.csv'),('Q','CHECK other choices of A','check_A.csv'),('E','LOOKED AT AFTERWARDS','check_after.csv')):
            F=fam[q].done(); print(f'\n{title}: {len(F.name)*4} comparisons, yardstick {F.crit:.2f} standard errors, days {F.days.min()} to {F.days.max()}'); show(table(F,H+file)); del F.D
        print(f'{time.time()-t0:.0f}s')
