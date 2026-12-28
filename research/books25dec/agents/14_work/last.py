import pandas as pd,numpy as np
A=pd.read_csv('rules.csv'); print(A[A.rule.isin(['R5','R2'])&A.p.isin([2,3,10])&A.book.isin(['spot_dc12_t12_first','spot_dc12_t12','spot_ft_prem10','premium_momentum','edge_breakout'])][['book','rule','p','n','refused','win','lose','big','ref_avg','kept_avg','gain','lo','hi','odd','even']].round(2).to_string())
print(A[A.rule.eq('R4')&A.book.isin(['spot_dc12_t12_first','spot_dc12_t12','spot_ft_prem10','edge_bracket_only'])][['book','p','refused','win','lose','big','ref_avg','kept_avg','gain','lo','hi','odd','even','slid']].round(2).to_string())
T=pd.read_pickle('two.pkl'); rng=np.random.default_rng(1)
for x in 'AB':
    t=T[(T.kind=='brk')&(T.x==x)].copy()
    for L in(2,3):
        keep=[]
        for d,g in t.groupby('day',sort=False):
            run=0
            for r in g.r:
                keep.append(run<L)
                if run<L: run=run+1 if r<=0 else 0
        m=np.array(keep); k=t[m]; v=k.groupby('day').r.agg(['sum','size']).values; q=v[rng.integers(0,len(v),(4000,len(v)))].sum(1); lo,hi=np.percentile(q[:,0]/q[:,1],[2.5,97.5]); D=sorted(t.day.unique()); h=D[len(D)//2]
        print(x,'stop after',L,'losses: kept',len(k),'avg %+.2f [%+.2f,%+.2f]'%(k.r.mean(),lo,hi),'halves %+.2f %+.2f'%(k.r[k.day<h].mean(),k.r[k.day>=h].mean()),'without best 10 trades %+.2f'%k.r.sort_values()[:-10].mean())
        t['hr']=t.i//30; z=pd.DataFrame(dict(hr=t.hr,m=m,r=t.r)); s=z.groupby(['hr','m']).r.agg(['mean','size']).unstack(); s=s.dropna(); print('   same half-hour of the day: kept minus refused %+.2f'%np.average(s['mean'][True]-s['mean'][False],weights=np.minimum(s['size'][True],s['size'][False])))
R=pd.read_pickle('R2.pkl'); x=R.drop_duplicates(['day','rr','strike','i','j']); o=x[(x.rr!=x.p_rr)&(x.gap<=5)]; print('ledger: distinct',len(x),'costs avg',(x.mid-x.real_net).mean())
B=['s03_recruit','n06_ctl_breadth','n02_ctl_mr','n01_ctl_price','p05_adaptive','fade_switch','spot_dc12_t12_first','p02_clock','spot_ft_prem10','p02_ctl_mom']
z=x[x.book.isin(B)]; print('ten busiest distinct',len(z),z.day.nunique(),'before %+.3f after %+.3f'%(z.mid.mean(),z.real_net.mean())); v=z.groupby('day').mid.agg(['sum','size']).values; q=v[rng.integers(0,len(v),(4000,len(v)))].sum(1); print(np.percentile(q[:,0]/q[:,1],[2.5,97.5]))
rr=pd.read_pickle('rec.pkl'); e=rr[rr.book=='random_entry'].groupby('day').size(); print('random per day',e.mean())
