import sys;sys.path.insert(0,'D:/ApexOptions/research/loss30');import tools as L,pandas as pd,numpy as np
W=pd.read_pickle('g1.pkl');out=[]
q=W[(W.rule=='C')&(W.x==5)&(W.src!='random')];print('copy vs record',q.groupby(['src','per','exp']).agg(n=('old','size'),old=('old','mean'),rec=('rec','mean')).round(2),'same win/loss',((q.old>0)==(q.rec>0)).mean())
dd=lambda v:((1+v/100).prod()-1)*100
for (src,per,ru,x),g in W.groupby(['src','per','rule','x'],sort=False):
    if ru in 'CEG' :g=g[g.exp]
    if not len(g):continue
    c=g[(g.new-g.old).abs()>.01];a=g.groupby('day').old.apply(dd);b=g.groupby('day').new.apply(dd);z=b-a;p=np.array([L.ALL.index(d)%2 for d in z.index]);t=(g.new-g.old);dz=t.groupby(g.day).sum()
    if src=='c20_9y':out+=[(ru,x,src,d,round(a[d],2),round(b[d],2),int((c.day==d).sum())) for d in a.index]
    f=lambda v:v.mean() if len(v) else 0
    print(f"{ru}{x:<4}{src:8s}{per:8s} n{len(g)} chg {len(c)} on {c.day.nunique()}d nobuy {(g.nwhy=='NOBUY').sum()} | per trade {t.mean():+.2f} (chg {f(c.new-c.old):+.2f}) odd {f(t[g.day.map(L.ALL.index)%2==0]):+.2f} even {f(t[g.day.map(L.ALL.index)%2==1]):+.2f} noBestDay {(dz.sum()-dz.max())/len(g):+.2f} | lost {(g.old<=0).sum()}->{(g.new<=0).sum()} L>W {((g.old<=0)&(g.new>0)).sum()} W>L {((g.old>0)&(g.new<=0)).sum()} | day {z.mean():+.1f} odd {f(z.values[p==0]):+.1f} even {f(z.values[p==1]):+.1f}")
pd.DataFrame(out).to_csv('rules_b.csv',index=False,header=False)
