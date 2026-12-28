import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('ana.py').read())
def ci(x):
    x=df(x); g=x.groupby('day').cost.agg(['sum','size']).values; i=rng.integers(0,len(g),(4000,len(g))); q=g[i][:,:,0].sum(1)/g[i][:,:,1].sum(1); return f"{x.cost.mean():+.2f} ({np.percentile(q,2.5):+.2f} to {np.percentile(q,97.5):+.2f}) n {len(x)} days {len(g)} without best5 {(x.cost.sum()-x.cost.nlargest(5).sum())/(len(x)-5):+.2f}"
bad=[d for d,a,b in HC['miss'] if a!=a or b!=b]; print('nan days',len(bad)); o,n=[df(H[k]) for k in('second','right')]; g=[d for d in hd if d not in bad]; o=o[o.day.isin(g)];n=n[n.day.isin(g)]; print('I2 2yr clean',o.cost.mean(),n.cost.mean(),len(o),len(n),fmt(J(o,n,g)))
m=np.array([[a,b] for _,a,b in HC['miss'] if a==a and b==b]); print('missed pts hi',np.percentile(m[:,0],[50,75,90,99]).round(1),'lo',np.percentile(m[:,1],[50,75,90,99]).round(1),'share any edge >=5',np.mean(m.max(1)>=5),'days result differs',J(o,n,g)['up']+J(o,n,g)['dn'],'of',len(g))
print('ORB 2yr',ci(H['right']))
for a in('20/10','20/20','40/20'): print('I8 2yr',a,ci(H[('I8',a)]),'random side',ci(H[('I8c',a)]))
z=df(H[('I8','40/20')]); z['q']=z.day.str[:4]+z.day.str[5:7].astype(int).sub(1).floordiv(3).add(1).astype(str).radd('Q'); print(z.groupby('q').cost.agg(['size','mean']).round(2).T.to_string())
for a in('mid','far','60min'): print('I7 2yr',a,ci(H[('I7',a)]),'ctl',ci(H[('I7c',a)]))
for a in('20/10','20/20','40/20'): 
    for nm,ds in(('L30',Q.L30),('E16',Q.E16)): x=df(R2[('I8',a)]); x=x[x.day.isin(ds)]; print('I8 live',a,nm,ci(x.to_dict('records')))
f=T[T.book=='spot_ft_prem10']; q=f[f.reason.str.contains('9000000000')]; print(q[['day','t_in','rr','strike','cost','hold_min']].assign(tm=pd.to_datetime(q.t_out,unit='s',utc=True).dt.tz_convert('Asia/Kolkata').dt.strftime('%H:%M:%S')).to_string())
x=f[f.day.isin(Q.L30)]; dd=Q.daily(x).sort_values(); print('ft worst days',dd.head(6).round(0).to_dict(),'best',dd.tail(3).round(0).to_dict()); print('sum cost',x.cost.sum(),'book price sum',x.ret.sum(),'spread+charges per trade',(x.ret-x.cost).mean())
F1=T[(T.book=='spot_dc12_t12_first')]; k=set(zip(f.day,f.strike,f.rr,f.t_in.round(0))); k2=set(zip(F1.day,F1.strike,F1.rr,F1.t_in.round(0))); print('ft entries shared with _first',len(k&k2),'of',len(k))
for b in('spot_orb45_r002','spot_orb45_r003','spot_orb45_r005','orbfade'): print(b,Q.card(T[(T.book==b)&T.day.isin(Q.L30)]))
c=pd.read_csv('rules.csv'); print(c.groupby(['idea','setting'],sort=False).agg(changed=('changed_trades','sum'),days=('changed_trades',lambda v:(v>0).sum())))
