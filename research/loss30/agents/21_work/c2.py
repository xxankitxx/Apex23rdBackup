from c1 import *
G,fam,_=pd.read_pickle(W+'panel.pkl'); books=[b for b in fam if sum(len(G.get((b,d),())) for d in L.ALL)>=15]; print(len(books))
P,A,T,I,st=build(G,books,L.ALL); pickle.dump((books,P,A,T,I,st),open(W+'A.pkl','wb')); ix={p:i for i,p in enumerate(P)}; pd.set_option('display.width',300); pd.set_option('display.max_colwidth',60)
base={'pair':('apex_edge','orb_right'),'Pullback':('apex_edge',)}; rows=[]
for k,p in base.items(): rows.append(dict(who=k,**stats(*[a[ix[p]][16:] for a in A])))
g=[dayres(('c20_9y',),G,d) for d in L.ALL]; c9=np.array([[comp(o),len(o),sum(x[0]<=0 for x in o),sum(x[0] for x in o)] for o in g]).T; rows.append(dict(who='c20_9y',**stats(*[a[16:] for a in c9])))
nop=~np.array(['apex_edge' in p for p in P]); log=[]; D=L.L30
for mk,tag in ((None,''),(nop,' (no Pullback in list)')):
    for size,step in ((1,1),(2,1),(2,5)):
        rn=rnd(A,T,I,st,16,size,step,mask=mk)
        for w in range(5):
            ch=walk(A,T,I,st,16,size,step,w,mk); X=take(A,ch,16); nm='>'.join
            rows.append(dict(who=f'{NM[w]} | size {size} step {step}{tag}',**full(X,rn),switches=int((np.diff(ch)!=0).sum()),last=nm(P[ch[-1]])))
            c=pd.Series(['>'.join(P[i]) for i in ch]).value_counts(); print(NM[w],size,step,tag,c.head(4).to_dict())
            for j,d in enumerate(D): log.append((NM[w]+tag,f'size {size} step {step}','>'.join(P[ch[j]]),d,round(A[0][ix[base['pair']],16+j],3),round(X[0][j],3),int(X[1][j])))
R=pd.DataFrame(rows); print(R.to_string()); pd.DataFrame(log,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'r_walk30.csv',index=False)
# odd/even, and last30 -> early16
print('\nCHOOSE HERE, TRADE THERE (fixed pool)'); n=len(L.ALL); od=np.zeros(n,bool); od[16::2]=1; ev=np.zeros(n,bool); ev[17::2]=1; l3=np.zeros(n,bool); l3[16:]=1; ea=~l3; rows=[]
for a,b,t in ((od,ev,'odd->even'),(ev,od,'even->odd'),(l3,ea,'last30->early16'),(ea,l3,'early16->last30')):
    Rk,el=score(A,a,T,I,st)
    for size in (1,2):
        k=(I[:,0]==I[:,1]) if size==1 else (I[:,0]!=I[:,1]); q=np.flatnonzero(el&k); m=A[0][q][:,b].mean(1); ld=((A[0][q][:,b]<=0)&(A[1][q][:,b]>0)).sum(1)
        for w in range(5):
            i=q[Rk[w][q].argmax()]; s=stats(*[x[i][b] for x in A]); rows.append(dict(test=t,size=size,by=NM[w],pick='>'.join(P[i]),chosen_day=round(A[0][i][a].mean(),1),losing=f"{s['losing_days']}/{s['days']}",lost=f"{s['lost']}/{s['trades']}",avg_trade=s['avg_trade'],then_day=s['avg_day'],growing=s['growing'],typical=round(np.median(m),1),beaten_by=round((m>=s['avg_day']).mean(),2),pair=round(A[0][ix[base['pair']]][b].mean(),1),rankcorr=round(pd.Series(Rk[w][q]).corr(pd.Series(m),method='spearman'),2)))
print(pd.DataFrame(rows).to_string())
