import pandas as pd,numpy as np
pd.set_option('display.width',230,'display.max_rows',300,'display.max_columns',40,'display.max_colwidth',50)
exec(open('audit.py').read().split("print('overlap")[0])
f=d[d.book=='fx_c20_9y'].copy(); f['viol']=(f.gap>=0)&(f.tgap<58); f['same']=f.rr==f.p_rr
f['dearer']=(f.strike==f.p_strike)&(f.rr==f.p_rr)&(f.entry>f.p_exit)
print(f[f.viol][['day','T','strike','rr','p_rr','tgap','p_exit','entry','exit','ret','p_ret','p_reason']].to_string())
print('viol same side',f[f.viol].same.mean(),'dearer than sale',f[f.viol].dearer.sum(),'of',((f.strike==f.p_strike)&(f.rr==f.p_rr)&f.viol).sum())
net=f.ret-.51
print('viol',f.viol.sum(),net[f.viol].mean(),'other',net[~f.viol].mean(), (net[f.viol]>0).mean(),(net[~f.viol]>0).mean())
print(f.groupby('day').agg(n=('ret','size'),v=('viol','sum'),ret=('ret','sum')).assign(k=lambda x:x.v).query('v>0'))
y=d[d.book=='c20_9y']; print('c20_9y same days',y[y.day.isin(f[f.viol].day)].groupby('day').ret.agg(['size','sum']))
# rule audit: last-swing rule. same dir as last trade => trigger spot must be beyond p_best_spot
SW=d[d.ep.isin(['SPOT-BREAKOUT','SPOT-RETEST','SPOT-RETEST-FILL'])&(d.gap>=0)&(d.rr==d.p_rr)].copy()
import re
SW['sp']=SW.why.str.extract(r'spot ([\d.]+)')[0].astype(float); s=np.where(SW.rr=='CE',1,-1); SW['beyond']=(SW.sp-SW.p_best_spot)*s
L=SW.why.str.extract(r'(?:high|low) ([\d.]+)')[0].astype(float); SW['lv']=(L-SW.p_best_spot)*s
for e,x in SW.groupby('ep'): print(e,len(x),'nan best',x.p_best_spot.isna().sum(),'not beyond last best',(x.beyond<=0).sum(), 'by >3',(x.beyond<-3).sum(),x[x.beyond<-0.1].book.value_counts().head(12).to_dict())
x=SW[(SW.ep=='SPOT-BREAKOUT')&(SW.beyond<=0)]; print(x[['day','book','T','rr','sp','p_best_spot','p_reason']].head(12))
# orb: same side twice
o=d[d.book.str.startswith('spot_orb45')&(d.ep.str.contains('ORB',na=False))]; print(o.groupby(['book','day','rr']).size().loc[lambda z:z>1])
# streak & day stop: any entry after capital <= -stop
d['cap_before']=g.cap.shift(); z=d[(d.c_stop.fillna(0)>0)&d.cap_before.notna()]; z=z.assign(dd=100*(z.cap_before/1e5-1)); v=z[z.dd<=-z.c_stop]
print('day-stop books',z.book.unique(),'entries after the stop',len(v)); print(v[['day','book','T','dd','c_stop']].head(20))
last=d[d.c_stop.fillna(0)>0].groupby(['book','day']).cap.agg(['min','last','size']); last['mindd']=100*(last['min']/1e5-1); print('days that reached the stop',(last.mindd<=-20).sum(), last[last.mindd<=-20].to_string())
print(d.groupby('book').c_stop.agg(lambda x:sorted(set(x.fillna(0)))).loc[lambda s:s.map(lambda t:t!=[0])])
# max per day for rev_fbreak and random
for b in('rev_fbreak','random_entry','noise_brk','ec_noise_brk','orbfade','mem_brk','summit_turn','itm_vw'):
    q=d[d.book==b]; print(b,'max/day',q.groupby('day').size().max() if len(q) else None,'min trigger gap',q.tgap.min())
