"""Old offer, or a real move? The index (another instrument) says how far the option should have moved in the same one to two seconds."""
import hdr, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); rng=np.random.default_rng(25)
C=pd.read_pickle('cols2.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str)
S=pd.concat([pd.read_pickle('spot_0.pkl'),pd.read_pickle('spot_23.pkl')]).set_index(['session','t_in']); N=pd.concat([pd.read_pickle('near_0_23.pkl.gz'),pd.read_pickle('near_23_46.pkl.gz')]); I=N[N.side=='in'].set_index(['session','key','t'])
J=C.join(S,on=['session','t_in']).join(I[['a1','b1','l1']],on=['session','key','t_in'])
J['exp']=100*J.delta_in*(J.s1-J.spot_in)/J.entry; J['da']=100*(J.a1.astype(float)/J.entry_ask-1); J['db']=100*(J.b1.astype(float)/J.entry_bid-1); J['lead']=100*(J.entry/((J.entry_ask+J.entry_bid)/2)-1); J['dl']=100*(J.l1.astype(float)/J.entry-1)
J=J.replace([np.inf,-np.inf],np.nan).dropna(subset=['exp','da','db','lead','dl']); J=J[(J.da.abs()<20)&(J.exp.abs()<20)&(J.dl.abs()<20)&((J.entry_ask/J.entry_bid-1)<.1)]
print('delta sign check: calls',round(J[J.key.str.endswith('CE')].delta_in.median(),2),'puts',round(J[J.key.str.endswith('PE')].delta_in.median(),2),'| fill waits (s) median',round(J.fill_delay_s.median(),2))
def tab(n,X):
    X=X.drop_duplicates(['session','key','t_in']); st=X.da-X.exp; days=X.session.unique(); g={d:st[X.session==d].values for d in days}; bs=[np.concatenate([g[d] for d in rng.choice(days,len(days))]).mean() for _ in range(2000)]
    print(f"{n:26s} n {len(X):5d} | ask {X.da.mean():+.3f} % | bid {X.db.mean():+.3f} % | last price {X.dl.mean():+.3f} % | expected from the index {X.exp.mean():+.3f} % | ask minus expected {st.mean():+.3f} % ({np.quantile(bs,.025):+.3f} to {np.quantile(bs,.975):+.3f}) | print over the middle {X.lead.mean():+.3f} %")
    return st
tab('Opening range',J[J.book=='spot_orb45']); tab('Pullback',J[J.book=='apex_edge']); tab('live pair',J[J.book.isin(['apex_edge','spot_orb45'])]); tab('random purchases',J[J.book=='random_entry']); tab('every distinct purchase',J)
U=J.drop_duplicates(['session','key','t_in']); hi=U[U.lead>.3]; lo=U[U.lead<-.3]
print('print 0.3 % above the middle at the trade: n',len(hi),'ask then',round(hi.da.mean(),3),'% expected from the index',round(hi.exp.mean(),3),'% | print 0.3 % below: n',len(lo),'ask then',round(lo.da.mean(),3),'% expected',round(lo.exp.mean(),3),'%')
b=np.polyfit(U.lead,U.da-U.exp,1); print('ask catch-up per 1 % of lead',round(b[0],2))
