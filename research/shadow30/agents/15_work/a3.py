from lib import *; import pickle
T=pd.read_pickle(W+'T.pkl'); base=pd.read_pickle(W+'base.pkl'); L=Q.L30; rows=[]
A='conductor_f7 conductor_f8 conductor_nd conductor_rg conductor_av conductor_cy conductor_p1 conductor_fl conductor_c9s conductor_cxe conductor_four conductor_alpha conductor_s17 conductor_pf conductor_p4 conductor_pp trial_summit trial_plan_pressure trial_entry conductor_y23 conductor'.split()
X={a:T[(T.book==a)&T.day.isin(L)] for a in A}; rng=np.random.default_rng(2)
exp=lambda x:x.expiry==x.day
print('ACCOUNT days | by source book: trades lost avg sum | expiry / other days sum | costs')
for a in A:
    x=X[a]; 
    if not len(x): continue
    b=base[base.day.isin(x.day.unique())]; d=Q.daily(x); s=' '.join(f"{k}:{len(g)}/{int((g.cost<=0).sum())}/{g.cost.mean():+.1f}/{g.cost.sum():+.0f}" for k,g in x.groupby('src'))
    print(f"{a} from {x.day.min()} days {x.day.nunique()} lost days {int((d<=0).sum())} trades {len(x)} lost {int((x.cost<=0).sum())} avg {x.cost.mean():+.2f} before costs {x.ret.mean():+.2f} day {d.mean():+.2f} best day {d.idxmax()} {d.max():+.0f} without it {(d.sum()-d.max())/max(1,len(d)-1):+.2f} | pair same days {Q.daily(b).reindex(d.index).fillna(0).mean():+.2f} | expiry {x.cost[exp(x)].sum():+.0f} on {int(exp(x).sum())}, other {x.cost[~exp(x)].sum():+.0f} on {int((~exp(x)).sum())} | wrong from start (never +3) {int(((x.peak_bid<3)&(x.cost<=0)).sum())} gave back (+10) {int(((x.peak_bid>=10)&(x.cost<=0)).sum())}\n    {s}")
    if a=='conductor_cy': pass
print('\nSAME TRADES (share of row account trades also in column, shared days)')
ks={a:set(zip(X[a].day,X[a].rr,X[a].strike,X[a].t_in.round(0),X[a].t_out.round(0))) for a in A}
for a in A:
    ds=set(X[a].day); o=[]
    for b in A:
        if a==b: continue
        kb={q for q in ks[b]}; ka={q for q in ks[a] if q[0]>=min(X[b].day,default='9')}
        if len(ka)>=3: o.append((len(ka&kb)/len(ka),b,len(ka)))
    print(a,[(b,round(s,2),n) for s,b,n in sorted(o,reverse=True)[:5]])
print('\nG rest after a book\'s 2nd loser')
for a in A[:12]:
    x=X[a].copy(); x['k']=(x.ret<0).groupby([x.day,x.src]).cumsum()-(x.ret<0); y=x[x.k<2]; z=x[x.k>=2]; o=cmp(x,y,L,a,rows,'G','rest2')
    show(o); n=len(z); g=[]
    for _ in range(600): g.append((dayv(x.iloc[np.sort(rng.choice(len(x),len(x)-n,replace=False))],L)-dayv(x,L)).mean())
    print(f"    dropped {n}: winners lost {int((z.cost>0).sum())} sum {z.cost.sum():+.0f}; random drops gain {np.mean(g):+.2f}, better than random in {100*np.mean(np.array(g)<o['gain']):.0f} %")
o=base[base.day.isin(L)].copy(); o['src']=o.book; o['k']=(o.ret<0).groupby([o.day,o.src]).cumsum()-(o.ret<0); print('pair itself: trades after a book\'s 2nd loser',len(o[o.k>=2]),'sum',o[o.k>=2].cost.sum())
q=T[(T.book=='random_entry')&T.day.isin(L)].copy(); q['k']=(q.ret<0).groupby(q.day).cumsum()-(q.ret<0); y=q[q.k<2]; o=cmp(q,y,L,'random_entry',rows,'G control','rest2'); show(o)
pickle.dump(rows,open(W+'rows_G.pkl','wb'))
print('\nconductor_av against conductor_cy / the live account on its days'); 
for b in('conductor','conductor_cy','conductor_four','conductor_c9s'):
    ds=sorted(set(X['conductor_av'].day)&set(X[b].day)|set(d for d in L if d>=max(X['conductor_av'].day.min(),X[b].day.min()))); u=dayv(X['conductor_av'],ds)-dayv(X[b],ds); print(b,len(ds),'days: av better by %.2f, without its best day %.2f, days +%d -%d'%(u.mean(),(u.sum()-u.max())/(len(u)-1),(u>0).sum(),(u<0).sum()))
for b in('conductor_av',):
    x=X[b]; print(x[x.src.isin(['ts_c20_9y'])][['day','rr','strike','cost','peak_bid']].to_string())
