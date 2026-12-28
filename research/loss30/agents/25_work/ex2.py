from com import *
T=pd.read_csv(W+'newtrades.csv'); T=T[T.day.isin(L.L30)]
for r,X,n in (('R1',.33,3),('R2',25,2),('R3',12,3),('R4',.12,3),('R5',1.2,2)):
    t=T[(T.rule==r)&(T.X==X)].sort_values('x')
    for q in pd.concat([t.head(n),t.tail(1)]).itertuples():
        D=B.day(q.day); k=int(q.k); i=int(q.i); j=int(q.j); w=D.bid[k,i+2:i+1802]; a=D.ask[k,i+1]
        print(r,q.day,hm(i),D.keys[k][10:],f"signal Nifty {D.spot[i]:.0f}; ask {a:.2f}, sold {hm(j+1)} at {D.bid[k,j+1]:.2f} = {(D.bid[k,j+1]/a-1)*100-.3:+.1f}% (file {q.x:+.1f}); best bid in 30 min {np.nanmax(w):.2f} low {np.nanmin(w):.2f}; Nifty at the sale {D.spot[j+1]:.0f}")
# same rule bought twice or more across settings, and rule days without a trade
M=pd.read_csv(W+'moves.csv'); m=M[M.period=='last30']; print('days with a move',m.day.nunique(),'moves/day other',round((m.dte>0).sum()/24,1),'expiry',round((m.dte==0).sum()/6,1))
c=set(T[T.caught.notna()].caught.astype(str).str.split().explode().astype(float).astype(int)); q=m[m.index.isin(c)]; print('moves any new rule/setting bought early',len(q),'of',len(m),'; of calm NOBODY',(q.calm=='NOBODY').sum(),'of',(m.calm=='NOBODY').sum(),'; of LATE',(q.calm=='LATE').sum(),'of',(m.calm=='LATE').sum())
