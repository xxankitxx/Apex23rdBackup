"""Agent 25: is a whole trade booked too kindly? Purchase at the offer on screen, sale at the bid on screen, each against the offer / bid one to two seconds later.
Two measures, both sides alike: as it stood, and less what the index explains (delta x index move). Rule = agent 02's: pay the last price when it is above the offer. Whole days redrawn 5,000 times. Plus = too kind."""
import hdr, sys, numpy as np, pandas as pd
sys.stdout.reconfigure(encoding='utf-8'); rng=np.random.default_rng(25)
C=pd.read_pickle('cols.pkl.gz'); D=pd.read_csv('D:/ApexOptions/docs/194_ALL_RECORDED_TRADES_25DEC.csv',usecols=['session','book','key','t_in','delta_in','delta_out','trade_age_in'],encoding='utf-8-sig')
for x in (C,D):
    for c in ('session','key','book'): x[c]=x[c].astype(str)
    x['k']=x.t_in.round(3)
C=C.merge(D[['session','book','key','k','delta_in','delta_out']].drop_duplicates(['session','book','key','k']),on=['session','book','key','k'],how='left'); C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s); C=C[~(C.trade_age_in.astype(float)>600)]
N=pd.concat([pd.read_pickle('near_0_23.pkl.gz'),pd.read_pickle('near_23_46.pkl.gz')]); S=pd.read_pickle('spot_both.pkl')
j=lambda side,cols,pre: N[N.side==side].drop_duplicates(['session','key','t']).set_index(['session','key','t'])[cols].add_prefix(pre)
sp=lambda side,pre: S[S.side==side].drop_duplicates(['session','t']).set_index(['session','t'])[['now','nxt']].add_prefix(pre)
J=C.join(j('in',['a1'],'i_'),on=['session','key','t_in']).join(j('out',['b1'],'o_'),on=['session','key','end']).join(sp('in','i_'),on=['session','t_in']).join(sp('out','o_'),on=['session','end'])
print('delta at the sale, middle value: calls',round(J[J.key.str.endswith('CE')].delta_out.median(),2),'puts',round(J[J.key.str.endswith('PE')].delta_out.median(),2),'| missing',int(J.delta_out.isna().sum()))
J['delta_out']=J.delta_out.fillna(J.delta_in); e_in=100*J.delta_in*(J.i_nxt-J.i_now)/J.entry; e_out=100*J.delta_out*(J.o_nxt-J.o_now)/J.exit
J['buy_raw']=100*(J.i_a1/J.entry_ask-1); J['sell_raw']=-100*(J.o_b1/J.exit_bid-1); J['buy_idx']=J.buy_raw-e_in; J['sell_idx']=J.sell_raw+e_out; J['floor']=np.maximum(0,100*(J.entry/J.entry_ask-1))
J=J.replace([np.inf,-np.inf],np.nan).dropna(subset=['buy_raw','sell_raw','buy_idx','sell_idx','floor']); J=J[(J[['buy_raw','sell_raw','buy_idx','sell_idx']].abs()<20).all(axis=1)]
for m in ('raw','idx'): J['whole_'+m]=J['buy_'+m]+J['sell_'+m]; J['rule_'+m]=J['whole_'+m]-J.floor
c=['buy_raw','sell_raw','whole_raw','rule_raw','buy_idx','sell_idx','whole_idx','rule_idx']
def show(n,X):
    X=X.drop_duplicates(['session','key','t_in','end']); g=X.groupby('session')[c]; s=g.sum().values; w=g.size().values; k=rng.integers(0,len(w),(5000,len(w))); R=s[k].sum(1)/w[k].sum(1)[:,None]; lo,hi=np.quantile(R,[.025,.975],axis=0)
    print(f"{n} n {len(X)} days {len(w)}"); [print(f"     {v:10s} {X[v].mean():+.3f} % ({lo[i]:+.3f} to {hi[i]:+.3f})",flush=True) for i,v in enumerate(c)]
P=['apex_edge','spot_orb45']; old=J.session<'2026-12-23'
show('live pair, before 23 Dec',J[J.book.isin(P)&old]); show('live pair, all 46 days',J[J.book.isin(P)]); show('Opening range, all',J[J.book=='spot_orb45']); show('Pullback, all',J[J.book=='apex_edge']); show('every different trade',J)
