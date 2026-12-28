from com import *
M=pd.read_pickle(W+'M.pkl')
def sh(n,x): print(f'{n:46s}',{k:v for k,v in Q.card(x).items() if k in('days','trades','lost','avg','mid','avg_without_best2','day_avg','losing_days')},'gross %.2f'%(x.ret.mean() if len(x) else 0))
F=M[M.book==FO].copy(); F['gate']=[('block' if r in BLOCK else 'other way' if (r in('DIRECTIONAL','BREAKOUT') and rd and rd!=d) else 'ok' if isinstance(r,str) else '?') for r,rd,d in zip(F.q_regime,F.q_regime_dir,F.d)]
for per in ('L30','E16'):
    G=F[F.per==per]; print('==',per,len(G)); sh('all FO',G)
    ep={b:set(zip(M[(M.book==b)&(M.per==per)].day,M[(M.book==b)&(M.per==per)].episode)) for b in (S4,S5,NV)}
    for b in ep: 
        inn=[(a,e) in ep[b] for a,e in zip(G.day,G.episode)]; print(b,'episodes',len(ep[b]),'of which also in FO',sum(inn)); sh('  FO trade in same episode',G[inn])
    print(pd.crosstab(G.gate,pd.cut(G.q_S,[-.01,.1,.2,.3,.4,.5,.6,1]))); print(pd.crosstab(G.gate,pd.cut(G.q_S_novol,[-.01,.1,.2,.3,.4,.5,.6,.8,1])))
    not4=~pd.Series([(a,e) in ep[S4] for a,e in zip(G.day,G.episode)],index=G.index)
    for g in ('ok','block','other way'):
        H=G[(G.gate==g)&not4]; sh(f'{g}, not in S4',H)
        for lo,hi in ((0,.2),(.2,.3),(.3,.4),(.4,1.01)): sh(f'   S {lo}-{hi}',H[(H.q_S>=lo)&(H.q_S<hi)])
        for lo,hi in ((0,.4),(.4,.6),(.6,.8),(.8,1.01)): sh(f'   S_novol {lo}-{hi}',H[(H.q_S_novol>=lo)&(H.q_S_novol<hi)])
    print('regimes blocked'); 
    for r in sorted(G.q_regime.dropna().unique()): sh('  '+r,G[G.q_regime==r])
