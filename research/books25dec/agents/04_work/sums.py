import pickle,sys,json,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,numpy as np,pandas as pd
R=pickle.load(open('opens.pkl','rb')); S=lambda v:(len(v),sum(x['ret']<=0 for x in v),round(sum(x['ret'] for x in v),1))
nd=[d for d in R if not R[d]['dte0']]; fb=[d for d in nd if R[d]['first']>=1]
print('normal days',len(nd),'first true row>=1',len(fb),'since 2 Dec',sorted(d for d in fb if d>='2026-12-02'))
for lab,ds in(('since 2 Dec, fallback days',[d for d in fb if d>='2026-12-02']),('all fallback days with a band',[d for d in fb if isinstance(R[d]['LIVE','noise_brk'],list)])):
    a=[x for d in ds for x in R[d]['LIVE','noise_brk']]; c=[x for d in ds for x in R[d]['CLEAN','noise_brk']]; ch=[d for d in ds if [(x['t_in'],x['K']) for x in R[d]['LIVE','noise_brk']]!=[(x['t_in'],x['K']) for x in R[d]['CLEAN','noise_brk']]]
    print(lab,len(ds),'n/lost/sum: index open',S(a),'true open',S(c),'days changed',len(ch),ch)
    for d in ch: print('    ',d,S(R[d]['LIVE','noise_brk']),S(R[d]['CLEAN','noise_brk']))
for d in('2026-12-03','2026-12-09','2026-12-16','2026-12-24'):
    v='LIVE' if R[d]['first'] else 'CLEAN'; print('restart',d,v,'without',[(x['t_in'],x['side'],round(x['ret'],1)) for x in R[d][v,'noise_brk']],'with',[(x['t_in'],x['side'],round(x['ret'],1)) for x in R[d][v+'+RE','noise_brk']])
for b in('orbfade','rev_fbreak','sq_expand','ch_break','c20_9y'):
    f=lambda v:[(x['t_in'],x['side']) if isinstance(x,dict) else x[:2] for x in (v[0] if b=='sq_expand' else [v[:2]] if b=='orbfade' else v)]
    ch=[d for d in fb if f(R[d]['LIVE',b])!=f(R[d]['CLEAN',b])]; print(b,'signals change on',len(ch),'of',len(fb),ch)
gap=np.array([R[d]['F']-R[d]['spot0'] for d in fb]); print('gap forward-index: median abs',np.median(abs(gap)),'max',abs(gap).max())
# missing pair prices later in the day
sys.path.insert(0,'D:/ApexOptions')
n=[]
for d in B.days():
    z=np.load(f'D:/ApexOptions/data/research/fastlab/{d}.npz'); f=z['fwd']; k=R[d]['first']; m=np.isnan(f[k:22000]); g=(z['lag'][k:22000]<=5); n.append((d,int((m&g).sum()),int(m.sum())))
print('rows with no pair price later in the day while the feed was alive:',[x for x in n if x[1]],'| all gaps',[x[::2] for x in n if x[2]])
# family: distinct, sold inside 2 minutes
T=pd.read_pickle('entry.pkl'); F=T[T.book.str.startswith('spot_dc12')]; U=F.drop_duplicates(['day','rr','strike','t_in','t_out']); q=F.copy(); q['m']=(q.t_in//5); V=q.drop_duplicates(['day','rr','strike','m'])
print('family rows',len(F),'distinct',len(U),'distinct within 5 s',len(V),'days',V.day.nunique(),'real',round(V.real_net.mean(),2),'gross mid-ish',round(V.ret.mean(),2),'spread',round(V.spread_pct.mean(),2))
for b,g in T.groupby('book'): print(b,'median rise 60s',round(g.prem60.median(),1),'sold inside 2 min',round((g.hold_min<=2).mean(),2),'of which lost',round((g[g.hold_min<=2].real_net<=0).mean(),2),'bid never above buy',round((g.peak_bid<=0).mean(),2),'without best 5%',round(g.real_net.sort_values()[:-max(1,len(g)//20)].mean(),2))
