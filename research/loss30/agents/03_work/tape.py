import sys; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd,numpy as np
A=pd.read_pickle('A.pkl'); A['time']=pd.to_datetime(A.t_in+19800,unit='s').dt.strftime('%H:%M:%S'); l=A[A.period=='last30']
def go(x):
    for _,r in x.iterrows():
        D=L.B.day(r.day); k=D.ix[r.key]; i=int(r.t_in)-D.base; z=int(r.t_out)-D.base; d=1 if r.rr=='CE' else -1; P=[-300,-120,-60,-30,-10,0,5,10,20,30,60,120,z-i]
        print(r.day,r.time,int(r.strike),r.rr,r.book[8:],f"{r.cost:+.1f} held {r.hold_min:.1f}",r.reason,'| sec:nifty our way/ask/bid',' '.join(f"{p}:{(D.spot[i+p]-D.spot[i])*d:+.1f}/{D.ask[k,i+p]:.1f}/{D.bid[k,i+p]:.1f}" for p in P if p<=z-i),'max spot age in trade',round(float(np.nanmax(D.age[D.ix[L.B.SPOT],i:z+1])),0))
print('STRAIGHT'); go(l[l.how=='STRAIGHT'].nsmallest(9,'cost')); go(l[(l.how=='STRAIGHT')&(l.dte>0)].nsmallest(5,'cost'))
print('DEAR'); go(l[l.dear].nsmallest(9,'cost').tail(7)); n=l[(l.dte>0)&(l.dear60>2)]; print('normal, ask 2 % above fair',len(n),n.cost.mean()); go(n.nsmallest(5,'cost'))
print('GAVE'); go(l[(l.cost<=0)&(l.peak_bid>=10)].assign(g=lambda v:v.peak_bid-v.cost).nlargest(7,'g')); n=l[(l.dte>0)&(l.cost<=0)]; go(n.nlargest(3,'peak_bid'))
for bk in('spot_dc12_t12','spot_dc12_t12_first'):
    x=L.facts(); x=x[(x.book==bk)&(x.period=='last30')&(x.dte==0)]; h=x.prem300>30; print(bk,'expiry >30 %',h.sum(),(x.cost[h]<=0).sum(),x.cost[h].mean(),'winners',x.cost[h][x.cost[h]>0].round(0).tolist(),'rest',(~h).sum(),(x.cost[~h]<=0).sum(),x.cost[~h].mean(), 'time median',x.minute[h].median())
