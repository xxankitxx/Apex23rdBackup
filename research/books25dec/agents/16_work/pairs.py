import pickle,pandas as pd,numpy as np,re
T=pd.DataFrame([{k:t[k] for k in('day','book','rr','strike','t_in','t_out','trigger_t','ep_type','ret_pct','reason','why')} for t in pickle.load(open('tr.pkl','rb'))]); T['t']=T.trigger_t.fillna(T.t_in)
print({b:len(T[T.book==b]) for b in('m1.5_s0.4','m2.0_s0.4','m2.5_s0.4','m1.5_s0.5','m2.0_s0.5','m2.5_s0.5')}, T[T.book=='m1.5_s0.4'].groupby('day').size().head(4).to_dict())
P=[('lvl_trail','lvl_trail_re','re-entry rules + 10 min expiry hold'),('lvl_trail_re','lvl_trail_rx','reentry_any'),('lvl_trail_rx','lvl_trail_rx_c10','cheap 600'),('lvl_trail_re','t28_gap','gap block'),('t28_ts','t28_gap_ts','gap block'),('t28_gap','t28_dur20','20 min impulse'),('t28_gap','t28_ivfall','IV fall'),('t28_gap','t28_bidpile','bid pile'),('t28_gap','t28_nohigh','5-min high'),('t28_gap','t28_req','reach'),('t28_req','t28_cheap','5-min high'),('t28_nohigh','t28_cheap','reach'),('t28_gap','t28_cheapK','cheap strike (expiry)'),('lvl_trail_re','t28_d46','strike 0.46'),('t28_gap','t28_mh15','15 min'),('t28_gap','t28_tt8','tight trail'),('t28_gap','t28_st20','spot trail 20'),('spot_pb45','spot_dual','expiry'),('spot_dual','spot_dual_rg','range gate'),('spot_dual_rg','spot_dual_lvl','book level'),('spot_dual_lvl','edge_gate_only','gate'),('edge_gate_only','edge_gate_trail','trail'),('t28_core','t28_core_fill','fill'),('t28_core_fill','t28_all','time stop'),('m2.0_s0.5','m2.0_s0.5_ivinterp','iv'),('m2.0_s0.5','m2.0_s0.5_novol','novol'),('m2.0_s0.5','m2.0_s0.5_bookexit','book exit'),('m2.0_s0.5','m2.0_s0.5_d20','stop 20'),('m2.0_s0.5','m2.0_s0.5_tvfast','tv'),('m2.0_s0.5','m2.0_s0.5_trend','trend')]
def J(a,b,same=True):
    f=max(T[T.book==a].day.min(),T[T.book==b].day.min()); A=T[(T.book==a)&(T.day>=f)]; B=T[(T.book==b)&(T.day>=f)]; m=0; used=set(); oa=[]; ex=0; ks=0
    for r in A.itertuples():
        c=B[(B.day==r.day)&(B.rr==r.rr)&((B.t-r.t).abs()<=3)]
        if len(c): m+=1; used.add(c.index[0]); ks+=c.strike.iloc[0]!=r.strike; ex+=abs(c.t_out.iloc[0]-r.t_out)>3
        else: oa.append(r)
    ob=B[~B.index.isin(used)]; return len(A),len(B),m,ks,ex,oa,ob
for a,b,w in P:
    na,nb,m,ks,ex,oa,ob=J(a,b); print(f'{a:16} {b:20} {w:26} {na:4} {nb:4} both {m:4} | only first {len(oa):3} only second {len(ob):3} | other strike {ks:3} other sale {ex:3}')
hm=lambda t:pd.to_datetime(t+19800,unit='s').strftime('%H:%M:%S')
for a,b in(('lvl_trail_re','t28_gap'),('t28_ts','t28_gap_ts'),('t28_gap','t28_bidpile'),('lvl_trail_re','lvl_trail_rx')):
    na,nb,m,ks,ex,oa,ob=J(a,b); print('--',a,b); [print('  first',r.day,hm(r.t),r.rr,r.ep_type,r.ret_pct,r.reason[:40]) for r in oa]; [print('  second',r.day,hm(r.t),r.rr,r.ep_type,r.ret_pct,r.reason[:40]) for r in ob.itertuples()]
