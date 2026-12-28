import sys,json; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
import numpy as np,pandas as pd,bench as B
u=pd.read_pickle('u.pkl'); m=pd.read_pickle('m.pkl')
u['k']=u.reason.str.extract(r'^(COUNCIL \w+|\w+)')[0]
u['old']=(u.t_in-u.tage)<np.floor(u.trig_t); print('fills on a print stamped before the trigger second',u[u.day>='2026-12-15'].groupby('day').old.agg(['mean','sum']).round(3).T.to_string())
c=u[(u.fam=='council')&~u.day.isin(['2026-12-22','2026-12-23'])]
def cl(x,n): 
    g=x.groupby('day')[n].sum(); N=x[n].count(); s=g.std()*np.sqrt(len(g))/N; return round(x[n].mean(),3),round(s,3),N,len(g)
print('council save excl 22-23: entry',cl(c,'save_e'),'exit',cl(c,'save_x')); 
for o in(0,1): print(o,cl(c[c.odd==o],'save_e'),cl(c[c.odd==o],'save_x'))
q=u[u.day.isin(['2026-12-22','2026-12-23'])]; print('clock days council',cl(q[q.fam=='council'],'save_e'),cl(q[q.fam=='council'],'save_x'),'others',cl(q[q.fam!='council'],'save_e'),cl(q[q.fam!='council'],'save_x'))
print('null (other days, step books)',cl(u[(u.fam!='council')&~u.day.isin(['2026-12-22','2026-12-23'])],'save_e'),cl(u[(u.fam!='council')&~u.day.isin(['2026-12-22','2026-12-23'])],'save_x'))
print('all: entry mid',cl(u,'c_mid'),'ask',cl(u,'c_ask'),'exit bid',cl(u,'x_bid'),'exit ltp',cl(u,'x_ltp'))
for k in('STOP','TARGET','TRAIL','LOCK','COUNCIL SL'): x=u[u.k==k]; print(k,'record',cl(x,'x_ltp'),'bid',cl(x,'x_bid'))
# overshoot past the stop
s=u[(u.k=='COUNCIL SL')&u.xpx.notna()]; s=s.assign(tp=100*(s.xpx/s.entry-1)); s=s[s.tp.between(-25,-14.9)]; print('council SL n',len(s),'trigger',s.tp.mean().round(2),s.tp.median().round(2),'sold',s.ret.mean().round(2),s.ret.median().round(2),(s.ret<-17).sum())
h=u[u.reason.astype(str).str.contains('hard stop -10 %')&u.xpx.notna()]; h=h.assign(tp=100*(h.xpx/h.entry-1)); print('hard stop -10 n',len(h),h.tp.mean().round(2),h.tp.median().round(2),h.ret.mean().round(2),h.ret.median().round(2),(h.ret<-12).sum())
# booked price against the quote at the same look
v=u[(u.ebid>0)&(u.eask>=u.ebid)]; e=100*(v.entry-v.eask)/v.entry; print('booked buy above ask: n',len(v),'share>0',(e>0).mean().round(3),'>0.3%',(e>.3).mean().round(3),'>1%',(e>1).mean().round(3),'mean',e.mean().round(3),'worst',e.max().round(2)); 
v=v.assign(o=e); print(v[v.day>='2026-12-15'].groupby('day').o.agg(['mean',lambda x:(x>.3).mean()]).round(3).T.to_string())
print('pair'); 
for b in('apex_edge','spot_orb45'):
    x=m[m.book==b]; print(b,len(x),x.day.nunique(),'wait',x.delay.median(),x.delay.quantile(.9),'c_mid',cl(x,'c_mid'),'xwait',x.xdelay.median(),x.xdelay.quantile(.9),'x_ltp',cl(x,'x_ltp'))
u['cost']=u.c_mid.fillna(u.c_ask); u['rs']=u.cost/100*u.entry*u.qty; u['tm']=pd.to_datetime(u.trig_t+19800,unit='s').dt.strftime('%H:%M:%S'); u['ox']=pd.to_datetime(u.xt+19800,unit='s').dt.strftime('%H:%M:%S')
print('median |cost|',u.cost.abs().median(),'share >1% dearer',(u.cost>1).mean(),'>1% cheaper',(u.cost<-1).mean())
print(u[u.day>='2026-12-01'].sort_values('cost',ascending=False)[['day','tm','book','key','trig_px','entry','ebid','eask','delay','gap','cost','rs','ret']].drop_duplicates(['day','key']).head(12).to_string())
print(u.sort_values('x_ltp',ascending=False)[['day','ox','book','key','entry','xpx','ex','xbid','xdelay','x_ltp','x_bid','ret','stale','reason']].drop_duplicates(['day','key']).head(14).to_string())
z=u[(u.fam=='council')&(u.day>='2026-12-22')]; print(z.sort_values('x_bid',ascending=False)[['day','ox','book','key','entry','xpx','ex','xdelay','x_ltp','x_bid','ret','reason']].drop_duplicates(['day','key']).head(8).to_string())
# stale exits
st=m[m.stale==True]; print('stale exits',len(st),st.day.value_counts().to_dict())
# lapses
hold=u[(u.fam=='council')&(u.day=='2026-11-09')]; H=int((hold.t_out-hold.t_in).median()); print('9 Nov council hold s',H,'n',len(hold),'mean ret',hold.ret.mean())
R=[]
for day,t,b,key,why in json.load(open('lapses.json')):
    D=B.day(day); k=D.ix.get(key); hh,mm,ss=map(int,t.split(':')); i=hh*3600+mm*60+ss-32400-3
    if k is None: R.append((day,t,b,key)+(None,)*4); continue
    a=D.ask[k,i]; seg=D.bid[k]; out=[]
    for h in(300,900): out.append((seg[i+h]/a-1)*100-B.FEES)
    w=np.where(seg[i:i+900]<=a*.85)[0]; j=i+(w[0] if len(w) else 900); R.append((day,t,b,key,a,*[round(float(x),2) for x in out],round(float(seg[j]/a-1)*100-B.FEES,2)))
R=pd.DataFrame(R,columns=['day','t','book','key','ask','n5','n15','n15sl']); R['s']=R.t.str[:2].astype(int)*3600+R.t.str[3:5].astype(int)*60+R.t.str[6:].astype(int)
R['new']=(R.key!=R.key.shift())|(R.s.diff().abs()>120); print(R.drop(columns='s').to_string()); print(R[['n5','n15','n15sl']].describe().round(2).to_string()); print('distinct setups',R[R.new][['n5','n15','n15sl']].agg(['count','mean']).round(2).to_string(),(R[R.new].n15sl>0).sum())
