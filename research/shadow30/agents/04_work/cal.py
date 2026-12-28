from lib import *
import collections
R=raw(); R=R[R.t_out.notna()&R.day.isin(B.days())]; pm={'spot_dual_rg':RG,'spot_dual_lvl':LVL,'lvl_trail':LT}
R=R[R.book.isin(pm)].sort_values('day'); a=collections.defaultdict(list)
for r in R.itertuples():
    D=B.day(r.day)
    if r.key not in D.ix: continue
    o=type('o',(),dict(day=r.day,key=r.key,rr=r.rr,t_in=r.t_in,entry=r.entry,pb=r.pb,lv=r.lv_ahead)); k=D.ix[r.key]; i,j=D.sec(r.t_in),D.sec(r.t_out); act=(D.bid[k,j]/D.ask[k,i]-1)*100-.3
    for tol in(0,.3,.6,1.):
        v,s,w=run(o,pm[r.book],tol=tol); a[(r.book,tol)].append((s-j,v-act))
for q in sorted(a): z=np.array(a[q]); print(q,len(z),'within 5s %.0f%%'%(100*(abs(z[:,0])<=5).mean()),'within 1%% %.0f%%'%(100*(abs(z[:,1])<=1).mean()),'mean %.2f abs %.2f'%(z[:,1].mean(),abs(z[:,1]).mean()))
