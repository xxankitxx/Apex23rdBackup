import sys,json,warnings;warnings.simplefilter('ignore');sys.path.insert(0,'D:/ApexOptions/research/books25dec');import bench as B,numpy as np,pandas as pd
Q=pd.read_pickle('stops3.pkl')
print('LATE triggers: price at each second')
for r in Q[Q.trig_s>3].itertuples():
    D=B.day(r.day);k=D.ix[r.key];P=(D.bid if r.basis=='bid' else D.ltp)[k];t=int(r.t_out-r.delay)-D.base;c=t-int(r.trig_s);u=(P[c:t+1]/r.entry-1)*100<=-r.lim
    print(r.day,r.book,r.key[-8:],'late',r.trig_s,'seconds under the limit before the trigger',int(u[:-1].sum()),'max quote age',D.age[k][c:t+1].max(),'spot flat run',int(np.max(np.diff(np.flatnonzero(np.r_[True,np.diff(D.spot[c-15:t+1])!=0,True])))))
R=pd.read_pickle('r1.pkl');U=lambda h,m,s:(h*60+m)*60+s
def ist(t): return (t+19800)%86400
bad=(R.day=='2026-12-24')&(((ist(R.t_in)<U(12,50,33))&(ist(R.t_out)>U(12,33,28)))|((ist(R.t_in)<U(14,50,31))&(ist(R.t_out)>U(14,48,6))))
x=R[bad];print('power cut / feed drop trades in R1:',len(x),'effect on gain',(x.l10-x.own).sum().round(1),x.groupby('fam').size().to_dict())
D0=R[~bad].drop_duplicates(['fam','day','key','ti','to']);dl=sorted(B.days());odd=set(dl[::2]);rng=np.random.default_rng(1)
for f,g in D0.groupby('fam'):
    s=(g.l10-g.own).groupby(g.day).sum().reindex(sorted(g.day.unique()));v=s.to_numpy();i=rng.integers(0,len(v),(4000,len(v)));t=v[i].sum(1);print(f'{f:36} gain {v.sum():+7.1f} range {np.percentile(t,2.5):+.0f} to {np.percentile(t,97.5):+.0f} without best day {v.sum()-v.max():+.1f}, days',len(v))
g=D0[D0.fam.str[0].isin(['A','B'])].drop_duplicates(['day','key','ti','to']);print('all six pullback books together, distinct',len(g),'gain',(g.l10-g.own).sum().round(1),'odd',(g.l10-g.own)[g.day.isin(odd)].sum().round(1),'losers helped',((g.l10>g.own)&(g.own<=0)).sum(),'winners killed',((g.l10<g.own)&(g.own>0)).sum())
# index stops touched for a moment
G=pd.read_pickle('rec.pkl');G=G[G.day.isin(B.days())&G.t_out.notna()&~G.book.str.startswith(('conductor','trial_'))].copy();G['ti']=G.t_in.round();G['to']=G.t_out.round();G=G[G.reason.astype(str).str.startswith('STOP (impulse')].drop_duplicates(['day','key','ti','to']);o=[]
for r in G.itertuples():
    D=B.day(r.day);k=D.ix[r.key];t=int(r.t_out-(r.exit_fill_delay_s if r.exit_fill_delay_s==r.exit_fill_delay_s else 0))-D.base;s=(D.spot[t:t+301]-r.stop_spot)*r.dir;b=(D.bid[k]/r.entry-1)*100;j=D.sec(r.t_out)
    o.append(dict(mom=np.nanmax(s[1:4])>3,m60=(s[1:61]>0).mean(),now=b[j],b5=b[min(j+300,B.N-1)],b10=b[min(j+600,B.N-1)],b30=b[min(j+1800,B.N-1)]))
o=pd.DataFrame(o);print(o.groupby('mom').agg(['mean','size']).round(1).to_string())
T=[json.loads(l) for l in open('two.jsonl',encoding='utf-8')];ok=[t for t in T if 'tr' in t];ok.sort(key=lambda t:t['day']);print('two years: days',len(ok),'skipped',len(T)-len(ok),ok[0]['day'],ok[-1]['day'])
ds=[t['day'] for t in ok];od=set(ds[::2]);h=set(ds[:len(ds)//2]);y=pd.DataFrame([dict(day=t['day'],exp=t['exp'],e=x['e'],own=x['r']['0'][1]-.51,w=x['r']['0'][2],**{'l'+L:x['r'][L][1]-.51 for L in('10','15')},**{'w'+L:x['r'][L][2] for L in('10','15')}) for t in ok for x in t['tr']])
print(y.w.value_counts().to_dict(),y.groupby('w').own.mean().round(2).to_dict())
def s2(y,n):
    for L in('10','15'):
        c=y['l'+L];d=c-y.own;v=d.groupby(y.day).sum().to_numpy();i=rng.integers(0,len(v),(4000,len(v)));t=v[i].sum(1)
        print(f"{n} -{L}: trades {len(y)} days {y.day.nunique()} own {y.own.mean():+.2f} -> {c.mean():+.2f} lost {(y.own<=0).sum()} -> {(c<=0).sum()} | helped {((d>0)&(y.own<=0)).sum()} hurt losers {((d<0)&(y.own<=0)).sum()} winners killed {((d<0)&(y.own>0)&(c<=0)).sum()} | gain {d.sum():+.0f} ({np.percentile(t,2.5):+.0f} to {np.percentile(t,97.5):+.0f}) odd {d[y.day.isin(od)].sum():+.0f} even {d[~y.day.isin(od)].sum():+.0f} first half {d[y.day.isin(h)].sum():+.0f} second {d[~y.day.isin(h)].sum():+.0f} | under -12: {(y.own<-12).sum()} -> {(c<-12).sum()} worst {y.own.min():.0f} -> {c.min():.0f}")
s2(y,'ALL');s2(y[y.exp],'EXPIRY');s2(y[~y.exp],'OTHER')
