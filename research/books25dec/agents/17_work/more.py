import pickle,numpy as np,pandas as pd,sys
sys.path.insert(0,'../..'); import bench as B
pd.set_option('display.width',250)
T=pd.read_pickle('T.pkl')
f=T[(T.book=='fade_switch')&T.r15_trig.notna()]; print('fade: r15 signed with the trade; right way',(np.where(f.ep_type=='FOLLOW',f.r15_trig>0,f.r15_trig<0)).mean(),len(f))
g=pd.read_pickle('g.pkl').reset_index(drop=True); h=g[g.raw_out.notna()&(g.raw_out>=-.0576)]
rows=[]
for day,x in h.groupby('day'):
    D=B.day(day)
    for r in x.itertuples():
        k=D.ix.get(f'NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}'); i,j=D.sec(r.t_in),D.sec(r.t_out); a=D.ask[k,i]
        e=r.entry; b=D.bid[k]; n=min(i+300,B.N-1); y=np.where((b[j:n]/e>=1.05)|(b[j:n]/e<=.95))[0]; q=j+y[0] if len(y) else n
        rows.append((day,r.time_in,r.strike,r.rr,r.hold_s,r.edge,r.raw_out,r.ec,r.e_exit,r.real_net,(b[q]/a-1)*100-.3,e,r.exit))
z=pd.DataFrame(rows,columns='day tin K rr hold raw_in raw_out cal_in cal_out got keep entry exit'.split())
print('false exits',len(z),'days',z.day.nunique(),'got',z.got.mean().round(3),z.got.sum().round(0),'kept to own bracket',z.keep.mean().round(3),z.keep.sum().round(0)); d=z.groupby('day')[['got','keep']].sum(); d=(d.keep-d.got); r=np.random.default_rng(0); print('per-day diff',d.mean().round(2),np.percentile([r.choice(d,len(d)).mean() for _ in range(4000)],[2.5,97.5]).round(2),'without best 2 days',d.sort_values()[:-2].sum().round(0))
print('kept: winners',(z.keep>0).sum(),'got winners',(z.got>0).sum()); z2=z[z.hold<=5].assign(dr=lambda q:(q.raw_in-q.raw_out).abs(),dc=lambda q:q.cal_in-q.cal_out); print('sold within 5 s, false:',len(z2),z2.day.nunique(),z2.got.sum().round(1),z2.dr.median(),z2.dc.median()); print(z2[(z2.dr<.02)].sort_values('got').head(14).round(3).to_string())
P=T[T.book=='p05_adaptive'].sort_values(['day','t_in']); same=(P.day==P.day.shift())&(P.strike==P.strike.shift())&(P.rr==P.rr.shift())&(P.t_in-P.t_out.shift()<120)&P.reason.shift().fillna('').str.startswith('FORECAST GONE'); print('p05 bought the same contract back within 2 min of a forecast-gone sale',same.sum(),'of',len(P), 'p05 own',P.real_net.mean(),'per day trades',len(P)/P.day.nunique())
FC=pd.DataFrame(pickle.load(open('fc.pkl','rb')),columns='day t inst role pT pA edge ec fid oc nul tag sid'.split()); s=FC[FC.role=='sample']; c=s.groupby(['day','t']).size(); print('contracts per 15-s sample',c.describe().round(1).to_dict(),'samples a day',s.groupby('day').size().mean())
# sq_expand: the day move it states against the real one
q=T[T.book=='sq_expand'].copy(); q['dm']=q.why.str.extract(r'day ([+\-]\d+)')[0].astype(float); o=[]
for day,x in q.groupby('day'):
    D=B.day(day)
    for r in x.itertuples(): t=D.sec(r.trigger_t); o.append((day,r.time_in,r.rr,r.dm,D.spot[t]-D.spot[900:960][np.isfinite(D.spot[900:960])][0],r.real_net,r.reason[:22]))
o=pd.DataFrame(o,columns='day tin rr said real rn why'.split()); print('sq_expand day move off by >15:'); print(o[(o.said-o.real).abs()>15].to_string())
print('thr days',T[T.book=='thr_hw'].groupby('day').dte_in.first().to_dict())
x=T[T.book=='rx_c20_9y']; y=x[x.re_leg==True]; print('rx re-entry legs',len(y),y.day.nunique(),y.real_net.sum(),y.real_net.mean(),'other',x[x.re_leg!=True].real_net.mean())
s3=T[T.book=='s03_recruit']; v=s3[s3.reason.str.startswith('RECR')]; print('s03 reversed exits by hold bins',v.groupby(pd.cut(v.hold_s,[0,10,20,30,40,60,120,999])).real_net.agg(['size','mean']).round(2).to_string()); 
Z=pd.read_pickle('com.pkl')
for b in ('s03_recruit','n06_lead','s01_transmit'): print(b,'median hold',T[T.book==b].hold_s.median())
print('control hold',T[T.book=='n06_ctl_breadth'].hold_s.median())
