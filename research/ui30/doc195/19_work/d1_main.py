"""The 198 comparisons of the design, all at once: 132 (more than nothing after charges? better than the next equal moment later that day?) + 66 against control A, as asked."""
from stats import *
bt=Boot(); S=U['sp180']; print(int(S.sum()),'breaks,',len(set(U['day'][S])),'days,',len(EXP),'expiry days; opposite test',len(O['day']))
H1=np.array([d<='2026-11-30' for d in DAYS]); res=[]; draws=[]
def add(name,way,h,q,di,v):
    ok=np.isfinite(v); di,v=di[ok],v[ok].astype(float); e,b=bt(di,v); se=np.nanstd(b); s=np.bincount(di,v,len(DAYS)); n=np.bincount(di,minlength=len(DAYS)); keep=np.ones(len(DAYS),bool); keep[np.argsort(-s)[:3]]=False
    res.append(dict(name=name,way=way,min=MIN[h],q=q,n=len(v),days=int((n>0).sum()),lost=int((v<=0).sum()),win=int((v>0).sum()),est=e,lo=np.nanpercentile(b,2.5),hi=np.nanpercentile(b,97.5),se=se,med=float(np.median(v)),
        h1=s[H1].sum()/max(1,n[H1].sum()),h2=s[~H1].sum()/max(1,n[~H1].sum()),wo3=s[keep].sum()/n[keep].sum(),up=int((s[n>0]>0).sum())))
    draws.append(np.nan_to_num(np.abs(b-e)/se))
def cell(name,way,z,m,p=''):
    for h in range(3):
        r=z[p+'res%d'%h][m]; di=z['di'][m]; add(name,way,h,'after charges',di,r); add(name,way,h,'minus later',di,r-z[p+'N%d'%h][m]); add(name,way,h,'minus any',di,r-z[p+'A%d'%h][m])
for nm,g in groups(U): cell(nm,'at once',U,S&g); cell(nm,'after 60 s',U,S&g&U['stay'],'L')
for nm,m in (('Put falls through, buy the call',~O['ce']),('Call falls through, buy the put',O['ce'])): cell(nm,'opposite',O,m)
mx=np.array(draws).max(0); q95=np.percentile(mx,95); print(len(res),'comparisons, corrected yardstick',round(q95,2),'standard errors')
for r in res: t=abs(r['est'])/r['se']; r['p']=float((mx>=t).mean()); r['clo'],r['chi']=r['est']-q95*r['se'],r['est']+q95*r['se']; r['see']=2.8*r['se']; r['seec']=(q95+.84)*r['se']
pickle.dump((res,q95),open(W+'main.pkl','wb')); f=lambda v:'%+.2f'%v
for r in res:
    print(f"{r['name'][:31]:31s}|{r['way']:10s}|{r['min']:2d} min|{r['q']:13s}|n {r['n']:5d} days {r['days']:2d}|"+(f"lost {r['lost']} won {r['win']}|" if r['q']=='after charges' else '')+f"{f(r['est'])} ({f(r['lo'])} to {f(r['hi'])})|corr {f(r['clo'])} to {f(r['chi'])} p {r['p']:.3f}|mid {f(r['med'])}|halves {f(r['h1'])} {f(r['h2'])}|wo3 {f(r['wo3'])}|days up {r['up']}|sees {r['see']:.2f}")
print('alone beyond 1 in 20: above',sum(r['lo']>0 for r in res),'below',sum(r['hi']<0 for r in res),'| after correction: above',sum(r['p']<.05 and r['est']>0 for r in res),'below',sum(r['p']<.05 and r['est']<0 for r in res))
