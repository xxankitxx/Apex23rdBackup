import pickle,numpy as np,pandas as pd,sys,json,glob
sys.path.insert(0,'../..'); import bench as B
T=pd.read_pickle('T.pkl'); A=pd.read_pickle('adv.pkl')
f=T[T.book=='fade_switch'].copy(); s=np.sign(f.r15_trig); d=np.where(f.rr=='CE',1,-1); 
print('fade_switch: direction as rule',((d==np.where(f.ep_type=='FOLLOW',s,-s))|(f.r15_trig.isna())).mean(),'|r15|>=10',(f.r15_trig.abs()>=10).mean(),'nan',f.r15_trig.isna().mean()); q=f[f.w_range15.notna()]; print(' range15 >=60 for FOLLOW',(q[q.ep_type=='FOLLOW'].w_range15>=58).mean(),' FADE under 60',(q[q.ep_type=='FADE'].w_range15<62).mean(),len(q)); print(f.groupby('ep_type').real_net.agg(['size','mean']))
print('adv aei-coil values',(A.aei-A.coil).value_counts().head(8).to_dict(),'over the possible 70:',((A.aei-A.coil)>70).sum())
print('adv before 09:30',(A.time_in<'09:30').sum(),A[A.time_in<'09:30'].real_net.mean())
bk=[b for b in T.book.unique() if b not in('fx_c20_9y','fr_c20_9y','rx_c20_9y','pm_c20_9y')]
X=T[T.book.isin(bk)].copy(); R=[]
for day,g in X.groupby('day'):
    try: D=B.day(day)
    except Exception: continue
    for r in g.itertuples():
        k=D.ix.get(f'NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}'); i=D.sec(r.t_in)
        if k is None or not(0<i<B.N-1300): continue
        a=D.ask[k,i]; 
        if not a>0: continue
        b=D.bid[k,i+1:i+301]; x=b/a-1; h=np.where((x>=.05)|(x<=-.05))[0]; j=h[0] if len(h) else 299
        c=[(D.bid[k,min(i+n,B.N-1)]/a-1)*100-.3 for n in(60,300,900)]
        R.append((day,r.book,x[j]*100-.3,*c,(D.spot[i+300]-D.spot[i])*(1 if r.rr=='CE' else -1),(D.spot[i+60]-D.spot[i])*(1 if r.rr=='CE' else -1)))
Z=pd.DataFrame(R,columns='day book com s60 s300 s900 nf300 nf60'.split()); Z.to_pickle('com.pkl')
print(Z.groupby('book').agg(n=('com','size'),days=('day','nunique'),com=('com','mean'),s60=('s60','mean'),s300=('s300','mean'),s900=('s900','mean'),nf60=('nf60','mean'),nf300=('nf300','mean')).round(2).to_string())
rng=np.random.default_rng(3)
def cmp(a,b):
    x=Z[Z.book==a].groupby('day').com.agg(['sum','size']); y=Z[Z.book==b].groupby('day').com.agg(['sum','size']); ds=sorted(set(x.index)|set(y.index)); x=x.reindex(ds).fillna(0).values;y=y.reindex(ds).fillna(0).values
    f=lambda i:x[i,0].sum()/max(1,x[i,1].sum())-y[i,0].sum()/max(1,y[i,1].sum()); i0=np.arange(len(ds)); o=[f(rng.integers(0,len(ds),len(ds))) for _ in range(3000)]
    own=T[T.book==a].real_net.mean()-T[T.book==b].real_net.mean()
    print(f'{a:13} - {b:16} same exit for both {f(i0):+.2f} ({np.percentile(o,2.5):+.2f} to {np.percentile(o,97.5):+.2f}); with their own exits {own:+.2f}')
for a,b in [('n01_absorb','n01_ctl_price'),('n01_absorb','n01_ctl_flow'),('n01_release','n01_ctl_flow'),('n01_ctl_price','n01_ctl_price_ind'),('n02_relax','n02_ctl_mr'),('n06_lead','n06_ctl_breadth'),('s03_recruit','n06_ctl_breadth'),('s01_transmit','s01_ctl_cash'),('s01_transmit','s01_ctl_sfut'),('p02_clock','p02_ctl_mom'),('p02_top1','p02_ctl_mom'),('p05_adaptive','p02_clock'),('p05_adaptive','p02_ctl_mom'),('s03_recruit','random_entry')]: cmp(a,b)
# ch_break blindness
tot=[]
for fn in sorted(glob.glob('D:/ApexOptions/data/paper/events_2026-1*.jsonl')):
    day=fn[-16:-6]
    if day<'2026-11-19': continue
    bl=np.zeros(20700,bool); n=0
    for l in open(fn,encoding='utf-8'):
        e=json.loads(l)
        if e.get('k')=='GAP' and 'data back' in e['x'] and e['t']>'09:16:30':
            h,m,s_=map(int,e['t'].split(':')); t=h*3600+m*60+s_-33300
            if 0<t<20700: n+=1; bl[max(0,t-22):min(20700,t+960)]=True
    tot.append((day,n,bl.mean()))
q=pd.DataFrame(tot,columns='d n b'.split()); print('ch_break blind share of 09:15-15:00, mean',q.b.mean().round(3),'median',q.b.median().round(3),'max',q.b.max().round(3),'gaps/day',q.n.mean().round(1)); cb=T[T.book=='ch_break'].groupby('day').size(); q['tr']=q.d.map(cb).fillna(0); print(q.round(2).to_string())
s=T[(T.book=='s01_transmit')&T.reason.str.startswith('COVERAGE')]; print(s.groupby('day').agg(n=('hold_s','size'),h=('hold_s','median'),rn=('real_net','mean')).to_string()); print(s.reason.head(5).tolist())
