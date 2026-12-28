# do the two best-looking checks (futures push against us; wide gap) mean anything on OTHER books' trades?
import sys,json; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L,numpy as np,pandas as pd
F=L.facts(); F=F[['day','book','rr','strike','t_in','t_out','cost','spread_pct','trade','period','ep_type']].copy(); Z={}
for d in L.ALL:
    b=json.load(open(f'D:/ApexOptions/data/paper/{d}.json',encoding='utf8')); b=b.get('books',b)
    for k,v in b.items():
        if isinstance(v,dict):
            for t in v.get('trades',[]):
                s=t.get('signal_trig') or t.get('signal') or {}
                if t.get('t_in') and s.get('z') is not None: Z[(d,k,round(t['t_in'],2))]=s['z']
F['z']=[Z.get((a,b,round(c,2)),np.nan) for a,b,c in zip(F.day,F.book,F.t_in)]
rng=np.random.default_rng(1)
def cmp(x,m,n):
    x=x[m.notna()]; m=m[m.notna()].astype(bool); a,b=x[m],x[~m]
    if len(a)<5: print(n,'too few',len(a)); return
    ds=sorted(set(x.day)); ga=a.groupby('day').cost.agg(['sum','size']).reindex(ds).fillna(0).values; gb=b.groupby('day').cost.agg(['sum','size']).reindex(ds).fillna(0).values; i=rng.integers(0,len(ds),(2000,len(ds)))
    q=ga[i].sum(1);p=gb[i].sum(1);dd=q[:,0]/np.maximum(q[:,1],1)-p[:,0]/np.maximum(p[:,1],1)
    print(f"{n:46} refused {len(a):5} on {a.day.nunique():2} days, lost {100*(a.cost<=0).mean():.0f}% avg {a.cost.mean():+.2f} | kept {len(b):5} lost {100*(b.cost<=0).mean():.0f}% avg {b.cost.mean():+.2f} | diff {a.cost.mean()-b.cost.mean():+.2f} ({np.percentile(dd,5):+.1f} to {np.percentile(dd,95):+.1f})")
acc=F.book.str.startswith(('conductor','trial')); N=F[~acc].copy(); pb=['spot_pb45','edge_gate_only','edge_bracket_only','edge_breakout','edge_gate_trail']
for nm,x in (('apex_edge',N[N.book=='apex_edge']),('apex_edge to 26 Nov (before the check existed)',N[(N.book=='apex_edge')&(N.day<'2026-11-27')]),('apex_edge from 27 Nov (after)',N[(N.book=='apex_edge')&(N.day>='2026-11-27')]),
  ('spot_pb45',N[N.book=='spot_pb45']),('edge_bracket_only not in apex_edge',N[(N.book=='edge_bracket_only')&~N.trade.isin(N.trade[N.book=='apex_edge'])]),('random_entry',N[N.book=='random_entry']),
  ('t28 pullback books, distinct',N[N.book.str.startswith('t28')].drop_duplicates('trade')),('all other books, distinct',N[~N.book.isin(['apex_edge'])].drop_duplicates('trade'))):
    for c in (1.5,): cmp(x,(x.z<-c).where(x.z.notna()),nm+f' z<-{c}')
for nm,x in (('spot_orb45',N[N.book=='spot_orb45']),('apex_edge',N[N.book=='apex_edge']),('random_entry',N[N.book=='random_entry']),('noise_brk',N[N.book=='noise_brk']),('spot_dc12_t12_first',N[N.book=='spot_dc12_t12_first']),('all others, distinct',N[N.book!='spot_orb45'].drop_duplicates('trade'))): cmp(x,x.spread_pct>=.26,nm+' gap>=0.26')
T=pd.read_pickle('T2.pkl') if 0 else pd.read_pickle('D:/ApexOptions/research/loss30/agents/14_work/T2.pkl'); a=T[(T.book=='apex_edge')&(T.z<-1.5)]; print(a[['day','buy','rr','z','cost','how','reason']].to_string())
a=T[(T.book=='orb_right')&(T.spread_pct>=.26)]; print(a[['day','buy','rr','paid','exp','spread_pct','cost','how']].to_string())
