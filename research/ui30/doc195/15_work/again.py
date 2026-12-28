"""Looked at afterwards: a price line that already held earlier the same day (same option, same side, same price; my own three-minute visits, all known
before the new visit starts). Does it hold again more often than ordinary prices? Steps: sums <first file> <last file> | result"""
from compare import *
def go(a,b):
    t0=time.time(); acc={}; xs,ys=np.load(H+'curve2.npy'); p=lambda v:np.interp(np.log(np.maximum(v,.5)),xs,ys)
    for f in names(2)[a:b]:
        z=np.load(f,allow_pickle=False); M,X,n,L=z['meta'],z['X'].astype(float),z['n'],z['L']; real=M[:,9]==0; r=np.flatnonzero(real)
        pr=np.round(M[r,12]*100).astype(np.int64); o=np.lexsort((M[r,4],pr,M[r,5],M[r,1],M[r,0])); r=r[o]; g=np.c_[M[r,0],M[r,1],M[r,5],np.round(M[r,12]*100)]; new=np.r_[True,(g[1:]!=g[:-1]).any(1)]
        h=(L[r,2]==1).astype(int); q=(L[r,2]==2).astype(int); start=np.maximum.accumulate(np.where(new,np.arange(len(r)),0)); ch=np.r_[0,np.cumsum(h)]; cq=np.r_[0,np.cumsum(q)]
        H0=np.zeros(len(M),int); Q0=np.zeros(len(M),int); H0[r]=ch[np.arange(len(r))]-ch[start]; Q0[r]=cq[np.arange(len(r))]-cq[start]
        for c in 'ABC':
            Cn,ok=control(M,X,n,c,p)
            for k,sel in (('held 1+ times, never broken',(H0>=1)&(Q0==0)),('held 2+ times, never broken',(H0>=2)&(Q0==0)),('broken before',Q0>=1),('never visited before',(H0==0)&(Q0==0))):
                keep=real&ok&sel; v=acc.setdefault((2,c,k),[0,0]); v[0]=v[0]+sums(M,X,Cn,keep); v[1]+=int(keep.sum())
        del z,M,X,n,L
    pickle.dump(acc,open(H+f'sums/again_{a:02d}.pkl','wb')); print('files',a,b,f'{time.time()-t0:.0f}s')
if __name__=='__main__':
    if sys.argv[1]=='sums': go(int(sys.argv[2]),int(sys.argv[3])); sys.exit()
    F=Fam(); acc={}
    for f in sorted(glob.glob(H+'sums/again_*.pkl')):
        for k,(S,N) in pickle.load(open(f,'rb')).items(): q=acc.setdefault(k,[0,0]); q[0]=q[0]+S; q[1]+=N
    for k,(S,N) in acc.items(): F.add(k,S,N)
    F.done(); print(len(F.name)*4,'comparisons, yardstick',round(F.crit,2)); show(table(F,H+'check_again.csv'))
