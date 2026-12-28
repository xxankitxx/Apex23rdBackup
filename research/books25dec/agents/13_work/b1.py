from lib import *
x=pd.read_pickle('a1.pkl'); rng=np.random.default_rng(5); days=sorted(x.day.unique()); odd=set(days[::2])
A=B.trades(); LV=A[A.book.isin(['apex_edge','spot_orb45'])][['day','book','t_in','t_out','net']]
def first(m): 
    q=np.flatnonzero(m); return q[0] if len(q) else 10**9
def apply(rule,b,j,e,i,ret):
    # b bid path, j second of the sale (base), e buy price. returns second of the new sale
    flat=6*3600; p=(b/e-1)*100
    if rule=='C1': end=min(i+3600,flat); s=p[j:end+1]; t=min(first(s>=20),first(s<=-10),len(s)-1)
    if rule=='C2': end=min(j+300,END); s=p[j:end+1]; t=min(first(s>=-5),first(s<=-15),len(s)-1)
    if rule=='C3': end=min(j+1800,max(flat,j)); s=p[j:end+1]; pk=np.fmax.accumulate(s); t=min(first(s<=pk-5),len(s)-1)
    if rule=='C4': end=min(j+300,END); s=p[j:end+1]; t=min(first(b[j:end+1]<=b[j]*.9),len(s)-1)
    return min(j+t+1,END)
SETS=[('C1','time limit',['Pullback (live)','Pullback exits, test books']),('C2','premium stop',['Pullback (live)','Opening range (live)','Pullback exits, test books','spot_ft_prem10','t28 family']),
 ('C3','target',['Pullback (live)','Pullback exits, test books','spot_ft_prem10','t28 family']),('C4','index/future trail',['Index breakout books','Index pullback books','Leader family','random_entry'])]
R=[]
for day,g in x.groupby('day'):
    D=B.day(day)
    for rule,w,fs in SETS:
        for r in g[(g.why==w)&g.fam.isin(fs)].itertuples():
            k=D.ix[f"NIFTY|OPT|{A.expiry[r.Index] if 0 else r.exp}|{int(r.strike)}|{r.rr}"] if hasattr(r,'exp') else None
            if k is None: continue
            b=D.bid[k].astype(float); j=D.sec(r.t_out)+1; i=D.sec(r.t_in)
            if j>=END or not b[j]>0: continue
            bw=BADW.get(day,[]); 
            n=apply(rule,b,j,r.entry,i,r.ret)
            if any(a<=n and j<=c for a,c in bw) or D.age[k,n]>15: continue
            own=(b[j]/r.entry-1)*100-.3-.21; new=(b[n]/r.entry-1)*100-.3-.21
            nx=LV[(LV.day==day)&(LV.t_in>r.t_out)&(LV.t_in<r.t_out+(n-j))] if 'live' in r.fam else LV[:0]
            R.append(dict(rule=rule,fam=r.fam,book=r.book,day=day,dte=r.dte,strike=r.strike,rr=r.rr,t_out=r.t_out,ret=r.ret,own=own,new=new,wait=n-j,block=len(nx),blocknet=nx.net.sum(),base0=(b[j]/b[j-1]-1)*100))
R=pd.DataFrame(R); R.to_pickle('b1.pkl')
def ci(g):
    s=g.groupby('day').gain.agg(['sum','count']).values
    if len(s)<4: return (np.nan,)*2
    i=rng.integers(0,len(s),(4000,len(s))); return np.percentile(s[i,0].sum(1)/s[i,1].sum(1),[2.5,97.5])
R['gain']=R.new-R.own
def pr(n,g):
    o=g.day.isin(odd); c=ci(g); print(f"{n:44} {len(g):5}/{g.day.nunique():2}d own {g.own.mean():+6.2f} new {g.new.mean():+6.2f} | gain {g.gain.mean():+5.2f} ({c[0]:+.2f},{c[1]:+.2f}) sum {g.gain.sum():+6.0f} odd {g.gain[o].mean():+.2f} even {g.gain[~o].mean():+.2f} | better {(g.gain>0).sum()} worse {(g.gain<0).sum()} | losers->win {((g.own<=0)&(g.new>0)).sum()} win->lose {((g.own>0)&(g.new<=0)).sum()} | without best 3 {g.gain.sum()-g.gain.nlargest(3).sum():+.0f} | wait {g.wait.mean()/60:.1f}m blocks {g.block.sum()} made {g.blocknet.sum():+.0f}")
for (r,f),g in R.groupby(['rule','fam']): pr(r+' '+f,g); (pr('      expiry day',g[g.dte==0]),pr('      other days',g[g.dte!=0])) if (g.dte==0).sum()>3 else 0
