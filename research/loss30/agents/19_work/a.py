from c import *
fam=dict(B20=['apex_edge','edge_bracket_only','edge_breakout'],B10=['spot_ft_prem10'],T12=['spot_dc12_t12_first'],LDR=['c20_9y','c20_9x'],F12=['random_entry','futures_only','premium_momentum'],FSW=['fade_switch'])
R=rows(); inv={b:x for x,v in fam.items() for b in v}; R=R[R.book.isin(inv)]; rng=np.random.default_rng(3); O=[]; days=L.ALL[int(sys.argv[1])::3]
for d in days:
    D=day(d)
    for r in R[(R.day==d)&(R.expiry==D.exp)].itertuples():
        x=inv[r.book]; i=r.a; 
        if not 0<=i<N-100: continue
        s=sim(D,r.strike,r.rr,i,x)
        O.append((r.period,d,r.book,'real',r.cost,r.peak_bid)); 
        if s: O.append((r.period,d,r.book,'rebuilt',s[0],s[1]))
        off=r.strike-D.spot[i]; n=20 if r.book in('apex_edge','edge_bracket_only','edge_breakout','c20_9y') else 6
        for _ in range(n):
            t=int(rng.integers(300,20000 if not D.dte0 else 18500))
            for rr,nm in((r.rr,'random'),('PE' if r.rr=='CE' else 'CE','random other side')):
                o2=off if rr==r.rr else -off
                k=round((D.spot[t]+o2)/50)*50 if np.isfinite(D.spot[t]) else 0; v=sim(D,k,rr,t,x) if k else None
                if v: O.append((r.period,d,r.book,nm,v[0],v[1]))
pd.DataFrame(O,columns='period day book kind cost peak'.split()).to_pickle(W+f'a{sys.argv[1]}.pkl'); print(len(O))
