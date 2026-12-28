from lib import *
rng=np.random.default_rng(7); T=B.trades(); T['why']=[why(r) for r in T.reason]; T=T[T.t_out.notna()]
days=sorted(T.day.unique()); odd=set(days[::2]); FB='spot_dc12_t12_first spot_dc12_t12 spot_dc12_t12_nolock spot_dc12_t12_1130 spot_dc12_t12_first_r003 spot_dual spot_dual_rg spot_dual_lvl edge_gate_trail lvl_trail lvl_trail_be lvl_trail_re lvl_trail_rx random_entry premium_momentum t28_all t28_fwd RAW futures_only adv_expand ch_break m2.0_s0.5_novol thr_sis thr_hw c20_9y'.split()
FB+= [b for b in T.book.unique() if b not in FB and re.match(r'm\d|gap\d',b)]
rows=[]
for day,g in T[T.book.isin(FB)].groupby('day'):
    D=B.day(day)
    for bk,h in g.groupby('book'):
        busy=-1
        for r in h.sort_values('t_in').itertuples():
            b=D.bid[D.ix[B.key(r)]].astype(float); i=D.sec(r.t_in); j=D.sec(r.t_out); skip=i<=busy
            o=dict(day=day,book=bk,why=r.why,dte=r.dte,net=r.net,strike=r.strike,rr=r.rr,t_out=r.t_out,skip=skip,gain=0.,gain0=0.,rnd=0.,hit=False)
            if not skip:
                busy=j
                if r.why=='index/future trail' and j+1<END and b[j]>0 and b[j+1]>0 and not any(a<=j+302 and j<=c for a,c in BADW.get(day,[])):
                    n=apply('C4',b,j+1,r.entry,i,0); o.update(hit=True,gain=100*(b[n]-b[j+1])/r.entry,gain0=100*(b[n]-b[j])/r.entry); busy=n
                    ss=rng.integers(START,END-301,20); q=[apply('C4',b,s,r.entry,i,0) for s in ss]; o['rnd']=np.nanmean([100*(b[m]/b[s]-1) for m,s in zip(q,ss)])*b[j]/r.entry
            rows.append(o)
R=pd.DataFrame(rows); R.to_pickle('c4.pkl')
def ci(v,d):
    s=pd.DataFrame(dict(v=v,d=d)).groupby('d').v.sum().values; i=rng.integers(0,len(s),(4000,len(s))); return np.percentile(s[i].sum(1),[2.5,97.5])
def pr(n,x):
    h=x[x.hit]; k=x[~x.skip]; new=np.where(x.skip,0,x.net+x.gain); d=pd.Series(new-x.net.values,index=x.index); c=ci(d.values,x.day.values); o=x.day.isin(odd)
    print(f"{n:26}{len(x):5}/{x.day.nunique():2}d trail sales {len(h):4} gain each {h.gain.mean():+5.2f} (from the sale second {h.gain0.mean():+5.2f}; random second {h.rnd.mean():+5.2f}) odd {h.gain[o].mean():+5.2f} even {h.gain[~o].mean():+5.2f} | struck out {x.skip.sum():3} made {x.net[x.skip].sum():+6.0f} | book {x.net.sum():+6.0f} -> {new.sum():+6.0f} change {d.sum():+5.0f} ({c[0]:+.0f},{c[1]:+.0f}) odd {d[o].sum():+5.0f} even {d[~o].sum():+5.0f}, no best 3 {d.sum()-d.nlargest(3).sum():+5.0f} | lost {(x.net<=0).sum()} -> {(new[~x.skip]<=0).sum()}")
for b in FB[:25]: pr(b,R[R.book==b])
m=R[~R.book.isin(FB[:25])]; m=m.sort_values('t_out').drop_duplicates(['day','rr','strike','t_out']); print('m*/gap* books, distinct trail sales'); pr('m/gap',m)
