from sim import *
import pickle,time
from sim import _c
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src)
swap='swap' in sys.argv; B.FEES=.51; t0=time.time(); rng=np.random.default_rng(2)
V=[(s,None) for s in SIB]+[('y',r) for r in RULES if r[0] in('R1','R2','R3')]
def path(a):
    O,H,L,C=a.T; up=(C>=O)^swap; p=np.stack([O,np.where(up,L,H),np.where(up,H,L),C],1); w=np.linspace(0,1,21)[:-1]; nx=np.r_[O[1:],C[-1:]]
    seg=np.concatenate([p[:,[0]]+(p[:,[1]]-p[:,[0]])*w,p[:,[1]]+(p[:,[2]]-p[:,[1]])*w,p[:,[2]]+(p[:,[3]]-p[:,[2]])*w],1); return seg.ravel()
class F: pass
def ff2(a):
    a=a.copy()
    for m in range(1,NB):
        for c in range(4):
            if not np.isfinite(a[m,c]): a[m,c]=a[m-1,3]
    return a
OUT=[];RN=[]
for d in days:
    exp=EXP[d]==d; sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); sp=ff2(sp); dte=(np.datetime64(EXP[d])-np.datetime64(d)).astype(int); D=F(); D.day=d; D.spot=np.full(24600,np.nan); D.spot[900:900+NB*60]=path(sp); _c.clear(); C={}
    def opt(k,r):
        if (k,r) not in C:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(k),r,d+" 09:15",d+" 15:30")))
            if np.isfinite(a[:,3]).sum()<200: C[(k,r)]=None
            else:
                a=ff2(ff(a)); z=np.full(24600,np.nan); z[900:900+NB*60]=path(a); C[(k,r)]=(a,z)
        return C[(k,r)]
    def go(m,s):      # buy at the open of minute m+1
        k=int(round(sp[m,3]/50)*50-(s*50 if exp else 0)); o=opt(k,'call' if s>0 else 'put')
        if o is None or not np.isfinite(o[0][m+1,0]) or o[0][m+1,0]<5: return None
        D.bid=o[1][None,:]; se=900+(m+1)*60; e=float(o[0][m+1,0]); P=prep(D,0,se,e,s>0,exp,k,13,dte)
        return None if P is None else [run(P,*v) for v in V]
    m=11 if exp else 21; arm=None; n=0; sc=sp[:,3]
    while m<(325 if exp else 344):
        s=0
        if exp:
            v=sc[m]-sc[m-3]; s=1 if sc[m]>sp[m-10:m,1].max() and v>=20 else -1 if sc[m]<sp[m-10:m,2].min() and -v>=20 else 0
        else:
            v=sc[m]-sc[m-20]; f=1 if sc[m]>sc[m-20:m].max() and v>=40 else -1 if sc[m]<sc[m-20:m].min() and -v>=40 else 0
            if f:
                if arm is None or arm[0]!=f: arm=[f,sc[m-20],sc[m],sc[m],m]
                else: arm[2]=arm[3]=sc[m]
            elif arm:
                if m-arm[4]>15: arm=None
                else:
                    a=arm; g=a[0]
                    if g*(sc[m]-a[2])>0: a[2]=a[3]=sc[m]
                    a[3]=min(a[3],sc[m]*g)*1 if False else (min(a[3],sc[m]) if g>0 else max(a[3],sc[m])); imp=abs(a[2]-a[1]); ret=abs(a[2]-a[3])
                    if imp>0 and ret>.75*imp: arm=None
                    elif imp>0 and ret>=.5*imp and g*(sc[m]-a[3])>=5: s=g; arm=None
        if not s: m+=1; continue
        R=go(m,s)
        if R is None: m+=1; continue
        OUT.append((d,exp,m,s,[x[0] for x in R],R[2][2])); n+=1; m=max(m+1,m+1+R[2][1]//60+1)
    for _ in range(n*4):
        R=go(int(rng.integers(21,325)),int(rng.choice([-1,1])))
        if R: RN.append((d,exp,[x[0] for x in R]))
pickle.dump((V,OUT,RN),open('two_swap.pkl' if swap else 'two.pkl','wb')); print(len(OUT),len(RN),time.time()-t0)
