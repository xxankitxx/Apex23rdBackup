"""Agent 25: the live pair's whole trade before 23 December. How much too cheap is the recorded offer at the purchase, how much too low the recorded bid at the sale,
one to two seconds later, after taking out the move of the last price over the same time? One measure, both sides, whole days redrawn."""
import hdr, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); rng=np.random.default_rng(25)
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str); C=C[C.book.isin(['apex_edge','spot_orb45'])&(C.session<'2026-12-23')].copy(); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s)
N=pd.concat([pd.read_pickle('near_0_23.pkl.gz'),pd.read_pickle('near_23_46.pkl.gz')]); N=N[N.session.isin(C.session.unique())]; I=N[N.side=='in'].set_index(['session','key','t'])[['a1','l1']].add_prefix('i_'); O=N[N.side=='out'].set_index(['session','key','t'])[['b1','l1']].add_prefix('o_')
J=C.join(I,on=['session','key','t_in']).join(O,on=['session','key','end']); f=lambda x,y: 100*(x.astype(float)/y.astype(float)-1)
J['buy']=f(J.i_a1,J.entry_ask)-f(J.i_l1,J.entry); J['sell']=f(J.o_b1,J.exit_bid)-f(J.o_l1,J.exit); J['floor']=J.buy-np.maximum(0,f(J.entry,J.entry_ask)); J=J.replace([np.inf,-np.inf],np.nan).dropna(subset=['buy','sell']); J=J[(J.buy.abs()<20)&(J.sell.abs()<20)]
J['round']=J.buy-J.sell; J['round_floor']=J.floor-J.sell
for n,b in (('live pair',['apex_edge','spot_orb45']),('Opening range',['spot_orb45']),('Pullback',['apex_edge'])):
    X=J[J.book.isin(b)].drop_duplicates(['session','key','t_in']); days=X.session.unique(); G={d:X[X.session==d] for d in days}; out=[]
    R=[pd.concat([G[d] for d in rng.choice(days,len(days))])[['buy','floor','sell','round','round_floor']].mean() for _ in range(600)]; R=pd.DataFrame(R)
    for c,w in (('buy','purchase too cheap'),('floor','the same with the rule'),('sell','sale too low'),('round','whole trade too kind'),('round_floor','whole trade with the rule')): out.append(f"{w} {X[c].mean():+.2f} % ({R[c].quantile(.025):+.2f} to {R[c].quantile(.975):+.2f})")
    print(f"{n} n {len(X)} | "+' | '.join(out),flush=True)
