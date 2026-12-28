import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,numpy as np,pandas as pd
d=pd.concat([pd.read_csv(f) for f in glob.glob('out_*_*.csv')]).sort_values('id').reset_index(drop=True)
d.to_csv('out_all.csv',index=False)
print(len(d),'different trades',d.day.nunique(),'days; not of the group\'s expiry',(~d.same_expiry).sum(),'; held seconds',d.held_s.sum())
print('entry, strikes in the money (forward):',d.fwd_in.value_counts().sort_index().to_dict(),'| Nifty:',d.spot_in.value_counts().sort_index().to_dict())
rng=np.random.default_rng(12); 
def boot(g,col):
    q=g.groupby('day').agg(h=('held_s','sum'),o=(col,'sum'),n=('id','size'),k=(col,lambda x:(x>0).sum())); v=q.values; i=rng.integers(0,len(v),(5000,len(v))); s=v[i].sum(1)
    return np.percentile(100*s[:,1]/s[:,0],[2.5,97.5]).round(1),np.percentile(100*s[:,3]/s[:,2],[2.5,97.5]).round(1)
def line(nm,g):
    for m in ('fwd','spot'):
        o=g[m+'_out_s']; h=g[o>0]
        bs,bt=boot(g,m+'_out_s')
        print(f"{nm:26s}{m:5s} trades {len(g):4d} days {g.day.nunique():2d} | ever outside {len(h):3d} = {100*len(h)/len(g):4.1f}% {bt} | seconds held {g.held_s.sum():7d} outside {o.sum():6d} = {100*o.sum()/g.held_s.sum():4.1f}% {bs} | deep ITM trades {(g[m+'_deep_s']>0).sum()} s {g[m+'_deep_s'].sum()} | OTM trades {(g[m+'_otm_s']>0).sum()} s {g[m+'_otm_s'].sum()} | when outside: median {h[m+'_out_s'].median() if len(h) else 0:.0f}s, longest {h[m+'_out_s'].max() if len(h) else 0}s, at the sale outside {h[m+'_last_out'].sum()} | opposite option outside {100*g[m+'_opp_out_s'].sum()/g.held_s.sum():.1f}% of seconds, {(g[m+'_opp_out_s']>0).sum()} trades")
A=d.who.str.contains('account'); P=d.who.str.contains('apex_edge'); O=d.who.str.contains('spot_orb45')
line('all different trades',d); line('account',d[A]); line('Pullback',d[P]); line('Opening range',d[O]); line('two live books',d[P|O])
line('account Oct',d[A&(d.day<'2026-11')]); line('account Nov',d[A&(d.day>='2026-11')&(d.day<'2026-12')]); line('account Dec',d[A&(d.day>='2026-12')])
# winners and losers, big winners
for m in ('fwd',):
    g=d; win=g.res>0; big=g.pct>=10
    for nm,q in (('winners',win),('losers',~win),('sold 10 % or more up',big),('20 % or more',g.pct>=20)):
        h=g[q]; print(f"{nm:22s} n {len(h):3d} ever outside {(h[m+'_out_s']>0).sum():3d} deep {(h[m+'_deep_s']>0).sum():3d} otm {(h[m+'_otm_s']>0).sum():3d} | share of seconds {100*h[m+'_out_s'].sum()/h.held_s.sum():.1f}% (deep {100*h[m+'_deep_s'].sum()/h.held_s.sum():.1f}%, otm {100*h[m+'_otm_s'].sum()/h.held_s.sum():.1f}%) sum Rs {h.res.sum():.0f} of which trades outside {h.res[h[m+'_out_s']>0].sum():.0f}")
x=d[d.fwd_out_s>0].sort_values('fwd_out_s',ascending=False)
pd.set_option('display.width',250)
print(x[['day','who','rr','strike','held_s','fwd_in','fwd_end','fwd_maxg','fwd_ming','fwd_out_s','fwd_deep_s','fwd_otm_s','fwd_first','spot_out_s','pct','res']].to_string())
