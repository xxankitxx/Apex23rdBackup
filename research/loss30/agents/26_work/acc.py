# accounts from saved scores: acc.py PATTERN DRAWS
from lib import *; import glob,pickle,csv,os
pat,B=sys.argv[1],int(sys.argv[2]); r=np.random.default_rng(3); rows=[]; out=[]
P=L_pair=None
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
def pool(p,ds):
    R=L.acct(p,[DAYS[d] for d in ds]); c=np.array([x['cost'] for x in R['trades']]); return R['days'],len(c),int((c<=0).sum()),c.mean()
def samek(s,D,T,ds):
    v=[]; n=[]
    for d in ds:
        k=int((di[T]==d).sum()) if len(T) else 0; i=np.flatnonzero((di==d)&np.isfinite(s)&~re); i=r.permutation(i); G=[]; m=1.
        for j in i:
            if len(G)>=k: break
            if all(t[j]>=tout[g] or tout[j]<=t[g] for g in G): G.append(j); m*=1+cost[j]/100
        v.append((m-1)*100); n+=G
    return np.mean(v),cost[n].mean() if n else np.nan
for f in sorted(glob.glob(f's_*{pat}*.pkl')):
    s,q=pickle.load(open(f,'rb')); ds=np.unique(di[np.isfinite(s)]); a=pool(['apex_edge','orb_right'],ds); b=pool(['apex_edge'],ds); z=f[2:-4]
    if not out or out[-1][0]!=len(ds): print(len(ds),'days | live pair',f'losing days {(a[0]<0).sum()} lost {a[2]} of {a[1]} avg {a[3]:.2f} day {a[0].mean():.2f}','| Pullback alone',f'losing days {(b[0]<0).sum()} lost {b[2]} of {b[1]} avg {b[3]:.2f} day {b[0].mean():.2f}')
    for h,Q in enumerate((50,80,90)):
        D,T=account(s,q[:,h],ds); l=line(D,T); o=D.values
        sh=[]; 
        for _ in range(B): e,g=account(shuffled(s,r),q[:,h],ds); sh.append((e.mean(),cost[g].mean() if len(g) else 0))
        sk=[samek(s,D,T,ds) for _ in range(B)]; sh,sk=np.array(sh),np.array(sk); g=rng(o-a[0].values); out.append((len(ds),))
        pc=lambda A,x:round(100*np.nanmean(A>=x))
        print(z,f'q{Q}',f"losing days {l['losing_days']}/{l['days']} lost {l['lost']}/{l['trades']} avg {l['avg']} day {l['day']} nobest {l['no_best']} odd {o[::2].mean():.2f} even {o[1::2].mean():.2f}",'| shuffled day',round(sh[:,0].mean(),2),'as good',pc(sh[:,0],l['day']),'% trade',round(sh[:,1].mean(),2),pc(sh[:,1],l['avg'] or -99),'% | same count random day',round(sk[:,0].mean(),2),pc(sk[:,0],l['day']),'% trade',round(np.nanmean(sk[:,1]),2),pc(sk[:,1],l['avg'] or -99),'% | against pair',g)
        rows+=[(z,f'top{100-Q}%','model account',DAYS[d],round(a[0].iloc[k],2),round(o[k],2),int((di[T]==d).sum())) for k,d in enumerate(ds)]
new=not os.path.exists('rules.csv')
with open('rules.csv','a',newline='') as h:
    w=csv.writer(h); new and w.writerow('idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')); w.writerows(rows)
