"""Is 112.20, booked on Monday 19 October 09:44:11, the price of Friday 16 October? And when did the option last trade there on Monday?"""
import hdr, os, numpy as np
K='NIFTY|OPT|2026-10-19|23050|CE'
for d in ('2026-10-16','2026-10-19'):
    p=f'D:/ApexOptions/research/books25dec/px/{d}.npz'
    if not os.path.exists(p): print(d,'no archive'); continue
    f=np.load(p,allow_pickle=False); k=[str(x) for x in f['keys']]
    if K not in k: print(d,'option not in the archive'); continue
    m=f['a'][k.index(K)][:,:5]; ok=np.isfinite(m[:,0])&(m[:,0]>0); w=np.flatnonzero(ok); hm=lambda i:'%02d:%02d:%02d'%tuple(int((int(f['base'])+i+19800)%86400//q%r) for q,r in ((3600,24),(60,60),(1,60)))
    print(d,'first',hm(w[0]),m[w[0]],'| last',hm(w[-1]),m[w[-1]])
    if d=='2026-10-16': print('   last ten different prices',[round(float(x),2) for x in m[w,0][np.r_[True,np.diff(m[w,0])!=0]][-10:]])
    else:
        i=1792383251-int(f['base']); a=w[w<=i]; n=np.flatnonzero(np.abs(m[:i+1,0]-112.2)<.3); print('   low and high before the purchase',m[a,0].min(),m[a,0].max(),'| last second near 112.2 before it',hm(n[-1]) if len(n) else 'none')
