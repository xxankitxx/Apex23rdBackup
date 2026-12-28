from com import *
G=pd.concat([pd.read_pickle(W+f'g{n}.pkl') for n in range(3)]); G=G[G.day.isin(L.L30[::2])]; G['hit']=G.best>=25
for e,x in (('expiry',G[G.dte==0]),('other',G[G.dte>0])):
    print('=== ODD DAYS ONLY',e,'days',x.day.nunique(),'rows',len(x),'hit rate %.3f bracket %.2f hold %.2f'%(x.hit.mean(),x.x.mean(),x.hold.mean()))
    for c in 'minute ask m1 m5 m15 m30 m60 mday room_ext off_opp since_ext since_opp r10 r30 r60 pos30 eff30 squeeze tv tv_pts o1 o5 o15 opp5 dte'.split():
        q=pd.qcut(x[c].rank(method='first'),5,labels=False); t=x.groupby(q).agg(lo=(c,'min'),hit=('hit','mean'),br=('x','mean'),ho=('hold','mean')); dd=x.groupby([q,'day']).x.mean().unstack(); 
        print(f"{c:10s}",' | '.join(f"{a:8.2f}: {h*100:4.1f}% {b:+5.2f} {o:+5.2f}" for a,h,b,o in t.values))
