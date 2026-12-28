from lib import *
import pickle
V,R,Z,zr,E=pickle.load(open(W+'r.pkl','rb')); rng=np.random.default_rng(1)
ZM=E.main.values[zr[:,0].astype(int)]; odd=E.odd.values==1; zo=odd[zr[:,0].astype(int)]
R0=np.nan_to_num(R); Z0=np.nan_to_num(Z); b=R[:,0]
def boot(x,g):
    u=np.unique(g); S=np.array([x[g==d].sum() for d in u]); C=np.array([(g==d).sum() for d in u]); i=rng.integers(0,len(u),(4000,len(u))); return np.percentile(S[i].sum(1)/C[i].sum(1),[2.5,97.5])
for nm,m,zm in (('MAIN',E.main.values,ZM),('WIDE',np.ones(len(E),bool),np.ones(len(Z),bool))):
    g=E.day.values[m]; print('\n==',nm,'expiry signals',m.sum(),'days',len(set(g)),'random',zm.sum(),'of trades',len(set(zr[zm,0])))
    print('%-14s bought missed(win/lose, their sum) | mean/signal  lost%%/bought | gain vs now per signal (95%%) | losers cut, winners hurt | odd even | random mean/signal, gain'%'rule')
    for j,v in enumerate(V):
        x=R[m,j]; y=b[m]; ms=np.isnan(x); d=R0[m,j]-R0[m,0]; lo,hi=boot(d,g)
        print('%-14s %4d %3d (%d/%d %+.0f) | %+.2f %3.0f%% | %+.2f (%+.2f to %+.2f) | better %d worse %d | %+.2f %+.2f | %+.2f %+.2f'%(v,(~ms).sum(),ms.sum(),(y[ms]>0).sum(),(y[ms]<=0).sum(),np.nansum(y[ms]),R0[m,j].mean(),100*(x[~ms]<=0).mean(),d.mean(),lo,hi,(d>.01).sum(),(d<-.01).sum(),R0[m&odd,j].mean(),R0[m&~odd,j].mean(),Z0[zm,j].mean(),(Z0[zm,j]-Z0[zm,0]).mean()))
    for fam in('R1','R2','R3'):
        J=[j for j,v in enumerate(V) if v[0]==fam]
        for a,c,t in((odd,~odd,'odd->even'),(~odd,odd,'even->odd')):
            q=max(J,key=lambda j:R0[m&a,j].mean()); print(fam,t,'chosen',V[q][1:],'chosen half %+.2f vs now %+.2f; judged half %+.2f vs now %+.2f'%(R0[m&a,q].mean(),R0[m&a,0].mean(),R0[m&c,q].mean(),R0[m&c,0].mean()))
    p=E.prem120.values
    for X in(15,20,25,30,40):
        z=m&(p>=X); print('R4 refuse >=%d: refused %d (win %d lose %d sum %+.0f) kept mean %+.2f per signal %+.2f | odd refused %+.0f even refused %+.0f'%(X,z.sum(),(b[z]>0).sum(),(b[z]<=0).sum(),b[z].sum(),b[m&~z].mean(),b[m&~z].sum()/m.sum(),b[z&odd].sum(),b[z&~odd].sum()))
    for lo,hi in((0,15),(15,30),(30,999)):
        q=m&(p>=lo)&(p<hi); zq=zm&(p[zr[:,0].astype(int)]>=lo)&(p[zr[:,0].astype(int)]<hi); print('same run %d-%d: real n %d %+.2f lost %.0f%% | random %+.2f lost %.0f%%'%(lo,hi,q.sum(),b[q].mean(),100*(b[q]<=0).mean(),Z[zq,0].mean(),100*(Z[zq,0]<=0).mean()))
    # without best 3 per rule
    print('sum without the best three: '+' '.join('%s %+.0f->%+.0f'%(v,R0[m,j].sum(),np.sort(R0[m,j])[:-3].sum()) for j,v in enumerate(V) if v in[('now',0,0),('R1',3,60),('R1',5,120),('R1',8,300),('R2',5,120),('R3',5,300)]))
    big=np.argsort(-b*m)[:8]; print('eight biggest winners under R1 5%/120, R2 5%/120, R3 5%:'); 
    for q in big: print('  ',E.day[q],E.rr[q],int(E.strike[q]),'now %+.1f'%b[q],[None if np.isnan(R[q,V.index(v)]) else round(R[q,V.index(v)],1) for v in(('R1',5,120),('R2',5,120),('R3',5,300))])
E['ord']=0
for d,g in E.groupby(['day','rr']):
    n=0; last=-9e9
    for q in g.index:
        n=n+1 if E.i[q]-last<900 else 1; last=E.i[q]; E.loc[q,'ord']=n
print('\nQ5 buying the same side again within 15 min of the previous buy'); 
for nm,X in(('WIDE',E),('MAIN',E[E.main])): print(nm,X.groupby(X.ord.clip(upper=4)).agg(n=('std','size'),days=('day','nunique'),lost=('std',lambda x:(x<=0).mean()),mean=('std','mean'),sum=('std','sum'),own=('y_real_net','mean'),run=('prem120','mean')).round(2).to_string())
