import json,pickle,sys
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd
R=[]
for d in L.ALL:
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b)
    for k,v in b.items():
        if not isinstance(v,dict): continue
        for t in v.get('trades',[]):
            if not t.get('t_in'): continue
            w=t.get('weather_trig') or {}; a=t.get('advisors') or {}; s=t.get('signal_trig') or {}; e=t.get('fill_ev') or {}
            iv=(a.get('iv_late') or {}); 
            R.append((d,k,round(t['t_in'],2),t.get('trigger_t'),t.get('entry'),t.get('entry_ask'),t.get('qty'),t.get('trade_age_in'),e.get('max_step_gap_s'),bool(t.get('late_entry')),t.get('src'),
              s.get('iv_rise'),t.get('iv_rise_in'),iv.get('veto'),(a.get('premium') or {}).get('veto'),w.get('spread_pct'),w.get('premium'),w.get('prem_chg1_pct'),w.get('quote_age'),w.get('e_iv_atm'),w.get('atm_iv_med'),w.get('atm_iv_chg5'),
              t.get('fill_entry'),t.get('fill_in'),t.get('exit'),t.get('t_out'),t.get('fill'),t.get('mins_open')))
    del b
X=pd.DataFrame(R,columns='day book k trig_t entry2 ask_rec qty tage maxgap late src ivr_sig ivr_fill iv_late prem_veto w_spread w_prem w_chg1 w_age iv_atm iv_med iv_chg5 fill_entry fill_in x_exit x_tout filler mo'.split()).drop_duplicates(['day','book','k'])
F=L.facts(); F=F.assign(k=F.t_in.round(2)).merge(X,on=['day','book','k'],how='left')
rows=[]
for d,g in F.groupby('day'):
    D=L.B.day(d)
    for ix,r in zip(g.index,g.itertuples()):
        k=D.ix.get(L.B.key(r)); 
        if k is None or r.trig_t!=r.trig_t: continue
        i=D.sec(r.trig_t); j=D.sec(r.t_in)
        lo=max(0,i-300); m=(D.bid[k,lo:i+1]+D.ask[k,lo:i+1])/2
        rows.append((ix,D.ltp[k,i],D.bid[k,i],D.ask[k,i],D.ask[k,i-1],D.ask[k,j],D.ask[k,j-1],D.askq[k,j],D.askq[k,i],D.age[k,i],float(pd.Series(m).max()),D.bid[k,i-60],D.ask[k,i-60]))
Y=pd.DataFrame(rows,columns='ix s_ltp s_bid s_ask s_ask1 f_ask f_ask1 f_askq s_askq s_age hi5 b60 a60'.split()).set_index('ix')
F=F.join(Y); F.to_pickle('D:/ApexOptions/research/loss30/agents/17_work/x.pkl')
print(len(F),F.trig_t.notna().mean(),F.s_ask.notna().mean())
for a,b in(('ask_rec','f_ask'),('ask_rec','f_ask1'),('trigger_ltp','s_ltp')): print(a,b,(abs(F[a]-F[b])<.011).mean(), (F[a]/F[b]-1).abs().mean()*100)
sp=(F.s_ask-F.s_bid)/((F.s_ask+F.s_bid)/2)*100; sp1=F.w_spread; print('spread',(abs(sp-sp1)<.02).mean())
print(F[['w_spread','iv_late','iv_med','ivr_sig','qty','maxgap']].notna().groupby(F.day).mean().round(2).iloc[::5])
