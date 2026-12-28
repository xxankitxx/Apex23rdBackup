import numpy as np,glob
A=np.concatenate([np.load(f) for f in glob.glob('D:/ApexOptions/research/loss30/agents/19_work/tw*.npy')]); rng=np.random.default_rng(1); print(len(A),'purchases',len(np.unique(A[:,0])),'days')
for kd,nm in((0,'random every 5 min'),(1,'12-minute break')):
    B=A[A[:,1]==kd]; l=B[:,3]-.51<=0; u=B[:,4]>=5; v=B[:,4]>=10; print(nm,len(B),'avg %.2f lost %.0f%% straight %.0f%% | up5 %.0f%%, of those lost %.0f%% | up10 %.0f%%, lost %.0f%%'%(B[:,3].mean()-.51,100*l.mean(),100*(l&(B[:,4]<1)).mean(),100*u.mean(),100*l[u].mean(),100*v.mean(),100*l[v].mean()))
    for e in(0,1): q=B[:,2]==e; print('   expiry' if e else '   other',int(q.sum()),'up5 lost %.0f%%'%(100*l[u&q].mean()))
    z=np.isfinite(B[:,11]); print('   selling at a random open minute after +5: %+.2f'%(B[z,11]-B[z,3]).mean())
    for j,x in enumerate((1,2,4)):
        f=B[:,5+2*j]>=0; f&=np.isfinite(B[:,6+2*j]); g=B[f,6+2*j]-B[f,3]; d=B[f,0]; ds,ix=np.unique(d,return_inverse=True); S=np.bincount(ix,g); C=np.bincount(ix); i=rng.integers(0,len(ds),(3000,len(ds))); q=S[i].sum(1)/C[i].sum(1); med=np.median(A[:,0]); r=B[f,3]
        print(f"   other side +{x} %: fired {f.sum()} on {len(ds)} days, gain {g.mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}); odd {g[d%2==1].mean():+.2f} even {g[d%2==0].mean():+.2f}; first year {g[d<med].mean():+.2f} second {g[d>=med].mean():+.2f}; random open minute on the same trades {(B[f,11]-B[f,3]).mean():+.2f}; expiry {g[B[f,2]==1].mean():+.2f} other {g[B[f,2]==0].mean():+.2f}; losers saved {int(((r<=.51)&(r+g>.51)).sum())} winners lost {int(((r>.51)&(r+g<=.51)).sum())}")
