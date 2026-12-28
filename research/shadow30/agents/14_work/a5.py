from lib14 import *; import pickle
t=pd.read_pickle('t30.pkl'); s=pd.read_pickle('sig.pkl'); res=pickle.load(open('res.pkl','rb')); D=pd.read_pickle('daily.pkl').fillna(0)
hm=lambda x:pd.to_datetime(x+19800,unit='s').strftime('%H:%M:%S')
ph={'17-20 Nov':('2026-11-17','2026-11-20'),'23-26 Nov':('2026-11-23','2026-11-26'),'27 Nov-1 Dec':('2026-11-27','2026-12-01'),'2-24 Dec':('2026-12-02','2026-12-24')}
o=pd.DataFrame({k:D.loc[a:b].mean() for k,(a,b) in ph.items()}); o['27 days']=D.mean(); o['no 17 Nov']=D.iloc[1:].mean(); o['losing']=(D<0).sum(); o['1 lakh a day ends sum Rs']=(D.sum()*1000).round(-2)
for p in('P2','L3','C5'):
    b=res[('L30',p,'base',None,'pool')]; d=Q.daily(b.astype({'cost':float})).reindex(D.index).fillna(0); o.loc['rebuilt_'+p]=[d.loc[a:b_].mean() for a,b_ in ph.values()]+[d.mean(),d.iloc[1:].mean(),(d<0).sum(),round(d.sum()*1000,-2)]
print(o.round(2).to_string()); print('corr with m',D.corr()['conductor_m'].round(2).to_dict())
# random two-book pools
bk=t[~t.book.str.startswith(('conductor','trial'))&(t.day>='2026-11-17')]; n=bk.groupby('book').day.nunique(); B0=[b for b in n.index if n[b]>=15 and b!='random_entry']
g={(d,b):list(zip(q.t_in,q.t_out,q.cost)) for (d,b),q in bk.sort_values('t_in').groupby(['day','book'])}; rng=np.random.default_rng(2)
def pool(P):
    v=[]
    for d in D.index:
        L=sorted((x[0],i,x[1],x[2]) for i,b in enumerate(P) for x in g.get((d,b),[])); f=-1;m=1
        for a,_,z,c in L:
            if a>f: m*=1+c/100; f=z
        v.append((m-1)*100)
    return np.mean(v),np.mean(v[1:]),sum(x<0 for x in v)
R=np.array([pool(list(rng.choice(B0,k,False))) for k in(2,)for _ in range(1500)]); R4=np.array([pool(list(rng.choice(B0,4,False))) for _ in range(1000)])
for nm,r in(('2 random books',R),('4 random books',R4)): print(nm,'day avg quartiles',np.percentile(r[:,0],[5,25,50,75,95]).round(1),'no 17 Nov',np.percentile(r[:,1],[5,50,95]).round(1),'losing days',np.percentile(r[:,2],[5,50,95]))
p=pool(['apex_edge','spot_orb45']); q=pool(['ts_c20_9y','spot_orb45','apex_edge','noise_brk']); print('pair',np.round(p,2),'beats %.3f of 2-pools (no 17 Nov %.3f)'%((R[:,0]<p[0]).mean(),(R[:,1]<p[1]).mean()),'| four constant',np.round(q,2),'beats %.2f of 4-pools'%(R4[:,0]<q[0]).mean())
# guard 2: broken extreme
r=s[(s.acct=='conductor_g2')&(s.event=='rule_block')&s.why.str.contains('R-024',na=False)].drop_duplicates(['day','i']); r=r.sort_values('t'); r=r[~r.duplicated(['day','key','cost'])]; neg=r.why.str.contains('= -'); 
for nm,x in(('extreme already broken',r[neg]),('extreme still ahead',r[~neg])): print('g2',nm,len(x),'days',x.day.nunique(),'lost',(x.cost<=0).sum(),'avg %.2f'%x.cost.mean(),'best two out %.2f'%((x.cost.sum()-x.cost.nlargest(2).sum())/(len(x)-2)))
print('extreme broken: share of -0.. sizes',r[neg].why.str.extract(r'= (-[\d.]+) <')[0].astype(float).describe().round(3).to_dict())
# switch cases
x=res[('L30','L3','switch','losing','pool')]; b=res[('L30','L3','base',None,'pool')]
for i in x.index[x.kind=='cut']:
    c,nw=x.loc[i],x.loc[i+1]; u=b[(b.day==c.day)&(b.key==c.key)&(b.t_in==c.t_in)].iloc[0]; print('switch',c.day,c.book,c.key[-8:],hm(c.t_in),'held to',hm(u.t_out),'%.1f'%u.cost,'-> cut',hm(c.t_out),'%.1f'%c.cost,'took',nw.book,nw.key[-8:],hm(nw.t_out),'%.1f'%nw.cost)
x=res[('L30','P2','late',30,'pool')]
for r_ in x[x.kind=='late'].itertuples(): print('late',r_.day,r_.book,r_.key[-8:],hm(r_.t_in),hm(r_.t_out),'%.1f'%r_.cost)
# biggest refused winners and best refusals of the rules
w={'conductor_sl':'side lock','conductor_wp60':'whipsaw','conductor_g1':'R-023','conductor_g2':'R-024','conductor_g3':'R-025','conductor_g4':'R-026','conductor':'same side'}
tt=t.set_index(t.index)
for a,k in w.items():
    q=s[(s.acct==a)&(s.event=='rule_block')&s.why.str.contains(k,na=False)].drop_duplicates('i').sort_values('cost')
    for r_ in list(q.head(1).itertuples())+list(q.tail(2).itertuples()): z=t.loc[int(r_.i)]; print(a,r_.day,r_.time,r_.book,r_.key[-8:],'buy %.2f sold %.2f %s cost %.1f'%(z.ask,z.ask*(1+(z.cost+.3)/100),hm(z.t_out),z.cost),str(r_.why)[:90])
