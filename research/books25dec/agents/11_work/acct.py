import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, pandas as pd, numpy as np
pd.set_option('display.width',250,'display.max_rows',300,'display.max_colwidth',90)
x=pd.read_pickle('raw.pkl'); x=x[x.t_out.notna()]
print(x[x.reason.str.contains('SUMMIT|FLOOR|TAKEOVER|RECOVERY|NO-UNDER')].groupby(['book',x.reason.str[:22]]).size().to_string())
c=x[x.book.str.startswith(('conductor','trial_'))&x.src.notna()].copy()
s=x[~x.book.str.startswith(('conductor','trial_'))].set_index(['day','book','t_in'])
s=s[~s.index.duplicated()]; m=c.join(s[['t_out','exit','reason','ret_pct']],on=['day','src','t_in'],rsuffix='_s')
m['dt']=m.t_out-m.t_out_s; m['dr']=m.ret_pct-m.ret_pct_s
own=m[(m.reason!=m.reason_s)]; print(len(m),'account trades; no source found',m.t_out_s.isna().sum(),'; reason differs',len(own),'; same reason but other price',((m.reason==m.reason_s)&(m.dr.abs()>.01)).sum(),'; time differs>1s',((m.reason==m.reason_s)&(m.dt.abs()>1)).sum())
print(own.groupby([own.reason.str[:24]]).agg(n=('dr','size'),dr=('dr','mean')).to_string())
print(m[(m.reason==m.reason_s)&(m.dr.abs()>.01)][['day','book','src','key','ret_pct','ret_pct_s','reason']].head(10).to_string())
t=x[x.true_fill==True]; t=t.assign(paid=(t.fill_entry/t.entry-1)*100,sold=(t.fill_exit/t.exit-1)*100,acct=(t.fill_exit/t.fill_entry-1)*100)
print('true fills',len(t),t.day.unique(),t[['paid','sold']].describe().round(2).to_string())
t['rk']=t.reason.str.split(r'[ (]').str[0]; d=t.drop_duplicates(['day','key','t_in','rk']); print(d.groupby('rk')[['paid','sold','ret_pct','acct']].agg(['size','mean']).round(2).to_string())
pf=x[x.book.isin(['conductor_pf','conductor'])&(x.day=='2026-12-24')]; print(pf[['book','key','t_in','entry','exit','fill_entry','fill_exit','reason','ret_pct','best_prem']].to_string())
r=pf[pf.reason.str.contains('FLOOR')].iloc[0]; D=B.day(r.day); k=D.ix[r.key]; i,j=D.sec(r.t_in),D.sec(r.t_out); a=np.flatnonzero(D.ltp[k,i:j]>=1.1*r.entry); print('armed s',a[:1],'exit s',j-i,'bids before exit',D.bid[k,j-8:j+3],'line',1.03*r.entry)
