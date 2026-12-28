from hdr import *
O=R+'research/itm5dec/out/'
D=strike_days(); tot=c1=c2=0; t0=time.time()
print('opt files',len(glob.glob(O+'opt_20*.npz')))
for d in D:
    b=breaks(d)
    with np.load(PX+d+'.npz') as z: ks=set(map(str,z['keys']))
    with np.load(O+f'opt_{d}.npz') as z: K=set(int(k) for k in z['K']); ex=str(z['expiry']); to=float(z['t_open'])
    e=collections.Counter(x['key'].split('|')[2] for x in b)
    a=[x['key'].split('|')[2]==ex and int(x['strike']) in K for x in b]; h=[x['key'] in ks for x in b]
    tot+=len(b); c1+=sum(h); c2+=sum(a)
    print(d,'expiry in opt',ex,'log expiries',dict(e),'n',len(b),'archive',sum(h),'opt',sum(a),'strikes',len(K),'to-base',to-base_of(d))
print(tot,c1/tot,c2/tot,round(time.time()-t0,1),'s')
