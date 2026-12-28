from c1 import *
G,D=pickle.load(open(W+'two.pkl','rb')); FIRST=40
books=['apex_edge','edge_breakout','spot_pb45','spot_dc12_t12','edge_gate_trail','orb_right','ft_prem10','orbfade','dc12_first','squeeze','false_break','noise_brk','itm_vw','channel','Leader','futures','burst']
P,A,T,I,st=build(G,books,D); ix={p:i for i,p in enumerate(P)}; pickle.dump((books,P,A,T,I,st,D),open(W+'A2.pkl','wb')); pd.set_option('display.width',300)
rows=[]; pr=ix[('apex_edge','orb_right')]
for k,p in dict(pair=('apex_edge','orb_right'),Pullback=('apex_edge',),Leader=('Leader',)).items(): rows.append(dict(who=k,**stats(*[a[ix[p]][FIRST:] for a in A])))
log=[]
for size,step in ((1,1),(2,1),(2,5)):
    rn=rnd(A,T,I,st,FIRST,size,step,n=1000)
    for w in range(5):
        ch=walk(A,T,I,st,FIRST,size,step,w); X=take(A,ch,FIRST); s=full(X,rn); g=X[0]; h=len(g)//2
        c=pd.Series(['>'.join(P[i]) for i in ch]).value_counts(); rows.append(dict(who=f'{NM[w]} | size {size} step {step}',**s,half1=round(g[:h].mean(),2),half2=round(g[h:].mean(),2),switches=int((np.diff(ch)!=0).sum()),most=f'{c.index[0]} {c.iloc[0]}',last='>'.join(P[ch[-1]])))
        for j,d in enumerate(D[FIRST:]): log.append((NM[w]+' (two years)',f'size {size} step {step}','>'.join(P[ch[j]]),d,round(A[0][pr,FIRST+j],3),round(g[j],3),int(X[1][j])))
print(pd.DataFrame(rows).drop(columns=['growing']).to_string()); pd.DataFrame(log,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).to_csv(W+'r_walk2y.csv',index=False)
print('\nnon-overlapping: choose on 40 days, trade the next 40; rank correlation of each measure with the next 40 days'); n=len(D); r=[]
for s0 in range(0,n-79,40):
    a=np.zeros(n,bool); a[s0:s0+40]=1; b=np.zeros(n,bool); b[s0+40:s0+80]=1; R,el=score(A,a,T,I,st); q=np.flatnonzero(el&(I[:,0]==I[:,1])); at=A[3][q][:,b].sum(1)/np.maximum(A[1][q][:,b].sum(1),1); dy=A[0][q][:,b].mean(1); nt=A[1][q][:,a].sum(1)
    for w in range(5): r.append(dict(by=NM[w],start=D[s0],n=len(q),pick=P[q[R[w][q].argmax()]][0],pick_avg_trade=at[R[w][q].argmax()],pick_day=dy[R[w][q].argmax()],typ_day=np.median(dy),corr_day=pd.Series(R[w][q]).corr(pd.Series(dy),method='spearman'),corr_trade=pd.Series(R[w][q]).corr(pd.Series(at),method='spearman'),few_trades_corr=pd.Series(-nt).corr(pd.Series(dy),method='spearman')))
r=pd.DataFrame(r); print(r.groupby('by')[['pick_avg_trade','pick_day','typ_day','corr_day','corr_trade','few_trades_corr']].mean().round(2)); print(r[r.by.str.startswith('C4')].round(2).to_string())
F40=np.zeros(n,bool);F40[:]=1; k=I[:,0]!=I[:,1]; g=A[0].mean(1); print('\nfixed pairs over all two years: share with a positive average day',round((g[k]>0).mean(),3),'live pair rank',int((g[k]>g[pr]).sum())+1,'of',int(k.sum()),'best',[('>'.join(P[i]),round(g[i],2)) for i in np.argsort(-np.where(k,g,-99))[:8]])
