from lib import *
x=pd.read_pickle('a1.pkl'); rng=np.random.default_rng(3); days=sorted(x.day.unique()); odd=set(days[::2])
def ci(v,d):
    s=pd.DataFrame(dict(v=v.values,d=d.values)).dropna().groupby('d').v.agg(['sum','count']).values
    if len(s)<4: return (np.nan,np.nan)
    i=rng.integers(0,len(s),(4000,len(s))); return tuple(np.percentile(s[i,0].sum(1)/s[i,1].sum(1),[2.5,97.5]))
def line(n,g):
    s=f"{n:52}{len(g):5}/{g.day.nunique():2}d "
    for m in (5,10,30):
        ex=(g[f'e{m}']-g[f'ce{m}']); c=ci(ex,g.day); s+=f"| {m:2}m end {g[f'e{m}'].mean():+5.1f} avg {g[f'a{m}'].mean():+5.1f} rnd {g[f'ce{m}'].mean():+5.1f}/{g[f'de{m}'].mean():+5.1f} exc {ex.mean():+5.1f} ({c[0]:+.1f},{c[1]:+.1f}) "
    o=g.day.isin(odd); ex=g.e30-g.ce30; e1=g.e10-g.ce10
    print(s+f"| exc10 odd {e1[o].mean():+.1f} even {e1[~o].mean():+.1f} exc30 odd {ex[o].mean():+.1f} even {ex[~o].mean():+.1f} | up after30 {100*(g.e30.dropna()>0).mean():.0f}% hi30 {g.hi30.mean():+.0f}")
print('ALL SALES'); u=x.sort_values('t_out').drop_duplicates(['day','rr','strike','why',]); line('all rows',x)
for f,g in sorted(x.groupby('fam'),key=lambda z:('live' not in z[0],z[0])):
    print('##',f); line('  all',g)
    for w,h in g.groupby('why'):
        if len(h)>=(5 if 'live' in f else 20): line('  '+w,h)
print('## by reason, all families, one sale a contract a minute')
y=x.sort_values(['why','day','rr','strike','t_out']); q=y.groupby(['why','day','rr','strike']).t_out.diff(); y=y[~(q<=60)]
for w,h in y.groupby('why'):
    if len(h)>=20: line('  '+w,h); line('     expiry day',h[h.dte==0]); line('     other days',h[h.dte!=0])
