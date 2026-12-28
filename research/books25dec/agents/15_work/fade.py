import sys,json,pickle; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
P=pickle.load(open('pres.pkl','rb')); L=json.load(open('D:/ApexOptions/data/learning/day_levels.json'))
EXP={'2026-11-17','2026-11-23','2026-12-01','2026-12-08','2026-12-15','2026-12-22'}
hm=lambda i:f"{9+i//3600:02d}:{i%3600//60:02d}"
def sg(d):
    cs=[float(L[k]['close']) for k in sorted(L) if k<d and (L[k] or {}).get('close')][-21:]
    return float(np.std(np.diff(np.log(cs)),ddof=1)) if len(cs)>=11 else None
for d in B.days():
    if d<'2026-11-16': continue
    s=B.day(d).spot[900:]; r=sg(d); em=s[59]*r if r else None; out=[]; mx={}
    for W,Z,bk in((20,.6,'fade20'),(60,.7,'fade60')):
        last={1:-9**9,-1:-9**9}; sig=[]; m=0
        for i in range(W*60+59,21600,60):
            mv=float(np.nanmean(s[i-10:i+1])-np.nanmean(s[i-W*60-10:i-W*60+1])); m=max(m,abs(mv)/em if em else 0)
            if em and abs(mv)>=Z*em:
                k=1 if mv>0 else -1
                if i-last[k]>=W*60: last[k]=i; sig.append(hm(900+i))
        out.append(f"{bk} signals {sig} biggest {m:.2f} of {Z} | took {[(t[0],hm(int(t[2])-B.day(d).base)) for t in P[d][bk]['tr']]}")
    print(d,'EXPIRY' if d in EXP else '','sigma pts',round(em or 0),'; '.join(out),'fade60x',[(t[0],hm(int(t[2])-B.day(d).base)) for t in P[d]['fade60x']['tr']])
