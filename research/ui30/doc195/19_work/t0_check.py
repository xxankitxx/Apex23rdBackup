"""Hand check of the rules on one made-up case and one real second. No results printed."""
from core import *
day='2026-12-24'; b=100*0+LAKH
q=np.floor(LAKH/(150*65))*65; v=q*150; s=q*151; fee=1.18*(20+.0003563*v)+.00003*v+1.18*(20+.0003563*s)+.0015*s
assert abs(net(np.array([150.]),np.array([151.]),day)[0]-100*(s-v-fee)/v)<1e-12; print('units',q,'charges Rs',round(fee,2),'=',round(100*fee/v,3),'% of',v)
for p in (3.,10.,50.,150.,300.): print(p,'charges %',round(-float(net(np.array([p]),np.array([p]),day)[0]),3))
bid=np.arange(1000.,1000.+700); ask=bid+1; mid=bid+.5; age=np.zeros(700,int); age[161+0:166]=np.arange(1,6)   # a hole after second 160
R,G=outcomes(bid,ask,mid,age,day)
assert np.isclose(R[0,10],net(ask[11],bid[71],day)); assert np.isclose(R[0,103],net(ask[104],bid[166] if age[164]>3 else bid[164],day)); assert np.isnan(R[2,99]) ; assert np.isfinite(R[2,98])
r=recent([10],300); assert r[10] and r[190] and not r[191] and not r[9]
mv=move(mid,np.zeros(700,int),60); assert np.isclose(mv[60],100*(mid[60]/mid[0]-1)); print('all rules as described')
