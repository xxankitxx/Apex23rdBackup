"""The same buys on true seconds and on seconds rebuilt from minute bars. Live entries, and same-side buys every 20 minutes outside the opening range on every taped day."""
import sys; sys.argv=['build.py','deg']; src=open('build.py').read().split("if SRC=='same'")[0]; exec(src); import core; from core import ladder,RULES
rng=np.random.default_rng(4); R=[]
for a,b in pickle.load(open('o_same.pkl','rb')):
    if a and b: R.append(('live entries',a['day'],a,b))
days=sorted(json.loads(l)['day'] for l in open(M+'out2/deg.jsonl'))
for day in days:
    s=sim.load_rec(day,False); z=sim.load_rec(day,True); sp=s.spot; H,Lw=float(sp[:2701].max()),float(sp[:2701].min())
    for i in range(2760,19801,1200):
        d=1 if sp[i]>H else -1 if sp[i]<Lw else 0; k=(round((sp[i]-d*55)/50)*50.,'CE' if d>0 else 'PE')
        if not d or k not in s.P or k not in z.P or not s.P[k][i]>5: continue
        ds=DayState(day,s.prior); ds.hi,ds.lo=float(sp[:i+1].max()),float(sp[:i+1].min()); ds.or_hi,ds.or_lo=H,Lw; lv=[float(q) for q,_ in ds.ahead(float(sp[i]),d)]
        R.append(('buys every 20 min',day,row(s,day,i,*k,d,lv,H,Lw,{}),row(z,day,i,*k,d,lv,H,Lw,{})))
pct=lambda r,rule,m:(lambda q:100*(q[1]/r['e']-1))(ladder(r,*RULES[rule][:2],m))
for kind in('live entries','buys every 20 min'):
    Z=[r for r in R if r[0]==kind]; D=sorted({r[1] for r in Z}); I=rng.integers(0,len(D),(6000,len(D)))
    print('==',kind,len(Z),'buys',len(D),'days')
    for k in RULES:
        if RULES[k][0] is None: continue
        t=np.array([pct(r[2],k,'next')-pct(r[2],'today','next') for r in Z]); o=f'{k:5} true {t.mean():+.2f}'
        for m in('line','next','harsh'):
            g=np.array([pct(r[3],k,m)-pct(r[3],'today',m) for r in Z]); x=g-t; s=np.array([x[[r[1]==d for r in Z]].sum() for d in D]); c=np.array([sum(r[1]==d for r in Z) for d in D]); lo,hi=np.percentile(s[I].sum(1)/c[I].sum(1),[2.5,97.5]); o+=f' | {m} {g.mean():+.2f}, false gain {x.mean():+.2f} ({lo:+.2f} to {hi:+.2f})'
        print(o)
    for m in('line','next'): print(' today ladder level: true %.2f, rebuilt %s %.2f'%(np.mean([pct(r[2],'today','next') for r in Z]),m,np.mean([pct(r[3],'today',m) for r in Z])))
    w=lambda j,k,m:sum(pct(r[j],k,m)<=.51 for r in Z); print(' losers today/L1: true',w(2,'today','next'),w(2,'10/3','next'),'rebuilt',w(3,'today','line'),w(3,'10/3','line'))
