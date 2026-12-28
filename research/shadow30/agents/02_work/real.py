from lib import *
for day,K,rr,a,b in (('2026-12-08',25900,'CE',2745,4262),('2026-11-25',25750,'PE',13913,20700),('2026-12-10',25950,'PE',5303,5961),('2026-12-21',25650,'PE',3288,4606),('2026-12-17',0,'',0,0)):
    if not K: continue
    d=Live(day); q=d.px(K,rr); hm=lambda i:f'{(i+33300)//3600:02d}:{(i+33300)%3600//60:02d}:{(i+33300)%60:02d}'
    seg=q[2][a:b+1]; p=a+int(np.nanargmax(seg)); print(day,K,rr,'ask in',q[1][a],'best bid',seg.max(),hm(p),'bid out',q[2][b],hm(b),'| Nifty in/out',d.S[a].round(1),d.S[b].round(1),'range',np.nanmin(d.S[:2701]).round(1),np.nanmax(d.S[:2701]).round(1))
d=Live('2026-12-10'); S=d.S; i=int(np.nanargmin(S[:2701])); print('10 Dec low second',i,S[i-3:i+4]); d=Live('2026-12-08'); print('8 Dec max 09:15:59-10:00:59',np.nanmax(d.S[59:2760]))
f=B.trades(); f=f[(f.book=='spot_ft_prem10')&(f.day=='2026-12-04')]; print(len(f),(f.real_net>0).sum(),f.ret.mean(),f.real_net.mean())
