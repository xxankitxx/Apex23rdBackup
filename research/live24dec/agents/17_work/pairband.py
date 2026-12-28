"""Agent 17: same split as afternoon.py on trades_hist2.csv, the file behind TWO_YEARS.md section 2 (the corrected index rebuild)."""
import csv,collections,numpy as np
rng=np.random.default_rng(17); P=collections.defaultdict(lambda:collections.defaultdict(list))
for r in csv.DictReader(open('D:/ApexOptions/research/live23dec/M/trades_hist2.csv')): P[(r['mode'],r['book'],int(r['time_in']>='12:16'))][r['day']].append(float(r['net_ret']))
for k in sorted(P):
    L=list(P[k].values()); s=np.array([sum(x) for x in L]); n=np.array([len(x) for x in L]); i=rng.integers(0,len(s),(4000,len(s))); q=s[i].sum(1)/n[i].sum(1)
    print(k[0],k[1],('to 12:15','12:16 on')[k[2]],'trades',n.sum(),'days',len(L),'lost',sum(x<0 for y in L for x in y),'mean %+.2f (%+.2f to %+.2f)'%(s.sum()/n.sum(),*np.percentile(q,[2.5,97.5])))
