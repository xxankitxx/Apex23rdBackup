from lib import *
C=pd.read_csv('accounts.csv').set_index('account'); R=pd.read_csv('refused.csv').set_index('acct'); A,_=load(); A=A[A.day>='2026-11-12']; O=[]
skip={'conductor_xs':0,'conductor_f2':0,'trial_plan_pressure':0,'trial_entry':0}
for a,c in C.sort_values(['days','rs_fresh'],ascending=False).iterrows():
    if a in skip: continue
    z=A[(A.book==a)&(A.cost<=0)].groupby('src').cost.sum().nsmallest(2); r=R.loc[a]; n=lambda b:{'ts_c20_9y':'Leader ts','c20_9y':'Leader','st15_c20_9y':'Leader st15','apex_edge':'Pullback','spot_orb45':'Opening range','noise_brk':'Breakout'}.get(b,b)
    nm=a.replace('conductor_','').replace('conductor','conductor (live)')+{'conductor_m':' (= xs, f2)','trial_summit':' (= trial_plan_pressure, trial_entry)'}.get(a,'')
    O.append(f"| {nm} | {c.days:.0f} | {c.lost:.0f}/{c.trades:.0f} | {c.straight:.0f} / {c.small_up:.0f} / {c.up5+c.up10:.0f} | {c.dear_lost:.0f}/{c.dear:.0f} | {c.losing_days:.0f} | {c.avg:+.2f} | {c.rs_fresh/1000:+.0f}k | "+', '.join(f'{n(b)} {v:.0f}' for b,v in z.items())+f" | "+(f"{r.ref_lost:.0f}/{r.refused:.0f}, {r.ref_avg:+.1f}" if r.refused else '-')+f" | {r.beats:.0f} |".replace('| 0 |','| - |' if r.refused==0 else '| 0 |'))
open('table.md','w',encoding='utf8').write('\n'.join(O)); print('\n'.join(O))
