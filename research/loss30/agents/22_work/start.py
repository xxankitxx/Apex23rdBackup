"""added after seeing idea 8 never move from apex_edge: start from EVERY book in turn, and compare with staying with that same book"""
from lib import *
s=open('day.py').read(); exec('def stay'+s.split("def stay")[1].split("odd=")[0])
rng=np.random.default_rng(8); R=mat(FAM); A=np.array([awake(FAM,i) for i in range(ND)]); early=[j for j,b in enumerate(FAM) if FIRST[b]<=S0]
T,D=pickle.load(open('two.pkl','rb')); X=pd.DataFrame(D).sort_index(); X=X[X.index<'2026-10-17'].fillna(0); R2=X.values; A2=np.ones(R2.shape,bool)
for nm,R_,A_,st,cols in(('live 46 days',R,A,early,FAM),('two years',R2,A2,list(range(R2.shape[1])),list(X.columns))):
    n=len(R_); print(nm,'starts',len(st))
    for th in(1.,1.64,2.33):
        H=[stay(R_,A_,th,j) for j in st]; z=np.mean([R_[np.arange(n),h]-R_[:,j] for h,j in zip(H,st)],0); lv=np.mean([R_[np.arange(n),h].mean() for h in H]); mv=np.mean([(h[1:]!=h[:-1]).sum() for h in H]); sh=[]
        for _ in range(20 if n<100 else 4):
            q=rng.permutation(n); sh.append(np.mean([R_[q][np.arange(n),stay(R_[q],A_[q],th,j)].mean() for j in st]))
        print(f'  t {th}: staying {np.mean([R_[:,j].mean() for j in st]):+.2f} a day, moving {lv:+.2f}, gain {z.mean():+.2f} {boot(z)}, first half {z[:n//2].mean():+.2f} second {z[n//2:].mean():+.2f}, moves {mv:.1f}, shuffled days {np.mean(sh):+.2f}; ends with',pd.Series([cols[h[-1]] for h in H]).value_counts().head(4).to_dict(),flush=True)

for c in('itm_vw','orb_right','rev_fbreak','apex_edge'): x=X[c].values; print(c,'alone two years',x.mean().round(2),boot(x),'without best 3 days',((x.sum()-np.sort(x)[-3:].sum())/len(x)).round(2),'first/second half',x[:237].mean().round(2),x[237:].mean().round(2),'days with a trade',(x!=0).sum(),'losing',(x<0).sum())
