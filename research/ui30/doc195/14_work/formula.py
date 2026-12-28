"""The document's own events against no direction; and the formula of section 7.B put right for one-second steps."""
from stats import *
c=pd.read_csv(H+'res_base.csv'); rng=np.random.default_rng(7); days=sorted(c.day.unique())
D=pd.read_csv('D:/ApexOptions/docs/195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv',encoding='utf-8-sig')
b0={d:int(pd.Timestamp(d+' 09:00:00',tz='Asia/Kolkata').timestamp()) for d in D.session.unique()}
D['sec']=np.floor(D.level_epoch).astype('int64')-D.session.map(b0)
m=D[D.outcome.isin(['held','broke'])].merge(c,left_on=['session','key','sec','side'],right_on=['day','key','sec','side'],how='left',suffixes=('_d','')); ok=m.nh.notna()
k=m[ok].assign(o=m.outcome[ok]); print('document resolved',len(m),'matched',int(ok.sum()))
f=lambda q:{a:round(float(b),2) for a,b in q.items() if a in('n','real','none','diff','lo','hi')}
for s in ('all','support','resistance'): print(s,f(line(k if s=='all' else k[k.side==s],days,rng)))
# one-second step in widths, from the same 59 seconds before the contact
z=np.load(H+'quotes_1.npz'); b,a,u=z['b']/20.,z['a']/20.,z['u']; ix=np.maximum(np.maximum.accumulate(np.where(u,np.arange(u.shape[1]),-1),axis=1),0); M=((b+a)/2)[np.arange(len(b))[:,None],ix]
d=np.diff(M,axis=1)[:,1:60]/c.w.values[:,None]; s=np.sqrt((d**2).mean(1)); over=(np.abs(d)**2).sum(1)/np.maximum(2*np.abs(d).sum(1),1e-9)
r=c.o.isin(['held','broke']); sim=(c.nh/(c.nh+c.nb)).values; x,uc=c.xc.values,c.uc.values; r=r.values&np.isfinite(sim)
print('one-second step (root mean square) in widths: median',np.median(s[r]).round(3),'| simulation mean',(100*sim[r].mean()).round(2))
for nm,e in (('as printed',0*s),('+0.58 step',.5826*s),('+0.75 step',.75*s),('+mean overshoot',over)):
    p=np.clip(.5+x/(4+uc+2*e),0,1); p=np.where(np.abs(x)>=2+uc/2-1e-6,(x>0)*1.,p); print(f'{nm:16} mean {100*p[r].mean():.2f}  typical miss against the simulation {100*np.abs(p-sim)[r].mean():.2f} points')
