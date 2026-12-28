"""The proposed display helper, checked against the full walk (tr.csv). Not part of the program."""
import os,sys,time,datetime; os.environ['APEX_PORT']='9770'; sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
import math,pandas as pd,numpy as np
from apex.engine.summit_entry import fees
def after_costs(t, day):
    try: a, b, q = float(t["entry_ask"]), float(t["exit_bid"]), int(t["qty"])
    except (KeyError, TypeError, ValueError): return None
    if not (math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0 and q > 0): return None
    rs = (b - a) * q - fees(q, a * q, True, day) - fees(q, b * q, False, day)
    return round(rs, 2), round(100.0 * rs / (a * q), 3)
if __name__=='__main__':
    d=pd.read_csv('tr.csv',low_memory=False); D={x:datetime.date.fromisoformat(x) for x in d.day.unique()}
    T=[dict(entry_ask=r.ea,exit_bid=r.xb,qty=r.qty) for r in d.itertuples()]; days=[D[x] for x in d.day]
    t0=time.perf_counter(); R=[after_costs(t,x) for t,x in zip(T,days)]; dt=time.perf_counter()-t0
    e=np.array([r[1] for r in R])-d.p_hon; print('microseconds a trade',dt/len(T)*1e6,'max diff in % vs walk',e.abs().max(),'mean',e.abs().mean(),'sign differs',((np.array([r[1] for r in R])>0)!=(d.p_hon>0)).sum())
    x=d.assign(h=[r[0] for r in R]); 
    tf=x[x.tf]; print('TRUE FILLS n',len(tf),'distinct',len(tf.drop_duplicates(['key','t_in','t_out'])),'helper minus booked, % of money:',((tf.h-tf.net)/(tf.fe*tf.qty)*100).describe().round(3).to_dict(),'sign differs',((tf.h>0)!=(tf.net>0)).sum())
    # 24 Dec power cut / feed drop
    s=lambda hm:pd.Timestamp('2026-12-24 '+hm,tz='Asia/Kolkata').timestamp()
    c=(d.day=='2026-12-24')&(((d.t_in<s('12:50:33'))&(d.t_out>s('12:33:28')))|((d.t_in<s('14:50:31'))&(d.t_out>s('14:48:06')))); print('cut trades',c.sum(),'distinct',(~d[c].duplicated(['key','t_in','t_out'])).sum()); y=d[c&~d.book.str.startswith(('conductor','trial'))].groupby('book')[['ret','p_hon']].sum(); y['g']=y.ret-y.p_hon; print(y.sort_values('g').round(1).to_string())
    w=d[~c].drop_duplicates(['day','key','t_in','t_out']); print('without cut: distinct',len(w),w.ret.mean().round(3),w.p_hon.mean().round(3),((w.ret>0)&(w.p_hon<=0)).sum())
    # by expiry day / premium
    z=d.drop_duplicates(['day','key','t_in','t_out']).copy(); z['g']=z.ret-z.p_hon; z['ex']=z.day==z.expiry; print(z.groupby('ex').g.agg(['size','mean']).round(3)); print(z.groupby(pd.cut(z.entry,[0,25,50,100,150,1000])).g.agg(['size','mean']).round(3))
    print('per-book average cost gap, books with 30+ trades',(g:=pd.read_csv('books.csv').query('n>=30 and not acct')).assign(c=g['mean']-g.mean_h).c.describe().round(2).to_dict()); print(g.assign(c=g['mean']-g.mean_h).sort_values('c')[['book','n','c']].iloc[[0,1,2,3,-4,-3,-2,-1]])
