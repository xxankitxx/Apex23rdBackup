"""Step 6: where the +18 % / 10 % lock (the only lock in the live pair) really lands, after spread and charges.
Each different trade once (day, option, entry second, sale price). Reads locks.csv."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import pandas as pd,numpy as np,re
H='D:/ApexOptions/research/ui30/doc195/04_work/'
d=pd.read_csv(H+'locks.csv')
def fee(q,v,buy,day):
    sl=-(-int(q)//(3510 if day<'2026-11-02' else 1755)); return 1.18*(20*sl+v*.0003563)+v*(.00003 if buy else .0015)
m=d.reason.str.extract(r'^LOCK \(([\d.]+) fell ([\d.]+) % from best ([\d.]+); armed \+(\d+) % at')
d['px'],d['fell'],d['best'],d['arm']=[m[i].astype(float) for i in range(4)]
print('arm levels',d.arm.value_counts(dropna=False).to_dict())
print('fell % below best, the trail',d.groupby('arm').fell.describe()[['count','min','50%','max']].round(1).to_string())
d=d[d.arm==18]
u=d.drop_duplicates(['session','key','time_in','entry','exit','qty']).copy()
u=u.sort_values('session'); one=u.drop_duplicates(['session','key','time_in','entry','exit']).copy()
print('sales by the +18 % lock',len(d),', different trades',len(one),'on',one.session.nunique(),'days')
one['floor']=one.best*.9
one['floor_pct']=100*(one.floor/one.entry-1); one['exit_pct']=100*(one.exit/one.entry-1); one['slip']=100*(one.exit/one.floor-1)
Q=780
def net(r,out,paid): return 100*((out-paid)*Q-fee(Q,paid*Q,True,r.session)-fee(Q,out*Q,False,r.session))/(paid*Q)
one['paid']=np.where(one.entry_ask>0,one.entry_ask,one.entry); one['sold']=np.where(one.exit_bid>0,one.exit_bid,one.exit)
one['after']=[net(r,r.sold,r.paid) for r in one.itertuples()]; one['floor_after']=[net(r,r.floor,r.paid) for r in one.itertuples()]
for k in ('floor_pct','exit_pct','slip','floor_after','after'): print(k,one[k].describe(percentiles=[.05,.25,.5,.75,.95]).round(2).to_dict())
print('sold below the floor on the print',(one.exit<one.floor-.005).sum(),'of',len(one),'; lost after spread and charges',(one.after<=0).sum(),'; below +3 % after costs',(one.after<3).sum())
print(one.sort_values('after')[['session','book','time_in','time_out','key','entry','paid','best','floor','exit','sold','floor_pct','exit_pct','floor_after','after','exit_fill_delay_s','reason']].head(12).to_string())
w=one[one.book=='spot_orb45']; o=d[d.book=='spot_orb45']; print('Opening range book itself: lock sales',len(o))
o=one[one.set_index(['session','key','time_in','entry','exit']).index.isin(o.set_index(['session','key','time_in','entry','exit']).index)]
print(o[['session','time_in','time_out','key','entry','paid','best','floor','exit','sold','floor_pct','floor_after','after']].round(2).to_string())
# the smallest floor, the moment it arms
for paid_over in (0,.0025,.005):
    e=150.; f=e*1.18*.9; p=e*(1+paid_over); print('at the moment it arms: floor +%.1f %% of the book price; account paid %.2f %% more -> after charges %.2f %%'%(100*(f/e-1),100*paid_over,100*((f-p)*Q-fee(Q,p*Q,True,'2026-12-28')-fee(Q,f*Q,False,'2026-12-28'))/(p*Q)))
