"""Is the account's purchase price an OLD offer, or did the market simply move on? If the offer was old, the last price (which refreshes twice as often)
moves LESS than the offer over the next second. Test: change of the ask, of the bid and of the last price, from the values written at the trade to the archive."""
import hdr, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); rng=np.random.default_rng(25)
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s)
N=pd.concat([pd.read_pickle('near_0_23.pkl.gz'),pd.read_pickle('near_23_46.pkl.gz')]); I=N[N.side=='in'].set_index(['session','key','t']); O=N[N.side=='out'].set_index(['session','key','t'])
C=C[~(C.trade_age_in.astype(float)>600)]
def tab(name,X,side):
    if side=='in': J=X.join(I,on=['session','key','t_in']); a0,b0,p0=J.entry_ask,J.entry_bid,J.entry
    else: J=X.join(O,on=['session','key','end']); a0,b0,p0=J.exit_ask,J.exit_bid,J.exit
    J=J.assign(a0=a0.astype(float),b0=b0.astype(float),p0=p0.astype(float)); f=lambda x,y: 100*(x.astype(float)/y-1)
    q=pd.DataFrame(dict(day=J.session,da=f(J.a1,J.a0),db=f(J.b1,J.b0),dl=f(J.l1,J.p0),lead=100*(J.p0/((J.a0+J.b0)/2)-1),spr=100*(J.a0/J.b0-1))).replace([np.inf,-np.inf],np.nan).dropna(); q=q[(q.da.abs()<20)&(q.dl.abs()<20)&(q.db.abs()<20)&(q.spr<10)]
    m=(q.da if side=='in' else q.db); st=m-q.dl
    days=q.day.unique(); g={d:st[q.day==d].values for d in days}; bs=[np.concatenate([g[d] for d in rng.choice(days,len(days))]).mean() for _ in range(2000)]
    print(f"{name:26s} n {len(q):5d} | {'ask' if side=='in' else 'bid'} one to two s later {m.mean():+.3f} % | last price over the same time {q.dl.mean():+.3f} % | difference {st.mean():+.3f} % ({np.quantile(bs,.025):+.3f} to {np.quantile(bs,.975):+.3f}) | last price above the middle at the trade {q.lead.mean():+.3f} % | spread {q.spr.median():.2f} %")
books=[('live pair',['apex_edge','spot_orb45']),('Opening range',['spot_orb45']),('Pullback',['apex_edge']),('Breakout',['noise_brk']),('Leader',['ts_c20_9y']),('random purchases',['random_entry'])]
print('PURCHASES')
for n,b in books: tab(n,C[C.book.isin(b)].drop_duplicates(['session','key','t_in']),'in')
tab('every distinct purchase',C.drop_duplicates(['session','key','t_in']),'in')
A=pd.DataFrame(__import__('json').load(open('acct_trades.json'))); keys=set(zip(A.d,A.ti)); 
print('SALES')
for n,b in books: tab(n,C[C.book.isin(b)].drop_duplicates(['session','key','end']),'out')
tab('every distinct sale',C.drop_duplicates(['session','key','end']),'out')
