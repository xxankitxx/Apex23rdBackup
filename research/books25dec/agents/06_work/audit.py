import json,numpy as np,pandas as pd; pd.set_option('display.width',220,'display.max_columns',30)
d=pd.read_pickle('rows.pkl'); F=json.load(open('fam.json')); d['adl']=d.dl.abs()
g=lambda f: 'second gen' if f.startswith('gen') else f
d['fams']=d.books.map(lambda b:sorted({g(F[x]) for x in b}))
W0=pd.to_datetime(d.day); 
def band(r): return (.65,.85) if r.exp else ((.52,.70) if r.dte>=3 else (.60,.80))
d[['lo','hi']]=[band(r) for r in d.itertuples()]
d['spr']=(d.a0/d.b0-1)*100
for s in range(-3,4): d[f'spr{s}']=(d[f'a{s}']/d[f'b{s}']-1)*100
# richness % premium
for s in (-1,0,1):
    n=(d[f'iv{s-1}']+d[f'iv{s+1}'])/2; d[f'rich{s}']=(d[f'iv{s}']-n)*100*d[f'vg{s}']/d[f'ma{s}']*100
d.to_pickle('r2.pkl')
e=d.explode('fams'); e=pd.concat([e.assign(fams='~ALL').drop_duplicates(['day','rr','K','t_in','t_out']),e,d[d.books.map(lambda b:'apex_edge' in b)].assign(fams='=apex_edge'),d[d.books.map(lambda b:'spot_orb45' in b)].assign(fams='=spot_orb45')])
def f(x):
    # nearest in band at trigger by my deltas: among strikes with delta>=lo,<=hi, min delta
    D=x[[f'd{s}' for s in range(-3,4)]].to_numpy(); ok=(D>=x.lo.to_numpy()[:,None])&(D<=x.hi.to_numpy()[:,None]); D2=np.where(ok,D,9); best=np.argmin(D2,1)-3; any_=ok.any(1)
    return pd.Series(dict(n=len(x),days=x.day.nunique(),below52=(x.adl<.52).sum(),below50=(x.adl<.5).sum(),dl=x.adl.median(),fb=(x.fb==True).sum(),outband=((x.d0<x.lo-.005)|(x.d0>x.hi+.005)).mean()*100,notnear=((best!=0)&any_).mean()*100,spr_med=x.spr.median(),spr_avg=x.spr.mean(),spr1=(x.spr>1).sum(),spr2=(x.spr>2).sum(),stale5=(x.age>5).sum(),prem=x.a0.median(),mn=x.a0.min(),mx=x.a0.max(),q=x.qty.median(),askq=x.askq.median(),thin=(x.askq<x.qty).mean()*100,rich=x.rich0.median(),rich_abs=x.rich0.abs().median(),rich1=(x.rich0>1).mean()*100))
print(e.groupby('fams').apply(f).round(2).T.to_string())
print('delta below .50 list'); print(d[d.adl<.5][['day','time','K','rr','adl','d0','books']].assign(books=lambda z:z.books.str[0]).groupby('books').size().sort_values().tail(12))
print('spread by step'); print(d.groupby('exp')[[f'spr{s}' for s in range(-3,4)]].agg(['median','mean']).T.unstack().round(3))
print('richness by step, |.|'); print(d.groupby('exp')[['rich-1','rich0','rich1']].agg(['median','mean','std']).round(3).T.to_string())
print(d[d.spr>1.2].sort_values('spr',ascending=False)[['day','time','K','rr','a0','b0','spr','spr1','spr-1','age','reason','ret','exp','books']].assign(books=lambda z:z.books.str[:2]).head(15).to_string())
