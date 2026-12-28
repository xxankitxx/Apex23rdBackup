from lib14 import *
t=T(); x=pd.read_pickle('ev.pkl'); x=x[x.day.isin(Q.L30)]
bk=t[~t.book.str.startswith(('conductor','trial'))]; t.to_pickle('t30.pkl')
rng=np.random.default_rng(3)
s=x[x.event.isin(['entry','occupied','rule_block'])].copy()
s['i']=match(s,bk); s['cost']=[bk.cost.get(i,np.nan) if i==i and i is not None else np.nan for i in s.i]
s['net_before']=[bk.cost.get(i,np.nan)+0.3+(bk.spread_pct.get(i,0) or 0) if i==i and i is not None else np.nan for i in s.i]
s.to_pickle('sig.pkl')
print('matched share',s.groupby('event').cost.apply(lambda v:v.notna().mean()).round(2).to_dict())
rows=[]
for a in A:
    q=s[s.acct==a]; e=q[q.event=='entry']; o=q[q.event=='occupied'].dropna(subset='cost').drop_duplicates(['day','i']); r=q[q.event=='rule_block'].dropna(subset='cost').drop_duplicates(['day','i'])
    o=o[~o.i.isin(e.i)]; r=r[~r.i.isin(e.i)]
    rows.append(dict(acct=a,taken=len(e),lost=int((e.cost<=0).sum()),avg=e.cost.mean(),occ=len(o),occ_lost=int((o.cost<=0).sum()),occ_avg=o.cost.mean(),ref=len(r),ref_lost=int((r.cost<=0).sum()),ref_avg=r.cost.mean(),ref_days=r.day.nunique()))
print(pd.DataFrame(rows).round(2).to_string())
print('\nrefusal reasons')
z=s[s.event=='rule_block'].dropna(subset='cost').drop_duplicates(['acct','day','i']); z['why2']=z.why.str.replace(r'\d[\d.,]*','#',regex=True).str[:48]
print(z.groupby(['acct','why2']).cost.agg(['size',lambda v:int((v<=0).sum()),'mean']).round(2).to_string())
