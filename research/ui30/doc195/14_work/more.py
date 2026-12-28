from stats import *
pd.set_option('display.width',220)
c=pd.read_csv(H+'res_base.csv'); v=pd.read_csv(H+'visits_checked.csv'); r=c[c.o.isin(['held','broke'])].copy(); days=sorted(c.day.unique()); rng=np.random.default_rng(7)
print('width Rs median',r.w.median().round(2),'as % of premium',(100*r.w/r.m0).median().round(2),'| 2 widths Rs',(2*r.w).median().round(2),'=',(200*r.w/r.m0).median().round(2),'% | spread Rs',(r.uc*r.w).median().round(2),'premium',r.m0.median())
print('width set by: 10 paise',int((r.w<=.1000001).sum()),'spread',int(((r.sp0>=r.mv5)&(r.w>.1000001)).sum()),'move',int(((r.mv5>r.sp0)&(r.w>.1000001)).sum()))
print('seconds from purchase to contact median',r.contact_s.median(),'| contact to result median',r.rs.median(),'quartiles',r.rs.quantile([.25,.75,.9]).tolist(),'held',r[r.o=='held'].rs.median(),'broke',r[r.o=='broke'].rs.median())
print('\nby place at contact'); 
for lo,hi in ((.5,1.01),(0,.5),(-.5,0),(-99,-.5)):
    k=c[(c.xc>=lo)&(c.xc<hi)]; q=line(k,days,rng); print(f'{lo:>5} to {hi:<5}',{a:(round(b,2) if isinstance(b,float) else b) for a,b in q.items() if a in('n','real','none','diff','lo','hi')})
print('\nmirror: (real - mirrored)/2'); q=r[r.mir.isin(['held','broke'])]; g=q.assign(d=((q.o=='held').astype(float)-(q.mir=='held').astype(float))/2)
def boot(g):
    a=g.groupby('day').d.agg(['sum','count']).reindex(days,fill_value=0).values; W=rng.multinomial(40,np.ones(40)/40,10000); x=100*(W@a[:,0])/(W@a[:,1]); return round(100*a[:,0].sum()/a[:,1].sum(),2),np.percentile(x,[2.5,97.5]).round(2).tolist()
for s in ('all','support','resistance'): print(s,boot(g if s=='all' else g[g.side==s]))
print('\nhalves'); 
for t,ds in (('28 Oct-24 Nov',days[:18]),('first 20',days[:20]),('last 20',days[20:]),('to 30 Nov',[d for d in days if d<'2026-12']),('December',[d for d in days if d>='2026-12'])):
    k=c[c.day.isin(ds)]; q=line(k,ds,rng); o=line(k[k.label.fillna('').str.contains('OR ')],ds,rng); print(t,len(ds),{a:(round(b,2) if isinstance(b,float) else b) for a,b in q.items() if a in('n','real','none','diff','lo','hi')},'| opening range',{a:(round(b,2) if isinstance(b,float) else b) for a,b in o.items() if a in('n','real','none','diff','lo','hi')})
L=c.label.fillna('')
print('\nopening range after 09:30, by side'); k=c[L.str.contains('OR ')&(c.sec>=1800)]
for s in ('support','resistance'): q=line(k[k.side==s],days,rng); print(s,{a:(round(b,2) if isinstance(b,float) else b) for a,b in q.items() if a in('n','real','none','diff','lo','hi')})
print('\nput and call, support and resistance')
for rr in ('CE','PE'):
    for s in ('support','resistance'): q=line(c[(c.rr==rr)&(c.side==s)],days,rng); print(rr,s,{a:(round(b,2) if isinstance(b,float) else b) for a,b in q.items() if a in('n','real','none','diff','lo','hi')})
# document's own events against my no-direction share
D=pd.read_csv('D:/ApexOptions/docs/195E_FROZEN_OPTION_LEVEL_CONTACTS_25DEC.csv',encoding='utf-8-sig'); D['t4']=D.level_epoch.round(4); r['t4']=r.t_in.round(4)
m=D[D.outcome.isin(['held','broke'])].merge(c.assign(t4=c.t_in.round(4)),left_on=['session','key','t4','side'],right_on=['day','key','t4','side'],how='left'); ok=m.nh.notna()
print('\ndocument events resolved',len(m),'matched',int(ok.sum()),'real',round(100*(m.outcome[ok]=='held').mean(),2),'no direction',round(100*(m.nh/(m.nh+m.nb))[ok].mean(),2))
k=m[ok].assign(o=m.outcome[ok],day=m.session[ok]); 
for s in ('all','support','resistance'): q=line(k if s=='all' else k[k.side==s],days,rng); print(s,{a:(round(b,2) if isinstance(b,float) else b) for a,b in q.items()})
print('\nnames: first name picked by the document, resistance vs support with several names'); w=v[v.label.str.contains(r'\+',na=False)]; print(len(w), w.side.value_counts().to_dict())
