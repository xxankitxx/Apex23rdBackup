import sys; sys.path[:0]=['D:/ApexOptions/research/loss30','D:/ApexOptions/research/loss30/agents/01_work']; import tools as L,pandas as pd,numpy as np
R=pd.read_pickle('D:/ApexOptions/research/loss30/agents/01_work/real.pkl'); R=R[R.period=='last30'].sort_values('book'); R['b']=R.t_in.round(); U=R.drop_duplicates(['day','rr','strike','b'])
A=R[R.book=='apex_edge']
sets={'STRAIGHT':U[U.how=='STRAIGHT'].nsmallest(6,'cost'),'STRAIGHT live':A[A.how=='STRAIGHT'],'DEAR lost':U[U.dear&(U.cost<=0)&U.ex if 'ex' in U else U.dear&(U.cost<=0)&(U.ep_type=='SPOT-RETEST')].nlargest(6,'prem60'),'DEAR live lost':A[A.dear&(A.cost<=0)].nlargest(6,'prem60'),'DEAR live won':A[A.dear&(A.cost>0)].nlargest(6,'prem60'),'BACK live':A[A.how=='UP_10'].nsmallest(7,'cost')}
for n,x in sets.items():
    print('==',n)
    for r in x.itertuples():
        D=L.B.day(r.day); k=D.ix[L.B.key(r)]; i=D.sec(r.t_in); sg=1 if r.rr=='CE' else -1
        h=pd.to_datetime(r.t_in+19800,unit='s').strftime('%H:%M:%S')
        print(r.day[5:],h,r.book,int(r.strike),r.rr,r.ep_type[5:],'ask%.1f'%r.ask,'net%.1f'%r.cost,'best%.1f@%.1fm'%(r.peak_bid,r.t_peak),'hold%.1f'%r.hold_min,'| ltp% -300,-60,-20,-5:',*[round((D.ltp[k,i-s]/r.ask-1)*100,1) for s in(300,60,20,5)],'| bid% 5,15,30,60,120,300:',*[round((D.bid[k,min(i+s,D.ltp.shape[1]-1)]/r.ask-1)*100,1) for s in(5,15,30,60,120,300)],'| Nifty our way -300,-60,-10 | +10,60,120,300:',*[round((D.spot[i]-D.spot[i-s])*sg) for s in(300,60,10)],*[round((D.spot[i+s]-D.spot[i])*sg) for s in(10,60,120,300)],'| R%.0f f%.2f leg%s'%(r.R,r.f,r.leg) if r.R==r.R else '','iv%.2f'%r.iv_rise if r.iv_rise==r.iv_rise else '')
print('== table'); R['dl']=R.dear&(R.cost<=0); R['bk']=R.how.isin(['UP_5','UP_10'])
for b,g in R.groupby('book'):
    p=g[g.ep_type=='SPOT-PULLBACK']; q=g[g.ep_type!='SPOT-PULLBACK']; big=g[g.slip_pct>1]
    print(b,len(g),'lost',(g.cost<=0).sum(),'straight',(g.how=='STRAIGHT').sum(),'small',(g.how=='SMALL_UP').sum(),'back',g.bk.sum(),'dear',g.dear.sum(),'dear lost',g.dl.sum(),'| dear among pullbacks',p.dear.sum(),'lost',p.dl.sum(),round(p[p.dear].cost.mean(),2),'| among breakouts',q.dear.sum(),'lost',q.dl.sum(),round(q[q.dear].cost.mean(),2) if len(q) else '','not dear',round(q[~q.dear].cost.mean(),2) if len(q) else '','| ask >1% over signal',len(big),'lost',(big.cost<=0).sum(),round(big.cost.mean(),2),'| paid above 10-min avg',(g.vs_avg10>0).sum(),'pullbacks above avg',(p.vs_avg10>0).sum())
A=R[R.book=='apex_edge']; print('time to first -5% etc: hold of straight/small losers median',A[A.how.isin(['STRAIGHT','SMALL_UP'])].hold_min.median()); print('reasons',A.groupby([A.reason.str[:5],A.cost<=0]).size())
P=A[(A.ep_type=='SPOT-PULLBACK')]; print('live pullbacks dearer than at the same Nifty level:'); print(P[P.dear_lvl>0][['day','minute','rr','strike','dear_lvl','lvl_min','cost','how']].round(2).to_string())
x=P[P.t_peak==P.t_peak]; print('after buy: Nifty kept falling: bid low within 60s',P.groupby('how').dip60.median().round(1).to_dict())
