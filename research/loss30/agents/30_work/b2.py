import numpy as np,pandas as pd,sys
sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
W='D:/ApexOptions/research/loss30/agents/30_work/'; Z=pd.read_csv(W+'all_books0.csv').set_index('book'); F=L.facts(); f=F[F.period=='last30']
R=pd.read_csv('D:/ApexOptions/research/loss30/agents/15_work/rules.csv'); R=R[R.book.str.startswith('real ')&R.day.isin(L.L30)]; R['g']=R.new_day_pct-R.old_day_pct; R['b']=R.book.str[5:]; print(R.idea.unique(),R.setting.unique(),R.b.nunique())
G=R.groupby(['b','idea','setting']).agg(day=('g','mean'),ch=('changed_trades','sum'),odd=('g',lambda v:v.iloc[::2].mean()),even=('g',lambda v:v.iloc[1::2].mean())).reset_index()
for b in Z.index:
    if int(Z.agent[b])<14: continue
    q=G[G.b==b]; own=Z.result[b]
    if len(q):
        t=q.sort_values('day').iloc[-1]; Z.loc[b,'best_change']=f"not to buy the same contract dearer than its own last sale, {t.setting} (agent 15 idea 2, rows of rules.csv)"; Z.loc[b,'result']=f"day {t.day:+.2f} points (odd {t.odd:+.2f}, even {t.even:+.2f}), {int(t.ch)} trades changed: FAILS overall"
    else: Z.loc[b,'best_change']='none tested on this account by itself'; Z.loc[b,'result']='-'
    Z.loc[b,'own_refusals']=own
S=lambda b:set(zip(*[f[f.book==b][c] for c in('day','rr','strike')],f[f.book==b].t_in.round(),f[f.book==b].t_out.round()))
B2=lambda b:set(x[:4] for x in S(b))
for a,b in (('lvl_trail_re','t28_gap'),('t28_ts','t28_gap_ts'),('t28_nohigh','t28_gap'),('t28_cheapK','t28_gap'),('conductor_m','conductor_f2'),('trial_summit','trial_entry'),('trial_summit','trial_plan_pressure'),('noise_brk','ec_noise_brk'),('p02_clock','p05_adaptive'),('conductor_pf','conductor_pp')): print(a,b,len(S(a)),len(S(b)),'same in and out',len(S(a)&S(b)),'same buy',len(B2(a)&B2(b)))
use=[b for b in Z.index if b.startswith('conductor') and b in set(f.book) and len(B2(b)&(B2('lvl_trail_re')-B2('spot_dual_lvl')))>3]; print('accounts holding level-trail re trades',use)
V={'p02_clock':'KEEP while p05_adaptive runs (its untouched twin); agent 13 says STOP','lvl_trail_re':'One of the two is enough: stop this one when conductor_candidate stops, keep its settings line; t28_gap stays','t28_gap':'KEEP, it is the same book as lvl_trail_re (184 of 184)','conductor_pf':'KEEP, treat pf, p4, pp alike: one live day each','conductor_p4':'KEEP, treat pf, p4, pp alike: one live day each','conductor_pp':'KEEP, treat pf, p4, pp alike: one live day each','t28_nohigh':'STOP (agent 05, newer and direct evidence); last night said KEEP','t28_cheapK':'STOP (agent 05, newer and direct evidence); last night said KEEP','ec_noise_brk':'STOP later or leave: 18 trades prove nothing; last night TOO FEW','spot_dc12_t12_first':'STOP, but then no book records first-touch entries (its _r003 also stops)','trial_summit':'STOP only together with the start-up check','trial_plan_pressure':'STOP only together with the start-up check','trial_entry':'STOP only together with the start-up check','conductor_s17':'STOP, but its settings line must stay','pgb_c20_9y':'STOP','c20_9v':'STOP'}
Z['checker_verdict']=[V.get(b,'as verdict') for b in Z.index]; Z=Z.reset_index()
c=['book','agent','trades','lost','losing_days','straight','gave_back','up10_lost','dear','dear_lost','avg','main_reason_lost','best_change','result','own_refusals','verdict','checker_verdict']
for k in ('trades','lost','losing_days','straight','gave_back','up10_lost','dear','dear_lost'): Z[k]=Z[k].fillna(0).astype(int)
Z['agent']=Z.agent.astype(int); Z[c].to_csv(W+'all_books.csv',index=False); print(len(Z),Z.book.is_unique,Z.isna().sum()[lambda x:x>0]); print(Z[Z.agent>=14][['book','best_change','result']].to_string(max_colwidth=110))
for t,m in (('books',Z.agent<=13),('accounts',Z.agent>13)): q=Z[m]; print(t,len(q),q.trades.sum(),q.lost.sum(),q.straight.sum(),q.gave_back.sum(),q.dear.sum(),q.dear_lost.sum(),'positive avg',(q.avg>0).sum())
print('losing records share by none tested', Z.best_change.fillna('nan').str.contains('none|nan|not tested|-').sum())
