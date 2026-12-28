import json,os,numpy as np,glob,sys
S='D:/ApexOptions/research/itm5dec/out/'
D=json.load(open('D:/ApexOptions/data/learning/fall_levels.json'))['days']
def ff(x):
    ok=np.isfinite(x); idx=np.where(ok,np.arange(len(x)).reshape([-1]+[1]*(x.ndim-1)),0); np.maximum.accumulate(idx,axis=0,out=idx)
    r=np.take_along_axis(x,idx,axis=0); return r
for p in sorted(glob.glob(S+'opt_20*.npz')):
    d=os.path.basename(p)[4:14]
    if d<'2026-12-01' or d not in D: continue
    z=np.load(p,allow_pickle=True); b=D[d]
    if str(z['expiry'])!=b['expiry']: print(d,'expiry differs',str(z['expiry']),b['expiry']); continue
    K=z['K'].astype(float); l=ff(z['ltp'][:400].astype(float)); q=ff(z['ttq'][:400].astype(float)); out=[]; over=0
    for k,v in b['levels'].items():
        s,rr=k.split('|'); j=np.where(K==float(s))[0]
        if not len(j) or v['H']<10: continue
        c=0 if rr=='CE' else 1
        for m in range(1,6):
            i=60*m-1; px=l[i,j[0],c]
            if px>=v['H']: over+=1; out.append((k,m,round(px,1),v['H'],'vol x %.1f'%(q[i,j[0],c]/m/v['vf'])))
    print(d,'levels',len(b['levels']),'over top',over,out[:8])
