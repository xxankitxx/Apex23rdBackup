"""How many 'held' visits ever reached the level itself?"""
from lib import *
c=pd.read_csv(H+'res_base.csv'); z=np.load(H+'quotes_1.npz'); b,a,u=z['b']/20.,z['a']/20.,z['u']; O=61
mid=(a+b)/2; sg=np.where(c.side=='support',1,-1); near=np.where(sg[:,None]>0,b,a)     # the side of the spread that gets there first
rows=[]
for i,r in enumerate(c.itertuples()):
    if r.o not in('held','broke'): continue
    e=O+int(r.rs); k=np.flatnonzero(u[i,O:e+1])+O; x=sg[i]*(mid[i,k]-r.level)/r.w; y=sg[i]*(near[i,k]-r.level)/r.w
    rows.append((r.o,x.min(),y.min()))
t=pd.DataFrame(rows,columns='o x y'.split())
for o,g in t.groupby('o'): print(o,len(g),'middle price reached the level',int((g.x<=1e-9).sum()),'| at least bid (support) or ask (resistance) reached it',int((g.y<=1e-9).sum()),'| never',int((g.y>1e-9).sum()))
r=c[c.o.isin(['held','broke'])]; prem=r.m0.median(); sp=(r.uc*r.w).median(); print('round trip per unit: spread',round(sp,2),'charges',round(prem*(2*1.18*.0003563+.00003+.0015),2),'premium',prem,'2 widths',round((2*r.w).median(),2))
for th in (1,2,5,10,20,30,60): print(th,'s:',round(100*(r.rs<=th).mean(),1),end='% | ')
