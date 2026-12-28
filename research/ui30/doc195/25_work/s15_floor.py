"""Agent 25: would agent 02's rule (pay the last price when it is above the offer) have been nearer the next offer on purchases it was NOT chosen on?
Sessions before 23 December only. Two rules, no others tried. The next offer = ask at the end of the next second, less what the index alone explains."""
import hdr, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); rng=np.random.default_rng(25)
C=pd.read_pickle('cols2.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str)
S=pd.concat([pd.read_pickle('spot_0.pkl'),pd.read_pickle('spot_23.pkl')]).set_index(['session','t_in']); N=pd.concat([pd.read_pickle('near_0_23.pkl.gz'),pd.read_pickle('near_23_46.pkl.gz')]); I=N[N.side=='in'].set_index(['session','key','t'])
J=C[C.session<'2026-12-23'].join(S,on=['session','t_in']).join(I[['a1']],on=['session','key','t_in'])
J['exp']=100*J.delta_in*(J.s1-J.spot_in)/J.entry; J['next']=J.a1.astype(float)*(1-J.exp/100); J['ask']=J.entry_ask.astype(float); J['floor']=np.maximum(J.ask,J.entry.astype(float))
J=J.replace([np.inf,-np.inf],np.nan).dropna(subset=['next','ask','floor','exp']); J=J[((J.next/J.ask-1).abs()<.2)&(J.exp.abs()<20)&((J.entry_ask/J.entry_bid-1)<.1)]
def show(n,X):
    X=X.drop_duplicates(['session','key','t_in']); days=X.session.unique(); out=[]
    for r in ('ask','floor'):
        e=100*(X['next']/X[r]-1); g={d:e[X.session==d].values for d in days}; bs=[np.concatenate([g[d] for d in rng.choice(days,len(days))]).mean() for _ in range(2000)]
        out.append(f"{r}: {e.mean():+.3f} % ({np.quantile(bs,.025):+.3f} to {np.quantile(bs,.975):+.3f}), typical miss {e.abs().mean():.2f} %")
    print(f"{n:24s} n {len(X):5d}, last price above the offer in {int((X.floor>X.ask+1e-9).sum())} | too cheap by "+' | '.join(out),flush=True)
show('live pair',J[J.book.isin(['apex_edge','spot_orb45'])]); show('Opening range',J[J.book=='spot_orb45']); show('Pullback',J[J.book=='apex_edge']); show('account (conductor)',J[J.book=='conductor']); show('every different purchase',J)
