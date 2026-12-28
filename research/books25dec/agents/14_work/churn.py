import pandas as pd,numpy as np,warnings; warnings.filterwarnings('ignore')
pd.set_option('display.width',250,'display.max_rows',400,'display.max_columns',40)
R=pd.read_pickle('R2.pkl'); G=pd.read_pickle('G2.pkl'); rng=np.random.default_rng(2)
def day2(x): return x.groupby('day').real_net.agg(['sum','size'])
def diff(x,m,n=1000):       # difference of means (m) minus (not m), days resampled
    a,b=day2(x[m]),day2(x[~m]); z=a.join(b,how='outer',lsuffix='a',rsuffix='b').fillna(0).values
    if len(z)<5 or m.sum()<10: return (np.nan,np.nan)
    q=z[rng.integers(0,len(z),(n,len(z)))].sum(1); return tuple(np.nanpercentile(q[:,0]/q[:,1]-q[:,2]/q[:,3],[2.5,97.5]))
K=['day','rr','strike','i','j']
sets={'ALL distinct':(R.drop_duplicates(K),G.drop_duplicates(['book']+K+['r']).sample(300000,random_state=1))}
for b in ['s03_recruit','n06_ctl_breadth','fade_switch','n02_ctl_mr','n01_ctl_price','n01_ctl_flow','n02_relax','spot_dc12_t12_first','spot_ft_prem10','spot_dc12_t12','p05_adaptive','p02_clock','p02_ctl_mom','p02_top1','premium_momentum','s01_transmit','t28_all','t28_fill','adv_expand','edge_breakout','edge_bracket_only','spot_dual','c20_9y','c20_8x','fx_c20_9y','straddle_spike','spot_pb45','random_entry']:
    sets[b]=(R[R.book==b],G[G.book==b])
print('Q2 result after costs by number of the trade in the day (n) | slid copies'); B=[(1,1),(2,2),(3,3),(4,5),(6,10),(11,20),(21,999)]
for b,(x,y) in sets.items(): print(f'{b:20}',' '.join(f"{lo}-{hi}: {x.real_net[(x.no>=lo)&(x.no<=hi)].mean():+5.2f}({((x.no>=lo)&(x.no<=hi)).sum()})|{y.real_net[(y.no>=lo)&(y.no<=hi)].mean():+5.2f}" for lo,hi in B if ((x.no>=lo)&(x.no<=hi)).sum()>0))
print('\nQ3 same side within N min of a loss on that side: n, days, net, others, diff [range] | slid copies diff')
for b,(x,y) in sets.items():
    s=f'{b:20}'
    for N in(5,15,30):
        m=x.since<=N; k=y.since<=N; lo,hi=diff(x,m); s+=f" || {N}m n{m.sum()} d{x[m].day.nunique()} {x.real_net[m].mean():+.2f} vs {x.real_net[~m].mean():+.2f} [{lo:+.2f},{hi:+.2f}] slid {y.real_net[k].mean()-y.real_net[~k].mean():+.2f}"
    print(s)
print('\nQ4 same contract again within 15 min: dearer than own last sale / cheaper / slid')
for b,(x,y) in sets.items():
    def q4(x):
        s=(x.strike==x.p_strike)&(x.rr==x.p_rr)&(x.gap<=15); return x[s&(x.buy_ask>x.p_sell_bid*1.0)],x[s&(x.buy_ask<=x.p_sell_bid)],x[s&(x.buy_ask>x.p_sell_bid*1.02)]
    d,c,d2=q4(x); e,f,e2=q4(y); print(f"{b:20} dearer n{len(d)} {d.real_net.mean():+.2f} | >2% dearer n{len(d2)} {d2.real_net.mean():+.2f} | cheaper n{len(c)} {c.real_net.mean():+.2f} | all book {x.real_net.mean():+.2f} || slid dearer {e.real_net.mean():+.2f} >2% {e2.real_net.mean():+.2f} cheaper {f.real_net.mean():+.2f}; paid above last sale on avg {((d.buy_ask/d.p_sell_bid-1)*100).mean():.2f}%")
print('\nQ5 flips: opposite side within 5 / 15 min of the last sale; call-put-call inside 30 min, flat (30-min range under the middle) or not')
med=R.drop_duplicates(K).rng30.median(); print('middle 30-min range',round(med,1))
for b,(x,y) in sets.items():
    s=f'{b:20}'
    for N in(5,15):
        m=(x.rr!=x.p_rr)&(x.gap<=N); k=(y.rr!=y.p_rr)&(y.gap<=N); lo,hi=diff(x,m); s+=f" || {N}m n{m.sum()} {x.real_net[m].mean():+.2f} vs {x.real_net[~m].mean():+.2f} [{lo:+.2f},{hi:+.2f}] slid {y.real_net[k].mean()-y.real_net[~k].mean():+.2f}"
    m=(x.rr!=x.p_rr)&(x.pp_rr==x.rr)&((x.i-x.pp_j)<=1800); fl=x.rng30<med; k=(y.rr!=y.p_rr)&(y.pp_rr==y.rr)&((y.i-y.pp_j)<=1800)
    print(s+f" || CPC n{m.sum()} {x.real_net[m].mean():+.2f} flat n{(m&fl).sum()} {x.real_net[m&fl].mean():+.2f} moving {x.real_net[m&~fl].mean():+.2f}; all flat {x.real_net[fl].mean():+.2f} slid CPC {y.real_net[k].mean():+.2f}")
