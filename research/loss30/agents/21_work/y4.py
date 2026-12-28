from c1 import *
import glob
books,P,A,T,I,st,D=pickle.load(open(W+'A2.pkl','rb')); ix={p:i for i,p in enumerate(P)}; r=np.random.default_rng(4); rows=[]; n=len(D); FI=40
for size,step,near in ((1,1,6),(2,5,40)):
    k=(I[:,0]==I[:,1]) if size==1 else (I[:,0]!=I[:,1])
    for w in range(5):
        ch=walk(A,T,I,st,FI,size,step,w); X=take(A,ch,FI); O=np.zeros((1000,n-FI)); Q=O.copy()
        for j in range(FI,n):
            if (j-FI)%5==0:
                s=np.zeros(n,bool); s[:j]=1; q=np.flatnonzero(score(A,s,T,I,st)[1]&k); tp=A[1][q][:,:j].sum(1); z=q[np.argsort(abs(tp-A[1][ch[j-FI],:j].sum()),kind='stable')[:near]]; c=z[r.integers(0,len(z),1000)]
            O[:,j-FI]=A[0][c,j]; Q[:,j-FI]=(A[0][c,j]<=0)&(A[1][c,j]>0)
        m=O.mean(1); l=((X[0]<=0)&(X[1]>0)).sum(); rows.append((NM[w],size,step,round(X[0].mean(),2),int(l),round(np.median(m),2),int(np.median(Q.sum(1))),round((m>=X[0].mean()).mean(),3),round((Q.sum(1)<=l).mean(),3),float(np.prod(1+X[0]/100))))
print(pd.DataFrame(rows,columns='by size step day losing random_same_trades random_losing luck_day luck_losing growing'.split()).to_string())
for p in (('apex_edge','orb_right'),('orb_right','apex_edge'),('apex_edge',),('orb_right',),('orbfade',),('apex_edge','orbfade'),('orbfade','apex_edge'),('orb_right','orbfade'),('spot_pb45','itm_vw'),('itm_vw',),('false_break',)):
    x=[a[ix[p]] for a in A]; h=n//2; print('>'.join(p),stats(*x),'halves',round(x[0][:h].mean(),2),round(x[0][h:].mean(),2),'odd/even',round(x[0][::2].mean(),2),round(x[0][1::2].mean(),2))
S='D:/ApexOptions/research/shadow30/agents/02_work/'; o=[];c=[]
for f in sorted(glob.glob(S+'h_*.pkl')): R,_,_=pickle.load(open(f,'rb')); o+=R[('I7','mid')]; c+=R[('I7c','mid')]
o=pd.DataFrame(o); c=pd.DataFrame(c); g=c.groupby('day').cost.mean(); z=o.set_index('day').cost; w=(z-g).dropna().values; print('orbfade',len(o),round(o.cost.mean(),2),'lost',int((o.cost<=0).sum()),'random time and side',round(c.cost.mean(),2),'difference range',np.percentile([w[r.integers(0,len(w),len(w))].mean() for _ in range(3000)],[5,95]).round(2),'without best 5',round((o.cost.sum()-o.cost.nlargest(5).sum())/(len(o)-5),2)); print(o.groupby(o.day.str[:4]+'Q'+((o.day.str[5:7].astype(int)-1)//3+1).astype(str)).cost.agg(['size','mean']).round(2).T.to_string())
F=L.facts(); y=F[F.book=='orbfade'][['day','cost','peak_bid','hold_min','reason','how']]; print(y.round(1).to_string())
