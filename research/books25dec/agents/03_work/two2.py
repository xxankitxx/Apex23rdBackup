import pickle,numpy as np,warnings; warnings.simplefilter('ignore')
VV,OUT,RN=pickle.load(open('two.pkl','rb')); rng=np.random.default_rng(1)
def boot(x,g):
    u,i=np.unique(g,return_inverse=True); S=np.bincount(i,x); C=np.bincount(i); j=rng.integers(0,len(u),(4000,len(u))); return np.percentile(S[j].sum(1)/C[j].sum(1),[2.5,97.5])
Z=np.nan_to_num(np.array([r[2] for r in RN])); zrun=np.array([r[1] for r in RN])
for th in(20,10):
    t=OUT[th]; g=np.array([x[0] for x in t]); run=np.array([x[3] for x in t]); R=np.array([x[4] for x in t]); R0=np.nan_to_num(R); u=np.unique(g); odd=np.isin(g,u[::2]); h=g<u[len(u)//2]
    print('\nTRIGGER',th,'points: signals',len(t),'days',len(u),u[0],u[-1],'mean run %.1f'%run.mean(),'mean %+.2f (%+.2f to %+.2f)'%(R0[:,0].mean(),*boot(R0[:,0],g)),'lost %.0f%%'%(100*(R0[:,0]<=0).mean()))
    if th==10: break
    for j,v in enumerate(VV):
        ms=np.isnan(R[:,j]); d=R0[:,j]-R0[:,0]; y=R0[:,0]
        print('%-12s bought %d missed %d (win %d lose %d sum %+.0f) | per signal %+.2f lost %.0f%% | gain %+.2f (%+.2f to %+.2f) | odd %+.2f even %+.2f | first half %+.2f second %+.2f | better %d worse %d | random %+.2f gain %+.2f'%(v,(~ms).sum(),ms.sum(),(y[ms]>0).sum(),(y[ms]<=0).sum(),y[ms].sum(),R0[:,j].mean(),100*(R[~ms,j]<=0).mean(),d.mean(),*boot(d,g),d[odd].mean(),d[~odd].mean(),d[h].mean(),d[~h].mean(),(d>.01).sum(),(d<-.01).sum(),Z[:,j].mean(),(Z[:,j]-Z[:,0]).mean()))
    for lo,hi in((-99,5),(5,10),(10,15),(15,20),(20,30),(30,999)):
        q=(run>=lo)&(run<hi); zq=(zrun>=lo)&(zrun<hi)
        if q.sum(): print('run %d-%d n %d days %d lost %.0f%% mean %+.2f sum %+.0f | random %+.2f | R2 8%%/2min gain %+.2f'%(lo,hi,q.sum(),len(set(g[q])),100*(R0[q,0]<=0).mean(),R0[q,0].mean(),R0[q,0].sum(),Z[zq,0].mean() if zq.any() else np.nan,(R0[q,VV.index(('R2',8,2))]-R0[q,0]).mean()))
    b=R0[:,0]; big=b>=np.quantile(b,.95); o=[VV.index(('R1',x,2)) for x in(3,5,8)]
    for n,q in(('top 5%',big),('other winners',(b>0)&~big),('losers',b<=0)): print(n,q.sum(),'mean %+.1f'%b[q].mean(),'got 3/5/8 %% cheaper in 2 min:',[round(100*(~np.isnan(R[q,i])).mean()) for i in o])
