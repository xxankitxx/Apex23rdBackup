import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd
for dd in ('23','24'):
    d=pd.read_csv(f'ev_held_{dd}.csv',encoding='cp1252'); u=d[d.halted==0]
    print('==',dd,'rows',len(d),'unpaused',len(u),'out col',u.out.value_counts(dropna=False).to_dict())
    d['hm']=pd.to_datetime(d['at']+19800,unit='s').dt.strftime('%H:%M:%S')
    for (k,t),g in d.groupby(['key','t_in'],sort=False):
        x=g[g.halted==0]; o=x.out==1
        print(k[10:],g.src.iloc[0],g.hm.iloc[0],g.hm.iloc[-1],'rows',len(g),'unpaused',len(x),'outside',int(o.sum()),'%.1f%%'%(100*o.mean()),
              'first/last out',(x.hm[o].iloc[0],x.hm[o].iloc[-1]) if o.any() else None)
    print(u.scope.str.extract(r'^(\d)/8 fresh')[0].value_counts(dropna=False).to_dict())
    print('tested premium charts',u.tested.value_counts(dropna=False).to_dict())
    print(u.scope.iloc[0],'|',u.scope.iloc[-1])
import glob
c=pd.concat([pd.read_csv(f) for f in glob.glob('chk_*.csv')]).sort_values('day'); print(c.to_string())
print(c[['agree_spot','agree_fwd']].mean(), (c.agree_spot*c.n).sum()/c.n.sum(), (c.agree_fwd*c.n).sum()/c.n.sum())
