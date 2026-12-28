import sys,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
Q=pd.read_pickle('stops.pkl');pd.set_option('display.width',250);o=[]
print('trigger over 3 s after first crossing:',(Q.trig_s>3).sum(),'worst',Q.trig_s.max()); print(Q[Q.trig_s>3][['day','book','key','entry','lim','p_cross','trig','trig_s','bid','basis']].round(2).to_string())
for d,g in Q.groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        k=D.ix[r.key];i=D.sec(r.t_in);t=int(r.t_out-r.delay)-D.base;j=D.sec(r.t_out);e=r.entry;pc=lambda p:(p/e-1)*100
        bd,ak,lt=D.bid[k],D.ask[k],D.ltp[k];L=-r.lim
        w=slice(max(i,t-60),t+1); s=(ak/bd-1)*100
        # was the price ever really under the limit within 1 s of the trigger on last, bid and middle
        a=slice(t-1,t+2); mid=pc((bd+ak)/2)
        P=pc(bd) if r.basis=='bid' else pc(lt)
        und=P[t-1:t+2]<=L
        fut=P[t+1:t+4]; back=np.nanmax(fut) > L
        sp0=np.nanmax(s[a]); med=np.nanmedian(s[max(0,t-300):t+1])
        # what the bid did afterwards
        A=pc(bd); 
        o.append(dict(ix=r.Index,sp0=sp0,med=med,odd_last=(r.basis=='last') and np.nanmin(A[a])>L+.5,wide=(r.basis=='bid') and sp0>2 and sp0>2*med and np.nanmin(mid[a])>L,one=back,rec3=np.nanmax(P[t+1:t+4])>L,rec10=np.nanmax(P[t+1:t+11])>L,
          rec1pt=np.nanmax(P[t+1:t+4])>L+1,b60=A[min(t+60,B.N-1)],b300=A[min(t+300,B.N-1)],b600=A[min(t+600,B.N-1)],mx600=np.nanmax(A[t:t+600]),mn600=np.nanmin(A[t:t+600]),book_bid=A[j]))
Q=Q.join(pd.DataFrame(o).set_index('ix'));Q.to_pickle('stops3.pkl')
def f(g):return pd.Series(dict(n=len(g),days=g.day.nunique(),odd_last=g.odd_last.sum(),wide=g.wide.sum(),no_cross=g.cross.isna().sum(),rec3=g.rec3.sum(),rec3_1pt=g.rec1pt.sum(),rec10=g.rec10.sum(),sold=g.book_bid.mean(),b60=g.b60.mean(),b300=g.b300.mean(),b600=g.b600.mean(),up600=(g.mx600>0).mean()*100))
print(Q.groupby('fam').apply(f).round(2).to_string())
for n in ('odd_last','wide','rec1pt','rec3'):
    x=Q[Q[n]];y=Q[~Q[n]];print(n,'yes: sold %.2f later 1/5/10 min %.2f %.2f %.2f | no: %.2f  %.2f %.2f %.2f'%(x.book_bid.mean(),x.b60.mean(),x.b300.mean(),x.b600.mean(),y.book_bid.mean(),y.b60.mean(),y.b300.mean(),y.b600.mean()),len(x),x.day.nunique())
print(Q[Q.odd_last|Q.wide][['day','book','key','entry','lim','trig','fill','bid','sp0','med','odd_last','wide','b60','b300','b600','mx600','mn600']].round(2).to_string())
