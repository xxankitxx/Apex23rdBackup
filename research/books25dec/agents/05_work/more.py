import sys,json,glob,re; sys.path.insert(0,'D:/ApexOptions/research/books25dec')
import numpy as np,pandas as pd,bench as B
rng=np.random.default_rng(5)
d=pd.read_pickle('m.pkl'); d['xt']=d.xt.astype(float).fillna(d.t_out-d.xdelay)
def itp(a,k,x):
    s=x-1; i=int(np.floor(s)); return a[k,i]*(1-(s-i))+a[k,i+1]*(s-i) if 0<=i<B.N-1 else np.nan
acc=d[d.fam=='account']; u=d[d.fam!='account'].drop_duplicates(['day','key','trig_t','t_in','t_out']).copy()
u['has']=0
for c in ['bid0','bid1','ask_sim','bid_sim']: u[c]=np.nan
for day,g in u.groupby('day'):
    if day not in B.days(): continue
    D=B.day(day); pool=(21,)
    ref=u[(u.day==('2026-12-21' if day in('2026-12-22','2026-12-23') else day))&~u.fam.isin(['council'])]
    re_,rx=ref.delay.dropna().values,ref.xdelay.dropna().values
    R=[]
    for r in g.itertuples():
        k=D.ix.get(r.key); a=[np.nan]*4
        if k is not None:
            a[2]=itp(D.ask,k,r.trig_t-D.base+min(r.delay,rng.choice(re_)))
            if r.xdelay==r.xdelay: a[0]=itp(D.bid,k,r.xt-D.base); a[1]=itp(D.bid,k,r.t_out-D.base); a[3]=itp(D.bid,k,r.xt-D.base+min(r.xdelay,rng.choice(rx))) if len(rx) else np.nan
        R.append(a)
    u.loc[g.index,['bid0','bid1','ask_sim','bid_sim']]=R
u['x_bid']=100*(u.bid0-u.bid1)/u.entry; u['save_e']=100*(u.ask1-u.ask_sim)/u.entry; u['save_x']=100*(u.bid_sim-u.bid1)/u.entry; u['rs_x']=(u.bid0-u.bid1)*u.qty
u['odd']=u.day.str[-2:].astype(int)%2; u['all']=1; u.to_pickle('u.pkl')
u['k']=u.reason.str.extract(r'^(COUNCIL \w+|\w+)')[0]
f=lambda x,by:x.groupby(by).agg(n=('delay','size'),days=('day','nunique'),wait=('delay','median'),c_mid=('c_mid','mean'),c_ask=('c_ask','mean'),xw=('xdelay','median'),x_bid=('x_bid','mean'),x_med=('x_bid','median'),rsx=('rs_x','mean'),save_e=('save_e','mean'),save_x=('save_x','mean')).round(3).to_string()
print(f(u,'all'));print(f(u,'fam')); print(f(u[u.fam=='council'],'odd')); 
print('council by day');c=u[u.fam=='council'];print(f(c[c.day>='2026-12-15'],'day')); print(f(u[(u.fam!='council')&(u.day>='2026-12-15')],'day'))
print('council se',c.save_e.sem(),c.save_x.sem(),c.x_bid.sem(),'help/hurt entry',(c.save_e>0.01).sum(),(c.save_e<-.01).sum(),'exit',(c.save_x>.01).sum(),(c.save_x<-.01).sum())
print('day-clustered',c.groupby('day').save_e.sum().describe().round(2).to_dict(), c.groupby('day').save_x.sum().round(2).describe().to_dict())
print(f(u[u.day.isin(['2026-12-22','2026-12-23'])],'day')); q=u[u.day.isin(['2026-12-22','2026-12-23'])]; print('se',q.save_e.sem(),q.save_x.sem())
print(f(u,'k').split('\n')[0]); kk=u.k.value_counts(); print(f(u[u.k.isin(kk[kk>=40].index)],'k'))
print('--- winners v losers'); u['win']=u.ret>.51; print(f(u,'win'))
# perf join
P=[]
for p in glob.glob('D:/ApexOptions/data/logs/perf_2026-*.jsonl'):
    dy=re.search(r'2026-\d\d-\d\d',p)[0]
    for l in open(p,encoding='utf-8'):
        try: r=json.loads(l)
        except Exception: continue
        if 'p95' in r: P.append((dy,r['mkt'],r['p95'],r['max']))
P=pd.DataFrame(P,columns=['day','mkt','pp95','pmax']).drop_duplicates(['day','mkt'])
u['mkt']=pd.to_datetime(u.trig_t+19800,unit='s').dt.strftime('%H:%M'); v=u.merge(P,on=['day','mkt'],how='left')
v['pb']=pd.cut(v.pp95,[0,150,300,600,1000,3000,20000]); print(f(v,'pb')); print('minutes by p95',pd.cut(P[(P.mkt>='09:15')&(P.mkt<'15:30')].pp95,[0,150,300,600,1000,3000,20000]).value_counts().to_dict())
print(P[(P.mkt>='09:15')&(P.mkt<'15:30')].groupby('day').pp95.agg(['median','max']).round(0).T.to_string())
# accounts
a=acc.copy(); L=a[a.book=='conductor']; print('live acct',len(L),L.day.nunique(),L[['delay','c_mid','c_ask','xdelay','x_ltp','rs_e']].describe().round(3).to_string())
T=a[a.true==True]; print('true fills',len(T),(100*(T.fin-T.entry)/T.entry).describe().round(3).to_dict(),(100*(T.ex-T.fout)/T.entry).describe().round(3).to_dict())
print(L[L.day>='2026-12-21'][['day','key','trig_t','trig_px','entry','fin','delay','xpx','ex','fout','xdelay','ret','net','reason']].to_string())
