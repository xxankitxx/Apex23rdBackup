import pickle,pandas as pd,numpy as np
r,m,f=pickle.load(open('veto.pkl','rb')); pd.set_option('display.width',220)
for b in('t28_nohigh','t28_cheap','t28_gap'):
    q=r[(r.book==b)&r.ep.isin(['SPOT-PULLBACK','SPOT-RETEST'])]; print(b,len(q),'within 2% of 5-min high',(q.under>=-2).sum(),'within 1%',(q.under>=-1).sum())
q=r[r.book.isin(['t28_nohigh','t28_cheap'])&(r.under>=-1.3)&r.ep.isin(['SPOT-PULLBACK','SPOT-RETEST'])]; print(q.round(2).to_string())
for b in('t28_dur20','t28_core','t28_core_fill','t28_all'):
    q=r[(r.book==b)&(r.ep=='SPOT-PULLBACK')]; print(b,len(q),'impulse under 20 min',(q.dur<1190).sum()); print(q[q.dur<1190].round(2).to_string()) if b=='t28_dur20' else 0
n=r[~r.dte0]
for b in('t28_d46','t28_core','t28_gap','lvl_trail_re','lvl_trail'):
    q=n[n.book==b]; x=r[r.dte0&(r.book==b)]; print(b,'non-expiry',len(q),'delta<.50',(q.delta<.5).sum(),'<.52',(q.delta<.515).sum(),'mean',q.delta.mean().round(3),'| expiry <.5',(x.delta<.5).sum(),len(x), 'ret low',q[q.delta<.5].ret.mean(),x[x.delta<.5].ret.mean())
print(r[(r.book=='lvl_trail_re')&(r.delta<.5)][['day','time','rr','strike','ep','delta','ret']].round(2).to_string())
print('--- fills same side as previous'); g=f[f.ep=='SPOT-RETEST-FILL']; print(g.groupby(['pfill','viol']).agg(n=('ret','size'),ret=('ret','mean'),win=('ret',lambda x:(x>.5).mean()))); u=g[g.viol&g.pfill].drop_duplicates(['day','time','rr']); print('distinct viol',len(u)); print(u.head(25).round(2).to_string())
print('--- momentum',len(m),'strike same',m.ok.mean(),'tape vs said',(m.tape-m.said).abs().describe().round(2).to_dict()); print('said<floor',(m.said<m.thr-.6).sum(), 'delta<.52',(m.delta<.515).sum()); print(m[(m.said<m.thr-.6)|((m.tape-m.said).abs()>4)].round(2).to_string()[:4000])
print(m.assign(half=m.said>2*m.thr).groupby('half').ret.agg(['size','mean']))
