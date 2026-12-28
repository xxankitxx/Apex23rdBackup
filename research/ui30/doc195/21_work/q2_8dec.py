from core import *
P=pickle.load(open('state.pkl','rb'));c=P['col'];A=P['R']['2026-12-08'];g=lambda k:A[:,c.index(k)]
print('rows',len(A),'calls',int((g('rr')==0).sum()),'puts',int((g('rr')==1).sum()))
hr=(g('i')*5+33300)/3600
for lo in np.arange(9,15.1,.5):
    m=(hr>=lo)&(hr<lo+.5)
    if m.any():
        o=[]
        for rr in (0,1):
            q=m&(g('rr')==rr);o.append(f"{'CE' if rr==0 else 'PE'} n {q.sum():3d}"+(f" K {np.median(g('K')[q]):.0f} mid {np.median(g('mid')[q]):6.1f} spread {np.median((g('ask')-g('bid'))[q]):.2f} iv {100*np.median(g('iv')[q]):5.1f} otm {100*np.nanmedian(g('ivo')[q]):5.1f} delta {np.median(g('delta')[q]):+.2f}" if q.any() else ''))
        print(f"{int(lo):02d}:{int(lo%1*60):02d} index {np.median(g('S')[m]):.1f} future {np.median(g('F')[m]):.1f} forward {np.median(g('Fs')[m]):.1f} | "+' | '.join(o))
z=np.load('C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/x/2026-12-08.npz');K=z['K'];Q=z['Q'].astype(float)/20
print('strikes',K.tolist(),'expiry',z['exp'])
for hh,mm in ((10,0),(11,0),(12,0),(12,30),(13,0),(13,30),(14,0)):
    n=(hh*3600+mm*60-33300)//5;j=np.argsort(np.abs(K-z['F'][n]))[:3];print(f"{hh:02d}:{mm:02d} future {z['F'][n]:.1f} index {z['S'][n]:.1f}",' '.join(f"{K[a]} CE {Q[n,a,0,0]:.2f}/{Q[n,a,0,1]:.2f} PE {Q[n,a,1,0]:.2f}/{Q[n,a,1,1]:.2f} parity {K[a]+Q[n,a,0].mean()-Q[n,a,1].mean():.1f}" for a in sorted(j)))
