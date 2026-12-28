from lib import *
import pickle
T=pd.concat([Q.early(),Q.t30()]); rng=np.random.default_rng(4); R={}; C={}
F=T[T.book=='spot_ft_prem10']; O=T[T.book=='orbfade']; X=T[T.book=='random_entry']
def brk(L,i,tp,sl,end):
    seg=L[i+1:end]; x=f1((seg>=L[i]*(1+tp/100))|(seg<=L[i]*(1-sl/100)),i+1); return x if x is not None else end-1
def rep(D,day,g,tp,sl):
    """replay the recorded buys of a book with another bracket; a buy during a held trade is skipped"""
    out=[]; free=0; end=15*3600+25*60-32400
    for r in g.sort_values('t_in').itertuples():
        k=D.ix.get(B.key(r)); i=int(r.t_in-D.base)
        if k is None or i<free or i>end-60: continue
        L,A,Bd=(ff(z[k]) for z in(D.ltp,D.ask,D.bid)); 
        if not A[i]>0: continue
        j=brk(L,i,tp,sl,end); out.append(dict(day=day,t_in=i,t_out=j+1,cost=(Bd[j+1]/A[i]-1)*100-.3,peak_bid=0.)); free=j+1
    return out
for day in Q.DAYS:
    D=B.day(day); f=F[F.day==day]; s=pd.Series(ff(D.spot)[900:]); sg=np.where(f.rr=='CE',1,-1); i=(f.t_in-D.base-900).astype(int).values-1
    R.setdefault('ft',[]).extend(f[['day','t_in','cost','peak_bid']].to_dict('records'))
    for w in(1800,3600,30000):
        h=s.shift(5).rolling(w,min_periods=300).max().values; l=s.shift(5).rolling(w,min_periods=300).min().values
        ok=np.where(sg>0,np.fmax(s.values[i],s.values[np.minimum(i+1,len(s)-1)])>=h[i],np.fmin(s.values[i],s.values[np.minimum(i+1,len(s)-1)])<=l[i]) if len(f) else np.zeros(0,bool)
        R.setdefault(('I6',w),[]).extend(f[ok][['day','t_in','cost','peak_bid']].to_dict('records')); C.setdefault(('I6',w),[]).append((day,int(ok.sum()),f.cost.values,ok))
    for tp,sl in((10,10),(20,10),(20,20),(40,20)):
        R.setdefault(('I8',f'{tp}/{sl}'),[]).extend(rep(D,day,f,tp,sl)); R.setdefault(('I8rand',f'{tp}/{sl}'),[]).extend(rep(D,day,X[X.day==day],tp,sl))
    d=Live(day)
    if not d.zero:
        S=d.S; H,L=float(np.nanmax(S[:900])),float(np.nanmin(S[:900])); m=np.arange(959,9000,60); w=np.where((S[m]>H)|(S[m]<L))[0]; todo=[]
        rec=O[O.day==day]
        if len(rec): r=rec.iloc[0]; todo.append(('book',1 if r.rr=='CE' else -1,int(r.t_in-D.base-900)-1,r.strike)); R.setdefault('orbfade',[]).append(dict(day=day,t_in=0,cost=r.cost,peak_bid=r.peak_bid))
        elif len(w): ii=int(m[w[0]]); todo.append(('early' if day<Q.L30[0] else 'notrade',-1 if S[ii]>H else 1,ii,None))
        todo+=[('ctl',int(rng.choice([1,-1])),int(rng.integers(959,9000)),None) for _ in range(10)]
        for nm,g,ii,K in todo:
            p=(K,)*2+(d.px(K,'CE' if g>0 else 'PE'),) if K else pick(d,ii,g)
            if p is None or p[2] is None: continue
            q=p[2]; b=ii+1; st=f1(q[0][b+1:END]<=q[0][b]*.9,b+1)
            for a,lv in(('mid',(H+L)/2),('far',H if g>0 else L),('60min',None)):
                e=f1((S[b+1:END]-lv)*g>=0,b+1) if lv else b+3600
                j=min(x for x in(st,e,END-1) if x is not None); R.setdefault(('I7',a,nm),[]).append(dict(day=day,t_in=b,t_out=j+1,cost=float((q[2][j+1]/q[1][b]-1)*100-.3),peak_bid=0.,sg=g))
pickle.dump((R,C),open('live2.pkl','wb')); print({k:len(v) for k,v in R.items()})
