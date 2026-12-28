import sys; sys.path.insert(0,'../..'); import bench as B,pandas as pd,numpy as np
T=B.trades(); J=pd.read_csv('journal.csv'); T=T.merge(J[['day','book','t_in','ep','trig_t','trig','delay','late']],on=['day','book','t_in'],how='left'); o=[]
for day,x in T[T.book.isin(['apex_edge','edge_bracket_only','spot_pb45','t28_gap'])].groupby('day'):
    D=B.day(day)
    for r in x.itertuples():
        k=D.ix[B.key(r)]; i=D.sec(r.t_in); 
        if not r.trig_t>0: continue
        q=D.sec(r.trig_t); A,b=D.ask[k],D.bid[k]
        o.append(dict(book=r.book,day=day,n=r.Index,tm=pd.Timestamp(r.t_in+19800,unit='s').strftime('%H:%M:%S'),rr=r.rr,K=r.strike,e=r.entry,trig=r.trig,delay=r.delay,late=r.late,aT=A[q],aF=A[i],a2=A[i+2],bF=b[i],moved=(A[i]/A[q]-1)*100,flat=(r.entry/A[i]-1)*100,under_bid=r.entry<b[i],under_bid2=r.entry<np.nanmin(b[i-1:i+2]),real=r.real_net,net=r.net))
d=pd.DataFrame(o)
for g,x in d.groupby('book'):
    print(g,len(x),'ask signal->fill mean %+.2f med %+.2f dearer>0.5%%: %d cheaper: %d'%(x.moved.mean(),x.moved.median(),(x.moved>.5).sum(),(x.moved<-.5).sum()),'| book price v ask %+.2f'%x.flat.mean(),'| booked under the bid',x.under_bid.sum(),'under every bid +-1s',x.under_bid2.sum(),'| delay<=3',(x.delay<=3).sum(),'net real %+.2f booked %+.2f'%(x.real.mean(),x.net.mean()),'| delay>2: n %d moved %+.2f'%((x.delay>2).sum(),x.moved[x.delay>2].mean()))
a=d[d.book=='apex_edge']; print(a.sort_values('moved').tail(6).round(2).to_string()); print(a[a.late.notna()].round(2).to_string()); print(a[a.under_bid2].sort_values('flat').head(8).round(2).to_string())
