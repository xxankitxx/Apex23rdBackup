# control: random pools with a similar number of trades (nearest 8 books / 60 pairs by trades a day so far)
from c1 import *
books,P,A,T,I,st=pickle.load(open(W+'A.pkl','rb')); r=np.random.default_rng(4); rows=[]
for size,step,near in ((1,1,8),(2,1,60),(2,5,60)):
    k=(I[:,0]==I[:,1]) if size==1 else (I[:,0]!=I[:,1])
    for w in range(5):
        ch=walk(A,T,I,st,16,size,step,w); X=take(A,ch,16); O=np.zeros((2000,30)); L_=np.zeros((2000,30))
        for j in range(16,46):
            if (j-16)%step==0:
                s=np.zeros(46,bool); s[:j]=1; el=score(A,s,T,I,st)[1]&k; q=np.flatnonzero(el); f=np.minimum(st[I[q]].min(1),j-1); tpd=A[1][q][:,:j].sum(1)/(j-f); me=A[1][ch[j-16],:j].sum()/(j-min(st[I[ch[j-16]]].min(),j-1)); z=q[np.argsort(abs(tpd-me),kind='stable')[:near]]; c=z[r.integers(0,len(z),2000)]
            O[:,j-16]=A[0][c,j]; L_[:,j-16]=(A[0][c,j]<=0)&(A[1][c,j]>0)
        m=O.mean(1); rows.append((NM[w],size,step,round(X[0].mean(),2),int(((X[0]<=0)&(X[1]>0)).sum()),round(np.median(m),2),int(np.median(L_.sum(1))),round((m>=X[0].mean()).mean(),3),round((L_.sum(1)<=((X[0]<=0)&(X[1]>0)).sum()).mean(),3)))
print(pd.DataFrame(rows,columns='by size step day losing random_same_trades random_losing luck_day luck_losing'.split()).to_string())
n=46; a=np.zeros(n,bool); 
for t,x,y in (('odd->even',range(16,46,2),range(17,46,2)),('even->odd',range(17,46,2),range(16,46,2)),('early->last',range(16),range(16,46)),('last->early',range(16,46),range(16))):
    a[:]=0; a[list(x)]=1; b=np.zeros(n,bool); b[list(y)]=1; R,el=score(A,a,T,I,st); q=np.flatnonzero(el&(I[:,0]==I[:,1])); at=pd.Series(A[3][q][:,b].sum(1)/np.maximum(A[1][q][:,b].sum(1),1)); dy=pd.Series(A[0][q][:,b].mean(1)); print(t,len(q),'few trades vs next day result',round(pd.Series(-A[1][q][:,a].sum(1)).corr(dy,method='spearman'),2),'| average trade then vs later',round(pd.Series(R[0][q]).corr(at,method='spearman'),2),'| steadiness vs later average trade',round(pd.Series(R[3][q]).corr(at,method='spearman'),2))
