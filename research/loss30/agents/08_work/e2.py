import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,pandas as pd,numpy as np
X=pd.read_pickle('x.pkl');B=L.B
P=[('c20_9y','2026-12-22','13:46:14'),('c20_9y','2026-12-22','11:20:08'),('c20_9y','2026-12-22','14:37:37'),('c20_9y','2026-12-15','12:33:04'),('c20_9y','2026-12-21','09:59:36'),('fx_c20_9y','2026-12-15','10:32:23'),('fx_c20_9y','2026-12-08','14:21:06'),('fx_c20_9y','2026-12-22','13:19:21'),('c20_9y','2026-12-08','14:29:15'),('c20_9y','2026-12-15','10:52:18'),('c20_9y','2026-12-01','13:07:11'),('fx_c20_9y','2026-12-01','13:49:35'),('thr_sis','2026-12-21','09:16:02'),('thr_hw','2026-11-16','10:41:17'),('c20_9y','2026-12-08','10:15:05'),('c20_9y','2026-12-01','12:04:42')]
for b,d,h in sorted(P,key=lambda x:x[1]):
    r=X[(X.book==b)&(X.day==d)&(X.hm==h)].iloc[0];D=B.day(d);k=D.ix[B.key(r)];i=D.sec(r.t_in);S=D.spot
    ok=B.key(r).split('|');ok[-1]='PE' if r.rr=='CE' else 'CE';o=D.ix.get('|'.join(ok));g=1 if r.rr=='CE' else -1
    s5=pd.Series(S.astype(float)).ffill().ewm(alpha=.2,adjust=False).mean().values
    seg=s5[i-602:i-2];lev=seg.max() if g>0 else seg.min();best10=(S[i]-lev)*g
    print(f"\n{b} {d} {h} {r.strike:.0f}{r.rr} ask {r.ask} cost {r.cost:+.1f} best {r.peak_bid:+.1f} hold {r.hold_min:.1f}m {r.reason[:24]} | Nifty past 10min extreme (2s before) {best10:+.1f}; day range so far {np.nanmax(S[900:i])-np.nanmin(S[900:i]):.0f}")
    print(' sec | nifty | ltp bid ask(size) | other option')
    for t in(-300,-120,-60,-30,-15,-5,-2,-1,0,1,2,5,10,20,30,60,90,120,180,300,600):
        j=i+t
        if 0<=j<B.N:print(f"{t:5d} {S[j]:9.2f} {D.ltp[k,j]:8.2f} {D.bid[k,j]:8.2f} {D.ask[k,j]:8.2f} ({D.askq[k,j]:.0f})", f"{D.ltp[o,j]:8.2f}" if o is not None else '-')
