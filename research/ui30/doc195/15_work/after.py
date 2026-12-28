"""Checks after the 120 comparisons (all of them looked at afterwards, counted apart). Steps: sums <first file> <last file> | result
R = the document's visits, right names only; S = one side at a time (whole-day set, control A); D = is control A itself off at the
distances where the day's high and low stand? (made-up levels, same days, same sides, same distances)"""
from compare import *
def wsums(M,X,Cn,w):
    S=np.zeros((2,46,4,4)); L=np.nan_to_num(X[:,0]); day=M[:,0].astype(int)
    for s,sg in enumerate((1,-1)):
        k=(M[:,5]==sg)&(w>0)
        for m,(nm,a,b,sc) in enumerate(ME):
            for q,v in enumerate((L[k,a]*sc,L[k,b],Cn[k,a]*sc,Cn[k,b])): S[s,:,m,q]=np.bincount(day[k],v*w[k],46)
    return S
def go(a,b):
    t0=time.time(); acc={}; xs,ys=np.load(H+'curve2.npy'); p=lambda v:np.interp(np.log(np.maximum(v,.5)),xs,ys)
    def add(name,S,N): q=acc.setdefault(name,[0,0]); q[0]=q[0]+S; q[1]+=N
    for f in names(2)[a:b]:
        z=np.load(f,allow_pickle=False); M,X,n=z['meta'],z['X'].astype(float),z['n']; real=M[:,9]==0; fake=M[:,9]==2; ks=M[:,7].astype(int); add('count',0,int(real.sum()))
        for c in ('A','A far'):
            Cn,ok=control(M,X,n,c,p); dayx=real&ok&((ks&1)>0)
            if c=='A':
                for k,bit in KI:
                    keep=real&ok&((ks&bit)>0 if bit else True); S=sums(M,X,Cn,keep)
                    for q,sn in enumerate(('support','resistance')): T=S.copy(); T[1-q]=S[q]; add((2,'A',k+', '+sn),T,int((keep&(M[:,5]==(1,-1)[q])).sum()))
            else: add((2,c,'day high/low'),sums(M,X,Cn,dayx),int(dayx.sum()))
            w=np.zeros(len(M)); edges=np.r_[0,np.quantile(M[dayx,6],np.linspace(.1,.9,9)),1e9]; band=np.searchsorted(edges,M[:,6],side='right')
            for d_ in np.unique(M[:,0]):
                for sg in (1,-1):
                    for q in range(1,11):
                        g=(M[:,0]==d_)&(M[:,5]==sg)&(band==q); h=g&fake&ok; r=(g&dayx).sum()
                        if h.sum() and r: w[h]=r/h.sum()
            add((2,c,'made-up as day h/l'),wsums(M,X,Cn,w),int((w>0).sum()))
        del z,M,X,n
    pickle.dump(acc,open(H+f'sums/after_{a:02d}.pkl','wb')); print('files',a,b,f'{time.time()-t0:.0f}s')
if __name__=='__main__':
    if sys.argv[1]=='sums': go(int(sys.argv[2]),int(sys.argv[3])); sys.exit()
    F=Fam(); acc={}; xs,ys=np.load(H+'curve1.npy'); p=lambda v:np.interp(np.log(np.maximum(v,.5)),xs,ys)
    for i,f in enumerate(names(1)):
        z=np.load(f,allow_pickle=False); M,X,n=z['meta'],z['X'].astype(float),z['n']; ks=M[:,7].astype(int); right=np.load(H+f'right_{i}.npy')==1
        for c in 'ABC':
            Cn,ok=control(M,X,n,c,p)
            for k,bit in (('day high/low',1),('opening after 09:30',4)):
                keep=(M[:,9]==0)&ok&((ks&bit)>0)&right; q=acc.setdefault((1,c,k+' right'),[0,0]); q[0]=q[0]+sums(M,X,Cn,keep); q[1]+=int(keep.sum())
    for f in sorted(glob.glob(H+'sums/after_*.pkl')):
        for k,(S,N) in pickle.load(open(f,'rb')).items(): q=acc.setdefault(k,[0,0]); q[0]=q[0]+S; q[1]+=N
    print('real levels in the whole-day set',acc.pop('count')[1])
    for k,(S,N) in acc.items(): F.add(k,S,N)
    F.done(); print(len(F.name)*4,'comparisons, yardstick',round(F.crit,2)); show(table(F,H+'check_more.csv'))
