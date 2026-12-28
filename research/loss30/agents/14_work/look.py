import sys,json; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,pandas as pd,numpy as np
T=pd.read_pickle('T2.pkl'); W=[('apex_edge','2026-12-08','13:37:36'),('apex_edge','2026-12-22','09:56:35'),('apex_edge','2026-12-15','09:38:08'),('apex_edge','2026-12-15','09:27:10'),('orb_right','2026-12-08','10:00:22'),('spot_orb45','2026-11-16','10:46:48'),('apex_edge','2026-11-09','09:44:44'),('apex_edge','2026-11-18','09:25:44'),('apex_edge','2026-12-24','11:06:54'),('apex_edge','2026-10-28','09:43:28'),('apex_edge','2026-10-28','10:47:08'),('apex_edge','2026-12-11','10:14:46'),('apex_edge','2026-12-14','10:09:49'),('spot_orb45','2026-12-22','10:04:16'),('spot_orb45','2026-12-07','10:16:51')]
for b,d,t in W:
    x=T[(T.book==b)&(T.day==d)&(T.buy==t)].iloc[0]; D=L.B.day(d); k=D.ix[x.key]; i=int(x.i)
    print('\n',b,d,t,x.key[-8:],'z',round(x.z,1),'result',round(x.cost,1),x.reason); print('  ',' | '.join(f"{n:+d}s N{D.spot[i+n]:.0f} {D.ltp[k,i+n]:.2f} ({D.bid[k,i+n]:.2f}/{D.ask[k,i+n]:.2f})" for n in (-300,-60,-10,-3,-2,-1,0,1,2,3,10,30,60,120)))
    if b!='orb_right':
        r=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf8')); r=r.get('books',r)
        q=[y for y in r[b]['trades'] if y['time_in']==t]
        if q: q=q[0]; print('   record: signal price',q.get('trigger_ltp'),'entry',q['entry'],'bid/ask',q.get('entry_bid'),q.get('entry_ask'),'delay',q.get('fill_delay_s'),'IV',q.get('iv_in'),'|',q['why'][:110])
