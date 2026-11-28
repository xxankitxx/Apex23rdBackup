import numpy as np, fplab as L, time
rng=np.random.default_rng(1)
for a,b,sig,T,mu in [(68,35,9,30,0),(40,35,12,30,0),(68,35,9,30,0.5),(30,60,7,30,-0.3)]:
    n=20000; steps=1800; dt=T/steps
    x=np.zeros(n); alive=np.ones(n,bool); up=np.zeros(n,bool); dn=np.zeros(n,bool)
    for s in range(steps):
        x[alive]+=mu*dt+sig*np.sqrt(dt)*rng.standard_normal(alive.sum())
        u=alive&(x>=a); d=alive&(x<=-b); up|=u; dn|=d; alive&=~(u|d)
    print((a,b,sig,T,mu),'series',[round(v,4) for v in L.first_passage(a,b,sig,T,mu)],'mc',round(up.mean(),4),round(dn.mean(),4),round(alive.mean(),4))
print('touch', L.touch_prob(68,9,30))
t=time.time()
S=L.real_session('2026-11-27'); print('27 Nov session', S is not None, time.time()-t)
tr=L.run_day(S); print(time.time()-t)
for x in tr: print(L.FL.hm(x['i']), x['i']%60, x['side'], x['K'], round(x['entry'],2), x['why'], round(x['ret'],2), 'peak',round(x['peak'],1),'sig',round(x['sig'],2),'need',round(x['fp_a']),round(x['fp_b']),'p',round(x['fp_p_tgt'],3),round(x['fp_p_stop'],3),'gt',round(x['gt'],2))
